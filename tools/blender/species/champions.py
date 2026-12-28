"""The four champions of the kart race, rivals only: champ_snow, champ_room, champ_dino, champ_space (docs/references/kart_champions.jpg).
They are seen from behind most of the time, so every one has something to look at on its back."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector, noise

from penguin_base import belly_and_back, lay, plain, smooth
from shapes import blob, join, material, painted, sheet, tube
from species.dressed import power
from species.friends import glassy, hair_uv, lively_eyes, smile, smooth_step
from species.heroes import skin
from species.special import boots, box, button, one_sided, sleeves, turned
from species.wild import clear_face, dark_wings, level, ray, spike, unit

TAU = 2 * math.pi
BLACK = "#3a3e4e"


# --- shared ---

def fluff(obj, amount, size):
    """Fur: the points of a finely divided thing go out in round clumps."""
    mesh = obj.data
    mesh.update()
    where = [v.co + v.normal * amount * (1.0 - 2.0 * noise.voronoi(v.co / size)[0][0] ** 1.5) for v in mesh.vertices]
    for v, q in zip(mesh.vertices, where):
        v.co = q
    mesh.update()
    return obj


def clear(tint, alpha, name="glass"):
    glassy()
    skin_ = bpy.data.materials[name].node_tree.nodes["Principled BSDF"]
    skin_.inputs["Base Color"].default_value = material("tint", tint).node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    skin_.inputs["Alpha"].default_value = alpha
    return bpy.data.materials[name]


def looks_out(obj, way):
    """A one-sided sheet whose faces must look the given way."""
    if sum(f.normal.dot(way) * f.area for f in obj.data.polygons) < 0:
        obj.data.flip_normals()
    return obj


# --- champ_snow: a hat with ear flaps and ski goggles ---

SKY, CREAM, ORANGE = "#a3c3e4", "#f4e6c8", "#f07a24"
CROWN = (0.462, 0.455, 0.02, 0.84, 0.96)  # the hat is an egg over the head
CROWN_AT = np.array((0, 0.018, 0.050))


def hat_low(a):
    """The lower edge of the hat: over the goggles in front, down to the neck behind."""
    return -0.115 + 0.345 * smooth_step((math.cos(a) + 0.15) / 1.0)


def on_hat(a, z, out=0.0):
    """A place on the hat; a = angle from the front, z in the space of the head."""
    q = ray(CROWN, unit((math.sin(a), -math.cos(a) * CROWN[4], 0)))
    k = math.sqrt(max(0.0, 1 - (abs(z - CROWN_AT[2]) / CROWN[1]) ** 2.15))
    return CROWN_AT * (1, 1, 0) + q * k + (0, 0, z) + unit((q[0] * k, q[1] * k, (z - CROWN_AT[2]) * 0.9 + 1e-6)) * out


def snow_hat(p):
    def cloth(a, v):
        c = plain(np.zeros(a.shape + (3,)), SKY)
        c = lay(c, "#8fb2d8", (np.sin(a * 7 + 3 * np.sin(v * 9)) * np.sin(v * 21 + 2 * np.sin(a * 5)) > 0.25) * 0.35)
        rng = np.random.default_rng(4)
        for _ in range(130):  # snow on it
            a0, v0, size = rng.uniform(-math.pi, math.pi), rng.uniform(0.02, 0.9), rng.uniform(0.010, 0.026)
            c = lay(c, "#e4f0fb", smooth(size - np.hypot((a - a0) * 0.42 * math.cos(v0 * math.pi / 2), (v - v0) * 0.55), 0.012) * 0.8)
        return lay(c, "#7fa3cc", smooth(0.03 - np.abs(np.abs(a) - math.pi / 2), 0.03) * 0.7)
    wool = painted("wool", cloth, 256)
    wool.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    blue, fur = material("wool_plain", SKY, 0.95), material("fur", CREAM, 1.0)
    top = CROWN_AT[2] + CROWN[1]

    def crown(u, v):
        a = TAU * (u - 0.5)
        low = hat_low(a)
        return on_hat(a, low + (top - low) * math.sin(math.pi / 2 * v))
    o = sheet("crown", crown, 32, 11, wool, closed=True)
    hair_uv(o, 32, 12, True, v=(0, 1))
    p.add("Head", o, blob("button", (0.040, 0.040, 0.026), (0, CROWN_AT[1], top), fur, around=10, rings=6))
    # fur along the edge behind and at the sides
    ring = [on_hat(a, hat_low(a) + 0.012, 0.004) for a in np.linspace(0.62, TAU - 0.62, 60)]
    p.add("Head", fluff(tube("edge", ring, 0.056, fur, 10, 1), 0.026, 0.075))

    # the big turned-up flap in front
    def front(u, v):
        t = TAU * u
        r = math.sin(math.pi * min(v, 0.999) * 0.5) if v < 1 else 1.0
        x, z = power(math.cos(t), 0.55) * r, power(math.sin(t), 0.6) * r
        return on_hat(x * 0.86, 0.352 + z * 0.128, 0.014 + 0.066 * max(0.0, 1 - r ** 6) ** 0.5)
    o = sheet("front", lambda u, v: front(u, max(v, 0.002)), 44, 13, fur, closed=True)
    p.add("Head", fluff(looks_out(o, (0, -1, 0)), 0.034, 0.088))

    # ear flaps with fur round them and a string
    for side, tag in ((-1, "L"), (1, "R")):
        pivot = on_hat(side * 1.50, 0.035, 0.025)

        def flap(x, z, out):  # x = -1 .. 1 across (forward), z down in metres
            bow = 0.050 * math.sin(math.pi * min(1.0, z / 0.36)) + 0.16 * z * z
            return np.array((side * (bow + out), -x + 0.03 * z, -z))

        def edge(t):
            c, s = math.cos(t), math.sin(t)
            return power(c, 0.75) * 0.135 * (1 + 0.10 * s), 0.152 + power(s, 0.75) * 0.152
        rows = ((0.002, 0.041), (0.6, 0.040), (0.95, 0.024), (0.95, -0.018), (0.6, -0.026), (0.002, -0.026))

        def leather(u, v):
            k, out = rows[round(v * 5)]
            x, z = edge(TAU * u)
            return flap(x * k, 0.152 + (z - 0.152) * k, out)
        cloth_ = sheet("flap", leather, 16, 5, blue, closed=True)
        cloth_.data.materials.append(fur)
        for f in cloth_.data.polygons:
            if f.index >= 16 * 3:
                f.material_index = 1
        rim = fluff(tube("rim", [flap(*edge(t), 0.008) for t in np.linspace(0, TAU, 34, endpoint=False)], 0.036, fur, 8, 1, closed=True, up=(1, 0, 0)), 0.021, 0.070)
        end = flap(0, 0.320, 0.0)
        string = tube("string", [end, end + (side * 0.025, 0.005, -0.065), end + (side * 0.075, -0.012, -0.110)], [0.014, 0.014, 0.020], material("string", "#7d8797", 0.8), 6, 3)
        p.sway("Flap" + tag, "Head", pivot, [cloth_, rim, string])


def ski_goggles(p):
    frame, dark = material("frame", ORANGE, 0.35), material("frame_dark", "#c9561a", 0.45)

    def place(x, z, out):
        return np.array((x, -0.92 * math.sqrt(max(0.02, 0.475 ** 2 - x * x)) + 0.020 - out, z))

    def outline(t, k):
        c, s = math.cos(t), math.sin(t)
        x, z = 0.325 * power(c, 0.62), 0.066 + 0.152 * power(s, 0.66)
        if s < 0:  # room for the beak
            z += 0.105 * math.exp(-(x / 0.105) ** 4)
        return x * (1 + (k - 1) * 0.55), 0.080 + (z - 0.080) * k
    rows = ((1.06, -0.115), (1.10, -0.030), (1.13, 0.012), (1.08, 0.030), (0.94, 0.028), (0.86, 0.010), (0.86, -0.020))

    def ring(u, v):
        k, out = rows[round(v * 6)]
        x, z = outline(TAU * u, k)
        return place(x, z, out)
    p.add("Head", sheet("frame", ring, 44, 6, frame, closed=True))
    glass = sheet("glass", lambda u, v: place(*_toward(outline(TAU * u, 0.89), v), 0.004 + 0.014 * (1 - v * v)),
                  32, 4, clear("#8fd2f5", 0.36), closed=True)
    p.add("Head", looks_out(glass, (0, -1, 0)))
    shine = material("shine", "#ffffff", 0.2)
    for x, r in ((-0.215, 0.011), (-0.180, 0.006), (0.135, 0.009)):
        p.add("Head", tube("glint", [place(x + k * 0.050, 0.115 + 0.070 * k, 0.017) for k in (0, 0.5, 1)], [r * 0.5, r, r * 0.5], shine, 5, 2))

    def strap(u, v):  # over the hat, so that it is seen from behind
        a = 0.74 + (TAU - 1.48) * v
        s = TAU * u
        near = smooth_step((min(a, TAU - a) - 0.74) / 0.50)
        z = 0.070 + 0.036 * power(math.sin(s), 0.5)
        far = on_hat(a, z, -0.028 + 0.044 * smooth_step((min(a, TAU - a) - 1.35) / 0.35) + 0.012 * power(math.cos(s), 0.5))
        x = math.copysign(0.340, math.sin(a))
        return far * near + (place(x, z, -0.030) + (math.copysign(0.012, x) * math.cos(s), 0, 0)) * (1 - near)
    p.add("Head", sheet("strap", strap, 8, 40, frame, closed=True, caps=True))
    for side in (-1, 1):
        q = on_hat(side * 2.6, 0.070, 0.026)
        p.add("Head", box("buckle", q, unit(q * (1, 1, 0)), (0.030, 0.050), 0.016, dark, soft=0.004, around=12))


def _toward(q, v):
    return np.array((q[0] * max(v, 0.002), 0.085 + (q[1] - 0.085) * max(v, 0.002)))


def champ_snow(p):
    lively_eyes(p, "#5b82c4")
    snow_hat(p)
    ski_goggles(p)
    smile(p, 0.42)
    dark_wings(p)


# --- champ_room: a pot on the head, a checked scarf ---

def champ_room(p):
    lively_eyes(p, "#5b82c4")
    pot(p)
    neckerchief(p)
    smile(p, 0.42)
    dark_wings(p)


def pot(p):
    def shine(a, v):
        c = plain(np.zeros(a.shape + (3,)), "#aab4bf")
        for at, wide, color, k in ((-0.75, 0.30, "#e9eff4", 0.9), (-0.25, 0.07, "#dfe7ee", 0.6), (0.95, 0.25, "#7f8a97", 0.6), (1.75, 0.22, "#d9e1e8", 0.7), (2.75, 0.30, "#84909d", 0.55), (-1.75, 0.35, "#828d9a", 0.6), (-2.55, 0.22, "#e2e9ef", 0.75)):
            c = lay(c, color, np.exp(-((a - at) / wide) ** 2) * k)
        return c
    steel = painted("steel", shine, 256)
    steel.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.28
    grey, dark, inside = material("steel_plain", "#b4bec8", 0.28), material("handle", "#59616e", 0.5), material("inside", "#717b88", 0.5)
    lean, tip = 0.10, -0.07  # to the back, to the side
    up = unit((math.sin(tip), math.sin(lean), math.cos(lean)))
    x = unit(np.cross((0, 1, 0), up))
    y = np.cross(up, x)
    base = np.array((0, 0.020, 0.172))
    rows = ((0.385, 0.030), (0.398, -0.004), (0.424, -0.006), (0.434, 0.006), (0.428, 0.022), (0.404, 0.034), (0.398, 0.050), (0.390, 0.170), (0.382, 0.282), (0.370, 0.310), (0.342, 0.328), (0.300, 0.332), (0.150, 0.329), (0.001, 0.328))
    n = len(rows) - 1

    def wall(u, v):
        r, h = rows[round(v * n)]
        a = TAU * (u - 0.5)
        return base + x * math.sin(a) * r - y * math.cos(a) * r + up * h
    o = sheet("pot", wall, 40, n, steel, closed=True)
    hair_uv(o, 40, n, True, v=(0, 1))
    p.add("Head", o, sheet("inside", lambda u, v: base + x * math.sin(TAU * u) * (0.386 - 0.11 * v) - y * math.cos(TAU * u) * (0.386 - 0.11 * v) + up * (0.028 + 0.02 * v), 28, 1, inside, closed=True, both=True))
    for r in (0.300, 0.215):  # rings on the bottom, which is the top now
        p.add("Head", tube("ring", [base + x * math.sin(t) * r - y * math.cos(t) * r + up * 0.3295 for t in np.linspace(0, TAU, 30, endpoint=False)], 0.0055, inside, 5, 1, closed=True))
    # the handle, to its left side
    a = 1.32
    out = x * math.sin(a) - y * math.cos(a)
    across = np.cross(up, out)
    way = unit(out - up * 0.20)
    root = base + out * 0.388 + up * 0.165
    p.add("Head", box("plate", root - out * 0.006, out, (0.080, 0.048), 0.018, grey, up=up, soft=0.006, around=20))
    for s in (-1, 1):
        p.add("Head", blob("rivet", (0.015, 0.015, 0.015), root + out * 0.014 + across * 0.054 * s, material("rivet", "#e6ecf1", 0.25), around=8, rings=5))
    p.add("Head", tube("neck", [root, root + way * 0.075, root + way * 0.150], [0.032, 0.026, 0.030], grey, 10, 3))

    def grip(u, v):
        t = TAU * u
        k = (0.55, 0.92, 1.0, 0.98, 1.06, 1.16, 1.20, 1.0, 0.55)[round(v * 8)]
        far = (0.115, 0.122, 0.150, 0.220, 0.290, 0.345, 0.385, 0.412, 0.420)[round(v * 8)]
        return root + way * far + across * power(math.cos(t), 0.8) * 0.042 * k + np.cross(way, across) * power(math.sin(t), 0.8) * 0.027 * k
    p.add("Head", sheet("grip", grip, 14, 8, dark, closed=True, caps=True))
    for s in (-1, 1):
        hole = root + way * 0.368 + np.cross(way, across) * 0.0315 * s
        p.add("Head", tube("hole", [hole + (way * math.cos(t) * 0.017 + across * math.sin(t) * 0.013) for t in np.linspace(0, TAU, 12, endpoint=False)], 0.0055, grey, 5, 1, closed=True),
              blob("dark", (0.013, 0.013, 0.005), hole, material("hole", "#2f343d", 0.8), around=8, rings=4))


CHECK = 0.092  # a red and a white stripe


def gingham():
    def paint(a, v):
        u = a / TAU + 0.5
        c = plain(np.zeros(u.shape + (3,)), "#fffaf4")
        for t in (u, v):
            c = c * (1 - np.stack([k * smooth(0.25 - np.abs(t - 0.5), 0.02) for k in (0.07, 0.50, 0.50)], -1))
        return c
    mat = painted("checks", paint, 128)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    return mat


def neckerchief(p):
    cloth, line = gingham(), material("checks_edge", "#cf3d3d", 0.9)
    z = 0.935 - p.body_z

    def roll(a, s):  # the rolled cloth round the neck, lower in front
        r = 0.052 + 0.014 * math.cos(a) ** 2 + 0.005 * math.sin(3 * s + 5 * a)
        k = 0.345 + math.cos(s) * r * 1.05
        return np.array((k * math.sin(a), -0.94 * k * math.cos(a) + 0.005, z - 0.045 * math.cos(a) + r * math.sin(s) * 1.15))
    o = sheet("roll", lambda u, v: roll(TAU * v, -TAU * u), 12, 40, cloth, closed=True)
    hair_uv(o, 12, 40, True, u=(0, 4), v=(0, 24))
    p.add("Body", o)
    knot = np.array((-0.020, -0.400, z - 0.055))
    k = blob("knot", (0.062, 0.046, 0.058), knot, cloth, around=12, rings=8)
    hair_uv(k, 12, 8, True, u=(0, 3), v=(0, 1.2))
    p.add("Body", k)

    def end(side, long, wide, lean):
        def point(u, v):
            t = TAU * u
            w = wide * (0.40 + 0.60 * smooth_step(v * 1.6)) * (1.0 if v < 1 else 0.96)
            return np.array((power(math.cos(t), 0.6) * w + lean * v * long + side * 0.02, power(math.sin(t), 0.8) * 0.014 - 0.030 * math.sin(math.pi * 0.8 * v) - 0.012 * math.cos(t * 1.0) * side, -long * v - 0.02 * math.cos(t) * side * v))
        e = sheet("end", point, 12, 6, cloth, closed=True, caps=True)
        return hair_uv(e, 12, 6, True, u=(0, 3), v=(0, long / CHECK))
    p.sway("Scarf", "Body", knot, [end(-1, 0.150, 0.050, -0.45), end(1, 0.215, 0.056, 0.30)])

    # the cape behind: from the neck down and away, with two corners
    body = skin(p)

    def hang(u, v):
        b = (u * 2 - 1)
        a = math.pi - b * 1.12
        start = body(a, 0.945, 0.050) * (1, 1, 1)
        low = 0.520 - p.body_z - 0.060 * math.cos(math.pi * b) - 0.03 * b
        finish = np.array((0.560 * math.sin(b * 1.18), 0.600 - 0.30 * (1 - math.cos(b * 1.2)), low))
        q = start + (finish - start) * np.array((v ** 0.8, v ** 0.9, v))
        fold = math.cos(b * 10.0) * 0.030 + math.cos(b * 17 + 1) * 0.012 * v
        q[:2] += np.array((math.sin(b), math.cos(b))) * (fold * v ** 0.7 + 0.045 * math.sin(math.pi * min(1.0, v * 1.1)))
        return q
    across, along = 26, 9
    o = sheet("cape", hang, across, along, cloth, both=True)
    if sum(f.normal.y for f in o.data.polygons[:across * along]) < 0:
        o.data.flip_normals()
    hair_uv(o, across, along, False, u=(0, 9), v=(0, 5))
    edge = [hang(0, v) for v in np.linspace(0, 1, 7)] + [hang(u, 1) for u in np.linspace(0, 1, 27)[1:]] + [hang(1, v) for v in np.linspace(1, 0, 7)[1:]]
    pivot = body(math.pi, 0.945, 0.040)
    things = [o, tube("edge", edge, 0.0095, line, 5, 1)]
    for t in things:
        for v in t.data.vertices:
            v.co = v.co - Vector(pivot)
    p.sway("Cape", "Body", pivot, things)


# --- champ_dino: a hood with the head of a dinosaur ---

GREEN, SPOT, BONE, LIME = "#76b83c", "#4f9434", "#e9cf62", "#eff2b4"
HOOD = (0.462, 0.438, 0.14, 0.86, 0.96)
HOOD_AT = np.array((0, 0.022, 0.012))


def dino_body(p, a, v, s):
    c = belly_and_back(p, a, v, s)
    strip = 0.40 * np.clip((v - 0.10) / 0.55, 0, 1) ** 0.7 + 0.12  # the costume goes on along the spine
    behind = math.pi - np.abs(a)
    c = lay(c, SPOT, smooth(strip + 0.035 - behind, 0.03))
    return lay(c, GREEN, smooth(strip - behind, 0.03))


def hood(p):
    green, edge, spot = material("hood", GREEN, 0.75), material("hood_edge", "#5fa336", 0.75), material("hood_spot", SPOT, 0.8)
    count = 40

    def way(turn):
        c, s = math.cos(turn), math.sin(turn)
        x = 0.375 * power(c, 0.80)
        z = 0.225 * s if s > 0 else -0.345 * abs(s) ** 1.1
        return unit((x, -HOOD[0] * HOOD[4] * math.sqrt(max(1 - (x / HOOD[0]) ** 2 - (z / HOOD[1]) ** 2, 0.02)), z))

    def shell(u, v):
        start = way(TAU * u)
        back = np.array((0, 1.0, 0))
        angle = math.acos(np.dot(start, back))
        t = v * 0.9995
        return HOOD_AT + ray(HOOD, (start * math.sin(angle * (1 - t)) + back * math.sin(angle * t)) / math.sin(angle))
    p.add("Head", sheet("hood", shell, count, 14, green, closed=True),
          tube("edge", [HOOD_AT + ray(HOOD, way(TAU * i / count)) * 0.985 for i in range(count)], 0.032, edge, 7, 1, closed=True, up=(0, 1, 0)))
    # a soft collar on the shoulders
    body = skin(p)

    def collar(u, v):
        a = TAU * u
        k = 0.5 + 0.5 * math.cos(a)  # 1 in front
        drop = 0.115 + 0.055 * (1 - k)
        return body(math.atan2(math.sin(a), math.cos(a)), 0.965 - 0.055 * k - drop * v, 0.004 + 0.040 * math.sin(math.pi * min(1.0, 0.10 + 0.90 * v)) ** 0.6)
    p.add("Body", sheet("collar", collar, 36, 6, green, closed=True))
    rng = np.random.default_rng(8)
    for side in (-1, 1):  # darker spots on the cheeks and behind
        for a, e, r in ((1.42, 0.42, 0.044), (1.72, 0.20, 0.050), (1.50, 0.02, 0.034), (1.92, -0.12, 0.040), (1.66, -0.32, 0.030), (2.14, 0.34, 0.036), (2.36, 0.02, 0.046), (2.20, -0.38, 0.032), (1.98, 0.66, 0.034), (2.52, 0.62, 0.030)):
            d = unit((side * math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
            q = HOOD_AT + ray(HOOD, d)
            size = r * rng.uniform(0.85, 1.1)
            p.add("Head", blob("spot", (size, 0.006, size * 1.15), q, spot, rot=(-e * 0.9, 0, math.atan2(d[0], -d[1])), around=12, rings=4))


def snout(p):
    """The upper jaw over the face like the peak of a cap, with teeth, nostrils and the eyes on top."""
    green, dark, white = material("hood", GREEN, 0.75), material("hood_edge", "#5fa336", 0.75), material("tooth", "#fff7df", 0.4)
    # along the snout: y, half width, middle z, half height above, below
    rows = ((0.030, 0.290, 0.255, 0.150, 0.050), (-0.200, 0.320, 0.250, 0.186, 0.062), (-0.320, 0.298, 0.240, 0.165, 0.062), (-0.410, 0.285, 0.232, 0.150, 0.062), (-0.490, 0.275, 0.230, 0.148, 0.060),
            (-0.550, 0.248, 0.230, 0.136, 0.056), (-0.592, 0.195, 0.228, 0.106, 0.046), (-0.616, 0.108, 0.226, 0.060, 0.028), (-0.624, 0.004, 0.225, 0.003, 0.003))

    def skin_(t, k):
        """t = angle, 0 = its left side, up is positive; k = 0 .. 8 along."""
        i = min(int(k), 7)
        y, w, z, high, low = np.array(rows[i]) * (1 - k + i) + np.array(rows[i + 1]) * (k - i)
        c, s = math.cos(t), math.sin(t)
        return np.array((power(c, 0.75) * w, y, z + power(s, 0.85) * (high if s > 0 else low)))
    p.add("Head", sheet("snout", lambda u, v: skin_(TAU * u, v * 8), 28, 16, green, closed=True, caps=True))
    lip = [skin_(-0.30, k) + (0.004, 0, 0) for k in np.linspace(1.2, 6.6, 9)]
    lip = lip + [(0, -0.622, 0.212)] + [q * (-1, 1, 1) for q in lip[::-1]]
    p.add("Head", tube("lip", lip, 0.017, dark, 7, 2))
    # teeth: along the lip
    spots = [(1.75, 1.0), (3.2, 1.2), (4.9, 1.25)]
    for side in (-1, 1):
        for k, size in spots:
            q = skin_(-0.55, k) * (side, 1, 1)
            p.add("Head", blob("tooth", (0.034 * size, 0.030 * size, 0.054 * size), q + (0, 0.004, -0.024), white, rot=(math.pi, 0, 0), taper=0.80, axis=2, around=9, rings=6))
        p.add("Head", blob("tooth", (0.038, 0.030, 0.060), (side * 0.090, -0.585, 0.162), white, rot=(math.pi, 0, 0), taper=0.80, axis=2, around=9, rings=6))
        # nostrils with a swollen rim
        q = np.array((side * 0.105, -0.548, 0.352))
        p.add("Head", blob("bump", (0.064, 0.060, 0.044), q + (0, 0.018, -0.012), green, around=12, rings=7),
              blob("nostril", (0.025, 0.016, 0.028), q + (side * 0.006, -0.036, 0.010), material("nostril", "#2f5a24", 0.8), rot=(-0.6, side * 0.35, 0), around=9, rings=5))
        # the eye in its bump
        e = np.array((side * 0.268, -0.215, 0.328))
        look = unit((side * 0.62, -1.0, 0.18))
        turn = math.atan2(look[0], -look[1])
        p.add("Head", blob("lid", (0.108, 0.112, 0.112), e + (0, 0.022, 0.002), green, around=16, rings=10),
              blob("white", (0.086, 0.054, 0.094), e + look * 0.062, material("white", "#ffffff", 0.3), rot=(0, 0, turn), around=14, rings=9),
              blob("pupil", (0.054, 0.028, 0.066), e + look * 0.098 + (-side * 0.006, 0, 0), material("eye", "#15110f", 0.12), rot=(0, 0, turn), around=12, rings=8),
              blob("shine", (0.019, 0.010, 0.021), e + look * 0.125 + (-0.014, 0, 0.026), material("shine", "#ffffff", 0.2), around=7, rings=5))
        wide = unit((math.cos(turn), math.sin(turn), 0))
        brow = [e + look * 0.055 + wide * math.cos(t) * 0.100 + np.array((0, 0, 0.004 + math.sin(t) * 0.094)) for t in np.linspace(0.25, math.pi - 0.25, 6)]
        p.add("Head", tube("brow", brow, [0.010, 0.018, 0.021, 0.021, 0.018, 0.010], dark, 6, 2))


def champ_dino(p):
    lively_eyes(p, "#5b82c4")
    hood(p)
    snout(p)
    bone = material("spikes", BONE, 0.6)
    for t, size in ((1.50, 0.92), (1.98, 1.10), (2.46, 1.08), (2.92, 0.96), (3.36, 0.84)):  # over the hood: t = angle from the front
        d = np.array((0, -math.cos(t), math.sin(t)))
        q = spike("spike", HOOD_AT + ray(HOOD, d), d, (0, d[2], -d[1]), (0.090 * size, 0.060 * size, 0.135 * size), bone)
        p.add("Head", soft(q))
    for v, size in ((0.665, 0.92), (0.545, 0.86), (0.43, 0.78), (0.325, 0.66)):
        n = p.normal("Body", math.pi, v) + (0, 0, 0.25)
        p.add("Body", soft(spike("spike", p.at("Body", math.pi, v, 0.012 if v < 0.6 else 0.040), n, p.at("Body", math.pi, v + 0.05) - p.at("Body", math.pi, v), (0.080 * size, 0.054 * size, 0.115 * size), bone)))
    smile(p, 0.42)
    dark_wings(p)


def soft(obj):
    for f in obj.data.polygons:
        f.use_smooth = True
    return obj


# --- champ_space: a silver suit in a glass globe ---

SUIT, BLUE, STEEL = "#dad8d5", "#4f93dd", "#98a1ae"
GLOBE = 0.455
MIDDLE = np.array((0, 0, 0.020))


def globe(p):
    white, grey, dark = material("shell", SUIT, 0.35), material("grey", STEEL, 0.4), material("dark", "#7d8694", 0.45)
    lining = material("lining", "#6d7788", 0.7)
    blue = material("orange", BLUE, 0.5)
    one_sided(white, lining)

    def ball(turn, tilt, r):
        s = math.sin(tilt)
        return MIDDLE + r * np.array((s * math.cos(turn), -math.cos(tilt), s * math.sin(turn)))

    def opening(turn):
        return math.radians(60 + 13 * math.cos(turn) ** 2 - 6 * max(0.0, -math.sin(turn)))
    inner = GLOBE

    def shell(r, inside):
        def point(u, v):
            turn = TAU * (u if inside else -u)
            return ball(turn, opening(turn) + (math.pi - opening(turn)) * v * 0.9999, r)
        return point
    p.add("Head", sheet("shell", shell(inner, False), 36, 9, white), sheet("lining", shell(inner * 0.95, True), 28, 4, lining))
    ring = np.linspace(0, TAU, 20, endpoint=False)
    p.add("Head", tube("rim", [ball(t, opening(t), inner * 1.0) for t in ring], 0.028, grey, 8, 2, closed=True, up=(0, 1, 0)))
    # a blue stripe with thin seams from the brow to the neck
    for x, r, mat in ((0.0, 0.0, blue), (-0.105, 0.0045, dark), (0.105, 0.0045, dark)):
        turns = np.linspace(math.radians(62), math.radians(228), 18)
        far = math.sqrt(inner ** 2 - x * x)
        line = [MIDDLE + (x, -far * math.cos(t), far * math.sin(t)) for t in turns]
        if r:
            p.add("Head", tube("seam", line, r, mat, 4, 1))
        else:
            p.add("Head", sheet("stripe", lambda u, v, turns=turns: MIDDLE + (0.052 * power(math.cos(TAU * u), 0.5), *((np.array((-math.cos(t_(turns, v)), math.sin(t_(turns, v))))) * (inner + 0.004 + 0.006 * power(math.sin(TAU * u), 0.5)))), 8, 17, mat, closed=True, caps=True))
    for side in (-1, 1):  # ear pieces, through the glass
        d = unit((side, 0.10, -0.05))
        at = MIDDLE + d * (GLOBE - 0.030)
        p.add("Head", button("ear", at, d, 0.118, 0.092, grey, 22), button("ear", at + d * 0.086, d, 0.082, 0.022, white, 18), button("ear", at + d * 0.106, d, 0.044, 0.012, blue, 14))
    # clear glass that swells out in front; not over the shell, because glass throws a shadow, too
    glass = clear("#bfe4fb", 0.17)
    pixels = np.ones((64, 8, 4), dtype=np.float32)
    v = (np.arange(64) + 0.5) / 64
    pixels[..., :3] = (0.66, 0.86, 1.0)
    pixels[..., 3] = (0.045 + 0.40 * v ** 5)[:, None]
    image = bpy.data.images.new("globe", 8, 64, alpha=True)
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    node = glass.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    skin_ = glass.node_tree.nodes["Principled BSDF"]
    glass.node_tree.links.new(node.outputs["Color"], skin_.inputs["Base Color"])
    glass.node_tree.links.new(node.outputs["Alpha"], skin_.inputs["Alpha"])

    def dome(turn, v, out=0.0):
        return ball(turn, opening(turn) * v, GLOBE * (1.0 + 0.10 * (1 - v ** 4)) + out)
    o = sheet("glass", lambda u, v: dome(TAU * u, max(v, 0.001)), 32, 9, glass, closed=True)
    hair_uv(o, 32, 9, True, v=(0, 1))
    p.add("Head", looks_out(o, (0, -1, 0)))
    glint = material("glint", "#ffffff", 0.2)
    for turn0, turn1, k, r in ((2.75, 2.05, 0.80, 0.013), (2.98, 2.90, 0.80, 0.011)):
        line = [dome(t, k, -0.004) for t in np.linspace(turn0, turn1, 6)]
        p.add("Head", tube("glint", line, [r * 0.4, r, r * 1.1, r * 1.1, r, r * 0.4], glint, 6, 2, up=(0, 1, 0)))
    # the neck ring
    for r, z, thick, mat in ((0.335, 0.790, 0.036, grey), (0.352, 0.752, 0.026, blue), (0.345, 0.715, 0.030, grey)):
        p.add("Body", tube("collar", [(r * math.sin(a), -r * 0.96 * math.cos(a), z - p.body_z) for a in np.linspace(0, TAU, 16, endpoint=False)], thick, mat, 8, 2, closed=True))


def t_(turns, v):
    return turns[0] + (turns[-1] - turns[0]) * v


def space_body(p, a, v, s):
    c = plain(p, SUIT)
    side = np.abs(np.abs(a) - 1.05)
    c = lay(c, STEEL, smooth(0.115 - side, 0.02) * smooth(0.80 - v, 0.02))
    c = lay(c, BLUE, smooth(0.085 - side, 0.02) * smooth(0.80 - v, 0.02))
    c = lay(c, STEEL, smooth(0.012 - np.abs(v - 0.330), 0.008) + smooth(0.012 - np.abs(v - 0.275), 0.008))
    return c * (1 - 0.13 * np.clip((0.25 - v) / 0.25, 0, 1))[..., None]


def gear(p):
    grey, blue, white = material("grey", STEEL, 0.4), material("orange", BLUE, 0.5), material("shell", SUIT, 0.35)
    # chest panel
    front, d = np.array((0, -0.305, 0.570 - p.body_z)), np.array((0, -1, 0.06))
    p.add("Body", box("panel", front, d, (0.150, 0.092), 0.080, material("panel", "#f4f6f9", 0.45), soft=0.018, around=20), box("frame", front, d, (0.162, 0.104), 0.060, grey, soft=0.010, around=24))
    face = front + d * 0.078
    p.add("Body", button("button", face + (0.076, 0, 0.006), d, 0.040, 0.022, material("green", "#2fc58c", 0.25), 16), box("slot", face + (-0.060, 0, 0.030), d, (0.056, 0.016), 0.010, blue, soft=0.004, around=12),
          button("button", face + (-0.095, 0, -0.030), d, 0.018, 0.014, material("red", "#ee5636", 0.3), 10), button("button", face + (-0.045, 0, -0.030), d, 0.018, 0.014, material("yellow", "#f8c02c", 0.3), 10))
    # backpack: a rounded box with two bottles, a lamp and a blue stripe
    low = 0.330 - p.body_z
    p.add("Body", box("pack", (0, 0.26, low + 0.210), (0, 1, 0), (0.215, 0.205), 0.235, white, soft=0.050, around=20), box("lid", (0, 0.490, low + 0.245), (0, 1, 0), (0.125, 0.105), 0.022, grey, soft=0.010, around=20),
          box("stripe", (0, 0.505, low + 0.290), (0, 1, 0), (0.095, 0.022), 0.018, blue, soft=0.006, around=14), button("lamp", (0.055, 0.510, low + 0.205), (0, 1, 0), 0.026, 0.018, material("green", "#2fc58c", 0.25), 12),
          button("lamp", (-0.055, 0.510, low + 0.205), (0, 1, 0), 0.026, 0.018, material("yellow", "#f8c02c", 0.3), 12))
    for side in (-1, 1):
        x = side * 0.232
        p.add("Body", turned("bottle", (x, 0.375, low + 0.020), (0, 0, 1), ((-0.060, 0), (-0.018, 0.010), (0, 0.040), (0, 0.300), (-0.018, 0.330), (-0.055, 0.345)), grey, (0.072, 0.072), up=(0, 1, 0), around=14),
              turned("band", (x, 0.375, low + 0.110), (0, 0, 1), ((-0.004, 0), (0.005, 0.004), (0.005, 0.040), (-0.004, 0.044)), blue, (0.072, 0.072), up=(0, 1, 0), around=14),
              tube("hose", [(x, 0.375, low + 0.345), (x * 1.02, 0.350, low + 0.405), (x * 0.98, 0.270, low + 0.420), (x * 0.90, 0.190, low + 0.395)], 0.022, material("dark", "#7d8694", 0.45), 7, 3))


def champ_space(p):
    up = 0.06  # like the astronaut (special.py): the round suit sits higher, so that the legs show
    p.body_z += up
    p.parts["Body"].location.z = p.body_z
    for tag, side in (("L", -1), ("R", 1)):
        p.parts["Wing" + tag].location = (side * 0.285, 0, 0.715)
    mesh = bmesh.new()  # nobody can see the back of the head in the helmet
    mesh.from_mesh(p.parts["Head"].data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.calc_center_median().y > 0.2 * p.hr], context="FACES")
    mesh.to_mesh(p.parts["Head"].data)
    mesh.free()
    lively_eyes(p, "#5b82c4")
    material("orange", BLUE, 0.5)  # the borrowed sleeves and boots take their colours by name
    material("grey", STEEL, 0.4)
    globe(p)
    gear(p)
    sleeves(p)
    boots(p)
    glove = material("glove", "#8d97a6", 0.7)
    for tag in "LR":
        mesh = p.parts["Wing" + tag].data
        mesh.materials.append(glove)
        for f in mesh.polygons:
            if f.center.z < -p.s["wing"] * 0.665:
                f.material_index = len(mesh.materials) - 1
    smile(p, 0.42)


COMMON = dict(back=BLACK, belly="#fbf8f2", under="#4d5265", cap=BLACK, face="#fdfbf7", iris="#2b3d63", paint_head=clear_face)
SPECIES = {
    "champ_snow": dict(COMMON, top=1.75, foot_color="#f59a2c", dress=champ_snow),
    "champ_room": dict(COMMON, top=1.76, dress=champ_room),
    "champ_dino": dict(COMMON, belly=LIME, leg=BLACK, top=1.80, paint_body=dino_body, dress=champ_dino),
    "champ_space": dict(COMMON, tail_long=0, body=(0.375, 0.36, 0.12), full=0.60, head=0.345, head_z=1.125, top=1.63, back=SUIT, belly=SUIT, under="#cfd5de", leg=SUIT, cap=BLACK,
                        eye=0.058, eye_at=(0.47, 0.545), beak=(0.100, 0.115, 0.062), wing=0.50, wing_wide=0.105, wing_out=0.66, paint_body=space_body, dress=champ_space),
}
