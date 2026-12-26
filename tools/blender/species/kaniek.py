"""Kaniek, the player's first penguin (docs/references/penguin_kaniek.jpg). A good example for the others."""
import math

import numpy as np

from penguin_base import tuft
from shapes import blob, material, sheet, tube


def scarf(p):
    wool = material("scarf", "#d9433f", 0.9)
    fold = material("fold", "#b93333", 0.9)
    z = 0.945 - p.body_z  # between the head and the body
    ring = [(0.350 * math.sin(a), -0.325 * math.cos(a), z + 0.02 * math.cos(2 * a) - 0.025 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
    p.add("Body", tube("scarf", ring, 0.082, wool, around=14, closed=True, wide=0.85),
          tube("fold", [(x * 1.20, y * 1.20, h - 0.012) for x, y, h in ring], 0.011, fold, around=6, closed=True))
    knot = (0.13, -0.385, z - 0.02)
    p.add("Body", blob("knot", (0.090, 0.060, 0.092), knot, wool))

    def end(u, v):  # a flat end, a little wider at the bottom
        a = 2 * math.pi * u
        c, s = math.cos(a), math.sin(a)
        wide = 0.070 + 0.018 * v
        return (math.copysign(abs(c) ** 0.55, c) * wide + 0.015 * v, math.copysign(abs(s) ** 0.8, s) * 0.024 - 0.055 * math.sin(math.pi * 0.62 * v), -0.30 * v)
    p.sway("Scarf", "Body", knot, [sheet("end", end, 16, 8, wool, closed=True, caps=True)])


def dress(p):
    tuft(p, p.s["back"])
    scarf(p)


SPECIES = {"kaniek": dict(dress=dress)}
