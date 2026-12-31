"""Parts of the great moments of the belly slide (assets/models/slide_moments.glb; docs/references/slide_moments.jpg and slide_moments_2.jpg):
Stump (a foot of ice with snow, holds a loop on its left), Flag, HoopA and HoopB (hoops of the tunnel with gems, the origin in their middle).
Blender axes: Z up, the penguin comes from -Y. Usage: tools/blender/build.sh slide_moments.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, TAU, Clay, made, reset  # noqa: E402

R = 3.95


def stump():
    c = Clay()
    rows = [(0.0, 1.55, "#5fb4dd"), (0.9, 1.18, "#7ccaea"), (2.0, 0.86, "#9adcf2"), (3.1, 0.58, "#bdeaf8"), (3.9, 0.34, "#d8f4fc")]
    ring = []
    for i, (z, r, color) in enumerate(rows):
        row = []
        for k in range(7):
            a = TAU * k / 7 + i * 0.22
            far = r * (1 + 0.16 * math.sin(k * 2.7 + i * 1.3))
            row.append((far * math.cos(a) - 0.22 * z, far * math.sin(a) * 1.25, z + 0.12 * math.sin(k * 1.9 + i)))
        ring.append((row, color))
    for (a, ca), (b, _) in zip(ring, ring[1:]):
        for k in range(7):
            j = (k + 1) % 7
            shade = shapes_mix(ca, "#ffffff", 0.10 + 0.16 * (k % 3))
            c.face([a[k], a[j], b[j], b[k]], shade, out=(math.cos(TAU * (k + 0.5) / 7), math.sin(TAU * (k + 0.5) / 7), 0.2))
    c.face(ring[-1][0], "#e8f9ff", out=(0, 0, 1))
    c.snow((-0.86, 0, 3.78), (1.0, 1.0, 0.50), seed=1.0)
    for x, y, r in ((1.45, -0.7, 0.75), (0.5, -1.75, 0.70), (1.1, 1.3, 0.8), (-0.9, 1.55, 0.6), (-1.1, -1.4, 0.62)):
        c.ball((x, y, 0.12), (r * 1.3, r * 1.2, r * 0.62), SNOW, around=12, rings=6)
    made("Stump", [c.part()])


def shapes_mix(a, b, t):
    pa, pb = ([int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in (a, b))
    return "#" + "".join("%02x" % round(p + (q - p) * t) for p, q in zip(pa, pb))


def flag():
    c = Clay()
    c.stick((0, 0, -0.5), (0, 0, 2.05), 0.05, "#a5713f", around=6)
    c.ball((0, 0, 2.10), (0.10, 0.10, 0.10), "#ffcf45", around=8, rings=5)
    rows = 6
    for face in (-1, 1):
        for i in range(rows):
            q = []
            for k in (i, i + 1):
                t = k / rows
                y = 0.10 * math.sin(t * 5.0) * t
                half = 0.34 * (1 - t) + 0.02
                q.append(((0.05 + t * 0.95, y + face * 0.012, 1.66 - half), (0.05 + t * 0.95, y + face * 0.012, 1.66 + half)))
            c.face([q[0][0], q[1][0], q[1][1], q[0][1]], "#f0524a" if i % 2 else "#ff6d5e", out=(0, face, 0))
    c.ball((0, 0, 0.02), (0.34, 0.34, 0.16), SNOW, around=10, rings=5)
    made("Flag", [c.part()])


def hoop(name, colors, shift):
    c = Clay()
    low = math.radians(-62)
    many = 26
    line = [(R * math.cos(low + (math.pi - 2 * low) * k / many), 0, R * math.sin(low + (math.pi - 2 * low) * k / many)) for k in range(many + 1)]
    c.tube(line, 0.20, "#bfeefc", around=7, wide=1.0)
    c.tube([(x * 0.925, -0.13, z * 0.925) for x, _, z in line], 0.055, "#ffffff", around=5, kind="glow")
    n = 7
    for k in range(n):
        a = math.pi * (k + 0.5 + shift) / n - 0.0
        color = colors[k % len(colors)]
        gem(c, (R - 0.28) * math.cos(a), (R - 0.28) * math.sin(a), a, color)
    made(name, [c.part()])


def gem(c, x, z, a, color):
    """A cut stone that looks to the penguin and shines by itself."""
    size = 0.36
    out = [(size * math.cos(TAU * k / 6) * 0.86, size * math.sin(TAU * k / 6)) for k in range(6)]
    turn = a - math.pi / 2
    def at(p, y):
        return (x + p[0] * math.cos(turn) - p[1] * math.sin(turn), y, z + p[0] * math.sin(turn) + p[1] * math.cos(turn))
    inner = [(p[0] * 0.52, p[1] * 0.52) for p in out]
    for k in range(6):
        j = (k + 1) % 6
        c.face([at(out[k], -0.05), at(out[j], -0.05), at(inner[j], -0.30), at(inner[k], -0.30)], shapes_mix(color, "#ffffff", (0.0, 0.18, 0.42, 0.55, 0.30, 0.10)[k]), out=(0, -1, 0), kind="glow")
        c.face([at(out[k], -0.05), at(out[j], -0.05), at((0, 0), 0.22)], color, out=(0, 1, 0), kind="glow")
    c.face([at(p, -0.30) for p in inner], shapes_mix(color, "#ffffff", 0.66), out=(0, -1, 0), kind="glow")


reset()
stump()
flag()
hoop("HoopA", ["#ff5fa8", "#ffc83a", "#5ee06a", "#38c8ff", "#b06bff"], 0.0)
hoop("HoopB", ["#38c8ff", "#b06bff", "#ff7a4a", "#5ee06a", "#ffc83a"], 0.0)
shapes.export("slide_moments")
