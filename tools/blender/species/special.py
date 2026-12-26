"""The astronaut (docs/references/penguins_4.jpg, first row)."""
import math

import bmesh
import bpy
import numpy as np

from penguin_base import lay, oval, plain, smooth, tuft
from shapes import blob, join, material, sheet, tube

SUIT, NAVY, ORANGE = "#efe5d2", "#45506b", "#e8753a"
GLOBE = 0.445                     # radius of the helmet
MIDDLE = np.array((0, 0, 0.012))  # its middle, in the space of the head


def one_sided(*materials):
    """Seen from the front only: a sheet with two sides would flicker otherwise."""
    for m in materials:
        m.use_backface_culling = True


def turned(name, at, toward, profile, mat, size=(0.0, 0.0), up=(0, 0, 1), corner=1.0, around=24):
    """A button, a box, a bottle: an outline pushed from a place in a direction. profile: (added to the size, height) from the
    bottom to the top; corner = 1 is an ellipse, 0.35 a box with round corners."""
    d = np.array(toward, float) / np.linalg.norm(toward)
    x = np.cross(up, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    n = len(profile) - 1

    def point(u, v):
        grow, high = profile[round(v * n)]
        a = 2 * math.pi * u
        c, s = (math.copysign(abs(k) ** corner, k) for k in (math.cos(a), math.sin(a)))
        return np.array(at) + x * c * (size[0] + grow) + y * s * (size[1] + grow) + d * high
    return sheet(name, point, around, n, mat, closed=True, caps=True)


def button(name, at, toward, radius, thick, mat, around=16):
    return turned(name, at, toward, ((0, 0), (0, thick * 0.6), (-radius * 0.15, thick * 0.9), (-radius * 0.45, thick), (-radius * 0.97, thick * 1.04)),
                  mat, (radius, radius), around=around)


def box(name, at, toward, size, thick, mat, up=(0, 0, 1), soft=0.012, around=20):
    if around < 20:
        return turned(name, at, toward, ((0, 0), (0, thick - soft), (-soft, thick)), mat, size, up, 0.38, around)
    return turned(name, at, toward, ((0, 0), (0, thick - soft), (-soft * 0.15, thick - soft * 0.5), (-soft * 0.5, thick - soft * 0.15), (-soft, thick),
                                     (-soft * 1.4, thick)), mat, size, up, 0.38, around)


# --- helmet ---

def globe(turn, tilt, radius):
    """A point of the helmet: tilt = 0 straight in front, turn goes round the visor from its left side (+X) upwards."""
    s = math.sin(tilt)
    return MIDDLE + radius * np.array((s * math.cos(turn), -math.cos(tilt), s * math.sin(turn)))


def opening(turn):
    return math.radians(51 + 19 * math.cos(turn) ** 2 - 5 * max(0.0, -math.sin(turn)))


def set_uv(obj, uvs):
    for loop, corner in zip(obj.data.loops, obj.data.uv_layers[0].data):
        corner.uv = uvs[loop.vertex_index]


def visor():
    """Clear glass: nearly invisible before the face, a little blue at the rim."""
    pixels = np.ones((64, 8, 4), dtype=np.float32)
    v = (np.arange(64) + 0.5) / 64
    pixels[..., :3] = (0.72, 0.87, 1.0)
    pixels[..., 3] = (0.035 + 0.24 * v ** 4)[:, None]
    image = bpy.data.images.new("glass", 8, 64, alpha=True)
    image.alpha_mode = "CHANNEL_PACKED"
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    mat = material("glass", "#ffffff", 0.05)
    mat.blend_method = "BLEND"
    one_sided(mat)
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    skin = mat.node_tree.nodes["Principled BSDF"]
    mat.node_tree.links.new(node.outputs["Color"], skin.inputs["Base Color"])
    mat.node_tree.links.new(node.outputs["Alpha"], skin.inputs["Alpha"])
    return mat


def helmet(p):
    white, grey, dark = material("shell", SUIT, 0.35), material("grey", "#b3b1b2", 0.4), material("dark", "#86868c", 0.45)
    around, lining = 40, material("lining", "#3d4760")
    one_sided(white, lining)

    def shell(radius, inside):
        def point(u, v):
            turn = 2 * math.pi * (u if inside else -u)
            start = opening(turn)
            return globe(turn, start + (math.pi - start) * v * 0.9999, radius)
        return point
    p.add("Head", sheet("shell", shell(GLOBE, False), around, 11, white), sheet("lining", shell(GLOBE * 0.965, True), around, 5, lining))
    for grow, radius, mat, sides in ((1.005, 0.024, grey, 7), (0.965, 0.013, dark, 5)):
        p.add("Head", tube("rim", [globe(t, opening(t), GLOBE * grow) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)], radius, mat, sides, 2, closed=True, up=(0, 1, 0)))
    for side in (-1, 1):  # seams over the top and the back
        line = []
        for t in np.linspace(math.radians(47), math.radians(238), 20):
            x = GLOBE * (0.27 + 0.13 * math.sin(t - 0.8))
            r = math.sqrt((GLOBE * 1.001) ** 2 - x * x)
            line.append(MIDDLE + (side * x, -r * math.cos(t), r * math.sin(t)))
        p.add("Head", tube("seam", line, 0.0040, dark, 4, 1))
        d = np.array((side, 0.27, -0.06)) / np.linalg.norm((1, 0.27, 0.06))
        at = MIDDLE + d * (GLOBE - 0.014)
        p.add("Head", button("ear", at, d, 0.122, 0.064, material("ear", "#d9d5cf", 0.4), 24), button("ear", at + d * 0.060, d, 0.078, 0.018, grey, 20))

    glass = visor()
    p.add("Head", sheet("glass", lambda u, v: globe(2 * math.pi * u, opening(2 * math.pi * u) * max(v, 0.001), GLOBE * (1.0 + 0.05 * (1 - v * v))), around, 6, glass))
    set_uv(p.on["Head"][-1], [(i / around, j / 6) for j in range(7) for i in range(around + 1)])
    glint = material("glint", "#ffffff", 0.2)
    glint.blend_method = "BLEND"
    one_sided(glint)
    glint.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.72
    for turn, tilt, long, wide, lean in ((2.18, 0.72, 0.075, 0.030, 0.42), (2.62, 0.80, 0.026, 0.019, 0.5)):  # reflections, high above the eyes
        middle = globe(turn, tilt, 1.0) - MIDDLE
        x = np.cross(middle, (0, 0, 1))
        x /= np.linalg.norm(x)
        z = np.cross(x, middle)

        def spot(u, v, middle=middle, x=x, z=z, long=long, wide=wide, lean=lean):
            a = 2 * math.pi * u
            q, w = math.cos(a) * long * v, math.sin(a) * wide * v
            d = middle * GLOBE + x * (q * math.cos(lean) - w * math.sin(lean)) * -1 + z * (q * math.sin(lean) + w * math.cos(lean))
            return MIDDLE + d / np.linalg.norm(d) * GLOBE * 1.045
        o = sheet("glint", spot, 18, 2, glint)
        if o.data.polygons[20].normal.dot(tuple(middle)) < 0:
            o.data.flip_normals()
        p.add("Head", o)

    top = MIDDLE + (0, 0.03, GLOBE - 0.012)
    p.add("Head", turned("socket", top, (0, 0.05, 1), ((0, 0), (0, 0.012), (-0.012, 0.024), (-0.040, 0.034), (-0.060, 0.040)), grey, (0.080, 0.080)))
    p.sway("Antenna", "Head", top + (0, 0, 0.03), [
        turned("rod", (0, 0, 0), (0, 0.10, 1), ((0.017, 0), (0.011, 0.03), (0.007, 0.13)), grey, around=10),
        blob("ball", (0.036, 0.036, 0.036), (0, 0.0145, 0.145), material("ball", ORANGE, 0.3), around=16, rings=10)])


