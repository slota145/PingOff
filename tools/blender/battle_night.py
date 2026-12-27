"""Snowball battle, things of the vampire, the viking and the bee: assets/models/battle/<name>.glb, made like those of battle_props.py.
tools/blender/build.sh battle_night.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import GOLD, GOLD_DARK, SNOW, TAU, ball, dye, look, lumpy, made, mix, ring, rope, sheet, slab, smooth, snow_shade, stick, turned, unit  # noqa: E402,F401

WING, WING_DARK, PINK = "#8f7cd6", "#5f4da6", "#ffb3cb"


def snowbat():
    """A round bat of snow, 0.8 m wide, looks to -Y, the wings flat to the eyes; the origin in the middle."""
    parts = [lumpy(0.17, 14, 9, 4, 0.05)]
    for s in (-1, 1):
        wing = [(0.10, 0.10), (0.24, 0.23), (0.41, 0.19), (0.38, 0.02), (0.31, 0.05), (0.26, -0.09), (0.19, -0.02), (0.12, -0.09)]
        wing = [(s * x, z) for x, z in wing][::s]
        parts.append(dye(slab(wing, 0.005, 0.045, WING, "soft", 0.012), lambda p, n, c: mix(c, WING_DARK, 0.75 * smooth(0.10, 0.20, abs(math.sin(15 * abs(p.x) + 5 * p.z))) * (abs(p.x) > 0.2) * 0.6)))
        parts.append(rope([(s * 0.11, 0.02, 0.10), (s * 0.24, 0.02, 0.235), (s * 0.42, 0.02, 0.19)], 0.017, WING_DARK, around=5, steps=2))
        parts.append(dye(ball((s * 0.095, 0.0, 0.175), (0.055, 0.035, 0.085), WING, around=8, rings=6, rot=(0, s * 0.35, 0))))
        parts.append(ball((s * 0.092, -0.028, 0.175), (0.028, 0.016, 0.052), PINK, around=6, rings=4, rot=(0, s * 0.35, 0)))
        parts.append(ball((s * 0.066, -0.150, 0.035), (0.032, 0.020, 0.040), "#2b2c38", "shine", 8, 5))
        parts.append(ball((s * 0.066 + 0.010, -0.168, 0.050), (0.011, 0.007, 0.013), "#ffffff", "glow", 6, 4))
        parts.append(ball((s * 0.115, -0.128, -0.015), (0.026, 0.012, 0.017), PINK, around=6, rings=3, rot=(0, 0, s * 0.7)))
        parts.append(stick((s * 0.026, -0.160, -0.040), (s * 0.026, -0.166, -0.078), 0.011, "#ffffff", around=5, end=0.002))
    parts.append(rope([(-0.050, -0.158, -0.030), (0, -0.166, -0.046), (0.050, -0.158, -0.030)], 0.008, "#4a3f6e", around=5, steps=2))
    made("Bat", parts)


def snowshield():
    """A round wooden shield with an iron rim and snow on it, 1 m wide, lying flat, its face up; the origin in the middle."""
    face = turned([(0.40, -0.05), (0.43, 0.0), (0.42, 0.035), (0.28, 0.085), (0.13, 0.115), (0.02, 0.12)], (0, 0, 0), SNOW, around=48, sharp=60)

    def painted(p, n, c):  # planks, and snow on two sides, so that one sees it turn
        plank = math.floor(p.x / 0.15 + 0.5)
        gap = abs(p.x / 0.15 + 0.5 - plank - 0.5)
        wood = mix("#a8693a" if plank % 2 else "#c4834b", "#6d3f20", smooth(0.40, 0.49, gap))
        c = mix(wood, c, smooth(0.30, 0.36, p.y * 0.95 + 0.25 * p.x + 0.03 * math.sin(p.x * 40)) + smooth(0.34, 0.39, -p.y - 0.2 * p.x))
        return mix(c, "#7f9cc8", 0.5 * max(0.0, -n.z))
    parts = [dye(face, painted), ring((0, 0, 0.0), 0.44, 0.045, "#8894a6", count=26, around=6), ring((0, 0, 0.010), 0.145, 0.022, "#6f7b8e", "shine", 14, 5),
             ball((0, 0, 0.095), (0.125, 0.125, 0.095), "#a9b5c6", "shine", 14, 7)]
    parts[1] = dye(parts[1], lambda p, n, c: mix(c, "#c3cddb", 0.6 * max(0.0, n.z)))
    for x, y, s in ((-0.10, 0.36, 0.10), (0.08, 0.38, 0.12), (0.24, 0.31, 0.09), (0.05, -0.39, 0.09), (-0.12, -0.37, 0.07)):
        parts.append(ball((x, y, 0.05), (s, s * 0.7, 0.05), SNOW, around=9, rings=6))
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        parts.append(ball((0.44 * math.cos(a), 0.44 * math.sin(a), 0.036), (0.030, 0.030, 0.022), "#e6edf5", "shine", 7, 4))
    made("Shield", parts)


def honeyball():
    """A snowball dipped in honey: it still drips. Radius 0.2 m, origin in the middle."""
    r = 0.20

    def drip(a):
        return 0.12 - 0.58 * max(0.0, math.sin(3 * a + 0.6)) ** 1.3 - 0.30 * max(0.0, math.sin(5 * a + 2.0)) ** 2

    def honey(u, v):
        a = TAU * u
        t = math.acos(1.0 - v * (1.0 - drip(a)))
        q = r * (1.10 + 0.05 * smooth(0.80, 0.94, v)) if v < 0.99 else r * 0.97
        return q * math.sin(t) * math.cos(a), q * math.sin(t) * math.sin(a), q * math.cos(t)
    coat = dye(sheet("honey", honey, 45, 9, look("#ffb01f", "shine"), closed=True), lambda p, n, c: mix(mix(c, "#ffe07a", 0.8 * max(0.0, n.z) ** 2), "#e07f0c", 0.75 * smooth(0.05, -0.13, p.z)))
    made("Ball", [lumpy(r, 14, 9, 6, 0.06), coat, ball((-0.07, -0.07, 0.20), (0.035, 0.022, 0.012), "#fff6cf", "glow", 7, 4, (0.35, -0.3, 0.6))])


def beelet():
    """A small friendly bee, 0.45 m long, looks to -Y; the origin in the middle."""
    body = ball((0, 0.02, 0), (0.155, 0.215, 0.150), "#ffd042", around=16, rings=20)
    parts = [dye(body, lambda p, n, c: mix(mix(c, "#4a3527", 1.0 if 0.0 < p.y < 0.065 or 0.125 < p.y < 0.185 else 0.0), "#e2872a", 0.35 * max(0.0, -n.z)))]
    parts.append(ball((0, 0.235, 0), (0.030, 0.045, 0.030), "#4a3527", around=7, rings=5))
    for s in (-1, 1):
        parts.append(ball((s * 0.065, -0.150, 0.045), (0.034, 0.026, 0.044), "#2b2c38", "shine", 8, 5))
        parts.append(ball((s * 0.065 + 0.010, -0.172, 0.062), (0.012, 0.008, 0.014), "#ffffff", "glow", 6, 4))
        parts.append(ball((s * 0.110, -0.125, -0.005), (0.026, 0.016, 0.018), "#ff9aa0", around=6, rings=3, rot=(0, 0, s * 0.7)))
        parts.append(rope([(s * 0.045, -0.10, 0.13), (s * 0.065, -0.14, 0.20), (s * 0.085, -0.19, 0.225)], 0.010, "#4a3527", around=5, steps=2))
        parts.append(ball((s * 0.088, -0.195, 0.228), 0.022, "#4a3527", around=6, rings=4))
        for long, back in ((0.150, 0.25), (0.105, 0.75)):
            at = (s * (0.05 + long * math.cos(back)), 0.03 + long * math.sin(back), 0.165)
            parts.append(ball(at, (long, 0.062, 0.012), "#dff4ff", "shine", 10, 5, (0, -s * 0.30, s * back)))
    parts.append(rope([(-0.030, -0.178, -0.020), (0, -0.186, -0.034), (0.030, -0.178, -0.020)], 0.008, "#6e4630", around=5, steps=2))
    made("Bee", parts)


def longship():
    """A boat for one viking: 2.5 m long, 1.2 m wide, the dragon looks to -Y, he stands on the deck 0.22 m high. OarL and OarR turn round z."""
    wood, dark, light = "#a8693a", "#6e4024", "#d39a5f"

    def hull(u, v):
        t, f = u * 2 - 1, (v - 0.5) * math.pi
        wide = 0.58 * max(0.0, 1 - abs(t) ** 2.6) ** 0.62 + 0.02
        top, low = 0.44 + 0.34 * abs(t) ** 2.4, 0.02 + 0.34 * abs(t) ** 3
        return wide * math.copysign(abs(math.sin(f)) ** 0.8, math.sin(f)), 1.08 * t, top - (top - low) * max(0.0, math.cos(f)) ** 0.75
    boards = sheet("hull", hull, 22, 14, look(wood), both=True)
    parts = [dye(boards, lambda p, n, c: mix(mix(c, dark, 0.55 * smooth(0.75, 0.98, abs(math.sin(24 * p.z)))), light, 0.35 * max(0.0, n.z)))]
    for s in (0.0, 1.0):
        parts.append(rope([hull(u, s) for u in np.linspace(0.01, 0.99, 13)], 0.034, light, around=6, steps=2))
    outline = [(0.50 * math.cos(a), 0.86 * math.sin(a)) for a in np.linspace(0, TAU, 20, endpoint=False)]
    parts.append(dye(sheet("deck", lambda u, v: (outline[round(u * 20) % 20][0] * v, outline[round(u * 20) % 20][1] * v, 0.20), 20, 2, look(light), closed=True, both=True), lambda p, n, c: mix(c, dark, 0.5 * (abs(math.sin(16 * p.x)) > 0.93))))
    neck = [(0, -0.98, 0.45), (0, -1.16, 0.80), (0, -1.14, 1.14), (0, -1.24, 1.32)]  # the dragon
    parts.append(dye(rope(neck, [0.11, 0.10, 0.09, 0.10], "#4fae6a", around=10, steps=5), lambda p, n, c: mix(c, "#f3e2a4", smooth(0.25, 0.7, -n.y))))
    parts += [ball((0, -1.27, 1.36), (0.135, 0.165, 0.130), "#4fae6a", around=12, rings=8), ball((0, -1.42, 1.32), (0.100, 0.130, 0.080), "#6cc584", around=10, rings=7),
              rope([(-0.085, -1.44, 1.29), (0, -1.545, 1.30), (0.085, -1.44, 1.29)], 0.010, "#2f6b45", around=5, steps=3), ball((0.05, -1.50, 1.255), (0.030, 0.012, 0.045), "#ff7f96", around=6, rings=4)]
    for s in (-1, 1):
        parts += [ball((s * 0.085, -1.34, 1.45), (0.052, 0.050, 0.060), "#ffffff", "shine", 9, 6), ball((s * 0.090, -1.385, 1.455), (0.026, 0.018, 0.034), "#2b2c38", "shine", 7, 5),
                  ball((s * 0.040, -1.535, 1.355), 0.014, "#2f6b45", around=5, rings=3), stick((s * 0.07, -1.20, 1.44), (s * 0.13, -1.10, 1.62), 0.034, "#f6e7c2", around=7, end=0.006)]
    for k, (y, z) in enumerate(((-1.08, 1.36), (-1.02, 1.18), (-1.04, 0.98), (-1.02, 0.78))):
        parts.append(ball((0, y, z), (0.022, 0.065, 0.060), "#e5484d", around=6, rings=5, rot=(0.6, 0, 0)))
    curl = [(0, 1.00, 0.55), (0, 1.20, 0.82), (0, 1.22, 1.12), (0, 1.05, 1.26), (0, 0.93, 1.14), (0, 1.03, 1.05)]
    parts.append(dye(rope(curl, [0.09, 0.075, 0.065, 0.055, 0.045, 0.03], "#4fae6a", around=8, steps=4), lambda p, n, c: mix(c, "#2f8a50", 0.5 * max(0.0, n.y))))
    for s in (-1, 1):
        for k, y in enumerate((-0.52, 0.0, 0.52)):  # shields on the sides
            x = s * (0.585 + 0.02 - 0.16 * (y / 0.52) ** 2 * 0.55)
            m = "#e5484d" if (k + (s > 0)) % 2 else "#3f86d8"
            for r, h, c in ((0.185, 0.030, light), (0.155, 0.040, m), (0.075, 0.050, "#fff6e0"), (0.040, 0.065, GOLD)):
                parts.append(stick((x, y, 0.40), (x + s * h, y, 0.41), r, c, around=14))
    body = made("Boat", parts)
    for s, name in ((1, "OarL"), (-1, "OarR")):
        oar = []
        for y in (-0.26, 0.26):
            oar += [stick((s * 0.45, y, 0.52), (s * 1.02, y + 0.10, 0.10), 0.022, light, around=6), ball((s * 1.06, y + 0.107, 0.07), (0.12, 0.055, 0.030), "#e5484d", around=8, rings=5, rot=(0, 0.6 * s, 0))]
        made(name, oar, (s * 0.55, 0, 0.45), body)


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for piece in (snowbat, snowshield, honeyball, beelet, longship):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("battle/" + piece.__name__)
