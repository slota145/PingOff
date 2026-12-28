"""fijap (a washing machine), banana and catfish (docs/references/penguins_15.jpg)."""
import math

import bpy
import numpy as np
from mathutils import Matrix

from penguin_base import lay, oval, plain, smooth
from shapes import blob, egg_point, join, material, painted, parent, sheet, tube
from species.friends import lively_eyes
from species.forest import ear, props
from species.matter import colored, wing_skin
from species.special import box, button, set_uv, turned

TAU = 2 * math.pi


# --- shared ---

def unit(x):
    return np.array(x, float) / np.linalg.norm(x)


def matte(name, rough):
    material(name, "#ffffff").node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough


def loft(p, part, point, paint, around=40, rings=26, share=0.5, rough=0.7, size=512):
    """Another skin for the body or the head: point(a, v) -> places (arrays), a = angle from the front (+ = +X), v = 0 (bottom) .. 1 (top).
    paint(q, a, v) -> colours, q in metres. The front (share of the turn) gets 0.7 of the picture."""
    front = 0.7
    a = (np.arange(around) / around - 0.5) * TAU
    verts = [tuple(point(np.array(0.0), np.array(0.0)))]
    for i in range(1, rings):
        verts += [tuple(q) for q in point(a, np.full(around, i / rings))]
    verts.append(tuple(point(np.array(0.0), np.array(1.0))))
    top = len(verts) - 1

    def u_of(t):
        k = abs(t)
        return 0.5 + math.copysign(k / share * front if k < share else front + (k - share) / (1 - share) * (1 - front), t) / 2
    faces, uvs = [], []
    for i in range(rings):
        for j in range(around):
            k, u0, u1 = (j + 1) % around, u_of(j / around * 2 - 1), u_of((j + 1) / around * 2 - 1)
            v0, v1 = max(0.002, i / rings), min(0.998, (i + 1) / rings)
            if i == 0:
                faces.append((0, 1 + k, 1 + j))
                uvs += [((u0 + u1) / 2, v0), (u1, v1), (u0, v1)]
            elif i == rings - 1:
                b = 1 + (i - 1) * around
                faces.append((b + j, b + k, top))
                uvs += [(u0, v0), (u1, v0), ((u0 + u1) / 2, v1)]
            else:
                b = 1 + (i - 1) * around
                faces.append((b + j, b + k, b + around + k, b + around + j))
                uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    name = part.lower()
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])
        bpy.data.images.remove(bpy.data.images[name])

    def picture(ang, v):
        t = np.abs(ang) / math.pi
        ang = np.sign(ang) * math.pi * np.where(t < front, t / front * share, share + (t - front) / (1 - front) * (1 - share))
        return np.clip(paint(point(ang, v), ang, v), 0, 1)
    mat = painted(name, picture, size)
    matte(name, rough)
    mesh = bpy.data.meshes.new(part)
    mesh.from_pydata(verts, [], faces)
    layer = mesh.uv_layers.new(name="UVMap")
    for corner, uv in zip(layer.data, uvs):
        corner.uv = uv
    for f in mesh.polygons:
        f.use_smooth = True
    mesh.materials.append(mat)
    mesh.update()
    p.parts[part].data = mesh


def follow(p, move):
    """The face goes along when the head gets another shape: move(place) -> place."""
    for name in ("EyeL", "EyeR", "HappyL", "HappyR", "Jaw"):
        p.parts[name].location = move(np.array(p.parts[name].location))
    for o in p.on["Head"]:
        middle = np.mean([v.co for v in o.data.vertices], axis=0)
        o.data.transform(Matrix.Translation(move(middle) - middle))


def drop_beak(p):
    for o in [o for o in p.on["Head"] if o.name.split(".")[0] in ("beak", "mouth")]:
        p.on["Head"].remove(o)
        bpy.data.objects.remove(o)


def new_shape(p, part, objects):
    """Another mesh for a part that stays where it is."""
    join(objects[0], objects[1:])
    p.parts[part].data = objects[0].data
    bpy.data.objects.remove(objects[0])


def axis(p, name, part, at, turn):
    """A tilted middle between a part and a Spin thing: the game turns Spin parts round their own Z axis only."""
    mount = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(mount)
    mount.location, mount.rotation_euler = at, turn
    parent(mount, p.parts[part])
    p.parts[name] = mount


def ellipse(x, y, x0, y0, rx, ry, soft):
    return oval(x, y, x0, y0, rx, ry, soft)


def bubble(at, r, around=10):
    """A soap bubble that needs no glass: light blue, a white spot."""
    at = np.array(at, float)
    way = unit((-0.45, -0.75, 0.50))
    return [blob("bubble", (r, r, r), at, material("foam_bubble", "#bfe6f7", 0.12), around=around, rings=around * 2 // 3),
            blob("glint", (r * 0.34, r * 0.16, r * 0.26), at + way * r * 0.92, material("shine", "#ffffff", 0.2), rot=(0.5, 0, -0.5), around=7, rings=5)]


# --- fijap ---

BLUE, WHITE, LINE = "#6f9fcc", "#f3f7f9", "#9fb4c4"
EDGE, PLAN = 4.6, 4.2         # how square the box is, seen from the front and from above
FACE = 0.885                  # depth of the box / its width
DOOR = np.array((0, -0.130))  # the middle of the door on the front, in the space of the body
RED, SUN = "#ee5f69", "#f9cf3f"


def machine(p):
    """The box: places for an angle and a height, and the front plate for x and z."""
    r, h = p.r, p.h

    def girth(z):
        return r * np.clip(1 - np.abs(z / h) ** EDGE, 0, 1) ** (1 / EDGE) * (1 - 0.045 * z / h)

    def point(a, v):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
        t = math.pi * v
        z = -h * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / EDGE)
        wide = r * np.sin(t).clip(0) ** (2 / EDGE) * (1 - 0.045 * z / h)
        s, c = np.sin(a), np.cos(a)
        k = (np.abs(s) ** PLAN + np.abs(c) ** PLAN) ** (-1 / PLAN)
        return np.stack((wide * k * s, -wide * k * c * FACE, z), -1)

    def front(x, z, out=0.0):
        w = girth(z)
        return np.array((x, -w * FACE * (1 - min(0.999, abs(x / w)) ** PLAN) ** (1 / PLAN) - out, z))
    return point, front


def fijap_body(q, a, v):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    c = lay(plain(q, WHITE), "#ffffff", ellipse(x, z, -0.25, 0.05, 0.16, 0.40, 0.25) * (y < 0) * 0.8)
    c = lay(c, "#d3e0e8", np.clip((-0.25 - z) / 0.35, 0, 1) * 0.8)
    c = lay(c, "#dfe8ee", smooth(0.10 - np.abs(np.abs(a) - 1.75), 0.5) * 0.8)
    front = y < -0.30
    # the panel: a line below it, one beside the drawer, marks round the knob
    panel = z > 0.262
    c = lay(c, "#ffffff", panel * front * 0.6)
    c = lay(c, LINE, smooth(0.0045 - np.abs(z - 0.262), 0.004) * smooth(-0.02 - y, 0.04))
    c = lay(c, LINE, smooth(0.0040 - np.abs(x + 0.185), 0.004) * panel * smooth(0.445 - z, 0.01) * front)
    ang, far = np.arctan2(x, z - 0.348), np.hypot(x, z - 0.348)
    ticks = np.abs((ang / TAU * 16 + 0.5) % 1.0 - 0.5) / 16 * TAU * far < 0.0045
    c = lay(c, "#7d8b98", ticks * (far > 0.078) * (far < 0.094) * (np.abs(ang) < 2.5) * front * 1.0)
    # the shade round the door
    d = np.hypot(x - DOOR[0], z - DOOR[1])
    c = lay(c, "#b4c8d6", np.exp(-((d - 0.33) / 0.030) ** 2) * front * 0.8)
    # the back of a penguin
    back = lay(plain(q, BLUE), "#8dbbe2", ellipse(x, z, -0.18, 0.18, 0.20, 0.28, 0.4) * 0.7)
    back = lay(back, "#547fae", np.clip((-0.20 - z) / 0.35, 0, 1) * 0.7)
    rim = 0.245 - 0.03 * np.clip(z / 0.5, 0, 1)
    c = lay(c, "#4f7ba8", smooth(y - rim + 0.012, 0.010))
    return lay(c, back, smooth(y - rim, 0.010))