# --- suit ---

def ribbon(p, places, width, thick, mat, out=0.0, steps=3):
    """A strap that lies on the body: places = (angle, height v)."""
    q = np.array(places, float)
    line = []
    for i in range(len(q) - 1):
        a, b, c, d = q[max(i - 1, 0)], q[i], q[i + 1], q[min(i + 2, len(q) - 1)]
        line += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in np.arange(steps) / steps]
    line.append(q[-1])
    pos = [p.at("Body", a, v, out) for a, v in line]
    n = len(line) - 1

    def point(u, v):
        i = round(v * n)
        normal = p.normal("Body", *line[i])
        side = np.cross(pos[min(i + 1, n)] - pos[max(i - 1, 0)], normal)
        side /= np.linalg.norm(side)
        a = 2 * math.pi * u
        return pos[i] + side * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) * width + normal * math.sin(a) * thick
    return sheet("ribbon", point, 8, n, mat, closed=True, caps=True)


def sleeves(p):
    """A thick sleeve with an orange cuff; the tip of the wing is the glove."""
    suit, orange = material("back", SUIT), material("orange", ORANGE, 0.6)
    long = p.s["wing"]
    for side, tag in ((-1, "L"), (1, "R")):
        wing = p.parts["Wing" + tag]

        def sleeve(u, v, side=side):
            a = 2 * math.pi * u
            grow = math.sin(math.pi / 2 * min(1.0, v / 0.30)) ** 0.7 if v < 0.30 else 1 - 0.13 * (v - 0.30) / 0.70
            t = 0.65 * v
            return (math.cos(a) * 0.088 * max(grow, 0.02) + side * 0.045 * math.sin(math.pi * t), math.sin(a) * 0.122 * max(grow, 0.02) + 0.10 * long * t * t, 0.075 - long * t)

        def cuff(u, v, side=side):
            grow = 1 + (0.13, 0.20, 0.20, 0.13, -0.3)[round(v * 4)]
            t = 0.60 + (0.0, 0.010, 0.075, 0.088, 0.088)[round(v * 4)]
            a = 2 * math.pi * u
            return (math.cos(a) * 0.076 * grow + side * 0.043, math.sin(a) * 0.106 * grow + 0.10 * long * t * t, 0.070 - long * t)

        def glove(u, v, side=side):
            a, t = 2 * math.pi * u, math.pi * (0.30 + 0.70 * v)
            r = max(math.sin(t), 0.02)
            return (math.cos(a) * 0.062 * r + side * 0.040, math.sin(a) * 0.092 * r + 0.045, -long * 0.72 + 0.150 * math.cos(t))
        patch, look = np.array((side * 0.088, -0.074, -0.120)), np.array((side, -0.62, 0.05))
        patch -= look * 0.010
        join(wing, [sheet("sleeve", sleeve, 16, 9, suit, closed=True, caps=True), sheet("cuff", cuff, 16, 4, orange, closed=True, caps=True),
                    sheet("glove", glove, 14, 6, suit, closed=True, caps=True),
                    blob("thumb", (0.030, 0.036, 0.062), (side * -0.022, 0.020, -long * 0.80), suit, rot=(0, side * 0.55, 0), around=10, rings=6),
                    box("patch", patch, look, (0.046, 0.034), 0.024, material("blue", "#5b86c4", 0.5) if side < 0 else orange, soft=0.005, around=16),
                    box("patch", patch + look * 0.012, look, (0.028, 0.019), 0.016, material("grey", "#b3b1b2", 0.4), soft=0.004, around=16)])


