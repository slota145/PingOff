"""Snowball battle, things of kaniek: a slingshot and a long scarf round a heart. Like battle_props.py: they look to -Y.
tools/blender/build.sh battle_kaniek.py"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import TAU, ball, dye, look, lumpy, made, mix, rope, sheet, smooth, stick  # noqa: E402,F401

WOOD, BARK, RED, DARK, CREAM = "#a8693a", "#6e4024", "#e0383f", "#a8202c", "#ffe9c9"


def slingshot():
    """A forked branch with a scarf as its band, 0.75 m high, held at the origin; Band stretches back (+Y) when it is drawn (scale y)."""
    def grain(p, n, c):
        return mix(mix(c, BARK, 0.6 * smooth(0.7, 0.98, abs(math.sin(38 * p.x + 9 * p.z)))), "#d39a5f", 0.4 * max(0.0, n.z))
    parts = [dye(rope([(0, 0, -0.30), (0.01, 0, -0.10), (0, 0, 0.10)], [0.058, 0.062, 0.075], WOOD, around=10, steps=4), grain)]
    for s in (-1, 1):
        parts.append(dye(rope([(0, 0, 0.06), (s * 0.13, 0, 0.17), (s * 0.21, 0, 0.32), (s * 0.20, 0, 0.44)], [0.062, 0.056, 0.050, 0.046], WOOD, around=9, steps=5), grain))
        parts.append(ball((s * 0.20, 0, 0.445), (0.050, 0.050, 0.030), "#e8c08c", around=9, rings=5))
        for z in (0.33, 0.365, 0.40):
            parts.append(rope([(s * 0.20 + 0.056 * math.cos(a), 0.056 * math.sin(a), z) for a in [TAU * k / 8 for k in range(9)]], 0.019, RED if z != 0.365 else CREAM, around=5, steps=1))
    body = made("Fork", parts)
    band = [dye(rope([(-0.20, 0.02, 0.365), (-0.13, 0.62, 0.37), (0, 1.0, 0.37), (0.13, 0.62, 0.37), (0.20, 0.02, 0.365)], [0.030, 0.040, 0.075, 0.040, 0.030], RED, around=8, steps=6), lambda p, n, c: mix(c, CREAM, 1.0 * (abs(p.y % 0.25 - 0.12) < 0.035)))]
    made("Band", band, (0, 0, 0), body)


def scarfring():
    """A knitted scarf lying round in a ring, radius 1 m, 0.42 m high, both ends fly behind; the origin on the snow in the middle."""
    def band(u, v):
        a = TAU * 1.12 * u
        r = 1.0 + 0.10 * u + 0.035 * math.sin(9 * a) + 0.05 * math.sin(math.pi * v)
        return r * math.cos(a), r * math.sin(a), 0.34 + 0.42 * (v - 0.5) + 0.05 * math.sin(5 * a)
    knit = sheet("band", band, 96, 7, look(RED), both=True)

    def wool(p, n, c):
        a = math.atan2(p.y, p.x)
        c = mix(c, CREAM, 1.0 if abs((a * 8 / TAU) % 1 - 0.5) < 0.11 else 0.0)
        return mix(c, DARK, 0.45 * smooth(0.55, 1.0, abs(math.sin(46 * p.z))) + 0.25 * smooth(0.45, 0.10, p.z))
    parts = [dye(knit, wool)]
    for u in (0.0, 1.0):
        for k in range(6):
            x, y, z = band(u, (k + 0.5) / 6)
            a = TAU * 1.12 * u + (-1 if u == 0 else 1) * 0.12
            parts.append(rope([(x, y, z), (1.05 * math.hypot(x, y) * math.cos(a), 1.05 * math.hypot(x, y) * math.sin(a), z - 0.03)], 0.026, RED if k % 2 else CREAM, around=5, steps=2))
    made("Scarf", parts)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (slingshot, scarfring):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