def fijap_head(q, a, v):
    x, z, front = np.abs(q[..., 0]), q[..., 2], q[..., 1] < 0.05
    c = lay(plain(q, BLUE), "#8dbbe2", ellipse(q[..., 0], z, -0.10, 0.27, 0.16, 0.08, 0.12) * 0.8)
    c = lay(c, "#547fae", np.clip((-0.05 - z) / 0.3, 0, 1) * 0.5)

    def face(grow, soft):
        # two big ovals and the cheeks that go straight down into the box
        cheeks = ellipse(x, z, 0.0, -0.115, 0.335 + grow, 0.150 + grow, soft)
        down = smooth(0.318 + grow - x, soft) * smooth(-0.115 - z, soft)
        return np.maximum(np.maximum(ellipse(x, z, 0.172, 0.075, 0.132 + grow, 0.185 + grow, soft), cheeks), down) * front
    c = lay(c, "#4a76a4", face(0.010, 0.008))
    c = lay(c, lay(plain(q, "#fbfdfe"), "#cfdfea", np.clip((-0.13 - z) / 0.1, 0, 1) * 0.8), face(0.0, 0.008))
    brow = np.abs(np.hypot((x - 0.175) / 0.045, (z - 0.165) / 0.030) - 1) * 0.030
    c = lay(c, "#53667a", smooth(0.0045 - brow, 0.005) * (z > 0.178) * front)
    return lay(c, "#f9b3ac", ellipse(x, z, 0.250, -0.070, 0.062, 0.034, 0.060) * front * 0.9)


def sock(at, turn, size, color, stripe, flat=0.5):
    """A sock in the plane X-Z, seen from -Y."""
    main, other = material("sock" + color, color, 0.8), material("sock" + stripe, stripe, 0.8)
    line = [(0, 0, 0.100), (0, 0, 0.040), (0.0, 0, -0.010), (0.020, 0, -0.058), (0.075, 0, -0.078), (0.135, 0, -0.080)]
    made = [tube("sock", line, [0.042, 0.041, 0.042, 0.052, 0.043, 0.034], main, 10, 3, up=(0, 1, 0)), tube("cuff", [(0, 0, 0.085), (0, 0, 0.122)], 0.050, other, 10, 1, up=(0, 1, 0))]
    made[0].data.materials.append(other)
    for f in made[0].data.polygons:  # a stripe, the toes and the heel
        ring, c = f.index // 10, f.center
        if ring in (2, 3) or ring >= 13 or (4 < ring < 12 and c.x + 0.9 * c.z < -0.058):
            f.material_index = 1
    move = Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Diagonal((size, size * flat, size, 1))
    for o in made:
        o.data.transform(move)
    return made


def fijap_door(p, front):
    chrome, dark = material("chrome", "#a9b2ba", 0.28), material("chrome_dark", "#6d7780", 0.35)
    middle = np.array((DOOR[0], front(0, DOOR[1])[1], DOOR[1]))

    def ring(name, rows, mat, around=36):
        n = len(rows) - 1
        return sheet(name, lambda u, v: middle + (math.cos(TAU * u) * rows[round(v * n)][0], -rows[round(v * n)][1], math.sin(TAU * u) * rows[round(v * n)][0]), around, n, mat, closed=True)
    p.add("Body", ring("ring", ((0.330, -0.14), (0.334, 0.012), (0.326, 0.040), (0.306, 0.056), (0.284, 0.058), (0.266, 0.046)), chrome),
          ring("lip", ((0.268, 0.047), (0.256, 0.050), (0.248, 0.036), (0.246, -0.02)), dark))

    # behind the glass: the drum with its holes, half full of water
    def inside(a, v):
        x, z = a / math.pi, v * 2 - 1
        far = np.hypot(x, z)
        c = lay(np.ones(x.shape + (3,)) * (0.33, 0.47, 0.60), "#7fa6c4", np.clip(0.9 - far, 0, 1) * 0.8)
        for n, r in ((8, 0.40), (14, 0.68)):
            ang = (np.arctan2(z, x) / TAU * n) % 1.0 - 0.5
            c = lay(c, "#2f4a62", smooth(0.036 - np.hypot(ang / n * TAU * r, far - r), 0.02))
        wave = -0.05 + 0.045 * np.sin(x * 9)
        water = lay(np.ones(x.shape + (3,)) * (0.55, 0.83, 0.95), "#3f9fd0", np.clip((-0.05 - z) / 0.9, 0, 1))
        c = lay(c, lay(c, water, np.full(x.shape, 0.86)), smooth(wave - z, 0.02))
        c = lay(c, "#f2fbff", smooth(0.022 - np.abs(z - wave), 0.02))
        return lay(c, "#22384c", np.clip((far - 0.80) / 0.2, 0, 1) * 0.6)
    drum = button("drum", middle + (0, -0.003, 0), (0, -1, 0), 0.252, 0.002, painted("drum", inside, 256), 36)
    matte("drum", 0.35)
    set_uv(drum, [((w.co.x - middle[0]) / 0.504 + 0.5, (w.co.z - middle[2]) / 0.504 + 0.5) for w in drum.data.vertices])
    p.add("Body", drum)

    axis(p, "DrumAxis", "Body", middle + (0, -0.020, 0), (math.pi / 2, 0, 0))
    wash = sock((-0.080, 0, -0.055), 0.12, 1.12, RED, "#ffffff") + sock((0.080, 0, 0.055), 0.12 + math.pi, 1.12, SUN, "#4f9fe0")
    for x, z, r in ((0.0, 0.0, 0.030), (0.170, -0.090, 0.032), (0.205, -0.030, 0.015), (0.125, -0.165, 0.018), (-0.165, 0.110, 0.030), (-0.120, 0.170, 0.017), (-0.205, 0.040, 0.014)):
        wash += bubble((x, -0.004, z), r, 8)
    for o in wash:  # flat behind the glass; modelled as seen from the front, the axis looks out of the door
        o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Diagonal((1, 0.8, 1, 1)))
    p.spin("Laundry", "DrumAxis", (0, 0, 0), wash)

    # a thin dome of glass with two reflections
    clear = material("glass", "#d6efff", 0.05)
    clear.blend_method = "BLEND"
    clear.use_backface_culling = True
    clear.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.13

    def dome(u, v):
        r = 0.250 * (1 - v) + 0.0005
        return middle + (r * math.cos(TAU * u), -0.040 - 0.036 * (1 - (r / 0.25) ** 2), r * math.sin(TAU * u))
    glass = sheet("glass", dome, 28, 5, clear, closed=True)
    if sum(f.normal.y for f in glass.data.polygons) > 0:
        glass.data.flip_normals()
    p.add("Body", glass)
    for a0, a1, r, wide in ((2.05, 2.75, 0.185, 0.017), (1.80, 1.90, 0.187, 0.015)):
        way = [middle + (r * math.cos(t), -0.044 - 0.036 * (1 - (r / 0.25) ** 2), r * math.sin(t)) for t in np.linspace(a0, a1, 6)]
        p.add("Body", tube("glint", way, [wide * 0.5, wide, wide * 1.1, wide * 1.1, wide, wide * 0.5], material("shine", "#ffffff", 0.2), 6, 2, up=(0, 1, 0), wide=1.0))
    # hinge and handle
    p.add("Body", box("handle", middle + (0.278, -0.030, 0), (0, -1, 0), (0.046, 0.082), 0.058, chrome, soft=0.014))