def boots(p):
    """Boots instead of webbed feet: the parts stay, only their shape is new."""
    suit, orange = material("back", SUIT), material("orange", ORANGE, 0.6)
    for side, tag in ((-1, "L"), (1, "R")):
        foot = p.parts["Foot" + tag]
        ground = -foot.location.z + 0.002
        sole = turned("sole", (0, -0.045, ground), (0, 0, 1), ((-0.006, 0), (0, 0.006), (0, 0.030), (-0.006, 0.036)), orange, (0.133, 0.180), up=(0, 1, 0), corner=0.85, around=22)
        join(sole, [turned("shoe", (0, -0.045, ground + 0.034), (0, 0, 1), ((-0.008, 0), (-0.005, 0.022), (-0.018, 0.048), (-0.048, 0.070), (-0.110, 0.080)),
                           suit, (0.133, 0.180), up=(0, 1, 0), corner=0.85, around=22),
                    turned("shaft", (0, 0.020, ground + 0.03), (0, 0, 1), ((0, 0), (0, 0.13)), suit, (0.112, 0.112), up=(0, 1, 0), around=18),
                    turned("ring", (0, 0.020, ground + 0.118), (0, 0, 1), ((-0.004, 0), (0.012, 0.007), (0.012, 0.029), (-0.004, 0.036)), orange, (0.114, 0.114), up=(0, 1, 0), around=20)])
        foot.data = sole.data
        bpy.data.objects.remove(sole)
        foot.location = (side * 0.206, -0.040, foot.location.z)
        foot.rotation_euler = (0, 0, 0.16 * side)
        p.add("Body", blob("pants", (0.148, 0.172, 0.165), (side * 0.214, -0.028, 0.292 - p.body_z), suit, around=16, rings=8))


