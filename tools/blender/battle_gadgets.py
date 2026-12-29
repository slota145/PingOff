"""Snowball battle, the gadgets (green button): assets/models/battle/gadget_<name>.glb after docs/references/battle_gadgets_*.jpg. They look to -Y
(= +Z in the game) and stand on the ground at the origin unless said otherwise. What a gadget needs only for a moment is shown as its picture.
tools/blender/build.sh battle_gadgets.py, only some: "battle_gadgets.py sled piggy"."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit  # noqa: E402
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, GOLD_LIGHT, SNOW, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, ball, blob, box, dye, look, made, mix, place, ring, rope, sheet, slab, smooth, stick, stripes, turned  # noqa: E402

RED, DARK, STEEL, STEEL_DARK, INK = "#e8433f", "#3a4152", "#c3ced9", "#7d8b9c", "#2b2c38"


def lit(o, light, dark, much=0.5):
    """Lighter above, darker below."""
    return dye(o, lambda p, n, c: mix(mix(c, light, much * max(0.0, n.z)), dark, much * max(0.0, -n.z)))


def eyes(x, y, z, r, turn=0.35, color=INK):
    out = []
    for s in (-1, 1):
        out += [ball((s * x, y, z), (r, r * 0.55, r * 1.25), color, "shine", 9, 6, (0, 0, s * turn)), ball((s * x + r * 0.3, y - r * 0.45, z + r * 0.5), (r * 0.36, r * 0.25, r * 0.36), "#ffffff", "glow", 6, 4)]
    return out


def sled():
    """1.7 m long, the penguin sits on it at a height of 0.34 m."""
    parts = []
    for s in (-1, 1):
        parts.append(rope([(s * 0.36, 0.80, 0.06), (s * 0.36, 0.0, 0.05), (s * 0.36, -0.62, 0.06), (s * 0.36, -0.88, 0.20), (s * 0.36, -0.86, 0.40), (s * 0.36, -0.74, 0.42)], 0.05, WOOD_LIGHT, "shine", 7, 2))
        parts += [stick((s * 0.36, y, 0.06), (s * 0.34, y, 0.30), 0.045, WOOD_DARK) for y in (-0.42, 0.45)]
    parts += [box((x, 0, 0.32), (0.17, 1.30, 0.06), WOOD_LIGHT if k % 2 else WOOD, bevel=0.02) for k, x in enumerate((-0.30, -0.10, 0.10, 0.30))]
    parts.append(slab([(-0.42, 0.30), (0.42, 0.30), (0.42, 0.62), (0.24, 0.78), (-0.24, 0.78), (-0.42, 0.62)], 0.58, 0.68, RED, "shine", 0.03))
    for s in (-1, 1):
        parts.append(box((s * 0.42, 0.42, 0.46), (0.07, 0.42, 0.26), RED, "shine", 0.03))
    made("Sled", parts)


def blanket():
    """A warm cape for a penguin 1.4 m tall: open in front, a heart on its back."""
    def cape(u, v):
        a = -math.pi / 2 + 0.55 + u * (TAU - 1.10)
        r = 0.36 + 0.26 * v ** 0.7 + 0.025 * math.sin(a * 9) * v
        return (r * math.cos(a), r * math.sin(a), 0.98 - 0.72 * v)
    o = sheet("cape", cape, 30, 8, look("#ffa53a"), both=True)
    dye(o, lambda p, n, c: mix(mix(c, "#ffd08a", 0.5 * (math.sin(p.z * 60) > 0.2)), "#d9751c", 0.6 if p.z < 0.34 else 0.0))
    pts = [cape(u, 0) for u in np.linspace(0, 1, 11)]
    parts = [o, rope(pts, 0.055, "#ffc877", around=7, steps=2)]
    parts += [ball((s * 0.075, 0.60, 0.67), (0.11, 0.05, 0.11), RED, around=10, rings=6) for s in (-1, 1)]
    parts.append(stick((0, 0.61, 0.63), (0, 0.625, 0.44), 0.13, RED, around=8, end=0.01))
    made("Blanket", parts)


def speaker():
    """A big loudspeaker, its mouth looks to -Y; the origin in its middle."""
    prof = [(0.15, 0.42), (0.17, 0.10), (0.24, -0.10), (0.38, -0.34), (0.56, -0.52), (0.60, -0.54), (0.56, -0.50), (0.32, -0.26), (0.10, -0.12), (0.02, -0.11)]
    o = place(turned([(r, z) for r, z in prof], (0, 0, 0), DARK, "shine", 24, 60), turn=(-math.pi / 2, 0, 0))
    o2 = place(turned([(0.18, 0.12), (0.19, 0.0), (0.18, -0.22), (0.02, -0.24)], (0, 0, 0), "#3f8fe0", "shine", 18), turn=(-math.pi / 2, 0, 0))
    parts = [o, place(o2, (0, 0.30, 0))]
    parts += [ring((0, -0.53, 0), 0.58, 0.045, GOLD, "shine", 26, 8, "y"), ball((0, -0.16, 0), (0.13, 0.12, 0.13), GOLD, "shine")]
    parts += [box((0, 0.20, -0.34), (0.12, 0.16, 0.36), DARK, bevel=0.03, turn=(0.25, 0, 0)), box((0, 0.10, -0.24), (0.07, 0.06, 0.12), "#ff8a2a", bevel=0.02)]
    made("Speaker", parts)


def springs():
    """Half an eggshell on two springs, for the feet: 0.62 m high, the rim open above."""
    n = 28

    def shell(u, v):
        a = TAU * u
        t = v * (1.62 + 0.16 * (1 if round(u * n) % 4 in (0, 1) else -1))
        return (0.46 * math.sin(t) * math.cos(a), 0.46 * math.sin(t) * math.sin(a), 0.72 - 0.42 * math.cos(t))
    parts = [lit(sheet("shell", shell, n, 9, look("#fff3dc", "shine"), closed=True, both=True), "#ffffff", "#d9c09a", 0.4)]
    for s in (-1, 1):
        parts.append(rope([(s * 0.20 + 0.09 * math.cos(a), 0.09 * math.sin(a), 0.03 + 0.34 * a / 25) for a in np.linspace(0, 25, 34)], 0.022, STEEL_DARK, "shine", 6, 1))
        parts.append(turned([(0.14, 0), (0.14, 0.04), (0.02, 0.05)], (s * 0.20, 0, 0), STEEL_DARK, "shine", 12))
    made("Springs", parts)


def swimring():
    """Around the belly: the hole is 0.42 m wide on each side; the origin in its middle."""
    o = ring((0, 0, 0), 0.62, 0.20, "#43b0f5", "shine", 32, 12)
    dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.95 * (abs(math.sin(4 * math.atan2(p.y, p.x))) > 0.93)), "#1f76c4", 0.55 * max(0.0, -n.z)))
    made("Ring", [o, stick((0.44, 0.44, 0.14), (0.47, 0.47, 0.28), 0.045, GOLD, "shine")])


def soup():
    """A red pot with a ladle, 0.95 m wide."""
    parts = [lit(turned([(0.30, 0.02), (0.42, 0.05), (0.47, 0.20), (0.47, 0.50), (0.50, 0.53), (0.47, 0.56), (0.42, 0.53), (0.42, 0.46)], (0, 0, 0), RED, "shine", 26), "#ff8a7a", "#9c2024"),
             ball((0, 0, 0.46), (0.43, 0.43, 0.04), "#f5b942", "shine", 22, 6)]
    parts += [ball((0.42 * r * math.cos(a), 0.42 * r * math.sin(a), 0.495), (0.055, 0.055, 0.03), c, around=7, rings=4) for r, a, c in ((0.6, 0.4, "#ff7a2a"), (0.4, 2.2, "#ffffff"), (0.7, 3.6, "#6cc455"), (0.3, 5.0, "#ff7a2a"), (0.75, 5.4, "#ffffff"))]
    for s in (-1, 1):
        parts.append(rope([(s * 0.46, -0.13, 0.40), (s * 0.60, -0.12, 0.42), (s * 0.60, 0.12, 0.42), (s * 0.46, 0.13, 0.40)], 0.035, "#b52a2c", "shine", 7, 2))
    parts += [stick((0.05, 0.05, 0.48), (0.36, 0.20, 0.96), 0.030, WOOD_LIGHT), ball((0.38, 0.21, 0.99), 0.045, WOOD_LIGHT)]
    made("Soup", parts)


def alarm():
    """A yellow alarm clock, 0.95 m high; Bells shake."""
    parts = [place(turned([(0.02, -0.16), (0.36, -0.16), (0.40, -0.12), (0.40, 0.12), (0.36, 0.16), (0.02, 0.16)], (0, 0, 0), "#ffc21f", "shine", 28), (0, 0, 0.48), (math.pi / 2, 0, 0)),
             ball((0, -0.155, 0.48), (0.32, 0.02, 0.32), "#fffaf0", around=26, rings=6)]
    parts += [box((0.27 * math.sin(a), -0.185, 0.48 + 0.27 * math.cos(a)), (0.03, 0.02, 0.06), INK, bevel=0.0, turn=(0, a, 0)) for a in np.arange(12) * TAU / 12]
    parts += [stick((0, -0.19, 0.48), (0, -0.19, 0.68), 0.020, INK), stick((0, -0.19, 0.48), (0.12, -0.19, 0.40), 0.024, INK), ball((0, -0.19, 0.48), 0.035, "#ff7a2a")]
    for s in (-1, 1):
        parts.append(stick((s * 0.22, 0, 0.16), (s * 0.32, 0, 0.0), 0.040, STEEL_DARK, "shine"))
    made("Clock", parts)
    bells = []
    for s in (-1, 1):
        o = turned([(0.19, 0.0), (0.18, 0.08), (0.12, 0.15), (0.02, 0.18)], (0, 0, 0), "#ffd95a", "shine", 16)
        bells += [place(o, (s * 0.24, 0, 0.84), (0, s * 0.55, 0)), stick((s * 0.18, 0, 0.80), (s * 0.24, 0, 0.86), 0.035, STEEL_DARK, "shine")]
    bells += [stick((0, 0, 0.86), (0, 0, 0.97), 0.025, STEEL_DARK, "shine"), ball((0, 0, 0.99), (0.07, 0.05, 0.045), STEEL_DARK, "shine")]
    made("Bells", bells, (0, 0, 0.84))


def glasses():
    """Glasses with spirals, 0.9 m wide, look to -Y; the origin between them. GlassL and GlassR turn."""
    parts = [stick((-0.08, 0, 0.02), (0.08, 0, 0.02), 0.030, RED, "shine")]
    for s in (-1, 1):
        parts += [ring((s * 0.24, 0, 0), 0.19, 0.035, RED, "shine", 22, 8, "y"), stick((s * 0.43, 0.0, 0.03), (s * 0.42, 0.34, 0.06), 0.028, RED, "shine")]
    made("Frame", parts)
    for s, name in ((1, "GlassL"), (-1, "GlassR")):
        glass = [ball((s * 0.24, 0, 0), (0.18, 0.02, 0.18), "#ffffff", "shine", 20, 5)]
        glass.append(rope([(s * 0.24 + 0.0105 * a * math.cos(a), -0.028, 0.0105 * a * math.sin(a)) for a in np.linspace(0.3, 14.5, 40)], 0.020, INK, around=5, steps=1))
        made(name, glass, (s * 0.24, 0, 0))


def fan():
    """A light blue fan, 1.35 m high, blows to -Y; Blades turn around Y."""
    blue, dark = "#8fd0f5", "#3f7fb8"
    parts = [lit(turned([(0.36, 0.0), (0.36, 0.07), (0.20, 0.13), (0.09, 0.17), (0.07, 0.62), (0.02, 0.64)], (0, 0, 0), blue, "shine", 22), "#ffffff", dark), ball((0, 0.13, 0.85), (0.15, 0.22, 0.15), blue, "shine")]
    parts += [ball((x, -0.30, 0.075), 0.035, c, "shine", 8, 5) for x, c in ((-0.08, "#ffc63a"), (0.05, "#e8433f"))]
    for y in (-0.20, 0.02):
        parts.append(ring((0, y, 0.85), 0.47, 0.025, dark, "shine", 28, 6, "y"))
    for a in np.arange(12) * TAU / 12:
        c, s = math.cos(a), math.sin(a)
        parts.append(rope([(0.07 * c, -0.27, 0.85 + 0.07 * s), (0.34 * c, -0.27, 0.85 + 0.34 * s), (0.47 * c, -0.20, 0.85 + 0.47 * s), (0.48 * c, 0.02, 0.85 + 0.48 * s)], 0.011, dark, around=4, steps=2))
    made("Fan", parts)
    blades = [ball((0, -0.12, 0.85), (0.10, 0.09, 0.10), "#ffffff", "shine")]
    for k in range(4):
        a = TAU * k / 4
        blades.append(ball((0.24 * math.cos(a), -0.10, 0.85 + 0.24 * math.sin(a)), (0.20, 0.025, 0.13), "#5fb5ec", "shine", 12, 6, (0.35, -a, 0)))
    made("Blades", blades, (0, -0.12, 0.85))


def wool():
    """A ball of wool, radius 0.5 m, the origin in its middle."""
    rnd = random.Random(4)
    parts = [ball((0, 0, 0), 0.46, "#c22b36", around=18, rings=12)]
    for k in range(5):
        way = np.array([rnd.gauss(0, 1) for _ in range(3)])
        way /= np.linalg.norm(way)
        side = np.cross(way, (0.3, 0.9, 0.2))
        side /= np.linalg.norm(side)
        up = np.cross(way, side)
        for q in (-0.20, -0.10, 0.0, 0.10, 0.20):
            r = math.sqrt(0.47 ** 2 - q * q)
            parts.append(rope([way * q + (side * math.cos(a) + up * math.sin(a)) * r for a in np.arange(14) * TAU / 14], 0.042, "#ee4a52" if k % 2 else "#e03a45", around=5, steps=1, closed=True))
    made("Wool", parts)


def surfboard():
    """2.1 m long, floats at 0.14 m; Wave is its white spray behind."""
    ys = np.linspace(-1.05, 1.0, 15)

    def wide(y):
        t = (y + 1.05) / 2.05
        return 0.40 * (math.sin(math.pi * min(1.0, t * 0.92 + 0.02)) ** 0.6)
    n = 16

    def point(u, v):
        y = -1.05 + 2.05 * v
        a = TAU * u
        w = wide(y)
        return (w * math.cos(a), y, 0.14 + 0.055 * math.sin(a) + 0.22 * max(0.0, -y - 0.5) ** 2 * 1.6)
    o = sheet("board", point, n, len(ys) * 2, look("#ffd23c", "shine"), closed=True, caps=True)
    dye(o, lambda p, n_, c: mix(c, "#ff7a3c" if p.y < -0.62 or p.y > 0.72 else "#39c5d6" if 0.36 < p.y < 0.62 else "#fff4c9", float(abs(p.x) < 0.05 or p.y < -0.62 or p.y > 0.36)))
    parts = [o] + [ball((0.13 * math.cos(a), -0.12 + 0.13 * math.sin(a), 0.205), (0.09, 0.09, 0.02), "#ff5f97", around=9, rings=4) for a in np.arange(5) * TAU / 5] + [ball((0, -0.12, 0.215), (0.06, 0.06, 0.02), "#fff08a", around=8, rings=4)]
    made("Board", parts)
    spray = []
    for s in (-1, 1):
        for k in range(5):
            r = 0.10 + 0.035 * k
            spray.append(ball((s * (0.36 + 0.06 * k), 0.30 + 0.17 * k, 0.05 + 0.03 * k), (r, r * 1.2, r * 0.8), "#ffffff" if k % 2 else "#bfeaff", around=8, rings=5))
    made("Wave", spray)


def siren():
    """A red lamp for the head, 0.42 m high; Light turns inside."""
    parts = [turned([(0.21, 0.0), (0.21, 0.08), (0.17, 0.10), (0.02, 0.10)], (0, 0, 0), STEEL_DARK, "shine", 20), turned([(0.165, 0.09), (0.16, 0.26), (0.12, 0.36), (0.02, 0.39)], (0, 0, 0), "#ff3b33", "glow", 20)]
    made("Lamp", [parts[0], dye(parts[1], lambda p, n, c: mix(c, "#ffb09a", 0.8 * max(0.0, n.z) + 0.5 * (abs(p.z - 0.2) < 0.05)))])


def periscope():
    """A yellow periscope in a heap of snow, looks to -Y, 1.15 m high."""
    yellow, dark = "#ffc21f", "#d98a16"
    parts = [stick((0, 0, -0.05), (0, 0, 0.72), 0.13, yellow, "shine", 14), ring((0, 0, 0.48), 0.14, 0.045, dark, "shine", 18, 7),
             rope([(0, 0, 0.62), (0, 0, 0.84), (0, -0.10, 0.96), (0, -0.30, 0.98)], 0.13, yellow, "shine", 14, 3), ring((0, -0.32, 0.98), 0.17, 0.055, dark, "shine", 20, 8, "y"),
             ball((0, -0.33, 0.98), (0.16, 0.05, 0.16), "#4fb4ff", "shine", 16, 7), ball((-0.05, -0.375, 1.04), (0.045, 0.015, 0.045), "#ffffff", "glow", 7, 4)]
    for k in range(9):
        a = TAU * k / 9
        parts.append(ball((0.30 * math.cos(a), 0.30 * math.sin(a), 0.02), (0.20, 0.18, 0.15 + 0.04 * (k % 3)), SNOW, around=8, rings=5))
    made("Periscope", parts)


def dinoegg():
    """A spotted egg, 0.8 m high; the origin on the ground."""
    o = ball((0, 0, 0.42), (0.32, 0.32, 0.42), "#b6e07a", "shine", 20, 14)
    spots = [(0.2, 0.55), (1.5, 0.30), (2.6, 0.62), (3.9, 0.32), (5.0, 0.58), (5.9, 0.25), (0.9, 0.78), (4.4, 0.76)]
    made("Egg", [dye(o, lambda p, n, c: mix(c, "#ff9a4a", 0.95 * max(smooth(0.16, 0.12, math.dist(p, (0.31 * math.cos(a) * math.sin(math.pi * z), 0.31 * math.sin(a) * math.sin(math.pi * z), z * 0.84))) for a, z in spots)))])


def babydino():
    """A little green dino, 0.75 m high, looks to -Y; LegL, LegR swing and Tail wags."""
    green, light, dark = "#5fc254", "#c9f0a0", "#2f8a3c"
    parts = [lit(ball((0, 0.04, 0.34), (0.20, 0.24, 0.22), green, around=16, rings=10), light, dark), ball((0, -0.12, 0.31), (0.14, 0.13, 0.17), light, around=12, rings=8),
             lit(ball((0, -0.14, 0.62), (0.18, 0.20, 0.17), green, around=16, rings=10), light, dark), lit(ball((0, -0.30, 0.57), (0.13, 0.13, 0.095), green, around=12, rings=8), light, dark)]
    parts += eyes(0.115, -0.265, 0.68, 0.042) + [ball((s * 0.13, -0.335, 0.60), (0.035, 0.02, 0.022), "#ff9fb0", around=7, rings=4) for s in (-1, 1)]
    parts += [ball((s * 0.04, -0.425, 0.60), 0.012, dark, around=5, rings=4) for s in (-1, 1)] + [stick((s * 0.15, -0.12, 0.40), (s * 0.19, -0.24, 0.36), 0.040, green, end=0.030) for s in (-1, 1)]
    parts += [ball((0, 0.02 + 0.10 * k, 0.76 - 0.13 * k), (0.030, 0.055, 0.06), "#ff9a3a", around=7, rings=5) for k in range(3)]
    made("Body", parts)
    for s, name in ((1, "LegL"), (-1, "LegR")):
        made(name, [stick((s * 0.12, 0.05, 0.24), (s * 0.12, 0.04, 0.05), 0.075, green, end=0.06), ball((s * 0.12, -0.01, 0.045), (0.075, 0.12, 0.045), dark, around=9, rings=5)], (s * 0.12, 0.05, 0.24))
    made("Tail", [rope([(0, 0.20, 0.30), (0, 0.38, 0.22), (0, 0.55, 0.24), (0, 0.66, 0.34)], [0.13, 0.09, 0.055, 0.015], green, around=9, steps=2)], (0, 0.20, 0.30))


def jetpack():
    """On the back: two white rockets with red tips; the origin between them, FlameL and FlameR burn below."""
    parts = [box((0, 0, 0), (0.20, 0.16, 0.36), STEEL_DARK, "shine", 0.04)]
    for s in (-1, 1):
        parts += [turned([(0.10, -0.34), (0.15, -0.28), (0.16, 0.16), (0.02, 0.18)], (s * 0.23, 0, 0), "#f4f7fb", "shine", 16), turned([(0.16, 0.15), (0.12, 0.32), (0.05, 0.44), (0.005, 0.47)], (s * 0.23, 0, 0), RED, "shine", 16),
                  ball((s * 0.23, 0.15, 0.03), (0.06, 0.03, 0.06), "#4fb4ff", "shine", 10, 5), turned([(0.09, -0.42), (0.12, -0.36), (0.08, -0.32)], (s * 0.23, 0, 0), DARK, "shine", 12),
                  slab([(s * 0.36, -0.24), (s * 0.62, -0.32), (s * 0.60, -0.16), (s * 0.36, 0.08)][::s], -0.02, 0.02, RED, "shine", 0.01)]
    made("Jetpack", parts)
    for s, name in ((1, "FlameL"), (-1, "FlameR")):
        made(name, [ball((s * 0.23, 0, -0.54), (0.09, 0.09, 0.20), "#ff8a1f", "glow", 10, 7), ball((s * 0.23, 0, -0.50), (0.055, 0.10, 0.13), "#fff2a0", "glow", 9, 6)], (s * 0.23, 0, -0.38))


def herobelt():
    """A red belt with a big golden star, around a penguin 1.4 m tall; the origin in its middle."""
    parts = [ring((0, 0, 0), 0.52, 0.055, RED, "shine", 30, 8), ring((0, 0, 0.05), 0.52, 0.025, GOLD, "shine", 30, 6), ring((0, 0, -0.05), 0.52, 0.025, GOLD, "shine", 30, 6)]
    pts = [((0.24 if k % 2 == 0 else 0.11) * math.sin(k * math.pi / 5), (0.24 if k % 2 == 0 else 0.11) * math.cos(k * math.pi / 5)) for k in range(10)]
    parts.append(slab(pts, -0.68, -0.56, "#ffd23c", "shine", 0.025))
    made("Belt", parts)


def leatherbelt():
    """The belt of the strongest: brown leather, a big silver buckle."""
    parts = [ring((0, 0, z), 0.52, 0.055, "#a5642c", "shine", 30, 7) for z in (-0.05, 0.05)] + [ring((0, 0, z), 0.53, 0.018, "#e0b070", "shine", 30, 5) for z in (-0.09, 0.09)]
    parts += [box((0, -0.60, 0), (0.36, 0.05, 0.30), STEEL, "shine", 0.03), box((0, -0.63, 0), (0.22, 0.04, 0.16), "#7a4520", bevel=0.02), box((0.03, -0.655, 0), (0.24, 0.03, 0.04), STEEL, "shine", 0.01)]
    made("Belt", parts)


def ducky():
    """A yellow rubber duck, 0.95 m high, looks to -Y."""
    yellow, dark = "#ffd42e", "#e8a01c"
    parts = [lit(ball((0, 0.06, 0.28), (0.36, 0.46, 0.28), yellow, "shine", 22, 14), "#fff2a0", dark), lit(ball((0, -0.16, 0.70), (0.26, 0.26, 0.25), yellow, "shine", 20, 13), "#fff2a0", dark),
             stick((0, 0.40, 0.36), (0, 0.62, 0.54), 0.16, yellow, "shine", 12, 0.03), ball((0, -0.43, 0.66), (0.14, 0.13, 0.045), "#ff8a2a", "shine", 14, 7), ball((0, -0.40, 0.61), (0.11, 0.10, 0.035), "#e06a14", "shine", 12, 6)]
    parts += [lit(ball((s * 0.33, 0.10, 0.33), (0.09, 0.25, 0.15), "#ffc61e", "shine", 14, 9, (0.35, 0, 0)), "#fff2a0", dark) for s in (-1, 1)]
    parts += eyes(0.13, -0.365, 0.77, 0.042)
    made("Duck", parts)


def piggy():
    """A golden piggy bank, 0.95 m high, looks to -Y."""
    parts = [lit(ball((0, 0.02, 0.50), (0.42, 0.50, 0.40), GOLD, "shine", 24, 16), GOLD_LIGHT, GOLD_DARK, 0.6), turned([(0.02, 0.0), (0.16, 0.0), (0.17, 0.08), (0.15, 0.12)], (0, 0, 0), GOLD_LIGHT, "shine", 16)]
    parts[1] = place(parts[1], (0, -0.60, 0.48), (-math.pi / 2, 0, 0))
    parts += [ball((s * 0.06, -0.605, 0.49), (0.025, 0.02, 0.04), GOLD_DARK, around=7, rings=5) for s in (-1, 1)]
    parts += [stick((s * 0.22, y, 0.22), (s * 0.23, y, 0.0), 0.10, GOLD_DARK, "shine", 10, 0.085) for s in (-1, 1) for y in (-0.22, 0.26)]
    for s in (-1, 1):
        parts += [stick((s * 0.22, -0.24, 0.78), (s * 0.30, -0.32, 1.0), 0.11, GOLD, "shine", 9, 0.02), rope([(s * 0.12, -0.47, 0.64), (s * 0.18, -0.445, 0.69), (s * 0.24, -0.41, 0.65)], 0.018, INK, around=5, steps=3), ball((s * 0.27, -0.37, 0.50), (0.055, 0.03, 0.04), "#ff9f8a", around=8, rings=4)]
    parts += [box((0, 0.05, 0.895), (0.06, 0.26, 0.03), INK, bevel=0.01), rope([(0, 0.50, 0.55), (0.07, 0.58, 0.60), (0.0, 0.62, 0.66), (-0.06, 0.58, 0.60), (0.0, 0.62, 0.55), (0.05, 0.70, 0.60)], 0.025, GOLD_DARK, "shine", 6, 3)]
    made("Piggy", parts)


def umbrella():
    """A rainbow umbrella 3.2 m wide on a high pole: one stands under it."""
    colors = ["#ff5a5a", "#ff9f3a", "#ffe04a", "#5fd06a", "#48a8ff", "#a070ff"]
    n = 48

    def cloth(u, v):
        a = TAU * u
        r = 1.62 * v
        return (r * math.cos(a), r * math.sin(a), 2.55 - 0.62 * v ** 2.1 - 0.05 * v ** 4 * (1 - abs(math.cos(6 * a))))
    o = sheet("cloth", cloth, n, 8, look(colors[0]), closed=True, both=True)
    stripes(o, lambda p: int((math.atan2(p.y, p.x) + 7 * math.pi / 6 * 6) / (TAU / 12)) % 6, colors, lambda p, n_, c: mix(c, "#5b6d8c", 0.25 * max(0.0, -n_.z)))
    made("Cloth", [o, ball((0, 0, 2.58), 0.07, "#ffffff", "shine")], (0, 0, 2.0))
    made("Pole", [stick((0, 0, 0), (0, 0, 2.5), 0.045, "#f4f7fb", "shine", 10), ball((0, 0, 0.02), (0.32, 0.32, 0.12), SNOW, around=12, rings=6)])


def robotlet():
    """A tiny helper robot, 0.85 m high, looks to -Y; Arm holds the wrench and waves."""
    white, blue = "#f2f6fb", "#6fb7ea"
    parts = [ball((0, 0, 0.60), (0.24, 0.21, 0.19), white, "shine", 18, 12), ball((0, -0.10, 0.60), (0.19, 0.13, 0.13), "#23365c", "shine", 16, 10), box((0, 0, 0.29), (0.27, 0.22, 0.24), white, "shine", 0.07),
             ball((0, -0.11, 0.31), (0.07, 0.03, 0.05), "#ffc63a", "glow", 9, 5), stick((0, 0, 0.78), (0, 0, 0.88), 0.015, STEEL_DARK), ball((0, 0, 0.90), 0.045, blue, "shine", 9, 6)]
    parts += [ball((s * 0.075, -0.225, 0.61), (0.035, 0.015, 0.045), "#7ff0ff", "glow", 9, 5) for s in (-1, 1)] + [ball((s * 0.235, 0, 0.60), (0.04, 0.075, 0.075), blue, "shine", 9, 6) for s in (-1, 1)]
    parts += [stick((s * 0.09, 0, 0.18), (s * 0.09, 0, 0.06), 0.045, STEEL, "shine") for s in (-1, 1)] + [ball((s * 0.09, -0.03, 0.045), (0.075, 0.11, 0.045), blue, "shine", 10, 5) for s in (-1, 1)]
    parts.append(stick((0.15, 0, 0.36), (0.25, -0.02, 0.22), 0.035, STEEL, "shine"))
    made("Robot", parts)
    arm = [stick((-0.15, 0, 0.36), (-0.28, -0.04, 0.40), 0.035, STEEL, "shine"), stick((-0.28, -0.05, 0.30), (-0.30, -0.05, 0.62), 0.028, STEEL_DARK, "shine")]
    arm += [ball((-0.345, -0.05, 0.66), (0.03, 0.025, 0.055), STEEL_DARK, "shine", 8, 5), ball((-0.265, -0.05, 0.665), (0.03, 0.025, 0.055), STEEL_DARK, "shine", 8, 5)]
    made("Arm", arm, (-0.15, 0, 0.36))


def dragonwings():
    """Two green wings for the back; WingL and WingR flap; the origin between the shoulders."""
    for s, name in ((1, "WingL"), (-1, "WingR")):
        tips = [(1.05, 0.42), (1.12, 0.02), (0.82, -0.30), (0.44, -0.40)]
        root, elbow = np.array((s * 0.10, 0.0, 0.0)), np.array((s * 0.52, 0.04, 0.52))
        parts = [stick(root, elbow, 0.045, "#2f8a3c", "shine", end=0.035), ball(tuple(elbow), 0.055, "#2f8a3c", "shine", 8, 6), stick(elbow, elbow + (0.02 * s, 0, 0.13), 0.035, "#fff0c0", "shine", end=0.004)]
        ends = [np.array((s * x, 0.02, z)) for x, z in tips]
        rim = []
        for k, end in enumerate(ends):
            parts.append(stick(elbow, end, 0.026, "#3fa04a", "shine", 6, 0.008))
            rim.append(tuple(end))
            if k < 3:
                rim.append(tuple((end + ends[k + 1]) / 2 * 0.86 + elbow * 0.14))
        rim.append((s * 0.14, 0.02, -0.12))
        outline = [(elbow[0], elbow[2])] + [(p[0], p[2]) for p in rim] + [(root[0], root[2])]
        o = slab(outline if s < 0 else outline[::-1], 0.012, 0.032, "#a6dc6a")
        parts.append(dye(o, lambda p, n, c: mix(c, "#4fae4e", 0.5 * smooth(0.9, 0.2, math.hypot(p.x - elbow[0], p.z - elbow[2])))))
        made(name, parts, (s * 0.10, 0, 0))


def foamwall():
    """A wall of soap foam, 3.6 m wide (along X), 1.2 m high."""
    rnd = random.Random(8)
    parts = []
    for k in range(34):
        x = -1.75 + 3.5 * (k % 17) / 16
        z = rnd.uniform(0.12, 0.40) if k < 17 else rnd.uniform(0.55, 0.95) * (1.0 - 0.3 * abs(x / 1.8) ** 3)
        r = rnd.uniform(0.27, 0.38)
        c = "#ffffff" if k % 3 else "#dff4ff"
        parts.append(dye(ball((x, rnd.uniform(-0.18, 0.18), z), (r, r, r * 0.95), c, "shine", 10, 6), lambda p, n, col: mix(mix(col, "#9fd8f5", 0.55 * max(0.0, -n.z)), "#ffd3ee", 0.35 * max(0.0, -n.x))))
    made("Foam", parts)


def castlewall():
    """A piece of a castle, 3.2 m wide (along X), 1.35 m high."""
    grey = "#b3bcc8"
    parts = []
    for row in range(4):
        shift = 0.0 if row % 2 else 0.5
        n = 5
        for k in range(n + (row % 2 == 0)):
            w = 0.62
            x = (k - (n - 1) / 2 - shift * (row % 2 == 0)) * 0.64
            left, right = max(-1.6, x - w / 2), min(1.6, x + w / 2)
            if right - left < 0.1:
                continue
            c = mix(grey, "#ffffff" if (row * 3 + k * 5) % 4 == 0 else "#8f9aab", 0.28 if (row + k) % 2 else 0.12)
            parts.append(box(((left + right) / 2, 0, 0.13 + row * 0.26), (right - left, 0.44, 0.245), c, bevel=0.03))
    parts += [box((x, 0, 1.18), (0.38, 0.50, 0.28), "#c9d1da", bevel=0.04) for x in (-1.40, -0.70, 0.0, 0.70, 1.40)]
    parts += [ball((x, -0.24, 0.03), (0.13, 0.08, 0.10), "#6cc455", around=7, rings=4) for x in (-1.5, -0.4, 0.55, 1.45)]
    pts = [(-0.22, 0.42), (0.22, 0.42), (0.22, 0.70), (0.0, 0.92), (-0.22, 0.70)]
    parts.append(slab([(x, z + 0.02) for x, z in pts], -0.27, -0.21, "#3f8fe0", "shine", 0.01))
    made("Wall", parts)


def greenbush():
    """A round green bush with two little antlers, 1.5 m wide."""
    rnd = random.Random(2)
    parts = []
    for k in range(26):
        a, z = rnd.uniform(0, TAU), rnd.uniform(0.15, 0.95)
        r = 0.55 * math.sqrt(max(0.05, 1 - (z - 0.35) ** 2 * 1.6))
        q = rnd.uniform(0.24, 0.34)
        parts.append(lit(ball((r * math.cos(a), r * math.sin(a), z), (q, q, q * 0.9), "#5cbf4a" if k % 3 else "#74d05a", around=8, rings=6), "#a8ea7a", "#2f8a3c"))
    parts += [ball((0.62 * math.cos(a), 0.62 * math.sin(a), z), 0.055, "#ffffff", around=7, rings=4) for a, z in ((-1.2, 0.8), (-2.2, 0.5), (0.3, 0.7), (2.0, 0.6), (-1.7, 1.0))]
    for s in (-1, 1):
        b, t = np.array((s * 0.18, 0, 1.0)), np.array((s * 0.44, 0, 1.52))
        parts += [stick(b, t, 0.045, WOOD_DARK, end=0.025), stick(b + (t - b) * 0.45, b + (t - b) * 0.45 + (s * 0.24, 0, 0.10), 0.032, WOOD_DARK, end=0.015), stick(b + (t - b) * 0.7, b + (t - b) * 0.7 + (-s * 0.06, 0, 0.24), 0.030, WOOD_DARK, end=0.014)]
    made("Bush", parts)


def net():
    """A round net of rope, 2.2 m wide, lies flat (over somebody: a little higher in the middle)."""
    def up(x, y):
        return 0.10 + 0.62 * max(0.0, 1 - (x * x + y * y) / 1.1)
    parts = [rope([(math.cos(a), math.sin(a), 0.08) for a in np.arange(24) * TAU / 24], 0.045, "#c8965a", around=6, steps=1, closed=True)]
    for q in (-0.66, -0.33, 0.0, 0.33, 0.66):
        r = math.sqrt(1 - q * q)
        ts = np.linspace(-r, r, 9)
        parts += [rope([(t, q, up(t, q)) for t in ts], 0.026, "#dcb07a", around=5, steps=1), rope([(q, t, up(q, t)) for t in ts], 0.026, "#dcb07a", around=5, steps=1)]
    parts += [ball((1.08 * math.cos(a), 1.08 * math.sin(a), 0.09), 0.095, STEEL_DARK, "shine", 9, 6) for a in np.arange(8) * TAU / 8]
    made("Net", parts)


def hive():
    """A yellow beehive, 1.05 m high, its hole looks to -Y."""
    prof = [(0.20, 0.02), (0.36, 0.10), (0.36, 0.20), (0.43, 0.24), (0.45, 0.38), (0.43, 0.43), (0.42, 0.47), (0.43, 0.60), (0.38, 0.65), (0.36, 0.69), (0.36, 0.78), (0.27, 0.84), (0.25, 0.92), (0.14, 1.0), (0.01, 1.02)]
    parts = [lit(turned(prof, (0, 0, 0), "#ffc63a", "shine", 24, 70), "#ffe88a", "#d98a16"), ball((0, -0.43, 0.34), (0.13, 0.05, 0.13), "#5a3418", around=14, rings=6), ring((0, -0.43, 0.34), 0.14, 0.028, "#d98a16", "shine", 16, 6, "y")]
    parts += [ball((x, y, 0.03), (0.16, 0.14, 0.10), SNOW, around=8, rings=5) for x, y in ((0.30, 0.1), (-0.28, 0.15), (0.1, 0.32), (-0.2, -0.22), (0.28, -0.2))]
    made("Hive", parts)


def bananatoy():
    """A funny inflatable banana that stands and wobbles, 1.55 m high, looks to -Y."""
    pts = [(0.22, 0, 0.16), (0.05, 0, 0.30), (-0.08, 0, 0.62), (-0.06, 0, 0.98), (0.10, 0, 1.30), (0.20, 0, 1.44)]
    parts = [lit(rope(pts, [0.12, 0.30, 0.37, 0.34, 0.20, 0.07], "#ffd62e", "shine", 16, 4), "#fff3a0", "#e0a01a"), stick((0.19, 0, 1.40), (0.25, 0, 1.58), 0.060, "#8a5a28", end=0.05), ball((0, 0, 0.09), (0.46, 0.46, 0.12), "#e8433f", "shine", 20, 8)]
    parts += eyes(0.125, -0.325, 0.92, 0.055) + [ball((s * 0.21 - 0.05, -0.30, 0.79), (0.055, 0.03, 0.035), "#ff9f8a", around=8, rings=4) for s in (-1, 1)]
    parts.append(ball((-0.04, -0.365, 0.76), (0.095, 0.035, 0.075), "#a8322e", around=12, rings=6))
    parts.append(stick((0.30, 0.05, 0.62), (0.40, 0.06, 0.62), 0.035, "#7fb8e8", "shine"))
    made("Banana", parts)


def catbox():
    """A cardboard box a penguin hides in, 1.1 m wide, 1.15 m high: two eyes look out of the slit, two ears above."""
    brown, light, dark = "#c8935a", "#e0b27c", "#8a5c30"
    parts = [box((0, 0, 0.40), (1.05, 1.0, 0.78), brown, bevel=0.03), box((0, 0, 0.98), (1.05, 1.0, 0.22), brown, bevel=0.03), box((0, 0.02, 0.83), (0.96, 0.92, 0.14), INK, bevel=0.0),
             box((0, -0.505, 0.38), (0.16, 0.012, 0.76), light, bevel=0.0), box((0, 0, 1.095), (0.16, 1.0, 0.012), light, bevel=0.0)]
    for s in (-1, 1):
        parts += [box((s * 0.50, 0.0, 0.84), (0.06, 0.98, 0.14), brown, bevel=0.0), ball((s * 0.20, -0.475, 0.835), (0.085, 0.03, 0.055), "#ffd84a", "glow", 12, 6), ball((s * 0.20, -0.505, 0.835), (0.022, 0.015, 0.048), INK, around=7, rings=5)]
        ear = slab([(s * 0.38 - 0.14, 1.08), (s * 0.38 + 0.14, 1.08), (s * 0.42, 1.36)], -0.12, -0.02, brown, bevel=0.02)
        parts += [ear, slab([(s * 0.38 - 0.07, 1.10), (s * 0.38 + 0.07, 1.10), (s * 0.41, 1.25)], -0.135, -0.11, "#ff9fb0")]
    made("Box", [dye(o, lambda p, n, c: mix(c, dark, 0.35 * max(0.0, -n.z) + 0.12 * max(0.0, n.x))) for o in parts])


def orb():
    """A violet crystal ball on a golden stand, 0.95 m high."""
    o = ball((0, 0, 0.60), 0.36, "#a060f0", "shine", 24, 16)
    dye(o, lambda p, n, c: mix(mix(c, "#f6d8ff", 0.85 * smooth(0.55, 1.0, -n.y * 0.8 + n.z * 0.6 + 0.12 * math.sin(9 * p.x + 7 * p.z))), "#4a1f9c", 0.55 * max(0.0, -n.z)))
    parts = [o, ball((-0.13, -0.27, 0.78), (0.07, 0.03, 0.05), "#ffffff", "glow", 9, 5, (0.5, 0.6, 0)), ring((0, 0, 0.29), 0.24, 0.055, GOLD, "shine", 22, 8)]
    parts += [rope([(0.24 * math.cos(a), 0.24 * math.sin(a), 0.28), (0.33 * math.cos(a), 0.33 * math.sin(a), 0.16), (0.30 * math.cos(a), 0.30 * math.sin(a), 0.05), (0.38 * math.cos(a), 0.38 * math.sin(a), 0.035)], 0.045, GOLD, "shine", 7, 2) for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)]
    made("Orb", parts)


def potlid():
    """A shining pot lid held like a shield, 1.15 m wide, looks to -Y; the origin in its middle."""
    o = turned([(0.02, 0.17), (0.12, 0.16), (0.34, 0.10), (0.50, 0.01), (0.57, 0.0), (0.58, -0.03), (0.52, -0.05), (0.02, 0.05)], (0, 0, 0), STEEL, "shine", 34)
    dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.9 * abs(math.sin(2 * math.atan2(p.y, p.x) + 0.6)) ** 7), STEEL_DARK, 0.8 * (abs(math.hypot(p.x, p.y) - 0.42) < 0.03)))
    parts = [o, turned([(0.06, 0.15), (0.06, 0.20), (0.12, 0.24), (0.12, 0.30), (0.02, 0.34)], (0, 0, 0), DARK, "shine", 16)]
    made("Lid", [place(p, turn=(math.pi / 2, 0, 0)) for p in parts])


def frisbee():
    """A red disc with a paw, 0.95 m wide, lies flat; the origin in its middle."""
    o = turned([(0.02, 0.07), (0.34, 0.06), (0.45, 0.02), (0.475, -0.05), (0.43, -0.07), (0.40, -0.01), (0.02, 0.02)], (0, 0, 0), RED, "shine", 30)
    dye(o, lambda p, n, c: mix(c, "#ff9088", 0.8 * (abs(math.hypot(p.x, p.y) - 0.33) < 0.03 and n.z > 0.3)))
    parts = [o, ball((0, 0.06, 0.07), (0.11, 0.09, 0.02), "#fff0d8", around=12, rings=4)]
    parts += [ball((x, y, 0.07), (0.045, 0.055, 0.02), "#fff0d8", around=8, rings=4) for x, y in ((-0.13, -0.04), (-0.05, -0.12), (0.05, -0.12), (0.13, -0.04))]
    made("Disc", parts)


ALL = (sled, blanket, speaker, springs, swimring, soup, alarm, glasses, fan, wool, surfboard, siren, periscope, dinoegg, babydino, jetpack, herobelt, piggy, umbrella, robotlet, dragonwings,
       leatherbelt, ducky, foamwall, castlewall, greenbush, net, hive, bananatoy, catbox, orb, potlid, frisbee)

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in ALL:
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/gadget_" + piece.__name__)