def fijap_panel(p, front):
    gold, ridge, grey = material("knob", "#f2b63a", 0.35), material("knob_light", "#ffdc78", 0.35), material("slot", "#8fa1b0", 0.5)
    z = 0.348
    for name, x, r, color in (("red", 0.222, 0.042, "#e8434f"), ("green", 0.345, 0.042, "#3fb867")):
        at = front(x, z, -0.004)
        p.add("Body", button("socket", at, (0, -1, 0), r + 0.009, 0.010, material("chrome_dark", "#6d7780", 0.35), 18), blob(name, (r, 0.026, r), at + (0, -0.010, 0), material("button_" + name, color, 0.25), around=18),
              blob("glint", (r * 0.32, 0.005, r * 0.22), at + (-r * 0.32, -0.033, r * 0.38), material("shine", "#ffffff", 0.2), around=8, rings=5))
    at = front(0, z, -0.004)
    axis(p, "KnobAxis", "Body", at, (math.pi / 2, 0, 0))
    knob = [turned("knob", (0, 0, 0), (0, 0, 1), ((0, 0), (0, 0.022), (-0.008, 0.031), (-0.028, 0.035), (-0.065, 0.036)), gold, (0.066, 0.066), up=(0, 1, 0), around=24), box("grip", (0, 0, 0.026), (0, 0, 1), (0.019, 0.060), 0.026, ridge, up=(0, 1, 0), soft=0.006, around=14)]
    for o in knob:
        o.data.transform(Matrix.Rotation(-0.6, 4, "Z"))
    p._loose("Knob", "KnobAxis", (0, 0, 0), knob)
    at = front(-0.315, z + 0.004, -0.006)
    side = unit(front(-0.27, z) - front(-0.36, z))
    out = np.array((side[1], -side[0], 0))
    p.add("Body", box("drawer", at, out, (0.092, 0.029), 0.014, grey, soft=0.004), box("handle", at + out * 0.009, out, (0.080, 0.019), 0.010, material("panel", "#dfe8ef", 0.4), soft=0.003))


def foam(p):
    """A cap of foam with bubbles that swing above it."""
    snow, shade = material("foam", "#dfeef8", 0.9), material("foam_shade", "#b4d6ec", 0.9)
    puffs = [((0, 0.0, 0.390), 0.125), ((-0.035, -0.10, 0.375), 0.095), ((0.075, -0.09, 0.370), 0.085), ((-0.135, -0.05, 0.345), 0.085), ((0.150, -0.04, 0.345), 0.085),
             ((-0.225, -0.02, 0.300), 0.074), ((0.235, 0.0, 0.300), 0.074), ((-0.120, 0.09, 0.350), 0.090), ((0.115, 0.10, 0.350), 0.090), ((0.0, 0.140, 0.340), 0.092),
             ((-0.070, 0.03, 0.425), 0.084), ((0.080, 0.02, 0.415), 0.080), ((0.0, -0.03, 0.460), 0.076), ((-0.100, -0.155, 0.300), 0.062), ((0.015, -0.175, 0.305), 0.064), ((0.120, -0.150, 0.300), 0.058),
             ((-0.190, 0.10, 0.285), 0.060), ((0.195, 0.11, 0.285), 0.060), ((-0.085, 0.185, 0.285), 0.062), ((0.080, 0.190, 0.280), 0.060)]
    for i, (at, r) in enumerate(puffs):
        p.add("Head", blob("foam", (r, r, r * 0.95), at, snow, around=10, rings=7))
        if i % 3 == 1:
            p.add("Head", blob("shade", (r * 0.42, r * 0.42, r * 0.42), np.array(at) + unit((0.5 * (-1) ** i, -0.8, -0.35)) * r * 0.70, shade, around=8, rings=6))
    p.sway("Bubbles", "Head", (0, 0, 0.42), bubble((-0.165, -0.02, 0.060), 0.036) + bubble((0.195, -0.01, 0.030), 0.021) + bubble((-0.115, 0.03, 0.150), 0.014))
    for a, v, r in ((2.05, 0.80, 0.030), (2.10, 0.70, 0.015), (-2.55, 0.76, 0.034), (-2.75, 0.68, 0.016)):
        p.add("Head", *bubble(p.at("Head", a, v, r * 0.4), r))


def hose(p, point):
    grey, dark = material("hose", "#9aa1a8", 0.4), material("hose_dark", "#656c74", 0.6)
    pivot = np.array((0.0, FACE * p.r * 0.965, -0.335))
    line = [(0, -0.04, 0), (0, 0.055, 0.005), (0.005, 0.110, 0.055), (0.015, 0.120, 0.140), (0.030, 0.125, 0.215), (0.055, 0.170, 0.268), (0.075, 0.235, 0.275)]
    n = 40
    smooth_line = np.stack([np.interp(np.linspace(0, len(line) - 1, n), range(len(line)), np.array(line)[:, k]) for k in range(3)], -1)
    kernel = np.array((1, 2, 3, 2, 1)) / 9
    smooth_line = np.stack([np.convolve(np.pad(smooth_line[:, k], 2, "edge"), kernel, "valid") for k in range(3)], -1)
    ribs = [0.040 + (0.0085 if i % 3 else 0.0) for i in range(n)]
    tail = [tube("hose", smooth_line, ribs, grey, 12, 1, up=(1, 0, 0))]
    end, way = smooth_line[-1], unit(smooth_line[-1] - smooth_line[-3])
    tail += [turned("mouth", end - way * 0.015, way, ((0, 0), (0.004, 0.006), (0.004, 0.034), (0, 0.040), (-0.012, 0.040), (-0.016, 0.022)), grey, (0.050, 0.050), up=(1, 0, 0), around=16),
             button("hole", end + way * 0.012, way, 0.038, 0.002, dark, 14)]
    p.sway("Hose", "Body", pivot, tail)
    p.add("Body", button("socket", pivot + (0, -0.015, 0), (0, 1, 0), 0.075, 0.030, dark, 18))