def backpack(p):
    suit, orange, grey = material("shell", SUIT, 0.35), material("orange", ORANGE, 0.6), material("grey", "#b3b1b2", 0.4)
    low = 0.335 - p.body_z
    y = 0.455
    p.add("Body", box("plate", (0, 0.27, low + 0.22), (0, 1, 0), (0.150, 0.190), 0.17, material("ear", "#d9d5cf", 0.4)))
    for side in (-1, 1):
        x = side * 0.122
        curve = [(-0.108 + 0.108 * math.sin(t), 0.100 - 0.100 * math.cos(t)) for t in np.linspace(0.3, math.pi / 2, 4)]
        p.add("Body", turned("bottle", (x, y, low), (0, 0, 1), curve + [(0, 0.17), (0, 0.29)] + [(g, 0.455 - h) for g, h in curve[-2::-1]], suit, (0.110, 0.110), up=(0, 1, 0), around=18),
              turned("cap", (x, y, low + 0.435), (0, 0, 1), ((0, 0), (0, 0.028), (-0.010, 0.036)), grey, (0.045, 0.045), up=(0, 1, 0), around=16))
        for z in (0.115, 0.300):
            p.add("Body", turned("band", (x, y, low + z), (0, 0, 1), ((-0.004, 0), (0.005, 0.004), (0.005, 0.040), (-0.004, 0.044)), orange, (0.110, 0.110), up=(0, 1, 0), around=18))
        # the hose goes from the belly under the wing to the backpack
        port = p.at("Body", side * 0.76, 0.44, -0.004)
        p.add("Body", button("port", port, p.normal("Body", side * 0.76, 0.44), 0.046, 0.028, orange, 18),
              tube("hose", [p.at("Body", side * 0.76, 0.44, 0.010), p.at("Body", side * 0.88, 0.42, 0.050), p.at("Body", side * 1.20, 0.395, 0.050), p.at("Body", side * 1.70, 0.40, 0.048),
                            p.at("Body", side * 2.20, 0.45, 0.045), (side * 0.200, 0.375, low + 0.17)], 0.030, grey, 8, 4))
        for a, v in ((1.00, 0.401), (1.27, 0.395), (1.55, 0.396), (1.85, 0.412)):
            at, ahead = p.at("Body", side * a, v, 0.049), p.at("Body", side * (a + 0.05), v, 0.049)
            p.add("Body", turned("groove", at, ahead - at, ((-0.002, -0.005), (0.003, 0), (-0.002, 0.005)), material("dark", "#86868c", 0.45), (0.030, 0.030), around=8))
        p.add("Body", ribbon(p, [(side * a, v) for a, v in ((2.50, 0.70), (2.05, 0.76), (1.55, 0.78), (1.14, 0.77), (0.99, 0.72), (1.01, 0.60), (1.14, 0.51), (1.45, 0.47), (1.90, 0.52), (2.70, 0.66))],
                             0.034, 0.014, orange))
    top = low + 0.462
    p.add("Body", tube("handle", [(-0.122, y, top), (-0.119, y, top + 0.045), (-0.080, y, top + 0.075), (0, y, top + 0.080), (0.080, y, top + 0.075), (0.119, y, top + 0.045), (0.122, y, top)], 0.021, orange, 8, 2),
          box("buckle", (0, y, low + 0.235), (0, 1, 0), (0.075, 0.052), 0.125, material("ear", "#d9d5cf", 0.4)), box("buckle", (0, y + 0.12, low + 0.235), (0, 1, 0), (0.044, 0.025), 0.014, grey, soft=0.006, around=16))


