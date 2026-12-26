"""The launch pad (docs/references/island_3.jpg): a chubby rocket with a round window, a grey pad with lamps, a red tower with an arm.
The window is a real hole: the passenger stands in the cabin behind it."""
import math

import bmesh
import bpy
import numpy as np

from place_base import Land, beam, blob, box, glow, material, tube, turned
from shapes import sheet

X, Z = 0.75, -1.2  # the middle of the pad
PAD = 0.52  # its height
BODY = [(0.52, 0.42), (0.74, 0.62), (0.90, 0.98), (0.985, 1.45), (1.0, 1.95), (0.955, 2.45), (0.85, 2.95), (0.70, 3.40)]
NOSE = [(0.70, 3.40), (0.58, 3.70), (0.42, 4.00), (0.23, 4.24), (0.09, 4.36), (0.01, 4.40)]
WINDOW = 2.28  # height of its middle over the pad


def radius(h):
    r, z = zip(*(BODY + NOSE[1:]))
    return float(np.interp(h, z, r))


def smooth(profile, steps):
    """More rings on the lathe, so that the outline is round."""
    p = np.array(profile, float)
    out = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(p[-1])]


def on_body(foot, angle, h, out=0.0):
    r = radius(h) + out
    return (foot[0] + r * math.cos(angle), foot[1] + r * math.sin(angle), foot[2] + h)


def hoop(foot, r, h, thick, mat, around=24):
    return tube("hoop", [(foot[0] + r * math.cos(a), foot[1] + r * math.sin(a), foot[2] + h) for a in np.linspace(0, 2 * math.pi, around, endpoint=False)],
                thick, mat, around=5, steps=1, closed=True)


def fin(foot, a, mat):
    """A thick curved fin that stands on the pad."""
    out, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
    # inner and outer edge, from the top to the toe
    rows = [(0.90, 1.92, 0.98, 1.86, 0.03), (0.88, 1.62, 1.22, 1.62, 0.07), (0.82, 1.25, 1.44, 1.24, 0.095), (0.74, 0.92, 1.58, 0.80, 0.10),
            (0.98, 0.62, 1.63, 0.38, 0.095), (1.24, 0.32, 1.60, 0.10, 0.085), (1.38, 0.02, 1.56, 0.0, 0.07)]

    def point(u, v):
        k = min(int(v * 6), 5)
        t = v * 6 - k
        r0, z0, r1, z1, w = (np.array(rows[k]) * (1 - t) + np.array(rows[k + 1]) * t)
        b = 2 * math.pi * u
        m = (1 - math.copysign(abs(math.cos(b)) ** 0.75, math.cos(b))) / 2
        return tuple(np.array(foot) + out * (r0 + (r1 - r0) * m) + side * w * math.sin(b) + np.array((0, 0, z0 + (z1 - z0) * m)))
    return sheet("fin", point, 10, 12, mat, closed=True, caps=True)


