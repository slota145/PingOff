"""The ice rink (docs/references/island_1.jpg): shiny ice behind a low wall of snow, and strings of coloured bulbs on poles."""
import math

import bpy
import numpy as np

from place_base import Land, beam, blob, ease, glow, material, tube
from shapes import _object, linear, sheet

X, Z, A, B = 0.0, -0.4, 3.1, 2.25  # the middle of the ice and its half axes
LEVEL = 0.0
GAPS = ((-math.pi / 2 - 0.12, 0.30), (0.62, 0.05))  # ways in through the wall: angle (Blender: -90 degrees = front) and half width
BULBS = ("#ff4b4b", "#3ddc5a", "#ffd23c", "#3fa8ff")


def picture():
    """The ice seen from above: lighter streaks, scratches of skates, and what is mirrored in it."""
    n = 512
    u, v = np.meshgrid((np.arange(n) + 0.5) / n * 2 - 1, (np.arange(n) + 0.5) / n * 2 - 1)  # v grows to the back
    r = np.hypot(u, v)
    c = np.array(linear("#b9ecf6")) * np.ones((n, n, 3))

    def mix(much, color):
        m = np.clip(much, 0, 1)[..., None]
        return c * (1 - m) + np.array(linear(color)) * m
    c = mix(ease((r - 0.45) / 0.55) * 0.75, "#7fd0e8")
    d = u * 0.80 - v * 0.60
    for at, wide, much in ((-0.42, 0.16, 0.55), (-0.18, 0.05, 0.5), (0.35, 0.10, 0.45), (0.55, 0.03, 0.5)):
        c = mix(ease((wide - np.abs(d - at)) / 0.03) * much * ease((1.02 - r) / 0.3), "#e4fafd")
    # the bulbs at the back are mirrored
    for k in range(15):
        x = -0.72 + k * 0.103
        y = 0.62 - 0.40 * x * x - 0.05 * abs(math.sin(k * math.pi / 5))
        c = mix(ease(1 - np.hypot(u - x, (v - y) * 0.6) / 0.04) * 0.5, BULBS[k % 4])
    rng = np.random.default_rng(5)
    for _ in range(16):  # skates
        x, y, q, a = rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), rng.uniform(0.2, 0.6), rng.uniform(-math.pi, math.pi)
        line = np.abs(np.hypot(u - x, v - y) - q)
        part = np.cos(np.arctan2(v - y, u - x) - a) > 0.35
        c = mix((line < 0.0045) * part * (r < 0.93) * 0.6, "#ffffff")
    image = bpy.data.images.new("rink_ice", n, n)
    pixels = np.ones((n, n, 4), dtype=np.float32)
    pixels[..., :3] = np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    mat = material("rink_ice", "#ffffff", 0.12)
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = image
    mat.node_tree.links.new(node.outputs["Color"], mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    return mat


def build():
    def ground(x, z, h):
        q = np.hypot((x - X) / (A + 0.55), (z - Z) / (B + 0.55))
        flat = ease((1.12 - q) / 0.12)
        return h * (1 - flat) + (LEVEL - 0.10) * flat
    land = Land("rink", shape=ground, fence_open=[(0, -4.5, 4.6), (-5.3, -1.0, 2.6), (5.3, -1.0, 2.6)])
    verts, uvs, faces, n = [(X, -Z, LEVEL)], [(0.5, 0.5)], [], 56
    for k in range(n):
        a = 2 * math.pi * k / n
        verts.append((X + (A + 0.12) * math.cos(a), -Z + (B + 0.12) * math.sin(a), LEVEL))
        uvs.append((0.5 + 0.5 * math.cos(a), 0.5 + 0.5 * math.sin(a)))
        faces.append((0, k + 1, (k + 1) % n + 1))
    _object("ice", verts, faces, picture(), uvs)

    # the wall in two pieces between the gaps: ice below, a fat roll of snow on it
    icy, icy2 = material("wall_ice", "#8fd6ec", 0.5), material("wall_ice2", "#a9e2f2", 0.5)
    (g0, w0), (g1, w1) = GAPS
    for a0, a1 in ((g0 + w0, g1 - w1), (g1 + w1, g0 - w0 + 2 * math.pi)):
        def wave(a):
            return 0.05 * math.sin(a * 9.0) + 0.04 * math.sin(a * 5.0 + 1.0)

        def base(u, v):
            a = a0 + (a1 - a0) * u
            x, y = X + A * math.cos(a), -Z + B * math.sin(a)
            out = np.array((B * math.cos(a), A * math.sin(a)))
            out /= np.linalg.norm(out)
            off, h = ((0.02, -0.1), (0.0, 0.30), (0.48, 0.30), (0.55, -0.12))[round(v * 3)]
            return (x + out[0] * off, y + out[1] * off, LEVEL + h)

        def snow(u, v):
            a = a0 + (a1 - a0) * u
            end = min(1.0, 0.18 + min(u, 1 - u) * (a1 - a0) / 0.22) ** 0.5  # round ends
            x, y = X + A * math.cos(a), -Z + B * math.sin(a)
            out = np.array((B * math.cos(a), A * math.sin(a)))
            out /= np.linalg.norm(out)
            t = 2 * math.pi * v
            off = 0.27 + (0.36 + wave(a)) * math.cos(t) * end
            h = 0.30 + (0.17 + 0.6 * wave(a + 1.0)) * math.sin(t) * end * (1.0 if math.sin(t) > 0 else 0.55)
            return (x + out[0] * off, y + out[1] * off, LEVEL + h)
        many = max(4, int(abs(a1 - a0) / (2 * math.pi) * 60))
        o = sheet("wall", base, many, 3, icy)
        o.data.materials.append(icy2)
        for i, p in enumerate(o.data.polygons):
            p.material_index = (i // 2) % 2
            p.use_smooth = False
        sheet("snow", snow, many, 8, land.snow, caps=False)
        for end in (0, 1):  # closed ends
            _object("cut", [base(end, v / 3) for v in range(4)], [(0, 1, 2, 3)], icy2)
            a = a0 + (a1 - a0) * (0.012 if end == 0 else 0.988)
            blob("end", (0.24, 0.24, 0.22), (X + (A + 0.27) * math.cos(a), -Z + (B + 0.27) * math.sin(a), LEVEL + 0.22), land.snow, around=12, rings=8)

    # poles and strings of bulbs from the left round the back to the right
    poles = []
    for x, z, tall in ((-4.75, 1.2, 2.0), (-4.3, -1.85, 2.2), (-1.9, -3.8, 2.35), (1.9, -3.8, 2.35), (4.3, -1.85, 2.2), (4.75, 1.2, 2.0)):
        foot = land.at(x, z)
        beam((foot[0], foot[1], foot[2] - 0.2), (foot[0], foot[1], foot[2] + tall), 0.10, land.wood, 9)
        blob("cap", (0.13, 0.13, 0.07), (foot[0], foot[1], foot[2] + tall), land.snow, around=9, rings=5)
        tube("ring", [(foot[0] + 0.115 * math.cos(a), foot[1] + 0.115 * math.sin(a), foot[2] + tall - 0.16) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)],
             0.035, land.rope, around=4, steps=1, closed=True)
        poles.append(np.array((foot[0], foot[1], foot[2] + tall - 0.16)))
        land.block(x, z, 0.12)
    bulbs, count = [], 0
    cable = material("cable", "#5a4632", 0.8)
    for p, q in zip(poles, poles[1:]):
        def hang(t):
            return p + (q - p) * t - np.array((0, 0, 1.7 * t * (1 - t)))
        tube("cable", [tuple(hang(t)) for t in np.linspace(0, 1, 9)], 0.024, cable, around=4, steps=1)
        for t in np.linspace(0.1, 0.9, 6):
            c = hang(t)
            beam((c[0], c[1], c[2] - 0.10), tuple(c), 0.045, cable, 6)
            color = BULBS[count % 4]
            bulbs.append(blob("bulb", (0.105, 0.105, 0.14), (c[0], c[1], c[2] - 0.21), glow("rink_bulb%d" % (count % 4), color, 1.0), around=9, rings=6))
            count += 1
    land.part("Bulbs", bulbs, land.at(0, 0))
    a, b = A + 0.45, B + 0.45  # the ice belongs to the skaters: circles that fill the ellipse
    for c in np.linspace(-1, 1, 13) * (a * a - b * b) / a:
        land.block(X + c, Z, b * math.sqrt(1 - c * c / (a * a - b * b)))
    land.mark("gap", -0.35, 2.95)
    land.mark("ice", X, Z)
    land.points["ice"][1] = LEVEL
    land.finish(care=(-0.3, 3.0), tap=(X, Z, 0.4, 2.8))