def panel(p):
    z = 0.560 - p.body_z
    front = np.array((0, -0.295, z))
    d = np.array((0, -1, 0.06))
    p.add("Body", box("panel", front, d, (0.182, 0.120), 0.100, material("panel", "#dcdcdb", 0.5), soft=0.022, around=32))
    face = front + d * 0.097
    grey, red = material("grey", "#b3b1b2", 0.4), material("red", "#ee5636", 0.3)
    p.add("Body", box("slot", face + (-0.100, 0, 0), d, (0.040, 0.075), 0.012, grey, soft=0.006, around=16))
    for x, up, mat in ((0.010, 0.045, red), (0.107, 0.045, material("yellow", "#f8c02c", 0.3)), (0.107, -0.045, material("blue", "#5b86c4", 0.5))):
        p.add("Body", button("button", face + (x, 0, up), d, 0.034, 0.024, mat, 14))


def paint_suit(p, a, v, s):
    c = plain(p, SUIT)
    x, z, front = p[..., 0], p[..., 2], p[..., 1] < 0
    line = np.abs(np.abs(x) - 0.075) < 0.010
    line |= (np.abs(x) < 0.08) & (np.abs(z + 0.72) < 0.010)
    c = lay(c, "#a8a6a6", (line & front & (z > -0.73)) * 0.8)
    return c * (1 - 0.13 * smooth(-0.62 - z, 0.5))[..., None]


def paint_face(p, dark, light, soft=0.028):
    c = plain(p, dark)
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.10
    face = np.maximum(oval(x, z, 0.47, 0.13, 0.335, 0.46, soft), oval(x, z, 0.0, -0.43, 0.83, 0.42, soft))
    c = lay(c, light, face * front)
    return lay(c, "#f79f90", oval(x, z, 0.60, -0.17, 0.17, 0.11, 0.14) * front * 0.75)


def dress(p):
    up = 0.06  # the round suit sits higher than a penguin's body, so that the legs show
    p.body_z += up
    p.parts["Body"].location.z = p.body_z
    for tag, side in (("L", -1), ("R", 1)):
        p.parts["Wing" + tag].location = (side * 0.285, 0, 0.715)
    mesh = bmesh.new()  # nobody can see the back of the head in the helmet
    mesh.from_mesh(p.parts["Head"].data)
    bmesh.ops.delete(mesh, geom=[f for f in mesh.faces if f.calc_center_median().y > 0.2 * p.hr], context="FACES")
    mesh.to_mesh(p.parts["Head"].data)
    mesh.free()
    for o in p.on["Body"]:
        if o.name.startswith("tail"):
            o.data.materials[0] = material("tail", NAVY)
    tuft(p, NAVY, size=0.08)
    helmet(p)
    grey = material("grey", "#b3b1b2", 0.4)
    for r, z, thick, mat in ((0.312, 0.782, 0.040, grey), (0.334, 0.736, 0.031, material("dark", "#86868c", 0.45))):
        p.add("Body", tube("collar", [(r * math.sin(a), -r * 0.96 * math.cos(a), z - p.body_z) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)], thick, mat, 9, 2, closed=True))
    panel(p)
    backpack(p)
    sleeves(p)
    boots(p)


SPECIES = {"astronaut": dict(tail_long=0, body=(0.375, 0.36, 0.12), full=0.60, head=0.345, head_z=1.125, top=1.78, back=SUIT, belly=SUIT, under="#dcd6cc", leg=SUIT, cap=NAVY, face="#f6ecd8",
                             eye=0.058, eye_at=(0.47, 0.545), beak=(0.100, 0.115, 0.062), wing=0.50, wing_wide=0.105, wing_out=0.66, tail=0.20,
                             paint_body=paint_suit, paint_head=lambda p, a, v, s: paint_face(p, NAVY, "#f6ecd8"), dress=dress)}