def build():
    land = Land("rocket")
    white, orange = material("shell", "#fbf5ea", 0.5), material("orange", "#f06a2a", 0.5)
    grey, dark, light = material("grey", "#878d97", 0.7), material("dark", "#5d636d", 0.7), material("light", "#a7adb6", 0.7)
    red, brass = material("tower", "#d8432f", 0.6), material("brass", "#e8a23c", 0.45)
    ground = land.at(X, Z)
    # --- the pad ---
    turned("pad", [(2.02, -0.2), (2.02, 0.16), (1.94, 0.24), (1.94, 0.36), (2.0, 0.42), (1.92, PAD), (1.30, PAD)], ground, grey, 32)
    turned("plate", [(1.62, PAD - 0.05), (1.62, PAD + 0.025), (1.52, PAD + 0.03)], ground, light, 28)
    turned("burn", [(0.95, PAD), (0.95, PAD + 0.045), (0.6, PAD + 0.045)], ground, dark, 20)
    foot = np.array((ground[0], ground[1], ground[2] + PAD))
    for k in range(16):  # rivets
        a = 2 * math.pi * (k + 0.5) / 16
        blob("rivet", (0.05, 0.05, 0.03), (foot[0] + 1.77 * math.cos(a), foot[1] + 1.77 * math.sin(a), foot[2]), brass, around=6, rings=4)
    ways = (-math.pi / 2 - 0.62, -math.pi / 2 + 0.62)
    for a in ways:  # two flights of steps
        out, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        for i in range(3):
            c = foot + out * (1.98 + i * 0.22)
            box((c[0], c[1], foot[2] - 0.13 - i * 0.145), (0.24, 0.86, 0.11), light, a, bevel=0.02)
        for s in (-1, 1):
            p, q = foot + out * 1.86 + side * s * 0.48, foot + out * 2.56 + side * s * 0.48
            beam((p[0], p[1], foot[2] - 0.02), (q[0], q[1], foot[2] - 0.50), 0.075, dark, 6)
        c = foot + out * 2.0
        land.block(c[0], -c[1], 0.4)
    # five lamps for the countdown between and beside the steps; the shining ones are parts, switched on by the game
    on = glow("on", "#ffd23c", 1.6)
    for i, a in enumerate((-1.42, -1.02, 0.0, 1.02, 1.42)):
        a -= math.pi / 2
        p = (foot[0] + 1.99 * math.cos(a), foot[1] + 1.99 * math.sin(a), foot[2] - 0.22)
        blob("socket", (0.17, 0.17, 0.17), p, dark, around=10, rings=6)
        q = (foot[0] + 2.07 * math.cos(a), foot[1] + 2.07 * math.sin(a), foot[2] - 0.20)
        blob("off", (0.125, 0.125, 0.125), q, brass, around=10, rings=6)
        land.part("Light%d" % i, [blob("on", (0.155, 0.155, 0.155), q, on, around=10, rings=6)], q)

    # --- the rocket, modelled where it stands ---
    f = tuple(foot)
    body = turned("body", smooth(BODY, 2), f, white, 32)
    # the round hole of the window
    front = -math.pi / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=0.40, depth=1.0, vertices=24, location=(f[0], f[1] - 0.95, f[2] + WINDOW), rotation=(math.pi / 2, 0, 0))
    knife = bpy.context.object
    knife.data.materials.append(white)
    cut = body.modifiers.new("cut", "BOOLEAN")
    cut.object, cut.operation, cut.solver = knife, "DIFFERENCE", "EXACT"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(knife)
    shell_ = bmesh.new()  # only the hole stays, not the inside of the knife
    shell_.from_mesh(body.data)
    bmesh.ops.delete(shell_, geom=[p for p in shell_.faces if p.calc_center_median().y < f[1] - 0.2 and math.hypot(
        p.calc_center_median().x - f[0], p.calc_center_median().z - f[2] - WINDOW) < 0.402], context="FACES")
    shell_.to_mesh(body.data)
    shell_.free()
    # the cabin: a ball seen from inside; only the wall behind the passenger shows
    room = glow("cabin", "#4d86bf", 0.25)
    room.use_backface_culling = True
    cabin = blob("cabin", (0.62, 0.44, 0.72), (f[0], f[1] - 0.40, f[2] + WINDOW - 0.12), room, around=16, rings=10)
    cabin.data.flip_normals()
    y = f[1] - radius(WINDOW) - 0.01
    ring = [(f[0] + 0.45 * math.cos(a), y + 0.03 + 0.10 * abs(math.cos(a)) ** 2 - 0.055 * math.sin(a), f[2] + WINDOW + 0.45 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    frame = tube("frame", ring, 0.105, grey, around=8, steps=1, closed=True, up=(0, 1, 0))
    rocket = [body, turned("nose", smooth(NOSE, 2), f, orange, 28), hoop(f, 0.72, 3.40, 0.045, orange), hoop(f, 1.0, 1.66, 0.02, light, 32), cabin, frame]
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        rocket.append(blob("bolt", (0.028, 0.028, 0.028), (f[0] + 0.45 * math.cos(a), y - 0.05 + 0.10 * math.cos(a) ** 2 - 0.055 * math.sin(a), f[2] + WINDOW + 0.45 * math.sin(a)), light, around=6, rings=4))
    glint = glow("glint", "#eaf8ff", 0.6)
    rocket.append(tube("glint", [(f[0] + 0.30 * math.cos(a), y + 0.02 - 0.04 * math.sin(a), f[2] + WINDOW + 0.30 * math.sin(a)) for a in (1.9, 2.25, 2.6)], [0.012, 0.03, 0.012], glint, around=6, steps=3))
    rocket += [fin(f, a, orange) for a in (math.pi / 2, front - 1.02, front + 1.02)]
    rocket.append(turned("nozzle", [(0.42, 0.12), (0.52, 0.16), (0.40, 0.44), (0.40, 0.55)], f, dark, 16))
    # the doorway under the window, dark inside, with a frame; the door is a part
    def on_door(w, h0, h1, out, mat, name):
        """An arched plate bent like the body."""
        def point(u, v):
            z = h0 + (h1 - h0) * v
            wide = w * (1.0 if z < h1 - w else math.sqrt(max(0.0, 1 - ((z - (h1 - w)) / w) ** 2)))
            x = wide * (2 * u - 1)
            r = radius(z) + out
            return (f[0] + x, f[1] - math.sqrt(r * r - x * x), f[2] + z)
        return sheet(name, point, 6, 12, mat, both=True)
    rocket.append(on_door(0.37, 0.52, 1.60, 0.012, dark, "way"))
    rocket.append(on_door(0.31, 0.56, 1.54, 0.022, material("inside", "#2f3b52", 0.9), "way"))
    shell = land.part("Rocket", rocket, f)
    door = [on_door(0.325, 0.55, 1.55, 0.055, orange, "door"),
            blob("knob", (0.045, 0.045, 0.045), (f[0] - 0.20, f[1] - radius(1.05) - 0.08, f[2] + 1.02), brass, around=8, rings=5)]
    land.part("Door", door, (f[0] + 0.325, f[1] - math.sqrt(radius(1.05) ** 2 - 0.325 ** 2) - 0.05, f[2] + 1.0), shell)
    # the flame hangs under the nozzle
    fire = [turned("fire", [(0.03, -1.50), (0.20, -1.05), (0.40, -0.45), (0.43, -0.10), (0.34, 0.20)], f, glow("fire", "#ff7a1e", 1.2), 12),
            turned("heart", [(0.03, -0.95), (0.14, -0.62), (0.26, -0.20), (0.45, 0.02)], f, glow("heart", "#ffe45c", 1.8), 10)]
    land.part("Flame", fire, (f[0], f[1], f[2] + 0.2), shell)
    # the parachute sits on the nose
    top = np.array((f[0], f[1], f[2] + 4.36))
    colours = [material("para%d" % i, c, 0.7) for i, c in enumerate(("#ff5f6d", "#ffd23c", "#4fb8f0", "#6fd06a"))]
    chute = []

    def silk(u, v):
        a = 2 * math.pi * u
        t = v * 1.45
        r = 1.62 * math.sin(t) * (1 + 0.045 * abs(math.sin(4 * a)) * v)
        return tuple(top + np.array((r * math.cos(a), r * math.sin(a), 0.55 + 1.12 * math.cos(t) - 0.10 * abs(math.sin(4 * a)) * v * v)))
    dome = sheet("silk", silk, 32, 6, colours[0], closed=True, both=True)
    for m in colours[1:]:
        dome.data.materials.append(m)
    half = len(dome.data.polygons) // 2
    for k, p in enumerate(dome.data.polygons):
        p.material_index = (k % half) % 32 // 4 % 4
    chute.append(dome)
    for k in range(8):
        a = math.pi * k / 4
        chute.append(beam(tuple(top), tuple(top + np.array((1.60 * math.cos(a), 1.60 * math.sin(a), 0.68))), 0.016, white, 4))
    chute.append(blob("button", (0.12, 0.12, 0.08), tuple(top + np.array((0, 0, 1.69))), colours[1], around=8, rings=5))
    land.part("Chute", chute, tuple(top), shell)

    # --- the tower ---
    tx, tz = -2.3, -1.2
    t = np.array(land.at(tx, tz))
    box((t[0], t[1], t[2] + 0.12), (1.35, 1.35, 0.50), dark, bevel=0.10)
    box((t[0], t[1], t[2] + 0.42), (1.08, 1.08, 0.16), grey, bevel=0.05)
    w, low, high, floors = 0.36, 0.48, 4.35, 6
    corner = [(-w, -w), (w, -w), (w, w), (-w, w)]
    for cx, cy in corner:
        beam((t[0] + cx, t[1] + cy, t[2] + low), (t[0] + cx, t[1] + cy, t[2] + high), 0.065, red, 6)
    for k in range(floors + 1):
        z = t[2] + low + (high - low) * k / floors
        for i in range(4):
            a, b = corner[i], corner[(i + 1) % 4]
            beam((t[0] + a[0], t[1] + a[1], z), (t[0] + b[0], t[1] + b[1], z), 0.038, red, 4)
            if k < floors:
                up = z + (high - low) / floors
                p, q = (a, b) if (i + k) % 2 else (b, a)
                beam((t[0] + p[0], t[1] + p[1], z), (t[0] + q[0], t[1] + q[1], up), 0.03, red, 4)
                if i < 2:  # crosses where the player looks
                    beam((t[0] + q[0], t[1] + q[1], z), (t[0] + p[0], t[1] + p[1], up), 0.03, red, 4)
    box((t[0], t[1], t[2] + high + 0.08), (1.06, 1.06, 0.20), grey, bevel=0.05)
    box((t[0], t[1], t[2] + high + 0.28), (0.44, 0.44, 0.26), light, bevel=0.05)
    beam((t[0], t[1], t[2] + high + 0.36), (t[0], t[1], t[2] + high + 0.98), 0.045, dark, 6)
    bulb = (t[0], t[1], t[2] + high + 1.05)
    blob("bulb", (0.12, 0.12, 0.12), bulb, red, around=10, rings=6)
    land.part("Lamp", [blob("lamp", (0.16, 0.16, 0.16), bulb, glow("lamp", "#ff4a3c", 1.8), around=10, rings=6)], bulb)
    # the arm holds the rocket; it turns round the tower
    root = np.array((t[0] + w, t[1], t[2] + 3.15))
    end = np.array((f[0] - radius(2.75) - 0.06, f[1], 0.0))
    d = end - root
    d[2] = 0
    long = np.linalg.norm(d)
    d /= long
    s = np.array((-d[1], d[0], 0))
    arm = []
    for a in (-1, 1):
        for z in (0, 0.36):
            p = root + s * a * 0.19 + np.array((0, 0, z))
            arm.append(beam(tuple(p - d * 0.1), tuple(p + d * long), 0.036, dark, 5))
        for k in range(5):
            p = root + s * a * 0.19 + d * long * k / 5
            arm.append(beam(tuple(p + np.array((0, 0, 0.36 * (k % 2)))), tuple(p + d * long / 5 + np.array((0, 0, 0.36 * ((k + 1) % 2)))), 0.024, dark, 4))
    for z in (0, 0.36):
        for k in range(1, 6):
            p = root + d * long * k / 5 + np.array((0, 0, z))
            arm.append(beam(tuple(p - s * 0.19), tuple(p + s * 0.19), 0.026, dark, 4))
    p = root + d * long + np.array((0, 0, 0.18))
    arm.append(box(tuple(p), (0.14, 0.62, 0.54), orange, math.atan2(d[1], d[0]), bevel=0.05))
    land.part("Arm", arm, (t[0], t[1], root[2]))
    beam((t[0], t[1], t[2] + 2.95), (t[0], t[1], t[2] + 3.70), 0.17, dark, 8)

    land.block(X, Z, 1.95)
    land.block_box(tx, tz, 1.2, 1.2)
    for i, a in enumerate(ways):
        land.points["steps%d" % i] = [round(foot[0] + 2.75 * math.cos(a), 3), 0.0, round(-(foot[1] + 2.75 * math.sin(a)), 3)]
    for name, h, out in (("pad", 0.0, 0.55), ("door", 0.60, -0.15), ("window", WINDOW, -0.42)):
        land.points[name] = [round(foot[0], 3), round(foot[2] + h, 3), round(-(foot[1] - radius(max(h, 0.6)) - out), 3)]
    land.finish(care=(-1.6, 2.6), tap=(X, Z, 2.4, 2.4))
