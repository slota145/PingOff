"""olek, alchemist, propeller, ola (docs/references/penguins_9.jpg, penguins_10.jpg, penguins_11.jpg)."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import belly_and_back, face_and_cap, face_mask, lay, oval, plain, smooth
from shapes import blob, join, material, painted, parent, sheet, tube
from species.dressed import Hat, power
from species.special import box, button, one_sided, ribbon, turned

TAU = 2 * math.pi


# --- shared ---

def glow(mat, color, strength):
    """The material shines a little by itself."""
    node = mat.node_tree.nodes["Principled BSDF"]
    node.inputs["Emission Color"].default_value = material(mat.name + "_glow", color).node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    node.inputs["Emission Strength"].default_value = strength
    return mat


def bend_all(objects, *turns):
    """Turns finished objects round (0, 0, 0): (angle, axis), ..."""
    for angle, axis in turns:
        for o in objects:
            o.data.transform(Matrix.Rotation(angle, 4, axis))
    return objects


def pot(name, at, profile, mat, around=16):
    """Something turned on a lathe, standing: profile = (radius, height) from the bottom to the top."""
    return turned(name, at, (0, 0, 1), profile, mat, up=(0, 1, 0), around=around)


def round_pot(name, r, z, low, high, mat, neck=(), around=16, steps=8):
    """A ball round (0, 0, z) between two heights (-1..1 of its radius), then more (radius, height)."""
    t = np.linspace(math.acos(-low), math.acos(-high), steps)
    return pot(name, (0, 0, 0), [(max(r * math.sin(k), 0.001), z - r * math.cos(k)) for k in t] + list(neck), mat, around)


def two_sided(obj, inside):
    """The second half of a sheet(both=True) gets the material of the lining."""
    obj.data.materials.append(inside)
    half = len(obj.data.polygons) // 2
    for f in obj.data.polygons:
        f.material_index = 1 if f.index >= half else 0
    one_sided(obj.data.materials[0], inside)
    return obj


def outside(obj, away):
    """Turns the faces so that those of the first half look towards `away`."""
    faces = list(obj.data.polygons)[:len(obj.data.polygons) // 2]
    if sum(f.normal.dot(away) * f.area for f in faces) < 0:
        obj.data.flip_normals()
    return obj


def paint_front(p, a, v, s):
    """Like belly_and_back(), with a narrower belly (belly_edge = its angle)."""
    c = belly_and_back(p, a, v, dict(s, belly=s["back"]))
    narrow = 0.20 * np.clip((0.24 - v) / 0.24, 0, 1) ** 2 + 0.34 * np.clip((v - 0.60) / 0.40, 0, 1) ** 1.5
    c = lay(c, s["belly"], smooth(s["belly_edge"] - narrow - np.abs(a), 0.04) * smooth(v - 0.045, 0.03))
    return c * (1 - 0.10 * np.clip((0.30 - v) / 0.30, 0, 1))[..., None]


def paint_sweet(p, a, v, s):
    """The common face with rosier cheeks and thin brows."""
    c = face_and_cap(p, a, v, s)
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0
    c = lay(c, "#f98d88", oval(x, z, s.get("cheek_x", 0.63), s.get("cheek_z", -0.27), 0.17, 0.105, 0.16) * face_mask(p) * s.get("rosy", 0.6))
    if s.get("wide_face"):  # no dark rim next to the hair
        c = lay(c, s["belly"], oval(x, z, 0.72, 0.0, 0.42, 0.72) * (p[..., 1] < 0.12) * (1 - face_mask(p)))
    if "brow" in s:
        bx, bz, half = s["brow"]
        t = (x - bx) / half
        line = smooth(0.018 * np.sqrt(np.clip(1 - t * t, 0, 1)) - np.abs(z - bz + 0.040 * t * t), 0.012) * (np.abs(t) < 1)
        c = lay(c, "#38415a", line * front)
    return c


def lively_eyes(p, light, strength=0.12):
    """Bigger pupils than the common eyes, turned a little to the beak, with a bright bow in the iris and more reflections."""
    e = p.s["eye"]
    bright = glow(material("iris_light", light, 0.2), light, strength)
    white, black, shine = material("white", "#ffffff", 0.3), material("eye", "#15110f", 0.12), material("shine", "#ffffff", 0.2)
    for side, tag in ((-1, "L"), (1, "R")):
        turn = p.s["eye_at"][0] * side
        c, n = math.cos(turn), math.sin(turn)

        def disc(name, w, h, x, y, z, mat, thick, around=12, rings=12):
            return blob(name, (w * e, thick * e, h * e), ((x * c + y * n) * e, (x * n - y * c) * e, z * e), mat, rot=(0, 0, turn), around=around, rings=rings)
        x = -0.09 * side
        eye = disc("eye", 1.08, 1.27, x, 0.16, -0.01, black, 0.35)
        join(eye, [disc("line", 1.38, 1.58, 0, -0.09, 0, material("line", "#3a3743"), 0.35), disc("white", 1.31, 1.50, 0, 0.0, 0, white, 0.35),
                   disc("iris", 0.86, 0.70, x, 0.30, -0.42, material("iris", p.s["iris"], 0.15), 0.27, 10, 10), disc("bow", 0.60, 0.32, x, 0.445, -0.66, bright, 0.16,
                           10, 10),
                   disc("pupil", 0.50, 0.58, x, 0.42, -0.10, black, 0.21, 10, 10), disc("shine", 0.37, 0.42, x - 0.33, 0.52, 0.50, shine, 0.12, 10, 10),
                   disc("shine", 0.17, 0.18, x + 0.40, 0.55, -0.36, shine, 0.10, 8, 6), disc("shine", 0.11, 0.12, x - 0.50, 0.50, -0.10, shine, 0.10, 8, 6)])
        old = p.parts["Eye" + tag]
        old.data = eye.data
        bpy.data.objects.remove(eye)


def chubby(p, more, z0, high):
    """Puffs the cheeks: everything on the head is stretched sideways round the height z0."""
    def wide(z):
        return 1 + more * math.exp(-((z - z0) / high) ** 2)
    for o in [p.parts["Head"]] + p.on["Head"]:
        for v in o.data.vertices:
            v.co.x *= wide(v.co.z)
        o.data.update()
    for part in ("EyeL", "EyeR", "HappyL", "HappyR"):
        p.parts[part].location.x *= wide(p.parts[part].location.z)


def smile(p, angle):
    """The beak rests a little open."""
    p.parts["Jaw"].rotation_euler = (angle, 0, 0)


def hand(p, tag, start=0.72):
    """The end of a wing that holds something is dark on both sides."""
    for f in p.parts["Wing" + tag].data.polygons:
        if f.center.z < 0.05 - p.s["wing"] * start:
            f.material_index = 0


def in_wing(p, tag, t):
    """The middle of the wing at t = 0 (shoulder) .. 1 (tip), in the space of the wing."""
    side = -1 if tag == "L" else 1
    long = p.s["wing"]
    q = np.array((side * 0.07 * math.sin(math.pi * t), 0.10 * long * t * t, 0.05 - long * t))
    a = 0.50 * side
    return np.array((q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), q[2]))


# --- olek ---

def phone(p):
    blue, edge = material("phone", "#2e8fe0", 0.25), material("phone_edge", "#1f6fbd", 0.3)
    dark, white = material("eye", "#15110f", 0.12), material("white", "#ffffff", 0.3)
    screen = glow(material("screen", "#a9e4fb", 0.15), "#a9e4fb", 0.35)
    ahead, back = np.array((0, -1.0, 0)), np.array((0, 1.0, 0))
    things = [box("phone", (0, 0, 0), ahead, (0.112, 0.170), 0.040, blue, soft=0.012, around=28),
              box("frame", (0, -0.036, 0.006), ahead, (0.094, 0.130), 0.008, edge, soft=0.003),
              box("screen", (0, -0.042, 0.006), ahead, (0.086, 0.121), 0.005, screen, soft=0.002),
              button("home", (0, -0.038, -0.146), ahead, 0.014, 0.006, edge, 12), box("slot", (0, -0.038, 0.152), ahead, (0.026, 0.005), 0.005, edge, soft=0.002,
                                                                                      around=16),
              box("lens", (0.070, 0.0, 0.118), back, (0.027, 0.041), 0.010, edge, soft=0.004, around=16)]
    for z in (0.138, 0.100):
        things.append(button("eye", (0.070, 0.008, z), back, 0.014, 0.007, dark, 10))

    def spot(name, w, h, x, z, y, mat):
        return blob(name, (w, 0.0035, h), (x, y, z), mat, around=14, rings=6)
    navy = material("back", p.s["back"])
    things += [spot("mini", 0.056, 0.050, 0, 0, -0.047, navy), spot("mini", 0.045, 0.026, 0, -0.018, -0.050, white)]
    things.append(spot("mini", 0.010, 0.020, 0.004, 0.052, -0.046, navy))
    for side in (-1, 1):
        things += [spot("mini", 0.022, 0.026, side * 0.021, 0.005, -0.0505, white), spot("mini", 0.009, 0.011, side * 0.020, 0.004, -0.0535, dark),
                   spot("mini", 0.007, 0.005, side * 0.034, -0.016, -0.0525, material("tongue", "#f0707a"))]
    things.append(spot("mini", 0.012, 0.007, 0, -0.012, -0.0545, material("beak", p.s["beak_color"])))
    for o in things:
        o.data.transform(Matrix.Translation((-0.045, -0.032, 0.050)))
    p.hold("Phone", "L", in_wing(p, "L", 0.86), bend_all(things, (-0.13, "Y"), (0.10, "Z")))


def olek(p):
    for x, lean, size in ((-0.030, -0.42, 0.075), (0.012, 0.22, 0.120), (0.052, 0.85, 0.072)):
        p.add("Head", blob("tuft", (0.046, 0.034, size), (x + size * 0.55 * math.sin(lean), 0.015, p.hr * 0.90 + size * 0.75 * math.cos(lean)),
                           material("back", p.s["back"]),
                           rot=(-0.20, lean, 0), taper=0.38, axis=2))
    lively_eyes(p, "#4a7cdc")
    smile(p, 0.70)
    chubby(p, 0.105, -0.06, 0.27)
    hand(p, "L")
    phone(p)


# --- alchemist ---

GREEN, TRIM = "#2f6b4c", "#c99a3f"


def cork(at, r, high):
    return pot("cork", at, ((r * 0.82, 0), (r, high * 0.85), (r * 0.85, high)), material("cork", "#b9804a", 0.9), 12)


def glassy():
    mat = material("glass", "#cfeaf6", 0.05)
    mat.blend_method = "BLEND"
    one_sided(mat)
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.34
    return mat


def flask(p):
    """Hangs from the wing by its neck: (0, 0, 0) is where the wing holds it."""
    glass, rim = glassy(), material("rim", "#d5edf7", 0.15)
    r, z = 0.150, -0.235
    purple = glow(material("potion", "#8b2fd6", 0.2), "#8b2fd6", 0.18)
    foam = glow(material("foam", "#c48af5", 0.3), "#c48af5", 0.2)
    things = [round_pot("potion", r * 0.90, z, -0.999, 0.12, purple), pot("foam", (0, 0, z + r * 0.10), ((0.128, 0), (0.132, 0.008), (0.08, 0.013), (0.002, 0.014)), foam),
              round_pot("glass", r, z, -0.999, 0.955, glass, ((0.036, z + 0.165), (0.033, 0.0), (0.033, 0.105)), 18, 9),
              pot("lip", (0, 0, 0.098), ((0.034, 0), (0.046, 0.004), (0.048, 0.016), (0.040, 0.024), (0.030, 0.024)), rim), cork((0, 0, 0.110), 0.034, 0.062),
              blob("glint", (0.012, 0.007, 0.040), (-0.088, -0.108, z + 0.050), material("shine", "#ffffff"), rot=(-0.25, 0.65, -0.65), around=8, rings=6)]
    for x, y, h, k in ((0.05, -0.108, -0.03, 0.017), (-0.03, -0.122, -0.045, 0.011), (0.0, -0.105, -0.085, 0.014), (0.085, -0.075, -0.062, 0.010),
                       (-0.075, 0.09, -0.04, 0.014), (0.03, 0.11, -0.06, 0.012)):
        things.append(blob("foam", (k, k, k), (x, y, z + h), foam, around=8, rings=6))
    at = in_wing(p, "L", 0.90)
    p.hold("Flask", "L", at + np.array((0, -0.045, 0)), things)
    join(p.parts["WingL"], [blob("thumb", (0.060, 0.034, 0.046), at + np.array((0.004, -0.080, 0.010)), p.parts["WingL"].data.materials[0], rot=(0, 0, 0.3), around=10,
                                 rings=6)])


def coat(p):
    cloth, lining = material("coat", GREEN, 0.8), material("lining", "#1f4a35", 0.9)
    gold = material("trim", TRIM, 0.45)
    top = 0.80

    def front(v):  # the angle where the coat opens
        return 0.70 + 0.32 * max(0.0, (0.42 - v) / 0.24) ** 1.3 + 0.10 * max(0.0, (v - 0.55) / 0.25)

    def skin(u, k, out=0.0):
        a0 = front(0.19)
        a = a0 + (TAU - 2 * a0) * u
        hem = 0.185 + 0.150 * max(0.0, 1 - abs(a - math.pi) / 0.30) ** 0.9
        v = hem + (top - hem) * k
        a0 = front(v)
        a = a0 + (TAU - 2 * a0) * u
        if v > 0.42:
            return p.at("Body", a, v, 0.028 + out)
        # below the belt it falls straight and wide
        low = (0.42 - v) / 0.24
        q = p.at("Body", a, 0.42, 0.028)
        far = 0.100 * low ** 1.15 + 0.012 * math.cos(a * 9) * low + out
        return np.array((q[0] + math.sin(a) * far, q[1] - math.cos(a) * far, p.at("Body", 0, v)[2]))
    p.add("Body", outside(two_sided(sheet("coat", skin, 42, 11, cloth, both=True), lining), (0, 1, 0)))
    p.add("Body", tube("trim", [skin(u, 0.0, 0.002) for u in np.linspace(0, 1, 47)], 0.0115, gold, 6, 1))
    for u in (0.0, 1.0):
        p.add("Body", tube("trim", [skin(u, k, 0.002) for k in np.linspace(0, 1, 13)], 0.0115, gold, 6, 2))
    p.add("Body", tube("seam", [skin(0.5, k, 0.001) for k in np.linspace(0.30, 0.95, 8)], 0.0045, lining, 5, 2))
    a = -front(0.50) - 0.13
    p.add("Body", button("button", p.at("Body", a, 0.50, 0.024), p.normal("Body", a, 0.50), 0.024, 0.014, gold, 12))

    # the collar stands up behind the head and folds down; in front it becomes two lapels
    a1 = 0.62

    def fold(u, v):
        a = a1 + (TAU - 2 * a1) * u
        b = min(a, TAU - a)
        lapel = max(0.0, 1 - (b - a1) / 0.62)
        rise = smooth_step((b - a1) / 1.0)
        base = p.at("Body", a, 0.735 + 0.03 * rise, 0.020)
        away = np.array((math.sin(a), -math.cos(a), 0))
        ridge = base + away * (0.030 + 0.030 * rise) + np.array((0, 0, 0.030 + 0.078 * rise))
        point = lapel * (1 - abs(lapel - 0.55) * 0.5)
        edge = p.at("Body", a + math.copysign(0.02 + 0.16 * lapel, math.pi - a), 0.700 - 0.110 * point, 0.050 + 0.035 * rise)
        if v < 0.4:
            k = v / 0.4
            return base + (ridge - base) * k
        k = (v - 0.4) / 0.6
        return ridge + (edge - ridge) * k + away * 0.022 * math.sin(math.pi * k)
    p.add("Body", outside(two_sided(sheet("collar", fold, 36, 7, cloth, both=True), cloth), (0, 1, 0)))
    line = [fold(0.0, 0.4 + 0.6 * k) for k in (0, 0.33, 0.66)] + [fold(u, 1.0) for u in np.linspace(0, 1, 41)] + [fold(1.0, 0.4 + 0.6 * k) for k in (0.66, 0.33, 0)]
    p.add("Body", tube("trim", line, 0.0105, gold, 6, 1))

    # sleeves with a wide cuff
    long = p.s["wing"]
    for side, tag in ((-1, "L"), (1, "R")):
        def sleeve(u, v, side=side):
            a = TAU * u
            grow = max(0.02, math.sin(math.pi / 2 * min(1.0, v / 0.25)) ** 0.7) * (1 - 0.10 * v)
            t = 0.60 * v
            return (math.cos(a) * 0.094 * grow + side * 0.07 * math.sin(math.pi * t) * 0.8, math.sin(a) * 0.140 * grow + 0.10 * long * t * t, 0.080 - long * t)

        def cuff(u, v, side=side):
            grow = (1.0, 1.14, 1.20, 1.20, 1.10, 0.6)[round(v * 5)]
            t = 0.46 + (0.0, 0.004, 0.020, 0.185, 0.195, 0.175)[round(v * 5)]
            a = TAU * u
            return (math.cos(a) * 0.080 * grow + side * 0.052, math.sin(a) * 0.122 * grow + 0.10 * long * t * t, 0.075 - long * t)

        def ring(t):
            return [np.array(cuff(k / 16, 0.4, side)) * (1.02, 1.02, 0) + (0, 0, 0.075 - long * t) for k in range(16)]
        parts = [sheet("sleeve", sleeve, 14, 8, cloth, closed=True, caps=True), sheet("cuff", cuff, 16, 5, cloth, closed=True),
                 tube("trim", ring(0.50), 0.0095, gold, 6, 1, closed=True)]
        join(p.parts["Wing" + tag], bend_all(parts, (0.50 * side, "Z")))


def smooth_step(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def tool_belt(p):
    leather, brass = material("leather", "#7a4527", 0.65), material("brass", "#c8963a", 0.3)
    v0 = 0.405

    def at(a, up, out):
        return p.at("Body", a, v0) + p.normal("Body", a, v0) * (1, 1, 0) * (out + 0.034) + np.array((0, 0, up))

    def band(u, v):
        s = TAU * u
        return at(TAU * v, 0.042 * power(math.sin(s), 0.6), 0.010 + 0.014 * power(math.cos(s), 0.6))
    p.add("Body", sheet("belt", band, 8, 40, leather, closed=True))
    square = [at(0.155 * power(math.cos(t), 0.4), 0.060 * power(math.sin(t), 0.4), 0.026) for t in np.linspace(0, TAU, 20, endpoint=False)]
    p.add("Body", tube("buckle", square, 0.0125, brass, 7, 1, closed=True), tube("pin", [at(-0.14, 0, 0.032), at(0.03, 0, 0.034)], 0.009, brass, 6, 3))
    clear = material("rim", "#d5edf7", 0.15)
    for a, color, r in ((0.46, "#e23b3b", 0.068), (0.84, "#f6bf2f", 0.064), (1.20, "#3f8ee8", 0.068)):
        liquid = glow(material("drink" + color, color, 0.15), color, 0.25)
        things = [round_pot("drink", r, 0, -0.999, 0.25, liquid, ((r * 0.5, r * 0.26),), 11, 6),
                  round_pot("glass", r * 0.985, 0, 0.20, 0.93, clear, ((r * 0.34, r * 1.15), (r * 0.34, r * 1.75), (r * 0.50, r * 1.80), (r * 0.50, r * 2.0)), 11, 3),
                  cork((0, 0, r * 1.95), r * 0.36, 0.030), blob("glint", (0.007, 0.005, 0.017), (-r * 0.48, -r * 0.80, r * 0.12), material("shine", "#ffffff"),
                                                                rot=(0, 0.4, -0.5), around=7, rings=5)]
        turn = Matrix.Translation(at(a, -0.052, 0.030 + r * 0.72)) @ Matrix.Rotation(a, 4, "Z")
        for o in things:
            o.data.transform(turn)
        loop = [at(a, 0, 0.030 + r * 0.72) + r * 0.52 * np.array((math.cos(t), math.sin(t), 0)) for t in np.linspace(0, TAU, 10, endpoint=False)]
        p.add("Body", *things, tube("loop", loop, 0.013, leather, 6, 1, closed=True))


def goggles(p):
    leather, brass, dull = material("leather", "#7a4527", 0.65), material("brass", "#c8963a", 0.3), material("brass_dark", "#8a6226", 0.4)
    hat = Hat(p, 0.160, 0.33)

    def band(u, v):
        s = TAU * u
        a = TAU * v
        return hat.at(a, 0.0, 0.008 + 0.010 * power(math.cos(s), 0.6)) + hat.up * 0.026 * power(math.sin(s), 0.6)
    p.add("Head", sheet("strap", band, 8, 36, leather, closed=True))
    for side in (-1, 1):
        a = 0.62 * side
        at = hat.at(a, 0.06, -0.020)
        out = hat.at(a, 0.06, 1.0) - hat.at(a, 0.06, 0.0)
        out = out * (0.62, 1.0, 1.0) + np.array((0, -0.15, -0.12))
        out /= np.linalg.norm(out)
        p.add("Head", pot_along("cup", at, out, ((0.082, 0), (0.092, 0.045), (0.096, 0.070)), dull, 16),
              pot_along("rim", at + out * 0.062, out, ((0.096, 0), (0.114, 0.004), (0.114, 0.030), (0.104, 0.040), (0.086, 0.040), (0.084, 0.028)), brass, 20),
              pot_along("lens", at + out * 0.066, out, ((0.088, 0), (0.086, 0.026), (0.050, 0.034), (0.002, 0.037)), material("dark_glass", "#4a4640", 0.08), 16))
        x = np.cross((0, 0, 1), out)
        x /= np.linalg.norm(x)
        y = np.cross(out, x)
        for k, w in ((0.012, 0.0095), (-0.022, 0.005)):
            p.add("Head", tube("glint", [at + out * 0.099 + x * (k - 0.030) - y * 0.040, at + out * 0.102 + x * (k + 0.028) + y * 0.040], w,
                               material("glint", "#a39c90", 0.2), 5, 3))
        hinge = hat.at(1.18 * side, 0, 0.020)
        p.add("Head", box("clip", hinge, hinge * (1, 1, 0.3), (0.028, 0.036), 0.016, brass, soft=0.004, around=16))
    p.add("Head", tube("bridge", [hat.at(a, 0.06, 0.045) for a in (-0.32, -0.12, 0.12, 0.32)], 0.017, brass, 8, 3))


def pot_along(name, at, out, profile, mat, around):
    return turned(name, at, out, profile, mat, around=around)


def alchemist(p):
    hand(p, "L", 0.66)
    coat(p)
    tool_belt(p)
    goggles(p)
    lively_eyes(p, "#7c8db0")
    flask(p)


# --- propeller ---

def cap(p):
    hat = Hat(p, 0.115, 0.30)
    colors = [material("stripe" + c, c, 0.75) for c in ("#3f8fd6", "#f8cf45", "#e8474a")]
    rows, around = 12, 44

    def crown(u, v):
        e = 0.10 + (math.pi / 2 - 0.10) * v
        return hat.at(TAU * u, e, 0.030 + 0.050 * math.sin(e) ** 2)
    dome = sheet("crown", crown, around, rows, colors[0], closed=True)
    for c in colors[1:]:
        dome.data.materials.append(c)
    for f in dome.data.polygons:
        row = f.index // around
        f.material_index = 0 if row < 5 else 1 if row < 8 else 2
    folds = 22

    def cuff(u, v):
        k = round(v * folds * 4)
        a = (k // 4 + (0.0, 0.14, 0.5, 0.86)[k % 4]) / folds * TAU + math.pi
        deep = 0.010 if k % 4 == 0 else 0.0
        s = TAU * u
        return hat.at(a, 0.135 + 0.190 * power(math.sin(s), 0.7), 0.044 - deep + (0.034 - deep * 0.6) * power(math.cos(s), 0.7))
    p.add("Head", dome, sheet("cuff", cuff, 10, folds * 4, material("cuff", "#dd4146", 0.85), closed=True))

    # the propeller turns round the axis of the cap: a still, tilted holder with the turning part in it
    top = hat.at(0, math.pi / 2, 0.075)
    p.add("Head", tube("rod", [top - hat.up * 0.02, top + hat.up * 0.05, top + hat.up * 0.115], 0.019, material("rod", "#3f8fd6"), 8, 2),
          tube("socket", [top - hat.up * 0.010, top + hat.up * 0.012], 0.040, material("stripe#f8cf45", "#f8cf45"), 12, 1))
    yellow, edge = material("blade", "#f9cb35", 0.35), material("hub", "#eda71f", 0.35)

    def blade(side):
        def point(u, v):
            s = TAU * u
            t = v
            wide = 0.082 * max(0.02, 1 - max(0.0, (t - 0.55) / 0.45) ** 2.4) ** 0.5 * (0.30 + 0.70 * smooth_step(t * 1.7))
            y, z = math.cos(s) * wide, math.sin(s) * 0.011
            twist = 0.75 * side
            return (side * (0.025 + 0.360 * t), y * math.cos(twist) - z * math.sin(twist), y * math.sin(twist) + z * math.cos(twist) + 0.030 * t * t)
        return sheet("blade", point, 12, 14, yellow, closed=True, caps=True)
    tilt = bpy.data.objects.new("PropellerAxis", None)
    bpy.context.collection.objects.link(tilt)
    tilt.location = top + hat.up * 0.118
    tilt.rotation_euler = (-math.asin(hat.up[1]), 0, 0)
    parent(tilt, p.parts["Head"])
    spinner = p.spin("Propeller", "Head", (0, 0, 0), [pot("hub", (0, 0, -0.030), ((0.034, 0), (0.040, 0.006), (0.040, 0.052), (0.034, 0.058)), edge, 14), blade(-1),
                                                      blade(1),
                                                      blob("knob", (0.035, 0.035, 0.032), (0, 0, 0.045), material("knob", "#e8474a", 0.25), around=12, rings=8)])
    parent(spinner, tilt)


def bow_half(side, thick, mat):
    """One loop of a bow: grows from the knot to a round end."""
    def point(u, k):
        s = TAU * u
        end = max(0.0, (k - 0.72) / 0.28)
        high = (0.034 + 0.068 * k ** 0.8) * (1 - 0.30 * end ** 3)
        deep = thick * (0.45 + 0.75 * math.sin(math.pi * min(1.0, 0.1 + 0.8 * k))) * (1 - 0.6 * end ** 3)
        return (side * (0.020 + 0.150 * k - 0.016 * k * k * (1 - abs(math.sin(s)))), power(math.cos(s), 0.9) * deep + 0.030 * k * k, math.sin(s) * high)
    return sheet("bow", point, 14, 8, mat, closed=True, caps=True)


def bow_folds(side, mat):
    return [tube("fold", [(side * 0.036, -0.026, h * 0.7), (side * 0.072, -0.030, h), (side * 0.110, -0.022, h * 1.6)], [0.008, 0.007, 0.002], mat, 5,
                 3) for h in (-0.022, 0.020)]


def bow_tie(p):
    red, dark = material("bow", "#dd3f45", 0.6), material("bow_fold", "#b22c36", 0.7)
    things = [blob("knot", (0.038, 0.036, 0.044), (0, -0.010, 0), red)]
    for side in (-1, 1):
        things += [bow_half(side, 0.032, red)] + bow_folds(side, dark)
    for o in things:
        o.data.transform(Matrix.Translation(p.at("Body", 0, 0.605, 0.030)) @ Matrix.Rotation(-0.10, 4, "X") @ Matrix.Scale(1.12, 4))
    p.add("Body", *things)


def propeller(p):
    cap(p)
    bow_tie(p)
    lively_eyes(p, "#7f93ad")
    smile(p, 0.26)


# --- ola ---

VIOLET, LILAC = "#6d3fae", "#c9a2e6"


def hair():
    """Violet strands with a shining band; across = round the head, up = from the tips to the roots."""
    if "hair" in bpy.data.materials:
        return bpy.data.materials["hair"]

    def paint(a, v):
        x = a / TAU + 0.5
        c = plain(np.zeros(a.shape + (3,)), VIOLET)
        c = lay(c, "#5b2f96", np.clip(0.42 - v, 0, 1) * 1.5)
        streak = np.sin(TAU * x * 22 + 0.8 * np.sin(v * 7)) * 0.5 + np.sin(TAU * x * 37 + 1.3 * np.sin(v * 5 + 2)) * 0.5
        c = lay(c, "#53298c", np.clip(streak - 0.25, 0, 1) * 0.55)
        c = lay(c, "#9563d6", np.clip(-streak - 0.25, 0, 1) * 0.55)
        ragged = 0.035 * np.abs(np.sin(TAU * x * 13 + 1.0)) + 0.030 * np.abs(np.sin(TAU * x * 29))
        for at, wide, power_ in ((0.845, 0.022, 0.65), (0.27, 0.018, 0.40)):
            c = lay(c, "#bd97ec", smooth(wide + ragged - np.abs(v - at), 0.03) * power_ * (0.55 + 0.45 * np.sin(TAU * x * 5 + 0.7) ** 2))
        return c
    mat = painted("hair", paint, 512)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.38
    return mat


def hair_uv(obj, across, along, closed, u=(0.0, 1.0), v=(1.0, 0.0)):
    n = across if closed else across + 1
    layer = obj.data.uv_layers["UVMap"].data
    count = n * (along + 1)
    for f in obj.data.polygons:
        cols = [(i % count) % n for i in f.vertices]
        seam = closed and max(cols) - min(cols) > 1
        for loop, i, k in zip(f.loop_indices, f.vertices, cols):
            k = n if seam and k == 0 else k
            layer[loop].uv = (u[0] + (u[1] - u[0]) * k / across, v[0] + (v[1] - v[0]) * ((i % count) // n) / along)
    return obj


def lock(points, wide, thick, tone):
    """One flat strand along the points, pointed at the end. tone = (angle round the head it faces, part of the hair picture)."""
    pts = np.array(points, float)

    def path(t):
        k = t * (len(pts) - 1)
        i = min(int(k), len(pts) - 2)
        q = [pts[min(max(i + d, 0), len(pts) - 1)] for d in (-1, 0, 1, 2)]
        f = k - i
        return 0.5 * (2 * q[1] + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3)

    def point(u, v):
        s = TAU * u
        k = max(0.02, min(1.0, (v + 0.02) / 0.10) ** 0.5 * (1 - max(0.0, (v - 0.45) / 0.55) ** 2.4))
        return path(v) + across * math.cos(s) * wide * k + out * (math.sin(s) * thick * k - (math.cos(s) * wide * k) ** 2 / 0.70)
    turn = tone[0]
    out = np.array((math.sin(turn), -math.cos(turn), 0))
    across = np.array((math.cos(turn), math.sin(turn), 0))
    return hair_uv(sheet("lock", point, 8, 12, hair(), closed=True, caps=True), 8, 12, True, tone[1], (0.62, 0.02))


def hairdo(p):
    skin = hair()
    around, rows = 64, 15

    def edge(a):  # where the hair ends on the head: straight bangs, then down behind the cheeks
        b = abs(a)
        bangs = 0.668 - 0.012 * b
        for x, deep in ((-0.62, 0.022), (-0.30, 0.040), (0.20, 0.026), (0.48, 0.034)):  # gaps between the strands
            bangs += deep * max(0.0, 1 - abs(a - x) / 0.060)
        return bangs + (0.20 - bangs) * smooth_step((b - 0.90) / 0.42)

    def crown(u, v):
        a = (u - 0.5) * TAU
        low = edge(a)
        k = 0.0 if v < 0.5 / rows else (v - 1 / rows) / (1 - 1 / rows)
        h = low + (1 - low) * min(k, 0.9995)
        out = -0.004 if v < 0.5 / rows else 0.030 + 0.030 * k ** 1.5 + 0.004 * math.cos(a * 17) * (1 - k)
        out -= 0.016 * max(0.0, 1 - abs(a) / 0.22) * k ** 2  # the parting
        return p.at("Head", a, h, out)
    cap_ = sheet("hair", crown, around, rows, skin)
    hair_uv(cap_, around, rows, False)
    for loop in cap_.data.loops:  # the shining band lies at the same height all round
        j, i = divmod(loop.vertex_index, around + 1)
        low = edge((i / around - 0.5) * TAU)
        cap_.data.uv_layers["UVMap"].data[loop.index].uv[1] = 0.275 + 0.725 * (low + (1 - low) * j / rows)
    p.add("Head", cap_)

    # the long back hair hangs on the body, so that it lies on the back when she looks up; the head turns inside it
    lift = p.s["head_z"] - p.body_z
    pivot = np.array((0, 0.30, lift + 0.16))
    locks = 7

    def curtain(u, v):
        x = 2 * u - 1
        z0, low = 0.20, -0.490 - 0.085 * (1 - x * x)
        wave = (1 - abs(2 * (locks * u % 1.0) - 1)) ** 0.6
        z = z0 + (low + 0.060 * (1 - wave) - z0) * v
        half = 1.46 - 0.30 * smooth_step((-0.02 - z) / 0.32)
        a = math.pi + x * half
        r = np.interp(z, (-0.58, -0.45, -0.30, -0.15, 0.0, 0.10, 0.20), (0.425, 0.450, 0.440, 0.415, 0.384, 0.335, 0.260))
        r += 0.016 * wave * smooth_step(v * 1.6)
        edge_ = max(0.0, (abs(x) - 0.80) / 0.20)
        r -= 0.030 * edge_ ** 2
        return np.array((r * math.sin(a), -r * math.cos(a) * 0.94 + 0.010, z + lift)) - pivot
    c, r = 56, 12
    cloth = hair_uv(sheet("curtain", curtain, c, r, skin), c, r, False, u=(0.77, 1.23), v=(0.90, 0.0))
    p.sway("CapeHair", "Body", pivot, [outside(cloth, (0, 1, 0))])

    for side, tag in ((-1, "L"), (1, "R")):
        root = p.at("Head", 1.12 * side, 0.64, 0.0)
        ways = []
        for turn, long, wide, start in ((1.08, 0.510, 0.078, 0.05), (1.42, 0.590, 0.115, 0.06)):
            line = []
            for k in np.linspace(0, 1, 6):
                z = 0.13 - long * k
                r_ = float(np.interp(k, (0, 0.15, 0.33, 0.5, 1), (0.290, 0.345, 0.373, 0.390, 0.430)))
                b = (turn + start * k) * side
                line.append(np.array((r_ * math.sin(b), -r_ * 0.95 * math.cos(b), z)) - root)
            ways.append(lock(line, wide, 0.026, (turn * side, (0.1 * turn, 0.1 * turn + 0.22))))
        ways[1].data.transform(Matrix.Translation(root))
        p.add("Head", ways[1])  # the broad one stays with the head, the thin one in front swings
        p.sway("Hair" + tag, "Head", root, ways[:1])


def lashes(p):
    """Long lashes and a dark lid that belong to the eye, and finer ones on the closed eye."""
    e = p.s["eye"]
    ink = material("lash", "#1d1822", 0.5)
    for side, tag in ((-1, "L"), (1, "R")):
        turn = p.s["eye_at"][0] * side
        c, n = math.cos(turn), math.sin(turn)

        def place(x, y, z):  # x = to the outer side
            return np.array((side * x * c + y * n, side * x * n - y * c, z)) * e
        lid = [place(1.40 * math.cos(t), 0.12, 1.57 * math.sin(t)) for t in np.linspace(0.15, 2.75, 12)]
        things = [tube("lid", lid, [0.05 * e] + [0.15 * e] * 3 + [0.12 * e] * 5 + [0.06 * e] * 2 + [0.02 * e], ink, 6, 2)]
        for t, long, up in ((0.28, 0.62, 0.32), (0.58, 0.74, 0.42), (0.90, 0.66, 0.40)):
            x, z = 1.38 * math.cos(t), 1.55 * math.sin(t)
            dx, dz = math.cos(t * 0.9), math.sin(t * 0.9)
            things.append(tube("lash", [place(x, 0.10, z), place(x + dx * long * 0.55, 0.14, z + dz * long * 0.45), place(x + dx * long, 0.06, z + dz * long + up * 0.55)],
                               [0.13 * e, 0.10 * e, 0.012 * e], ink, 6, 4))
        join(p.parts["Eye" + tag], things)
        closed = []
        for t in (0.35, 0.80, math.pi - 0.80, math.pi - 0.35):
            x, z = 1.24 * math.cos(t), 1.24 * math.sin(t) - 0.62
            closed.append(tube("lash", [place(x, 0.34, z), place(x + math.cos(t) * 0.26, 0.38, z + math.sin(t) * 0.20),
                                        place(x + math.cos(t) * 0.52, 0.34, z + math.sin(t) * 0.56)],
                               [0.10 * e, 0.08 * e, 0.012 * e], ink, 5, 3))
        join(p.parts["Happy" + tag], closed)


def apron(p):
    cloth, hem = material("apron", LILAC, 0.8), material("apron_hem", "#a273cb", 0.8)
    waist = 0.455

    def bib(u, v):
        x = 2 * u - 1
        h = waist + (0.600 - waist) * v
        half = 0.70 - 0.08 * v
        return p.at("Body", x * half, h, 0.014 + 0.010 * (1 - x * x))

    def skirt(u, v):
        x = 2 * u - 1
        a = x * (0.74 + 0.20 * v)
        q = p.at("Body", a, waist, 0.018)
        far = 0.040 * v + 0.012 * v * math.cos(x * 11)
        low = p.at("Body", 0, waist - (waist - 0.205) * v)[2]
        return np.array((q[0] + math.sin(a) * far, q[1] - math.cos(a) * far, low))
    for part, across, along in ((bib, 18, 7), (skirt, 32, 8)):
        p.add("Body", outside(sheet("apron", part, across, along, cloth), (0, -1, 0)))
    p.add("Body", tube("hem", [skirt(0, v) for v in np.linspace(0, 0.98, 6)] + [skirt(u, 1.0) for u in np.linspace(0, 1, 25)] + [skirt(1, v) for v in np.linspace(0.98,
            0, 6)], 0.0075, hem, 5, 1),
          tube("hem", [bib(0, v) for v in np.linspace(0, 0.98, 5)] + [bib(u, 1.0) for u in np.linspace(0, 1, 13)] + [bib(1, v) for v in np.linspace(0.98, 0, 5)],
               0.0075, hem, 5, 1))
    for side in (-1, 1):  # over the shoulders, together at the back under the hair
        p.add("Body", ribbon(p, [(side * a, v) for a, v in ((0.55, 0.597), (0.60, 0.68), (0.85, 0.765), (1.5, 0.80), (2.2, 0.76), (2.75, 0.62), (2.98, 0.48))], 0.030,
                             0.012, cloth, out=0.012))

    def band(u, v):
        s = TAU * u
        a = TAU * v
        ahead = 0.018 * smooth_step(2.2 * math.cos(a) - 0.6)
        return p.at("Body", a, waist, 0.004 + ahead + 0.010 * power(math.cos(s), 0.6)) + np.array((0, 0, 0.026 * power(math.sin(s), 0.6)))
    p.add("Body", sheet("belt", band, 8, 38, cloth, closed=True))
    knot = p.at("Body", math.pi, waist, 0.040)
    p.add("Body", blob("knot", (0.036, 0.030, 0.038), knot, cloth))
    for side in (-1, 1):
        half = [bow_half(side, 0.026, cloth)] + bow_folds(side, hem)
        for o in half:
            o.data.transform(Matrix.Translation(knot + np.array((0, 0.022, 0.0))) @ Matrix.Rotation(-0.16 * side, 4, "Y") @ Matrix.Scale(-0.95, 4, (0, 1, 0)))
            o.data.flip_normals()
        p.add("Body", *half)

        def end(u, v, side=side):
            s = TAU * u
            return (side * (0.010 + 0.085 * v) + math.cos(s) * (0.022 + 0.018 * v), 0.010 + 0.035 * v + math.sin(s) * 0.006, -0.175 * v + 0.022 * v * abs(math.cos(s)) * -1)
        p.sway("Bow" + ("L" if side < 0 else "R"), "Body", knot + np.array((side * 0.010, 0.012, -0.015)), [sheet("end", end, 10, 6, cloth, closed=True, caps=True)])


def mop(p):
    """(0, 0, 0) = where the wing holds the stick; the strings are up, next to her head."""
    wood, cotton, shade = material("stick", "#a56a3a", 0.75), material("cotton", "#f3e8d6", 0.95), material("cotton_dark", "#d6c9b4", 0.95)
    ring = material("mop_ring", "#7b46bd", 0.5)
    at = in_wing(p, "L", 0.88)
    low, high = -0.580, 0.520
    things = [tube("stick", [(0, 0, low), (0, 0, 0), (0, 0, high)], 0.022, wood, 9, 3, up=(0, 1, 0)), blob("end", (0.022, 0.022, 0.016), (0, 0, low), wood),
              pot("bulb", (0, 0, high - 0.055), ((0.022, 0), (0.046, 0.020), (0.052, 0.045), (0.040, 0.075)), cotton, 12),
              pot("ring", (0, 0, high + 0.010), ((0.040, 0), (0.056, 0.006), (0.058, 0.055), (0.046, 0.064)), ring, 16)]
    for layer, (n, reach, drop) in enumerate(((13, 0.150, 0.340), (8, 0.105, 0.210))):  # a gap in front shows the ring
        for i in range(n):
            a = math.pi - 0.15 + 0.62 + (TAU - 1.24) * i / (n - 1)
            wobble = math.sin(i * 2.4)
            long = drop + 0.035 * wobble
            far = reach * (1 + 0.10 * math.sin(i * 1.7)) * (1.12 if math.sin(a) < 0 else 0.90)
            x, y = math.sin(a), math.cos(a)
            z = high + 0.060
            up = 0.125 + 0.030 * layer
            line = [(x * 0.022, y * 0.022, z), (x * far * 0.45, y * far * 0.45, z + up), (x * far * 0.95, y * far * 0.95, z + up * 0.45),
                    (x * far * 1.08, y * far * 1.08, z - long * 0.45),
                    (x * far * (1.20 + 0.06 * wobble), y * far * 1.20, z - long)]
            things.append(tube("string", line, [0.024, 0.031, 0.032, 0.031, 0.024], cotton if (i + layer) % 3 else shade, 5, 3))
    p.hold("Mop", "L", at + np.array((0, -0.050, 0)), bend_all(things, (-0.075, "Y")))
    join(p.parts["WingL"], [blob("thumb", (0.058, 0.040, 0.048), at + np.array((0.006, -0.070, 0.004)), p.parts["WingL"].data.materials[0], rot=(0, 0, 0.3), around=10,
                                 rings=6)])


def ola(p):
    hairdo(p)
    lively_eyes(p, "#a98be0")
    lashes(p)
    apron(p)
    smile(p, 0.20)
    hand(p, "L")
    mop(p)


SPECIES = {
    "olek": dict(body=(0.315, 0.355, 0.16), head=0.350, head_z=0.860, head_full=0.86, top=1.26, back="#33446b", leg="#33446b", belly="#fbf0de", belly_edge=1.02,
                 eye=0.080, eye_at=(0.51, 0.520), iris="#2c4f96",
                 beak=(0.102, 0.120, 0.060), beak_at=0.425, foot=0.82, wing=0.42, wing_wide=0.105, wing_out=(1.22, 0.80), tail_long=0.15,
                 brow=(0.44, 0.545, 0.110), rosy=0.85, paint_body=paint_front, paint_head=paint_sweet, dress=olek),
    "alchemist": dict(body=(0.335, 0.530, 0.22), full=0.86, head=0.345, head_z=1.250, top=1.66, back="#3a4660", leg="#3a4660", belly="#f8eedb", belly_edge=1.15,
                      eye=0.060, eye_at=(0.49, 0.500), iris="#46546f",
                      beak=(0.105, 0.165, 0.062), beak_at=0.415, foot=0.95, wing=0.58, wing_wide=0.120, wing_out=(1.08, 0.74), tail_long=0.24,
                      cheek_z=-0.36, paint_body=paint_front, paint_head=paint_sweet, dress=alchemist),
    "propeller": dict(body=(0.420, 0.475, 0.24), head=0.385, head_z=1.090, head_full=0.88, top=1.78, back="#2fa3a4", leg="#2fa3a4", belly="#fbf1df", belly_edge=0.96,
                      eye=0.070, eye_at=(0.45, 0.480), iris="#4b5a70",
                      beak=(0.110, 0.140, 0.066), beak_at=0.395, wing=0.56, wing_wide=0.125, wing_out=0.80, tail_long=0.20, cheek_z=-0.40, cheek_x=0.60,
                      paint_body=paint_front, paint_head=paint_sweet, dress=propeller),
    "ola": dict(body=(0.345, 0.530, 0.26), full=0.88, head=0.340, head_z=1.260, top=1.67, back="#5d6572", leg="#5d6572", belly="#fbf0de", belly_edge=1.00,
                under="#e6d8d0", eye=0.066, eye_at=(0.435, 0.480), iris="#5a4a86",
                beak=(0.088, 0.120, 0.055), beak_at=0.395, foot=0.90, wing=0.58, wing_wide=0.112, wing_out=(1.18, 0.66), tail_long=0.20,
                cheek_z=-0.40, cheek_x=0.60, rosy=0.85, wide_face=True, brow=(0.44, 0.355, 0.13), paint_body=paint_front, paint_head=paint_sweet, dress=ola),
}