def flying_sock(p):
    """The sock that the trick throws out: before the door, over the head, and at last across the beak and the brow."""
    door = np.array((0, -0.62, DOOR[1]))
    props(p, "2", "SockA", "Body", door, sock((0, 0, 0), 0.9, 1.5, RED, "#ffffff"))
    props(p, "3", "SockB", "Head", (0.22, -0.42, 0.62), sock((0, 0, 0), 2.6, 1.6, RED, "#ffffff"))
    hung = sock((0, 0, 0), 0, 1.75, RED, "#ffffff", 0.8)
    for o in hung:  # over the foam, the toes hang down beside the eye
        for v in o.data.vertices:
            x, y, z = v.co
            v.co = (x * 0.95 + 0.02, y - 0.30 * max(0.0, 0.05 - z) - 0.6 * z * z, z)
    props(p, "1", "SockC", "Head", (0.080, -0.260, 0.400), hung)


def fijap(p):
    point, front = machine(p)
    loft(p, "Body", point, fijap_body, 48, 28, 0.5, 0.35)
    shape = p.head_shape
    loft(p, "Head", lambda a, v: egg_point(a, v, *shape), fijap_head, 40, 26, 0.55, 0.45)
    lively_eyes(p, "#7fb4e0")
    fijap_door(p, front)
    fijap_panel(p, front)
    foam(p)
    hose(p, point)
    flying_sock(p)
    for side, tag in ((-1, "L"), (1, "R")):
        p.parts["Wing" + tag].location = (side * (p.r * 0.955), 0.02, 0.905)


# --- bodies whose lower back runs out into a tail ---

def swept(p, table):
    """A body seen from the side: rows of (front z, front y, back z, back y, half width) from the top to the end of the tail."""
    t = np.array(table, float)[::-1]
    n, fine = len(t), 140
    x = np.linspace(0, n - 1, fine)
    k = np.minimum(x.astype(int), n - 2)
    f = (x - k)[:, None]
    q = [t[np.clip(k + i, 0, n - 1)] for i in (-1, 0, 1, 2)]
    rows = 0.5 * (2 * q[1] + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3)
    far = np.linspace(0, 1, fine)

    def point(a, v, out=0.0):
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
        fz, fy, bz, by, wide = (np.interp(v, far, rows[:, i]) for i in range(5))
        c, s = np.cos(a), np.sin(a)
        long = np.maximum(np.hypot(fy - by, fz - bz) / 2, 1e-6)
        k = 1 + out / long
        return np.stack(((wide + out) * s, (fy + by) / 2 + (fy - by) / 2 * c * k, (fz + bz) / 2 + (fz - bz) / 2 * c * k - p.body_z), -1)
    return point


def level(point, z, a):
    """Which v of a swept body is at this height over its middle, at the angle a."""
    v = np.linspace(0.4, 0.985, 200)
    return float(np.interp(z, point(np.full(200, a), v)[:, 2], v))


# --- banana ---

YELLOW, AMBER, CREAM, BROWN, GREEN = "#f8d043", "#dfa22a", "#fbe7ae", "#6b4527", "#b9cf4a"
BANANA = ((1.050, -0.10, 1.050, 0.10, 0.10), (1.045, -0.24, 1.045, 0.24, 0.25), (1.015, -0.292, 1.015, 0.292, 0.312), (0.930, -0.312, 0.930, 0.310, 0.335), (0.800, -0.333, 0.800, 0.327, 0.356),
          (0.650, -0.345, 0.655, 0.352, 0.370), (0.500, -0.338, 0.545, 0.392, 0.370), (0.360, -0.305, 0.455, 0.450, 0.355), (0.240, -0.240, 0.395, 0.515, 0.322), (0.158, -0.125, 0.358, 0.575, 0.270),
          (0.125, 0.045, 0.338, 0.625, 0.207), (0.132, 0.225, 0.330, 0.662, 0.150), (0.165, 0.390, 0.328, 0.690, 0.106), (0.206, 0.510, 0.332, 0.690, 0.076), (0.232, 0.600, 0.336, 0.700, 0.058), (0.244, 0.655, 0.334, 0.700, 0.050))
RIDGES = 5


def ridge(a):
    """0 at the edges of a banana, 0.5 in the middle of its flat sides."""
    return np.abs((a / TAU * RIDGES + 0.5) % 1.0 - 0.5)


def spots(q, c, places, color):
    for x, y, z, r in places:
        d = np.sqrt((q[..., 0] - x) ** 2 + (q[..., 1] - y) ** 2 + ((q[..., 2] - z) * 0.75) ** 2)
        c = lay(c, color, smooth(r - d, 0.006) * 0.85)
    return c


def banana_body(q, a, v):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    edge = ridge(a + TAU / 10)
    c = lay(plain(q, YELLOW), "#ffe277", np.exp(-((edge - 0.24) / 0.10) ** 2) * 0.55)
    c = lay(c, "#f0b52f", np.clip((-0.15 - z) / 0.35, 0, 1) * 0.55)
    c = lay(c, AMBER, np.exp(-(edge * np.maximum(np.sin(math.pi * np.clip(v, 0, 1)), 0.1) / 0.0085) ** 2) * 0.65)
    c = lay(c, "#fff3b4", ellipse(x, z, -0.10, 0.12, 0.030, 0.13, 0.06) * (y < 0) * 0.7)
    c = lay(c, GREEN, np.clip((y - 0.49) / 0.14, 0, 1) * 0.85)
    c = lay(c, BROWN, smooth(y - 0.655, 0.02) * (z < -0.1))
    rng = np.random.default_rng(12)
    places = [(-0.175, -0.29, -0.080, 0.026), (-0.13, -0.32, -0.150, 0.010), (0.155, -0.30, -0.085, 0.011), (0.235, -0.22, -0.170, 0.013), (0.20, 0.28, 0.06, 0.017), (0.17, 0.33, -0.02, 0.011), (-0.24, 0.30, -0.10, 0.018)]
    places += [(sx * rng.uniform(0.28, 0.36), rng.uniform(-0.1, 0.35), rng.uniform(-0.32, 0.12), rng.uniform(0.006, 0.013)) for sx in (-1, 1) * 5]
    c = spots(q, c, places, "#96652b")
    return lay(c, CREAM, smooth(z - 0.462, 0.01))


def banana_head(q, a, v):
    x, z, front = np.abs(q[..., 0]), q[..., 2], q[..., 1] < 0.02
    c = lay(plain(q, CREAM), "#fff3cc", np.exp(-((ridge(a) - 0.25) / 0.16) ** 2) * 0.35)
    line = np.exp(-(ridge(a) * np.sin(math.pi * v) / 0.006) ** 2)
    c = lay(c, "#d8b46c", line * np.clip(0.75 + 0.25 * np.sin(z * 40), 0, 1) * 0.65 * (1 - smooth(0.16 - np.abs(a), 0.02)))
    ticks = np.clip(np.sin(a * 34 + 3 * np.sin(z * 11)) * np.sin(z * 47 + a * 5) - 0.72, 0, 1) * 3
    c = lay(c, "#e2c17c", np.clip(ticks, 0, 1) * 0.45 * (np.abs(a) > 1.15))
    c = spots(q, c, ((0.27, 0.12, 0.17, 0.012), (0.31, 0.05, 0.09, 0.008), (-0.15, 0.26, 0.06, 0.010), (-0.29, 0.10, 0.12, 0.009)), "#b98a4a")
    c = lay(c, "#c3d463", np.clip((z - 0.330) / 0.09, 0, 1) * 0.8)

    def face(grow):  # a heart upside up: a bow over each eye, straight down to the collar
        return np.maximum(ellipse(x, z, 0.118, 0.035, 0.128 + grow, 0.150 + grow, 0.006), smooth(0.246 + grow - x, 0.006) * smooth(0.035 - z, 0.006)) * front
    c = lay(c, "#cda259", face(0.0075))
    c = lay(c, lay(plain(q, "#fdf0c6"), "#f6d99a", np.clip((-0.16 - z) / 0.15, 0, 1) * 0.6), face(0.0))
    return lay(c, "#fbc0a0", ellipse(x, z, 0.200, -0.095, 0.045, 0.026, 0.050) * front * 0.75)


def flap(p, name, point, a, long, wide, rise, reach, tip):
    """One strip of peel: up, over and down; its inner side (cream) is outside now."""
    pivot = point(np.array(a), np.array(level(point, 0.440, a)), -0.012)
    out, across = np.array((math.sin(a), -math.cos(a), 0)), np.array((math.cos(a), math.sin(a), 0))
    line = np.array(((0.0, -0.05), (0.004, 0.0), (0.030, rise), (0.085, rise + 0.018), (reach * 0.72, rise - 0.035), (reach * 0.95, -long * 0.42), (reach, -long * 0.78), (reach + tip, -long)))
    size = np.array((0.90, 0.95, 1.0, 0.98, 0.88, 0.74, 0.54, 0.08)) * wide
    t = np.linspace(0, len(line) - 1, 22)
    k = np.minimum(t.astype(int), len(line) - 2)
    f = (t - k)[:, None]
    q = [line[np.clip(k + i, 0, len(line) - 1)] for i in (-1, 0, 1, 2)]
    way = 0.5 * (2 * q[1] + (q[2] - q[0]) * f + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * f * f + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * f ** 3)
    w = np.interp(t, range(len(line)), size)
    d = np.gradient(way, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]

    def strip(u, v):
        i = round(v * 21)
        c, s = math.cos(TAU * u), math.sin(TAU * u)
        side = math.copysign(abs(c) ** 0.75, c)
        normal = np.array((-d[i, 1], d[i, 0]))  # towards the outside of the bow
        thick = 0.017 * min(1.0, w[i] / 0.05) * math.copysign(abs(s) ** 0.6, s)
        r, z = way[i] + normal * (thick + 0.006 * math.cos(3 * math.pi * side))
        # bent round the body; the edges fold lower than the middle, so that two strips meet in a V
        r -= (0.32 if i < 14 else 0.32 - 0.012 * (i - 14)) * w[i] * side * side
        z -= 0.42 * w[i] * abs(side) ** 2.4 * min(1.0, i / 4)
        return out * r + across * side * w[i] + np.array((0, 0, z))

    def lines(ang, v):
        u = ang / TAU + 0.5
        c = lay(np.ones(v.shape + (3,)) * 1.0, "#f9e3a6", np.ones(v.shape))
        c = lay(c, "#fff4cf", np.exp(-((u - 0.5) / 0.22) ** 2) * 0.6)
        for at in (0.22, 0.42, 0.60, 0.80):
            c = lay(c, "#d9b566", smooth(0.010 - np.abs(u - at), 0.012) * np.clip(np.sin(v * 9 + at * 20) + 0.7, 0, 1) * 0.55)
        return lay(c, "#e5b63c", smooth(np.abs(u - 0.5) - 0.468, 0.02))
    inner = bpy.data.materials.get("peel_in") or painted("peel_in", lines, 128)
    peel = sheet("flap", strip, 24, 21, inner, closed=True, caps=True)
    set_uv(peel, [((0.5 + math.cos(TAU * (i % 24) / 24) / 2), 0.01 + 0.98 * (i // 24) / 21) for i in range(len(peel.data.vertices))])
    peel.data.materials.append(material("peel", "#f3c23a", 0.55))
    for face in peel.data.polygons:
        if len(face.vertices) == 4 and 12 <= face.index % 24:
            face.material_index = 1
    p.sway("Peel" + name, "Body", pivot, [peel])


def dropped_peel(size, flat=0.0):
    """An empty peel on the ground round (0, 0, flat): five strips, the yellow side up, a stem in the middle."""
    skin, pulp, brown = material("peel", "#f3c23a", 0.55), material("peel_pulp", "#fbe7ae", 0.75), material("cut", "#4c301b", 0.9)
    made = []
    for i in range(5):
        a = TAU * i / 5 + 0.3
        way, across = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))

        def strip(u, v, way=way, across=across, i=i):
            c, s = math.cos(TAU * u), math.sin(TAU * u)
            wide = 0.115 * math.sin(math.pi * (0.13 + 0.85 * v)) ** 0.8
            high = 0.090 * (1 - v) ** 2 + 0.030 * math.sin(math.pi * v) + 0.030 * max(0.0, v - 0.75) * (i % 2) * 4
            return (way * (0.02 + 0.40 * v) + across * (c * wide + 0.05 * math.sin(i * 2.1) * v * v) + np.array((0, 0, high + 0.006 - 0.10 * wide * c * c + s * 0.008))) * size + np.array((0, 0, flat))
        made.append(sheet("strip", strip, 8, 7, skin, closed=True, caps=True))
        made[-1].data.materials.append(pulp)
        for f in made[-1].data.polygons:
            f.material_index = int(f.normal.z < -0.2)
    made.append(tube("nub", [(0, 0, flat + 0.06 * size), (0, 0, flat + 0.12 * size), (0.012 * size, 0, flat + 0.175 * size)], [0.060 * size, 0.034 * size, 0.026 * size], skin, 8, 2, up=(0, 1, 0)))
    made.append(blob("nub", (0.028 * size, 0.028 * size, 0.012 * size), (0.013 * size, 0, flat + 0.178 * size), brown, around=8, rings=5))
    return made


def banana(p):
    point = swept(p, BANANA)
    loft(p, "Body", lambda a, v: point(a, v, 0.004 * np.cos(a * RIDGES + math.pi)), banana_body, 40, 30, 0.5, 0.5)
    shape = p.head_shape

    def tall(q):
        z = q[..., 2]
        slim = 0.905 - 0.20 * np.clip(z / 0.34, 0, 1) ** 1.6
        return np.stack((q[..., 0] * slim, q[..., 1] * (slim + 0.02), np.where(z > 0, z * 1.24, z * 1.10)), -1)
    follow(p, tall)
    loft(p, "Head", lambda a, v: tall(egg_point(a, v, *shape)), banana_head, 40, 26, 0.55, 0.6)
    lively_eyes(p, "#b98a55")
    for name, a, long, wide, rise, reach, tip in (("FrontL", -0.60, 0.420, 0.215, 0.050, 0.125, 0.000), ("FrontR", 0.60, 0.420, 0.215, 0.050, 0.125, 0.000), ("BackL", -2.54, 0.400, 0.215, 0.050, 0.125, 0.010),
                                                  ("BackR", 2.54, 0.400, 0.215, 0.050, 0.125, 0.010), ("SideL", -1.57, 0.150, 0.140, 0.065, 0.235, 0.090), ("SideR", 1.57, 0.150, 0.140, 0.065, 0.235, 0.090)):
        flap(p, name, point, a, long, wide, rise, reach, tip)

    end = np.array((0, 0.668, 0.288 - p.body_z))
    p.add("Body", turned("end", end, (0, 1, 0.04), ((0, 0), (0.004, 0.010), (0.002, 0.036), (-0.010, 0.042), (-0.050, 0.038)), material("cut", "#5a3920", 0.9), (0.052, 0.046), around=12))

    def stalk(a, v):
        c = np.ones(v.shape + (3,)) * (0.985, 0.945, 0.77)
        c = lay(c, "#bcd052", smooth(v - 0.20, 0.30))
        c = lay(c, "#93b23c", smooth(v - 0.55, 0.30) * 0.7)
        c = lay(c, "#8d6a34", smooth(v + 0.05 * np.sin(a * 5) - 0.76, 0.12))
        return lay(c, BROWN, smooth(v - 0.90, 0.06))
    line = [(0, 0, -0.030), (0, 0, 0.018), (0, -0.004, 0.060), (0, -0.014, 0.110), (0, -0.030, 0.165), (0, -0.036, 0.185)]
    stem = tube("stem", line, [0.135, 0.083, 0.055, 0.045, 0.050, 0.047], painted("stem", stalk, 64), 10, 3, up=(1, 0, 0))
    set_uv(stem, [((i % 10) / 10, 0.01 + (i // 10) / 15.4) for i in range(len(stem.data.vertices))])
    p.sway("Stem", "Head", (0, 0, 0.388), [stem, blob("cut", (0.040, 0.040, 0.008), (0, -0.0365, 0.187), material("cut", "#4c301b", 0.9), rot=(0.2, 0, 0), around=10, rings=5)])
    props(p, "1", "Slip", "FootR", (0, 0, 0), dropped_peel(0.85, -p.parts["FootR"].location.z))
    for side, tag in ((-1, "L"), (1, "R")):
        p.parts["Wing" + tag].location = (side * 0.330, 0.02, 0.905)
        join(p.parts["Foot" + tag], [tube("thigh", [(0, 0.005, 0.010), (0, 0.010, 0.060), (0, 0.022, 0.130), (0, 0.030, 0.200), (0, 0.030, 0.245)], [0.082, 0.097, 0.114, 0.104, 0.05],
                                          material("thigh", "#f3c23a", 0.5), 14, 3, up=(0, 1, 0))])


# --- catfish ---

GINGER, TABBY, MILK, ROSE = "#f59a3d", "#c9661f", "#fce3b4", "#f0808f"
CATFISH = ((0.990, -0.10, 0.990, 0.10, 0.10), (0.982, -0.23, 0.982, 0.23, 0.25), (0.955, -0.290, 0.955, 0.290, 0.320), (0.890, -0.332, 0.890, 0.328, 0.368), (0.790, -0.378, 0.790, 0.355, 0.415),
           (0.660, -0.412, 0.675, 0.388, 0.450), (0.520, -0.426, 0.570, 0.428, 0.465), (0.380, -0.415, 0.490, 0.470, 0.455), (0.250, -0.360, 0.435, 0.512, 0.420), (0.150, -0.255, 0.402, 0.552, 0.352),
           (0.102, -0.080, 0.385, 0.590, 0.268), (0.105, 0.130, 0.375, 0.620, 0.188), (0.148, 0.320, 0.368, 0.645, 0.127), (0.200, 0.465, 0.362, 0.664, 0.086), (0.240, 0.560, 0.358, 0.676, 0.060), (0.262, 0.610, 0.346, 0.680, 0.040))


def fur(c, u, w, power=0.035):
    """Fine hairs along w."""
    return c * (1 + 0.6 * power * np.sin(u * 71 + 2 * np.sin(w * 9)) * np.sin(u * 43 + 1.3 + 1.7 * np.sin(w * 7 + 1)))[..., None]


def tabby(c, across, along, places):
    """Stripes with pointed, ragged ends: (across, along, half length, half width, bow)."""
    for x, y, long, wide, bow in places:
        t = (across - x) / long
        w = wide * np.clip(1 - np.abs(t) ** 2.4, 0, 1) ** 0.7
        d = np.abs(along - y - bow * t * t + 0.0035 * np.sin(across * 55 + y * 40))
        c = lay(c, TABBY, smooth(w - d, 0.012) * (np.abs(t) < 1) * 0.88)
    return c


def catfish_body(q, a, v):
    x, y, z = q[..., 0], q[..., 1], q[..., 2]
    c = lay(plain(q, GINGER), "#ffb35c", ellipse(np.abs(x), z, 0.20, 0.20, 0.16, 0.16, 0.3) * (y > 0) * 0.5)
    c = lay(c, "#dd7d2a", np.clip((-0.15 - z) / 0.35, 0, 1) * 0.5)
    aa = np.abs(a)
    rows = []
    for k, (high, low, wide) in enumerate(((0.235, 1.35, 0.024), (0.135, 1.05, 0.026), (0.030, 1.05, 0.024))):
        # round the back, open at the spine, ending behind the wings
        rows += [(math.pi - low / 2 - 0.10, high, low / 2, wide, 0.03)]
    c = tabby(c, aa, z + 0.10 * np.cos(aa), rows)
    for high, wide in ((0.19, 0.020), (0.07, 0.022), (-0.05, 0.022), (-0.17, 0.018)):  # short ones at the edge of the belly
        c = tabby(c, aa, z, [(1.42, high, 0.26, wide, 0.0)])
    for at, wide in ((0.345, 0.0125), (0.285, 0.0115), (0.228, 0.0105), (0.175, 0.0095)):  # rings round the tail, pointed at the sides
        k = np.clip((aa - 1.55) / 1.1, 0, 1) ** 0.6
        c = lay(c, TABBY, smooth(wide * k - np.abs(v - at - 0.0025 * np.sin(aa * 40)), 0.005) * (aa > 1.55) * 0.88)
    edge = 0.90 + 0.12 * np.clip((0.1 - z) / 0.4, 0, 1) - 0.50 * np.clip((z - 0.10) / 0.33, 0, 1) ** 1.6 + 0.020 * np.sin(z * 95) * np.sin(z * 37)
    mask = smooth(edge - aa, 0.045) * smooth(0.12 - y, 0.05)
    milk = lay(plain(q, MILK), "#fff7e2", ellipse(x, z, -0.05, 0.03, 0.16, 0.20, 0.25) * 0.8)
    c = lay(c, lay(milk, "#ecc794", np.clip((-0.22 - z) / 0.25, 0, 1) * 0.6), mask)
    return lay(fur(c, a * 1.5, z), c, mask * 0.7)


def catfish_head(q, a, v):
    s, x, z = q[..., 0], np.abs(q[..., 0]), q[..., 2]
    front, aa = q[..., 1] < 0.10, np.abs(a)
    c = lay(plain(q, GINGER), "#ffb35c", ellipse(x, z, 0.0, 0.20, 0.30, 0.10, 0.2) * front * 0.5)
    c = lay(c, "#dd7d2a", np.clip((-0.10 - z) / 0.3, 0, 1) * 0.45)
    # the light muzzle: wide at the chin, a small tip between the eyes
    ragged = 0.010 * np.sin(z * 90 + 3 * np.sin(x * 30))
    milk = np.maximum(ellipse(x, z, 0.0, -0.290, 0.300, 0.200, 0.022), ellipse(x + ragged, z, 0.085, -0.135, 0.125, 0.100, 0.022))
    milk = np.maximum(milk, smooth(0.062 * np.clip((0.055 - z) / 0.13, 0, 1) + ragged * 0.6 - x, 0.016) * (z > -0.15) * (z < 0.040))
    c = lay(c, lay(plain(q, "#ffedc8"), "#f0cd94", np.clip((-0.22 - z) / 0.16, 0, 1) * 0.7), milk * front)
    # stripes: three on the forehead (and the same behind), three on each cheek
    for x0, low, wide in ((0.0, 0.195, 0.026), (0.088, 0.215, 0.022)):
        w = wide * np.clip((z - low) / 0.08, 0, 1) ** 0.6
        c = lay(c, TABBY, smooth(w - np.abs(x - x0 - 0.10 * (z - low)) + 0.003 * np.sin(z * 120), 0.010) * (z > low) * (np.abs(q[..., 1]) < 0.34) * 0.9)
    c = tabby(c, aa, z, [(1.50, 0.045, 0.42, 0.019, 0.02), (1.58, -0.055, 0.50, 0.021, 0.02), (1.50, -0.155, 0.42, 0.019, 0.02)])
    brow = np.abs(np.hypot((x - 0.185) / 0.052, (z - 0.135) / 0.034) - 1) * 0.034
    c = lay(c, "#a34f1c", smooth(0.0060 - brow, 0.006) * (z > 0.148) * front)
    for x0, z0 in ((0.066, -0.128), (0.092, -0.112), (0.088, -0.142)):  # where the whiskers grow
        c = lay(c, "#c98a55", smooth(0.0045 - np.hypot(x - x0, z - z0), 0.003) * front)
    return fur(c, s * 3 + a, z, 0.03)


def fin(name, root, edge, ribs, thick=0.013, part=8, teeth=0.24, tone=("#ffca5c", "#f2a238", "#d98325")):
    """A fin with ribs from its root to a scalloped edge; both are lists of places."""
    root, edge = np.array(root, float), np.array(edge, float)
    middle = edge.mean(0) - root.mean(0)
    normal = unit(np.cross(root[-1] - root[0], middle))

    def picture(a, v):
        u = (a / TAU + 0.5) * ribs % 1.0
        c = lay(lay(np.ones(v.shape + (3,)), tone[0], np.ones(v.shape)), tone[1], np.clip(1 - v * 1.6, 0, 1) * 0.8)
        return lay(c, tone[2], smooth(0.10 - np.abs(u - 0.5) * (1 + v), 0.08) * np.clip(1.15 - v, 0, 1) * 0.85)
    title = "%s%d" % (name, ribs)
    mat = bpy.data.materials.get(title) or painted(title, picture, 128)
    across, along = ribs * part, 7
    uvs = []

    def at(t, line):
        k = np.linspace(0, 1, len(line))
        return np.array([np.interp(t, k, line[:, i]) for i in range(3)])

    def point(u, v):
        t, side = (u * 2, 1) if u <= 0.5 else (2 - u * 2, -1)
        uvs.append((0.01 + 0.98 * t, 0.01 + 0.98 * v))
        scallop = 1 + teeth * (abs(math.sin(math.pi * (t * ribs))) - 0.8) * v ** 2
        q = at(t, root) + (at(t, edge) - at(t, root)) * v * scallop
        flat = min(1.0, 14 * t, 14 * (1 - t))
        return q + normal * (side * (thick * (1 - v) * flat) + 0.006 * math.cos(TAU * t * ribs) * v * flat)
    made = sheet("fin", point, across * 2 // 2 * 2, along, mat, closed=True)
    set_uv(made, uvs[:len(made.data.vertices)])
    return made


def cat_face(p):
    drop_beak(p)
    milk, ink = material("muzzle", "#ffedc8", 0.75), material("ink", "#7a3f28", 0.6)
    y = -0.402
    for side in (-1, 1):
        p.add("Head", blob("muzzle", (0.078, 0.062, 0.054), (0.056 * side, y + 0.018, -0.128), milk, rot=(0, 0.10 * side, 0.22 * side), around=16, rings=10))
        line = [(0.0, y - 0.046, -0.112), (0.008 * side, y - 0.047, -0.137), (0.032 * side, y - 0.047, -0.154), (0.066 * side, y - 0.040, -0.156), (0.098 * side, y - 0.020, -0.140), (0.112 * side, y - 0.004, -0.122)]
        p.add("Head", tube("smile", line, [0.0050, 0.0060, 0.0068, 0.0066, 0.0058, 0.0035], ink, 6, 3, up=(0, 1, 0)))
        for k, (z, up) in enumerate(((-0.096, 0.030), (-0.122, -0.006), (-0.146, -0.046))):
            hair = [(0.110 * side, y + 0.012, z), (0.220 * side, y - 0.010, z + up * 0.5 + 0.012), (0.335 * side, y + 0.030, z + up * 1.1 + 0.004), (0.415 * side, y + 0.085, z + up * 1.6 - 0.012)]
            p.add("Head", tube("whisker", hair, [0.0062, 0.0056, 0.0044, 0.0018], material("whisker", "#fffaf0", 0.5), 5, 3, up=(0, 1, 0)))
    # (called beak: noses and moustaches from eggs look for it)
    p.add("Head", blob("nose", (0.037, 0.028, 0.026), (0, y - 0.048, -0.086), colored("beak", ROSE, 0.3), taper=0.0, around=16, rings=10),
          blob("glint", (0.012, 0.005, 0.006), (-0.010, y - 0.072, -0.072), material("shine", "#ffffff", 0.2), around=8, rings=5),
          blob("mouth", (0.074, 0.060, 0.032), (0, y + 0.024, -0.172), material("mouth", "#7d2430"), around=16, rings=8))
    root = np.array((0, y + 0.075, -0.168))
    chin = np.array((0, y + 0.018, -0.186)) - root
    new_shape(p, "Jaw", [blob("jaw", (0.080, 0.066, 0.038), chin, milk, around=18, rings=10), blob("gum", (0.066, 0.055, 0.014), chin + (0, -0.002, 0.029), material("mouth", "#7d2430"), around=14, rings=6),
                         blob("tongue", (0.042, 0.046, 0.013), chin + (0, -0.010, 0.036), material("tongue", "#f0707a"), around=12, rings=6)])
    p.parts["Jaw"].location = root


def cat_tail(p, point):
    """The striped tail of a cat with a light tip."""
    size = np.array((0.060, 0.062, 0.064, 0.066, 0.069, 0.074, 0.070, 0.030))
    line = [(0, -0.05, -0.01), (0, 0.050, 0.015), (-0.012, 0.115, 0.085), (-0.030, 0.140, 0.180), (-0.055, 0.145, 0.280), (-0.080, 0.180, 0.370), (-0.105, 0.255, 0.410), (-0.120, 0.330, 0.400)]

    def paint(a, v):
        c = lay(np.ones(v.shape + (3,)) * 1.0, GINGER, np.ones(v.shape))
        ragged = 0.012 * np.sin(a * 9) + 0.008 * np.sin(a * 17 + 1)
        for at in (0.22, 0.35, 0.48, 0.61):
            c = lay(c, TABBY, smooth(0.032 - np.abs(v + ragged * 0.6 - at), 0.012) * 0.9)
        return lay(c, "#fff0d2", smooth(v + ragged * 1.8 - 0.74, 0.015))
    tail = tube("tail", line, size, painted("tail", paint, 256), 14, 5, up=(1, 0, 0))
    rings = len(tail.data.vertices) // 14
    set_uv(tail, [((i % 14) / 14, 0.01 + 0.98 * (i // 14) / (rings - 1)) for i in range(len(tail.data.vertices))])
    p.sway("Tail", "Body", point(np.array(math.pi), np.array(level(point, -0.020, math.pi)), -0.03), [tail])


def catfish(p):
    point = swept(p, CATFISH)
    loft(p, "Body", point, catfish_body, 40, 30, 0.5, 0.75)
    shape = p.head_shape

    def wide(q):
        z = q[..., 2]
        k = 1.045 + 0.055 * np.clip(-z / 0.2, -1, 1)
        return np.stack((q[..., 0] * k, q[..., 1], z * 0.95), -1)
    follow(p, wide)
    loft(p, "Head", lambda a, v: wide(egg_point(a, v, *shape)), catfish_head, 44, 26, 0.55, 0.75)
    lively_eyes(p, "#a86a3c")
    cat_face(p)
    outer, inner, hair = material("ear", GINGER, 0.75), material("ear_in", "#f5a3a5", 0.8), material("ear_hair", "#fff0d2", 0.8)
    for side in (-1, 1):
        base = np.array((side * 0.262, 0.000, 0.215))
        ear(p, base, (side * 0.30, 0.02, 1.0), (side * 0.25, -1, 0.0), 0.300, 0.150, outer, inner, fat=1.35, deep=0.62, hollow=0.68)
        for k in (-1, 0, 1):
            p.add("Head", blob("hair", (0.024, 0.014, 0.060 - 0.010 * abs(k)), base + (side * 0.030 + 0.034 * k, -0.026, 0.080 - 0.006 * k * side), hair, rot=(0.15, 0.5 * k + 0.2 * side, 0), taper=0.92, axis=2, around=8, rings=6))
    # fins: a comb from the back of the head to the shoulders, and the tail of a fish
    root = [wide(egg_point(math.pi, v, *shape)) * (1, 0.94, 1) for v in np.linspace(0.77, 0.16, 7)]
    out = np.array(((0, 0.075, 0.055), (0, 0.125, 0.035), (0, 0.150, 0.010), (0, 0.158, -0.005), (0, 0.150, -0.015), (0, 0.140, -0.020), (0, 0.130, -0.020)))
    p.add("Head", fin("fin", root, np.array(root) + out, 6))
    low = [point(np.array(math.pi), np.array(level(point, z, math.pi)), -0.02) for z in (0.325, 0.270, 0.215, 0.160)]
    p.add("Body", fin("fin", low, np.array(low) + ((0, 0.110, 0.0), (0, 0.095, -0.020), (0, 0.070, -0.035), (0, 0.030, -0.045)), 3))
    tip = np.array((0, 0.665, 0.300 - p.body_z))
    turn = np.array((math.sin(0.70), 0, math.cos(0.70)))  # half on its side and flicked to one side: seen from behind and from the side

    def lobe(k, y):
        return turn * k + np.array((-0.55, 0.84, 0)) * y
    edge = [lobe(k, y) for k, y in ((0.185, 0.120), (0.215, 0.230), (0.115, 0.235), (0.0, 0.180), (-0.115, 0.235), (-0.215, 0.230), (-0.185, 0.120))]
    p.sway("Fin", "Body", tip, [fin("tail", [lobe(k, -0.045) for k in (0.036, 0.024, 0.012, 0.0, -0.012, -0.024, -0.036)], edge, 6, 0.024, 8, 0.12, ("#f9ab4e", "#ee8f35", "#c9661f"))])
    cat_tail(p, point)

    # a red collar with a golden bell
    def ring(a, out):
        z = 0.345 - 0.022 * math.cos(a)
        return point(np.array(a), np.array(level(point, z, a)), out)
    turns = np.linspace(-math.pi, math.pi, 30, endpoint=False)
    p.add("Body", tube("collar", [ring(a, 0.012) for a in turns], 0.030, material("collar", "#d8343f", 0.45), 9, 2, closed=True, wide=0.62))
    gold, dark = material("bell", "#f0b52e", 0.25), material("bell_dark", "#5a3a14", 0.6)
    bell = [tube("eye", [(0.020 * math.cos(t), -0.004, 0.020 * math.sin(t) - 0.010) for t in np.linspace(0, TAU, 8, endpoint=False)], 0.0065, gold, 6, 2, closed=True, up=(0, 1, 0)),
            blob("bell", (0.066, 0.066, 0.066), (0, -0.030, -0.090), gold, around=20, rings=14),
            tube("rim", [(0.067 * math.cos(t), -0.030 + 0.067 * math.sin(t), -0.092) for t in np.linspace(0, TAU, 16, endpoint=False)], 0.0085, gold, 6, 1, closed=True),
            blob("hole", (0.013, 0.010, 0.013), (0, -0.090, -0.114), dark, around=10, rings=6), blob("slit", (0.0055, 0.010, 0.022), (0, -0.082, -0.132), dark, rot=(-0.5, 0, 0), around=8, rings=6),
            blob("glint", (0.014, 0.008, 0.018), (-0.026, -0.081, -0.062), material("shine", "#ffffff", 0.2), rot=(0.5, 0, -0.4), around=8, rings=6)]
    p.sway("Bell", "Body", ring(0.0, 0.040) + (0, 0, -0.012), bell)

    def wing(y, z):
        c = np.ones(y.shape + (3,)) * 1.0
        c = lay(c, GINGER, np.ones(y.shape))
        for k in (-0.10, -0.19, -0.28):
            c = lay(c, TABBY, smooth(0.017 - np.abs(z - k + 0.02 * np.sin(y * 40)), 0.012) * smooth(0.015 - y, 0.02) * 0.85)
        return lay(c, "#c9661f", smooth(0.0035 - np.abs(np.abs(y - 0.035) - 0.030) * 1.0, 0.004) * smooth(-0.36 - z, 0.05) * 0.8)
    wing_skin(p, wing, 0.75)
    for side, tag in ((-1, "L"), (1, "R")):
        p.parts["Wing" + tag].location = (side * 0.400, 0.02, 0.790)


SPECIES = {
    "fijap": dict(tail_long=0, body=(0.500, 0.520, 0.03), full=0.30, head=0.390, head_full=0.62, head_z=1.270, top=1.84, back=BLUE, belly=WHITE, under="#e3ecf3", leg="#f59a2c", iris="#2f5f92",
                  eye=0.066, eye_at=(0.47, 0.600), beak=(0.118, 0.150, 0.074), beak_at=0.475, wing=0.60, wing_wide=0.130, wing_out=0.62, foot=1.02, dress=fijap),
    "banana": dict(tail_long=0, body=(0.365, 0.475, 0.10), full=0.55, head=0.355, head_full=0.62, head_z=1.365, top=1.96, back=YELLOW, belly=CREAM, under="#fbeab8", leg="#f3c23a", iris="#6b4a2e",
                   eye=0.055, eye_at=(0.46, 0.475), beak=(0.098, 0.140, 0.062), beak_at=0.385, foot_color="#f5a934", foot=0.96, wing=0.56, wing_wide=0.115, wing_out=0.62, dress=banana),
    "catfish": dict(tail_long=0, body=(0.455, 0.450, 0.10), full=0.66, head=0.420, head_full=0.70, head_z=1.215, top=1.72, back=GINGER, belly=MILK, under="#fbc98a", leg=GINGER, iris="#5a3520",
                    eye=0.070, eye_at=(0.47, 0.530), foot_color="#f5a045", foot=1.02, wing=0.52, wing_wide=0.135, wing_out=0.74, dress=catfish),
}
