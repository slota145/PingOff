"""The great mech of the heroes, 24 m tall (docs/references/robot_mech.jpg), built of the five robots: the plane is its back with the wings, the gorilla its chest and arms,
the rhino one leg, the shark the other, the tiger its helmet and the sword of light. And the cabin in its chest where the five heroes sit.
Every part stands where it belongs, with its joint as the pivot; scripts/world/hero/robots/mech.gd moves them. The ground is at 0, F(x, up, ahead) as in hero_robots.py.
A = the side at -x (rhino, sword), B = the side at +x (shark).

    tools/blender/build.sh "hero_mech.py" """
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hero_robots import (AMBER, AMBER_HOT, AMBER_LOW, BLACK, BLUE, BLUE_LOW, CYAN, DARK, F, GREEN, GREEN_HIGH, GREEN_LOW, GREY, INK, INK_HIGH, INK_LOW, LAMP, LIGHT,  # noqa: E402
                         ORANGE, RED, RED_HIGH, RED_LOW, STEEL, STEEL_LOW, TEAL, TEAL_HIGH, TEAL_LOW, WHITE, WHITE_LOW, bar, box, joint, panel, tooth)
from city_kit import TAU, Mason, build  # noqa: E402

THINGS = {}


def thing(f):
    THINGS[f.__name__] = f
    return f


def loft(c, rows, color, caps=True, kind="soft", hole=()):
    """Armour with cut corners that runs upwards: rows = [(up, x, ahead, half width, half depth, cut), ...]; color = one or color(row, side):
    side 1 = front, 3 = towards -x, 5 = back, 7 = towards +x, the even ones are the cut corners between them."""
    rings = []
    for u, x, z, w, d, k in rows:
        rings.append([(x + w, u, z + d - k), (x + w - k, u, z + d), (x - w + k, u, z + d), (x - w, u, z + d - k), (x - w, u, z - d + k), (x - w + k, u, z - d), (x + w - k, u, z - d), (x + w, u, z - d + k)])
    mid = [(x, u, z) for u, x, z, *_ in rows]
    pick = lambda i, s: color(i, s) if callable(color) else color  # noqa: E731
    for i in range(len(rows) - 1):
        for s in range(8):
            if (i, s) in hole:
                continue
            t = (s + 1) % 8
            q = [rings[i][s], rings[i][t], rings[i + 1][t], rings[i + 1][s]]
            out = [sum(p[j] for p in q) / 4 - (mid[i][j] + mid[i + 1][j]) / 2 for j in (0, 1, 2)]
            out = F(out[0], out[1] * 0.3, out[2])
            for tri in ((0, 1, 2), (0, 2, 3)):
                c.face([F(*q[j]) for j in tri], pick(i, s), out=out, kind=kind)
    if caps:
        up = 1 if rows[-1][0] > rows[0][0] else -1
        c.face([F(*p) for p in rings[0]], pick(0, 0), out=F(0, -up, 0), kind=kind)
        c.face([F(*p) for p in rings[-1]], pick(len(rows) - 2, 0), out=F(0, up, 0), kind=kind)


def piston(c, a, b, r=0.16):
    """A hydraulic cylinder with its bright rod."""
    m = tuple((a[i] + b[i]) / 2 for i in range(3))
    c.stick(F(*a), F(*m), r, DARK, 7)
    c.stick(F(*m), F(*b), r * 0.58, "#f2f6fb", 7)


def plate(c, points, color, edge, thick=0.28):
    panel(c, points, thick, color, edge)


@thing
def mech():
    parts = []

    def part(name, at):
        c = Mason()
        parts.append((name, c, F(*at)))
        return c

    # --- the hips: the gorilla ---
    c = part("Hips", (0, 12.2, 0))
    loft(c, [(11.0, 0, 0, 1.15, 1.05, 0.35), (12.0, 0, 0, 2.3, 1.35, 0.45), (13.1, 0, 0, 2.1, 1.3, 0.4), (13.5, 0, 0, 1.5, 1.05, 0.35)], lambda i, s: [DARK, GREY, DARK][i])
    plate(c, [(-1.35, 13.2, 1.45), (1.35, 13.2, 1.45), (1.05, 11.5, 1.62), (0, 10.5, 1.5), (-1.05, 11.5, 1.62)], RED, RED_LOW, 0.4)
    plate(c, [(-0.55, 12.9, 1.72), (0.55, 12.9, 1.72), (0.35, 11.5, 1.86), (-0.35, 11.5, 1.86)], RED_HIGH, RED, 0.2)
    plate(c, [(-1.2, 13.2, -1.4), (1.2, 13.2, -1.4), (0.8, 11.0, -1.45), (-0.8, 11.0, -1.45)], RED_LOW, DARK, 0.3)
    for s in (-1, 1):
        plate(c, [(s * 1.45, 13.3, 1.35), (s * 2.75, 13.0, 0.9), (s * 2.95, 11.5, 0.9), (s * 1.75, 11.2, 1.5)], RED, RED_LOW, 0.34)
        plate(c, [(s * 2.72, 13.0, 0.85), (s * 2.72, 13.0, -0.85), (s * 3.05, 11.5, -0.8), (s * 3.05, 11.5, 0.85)], RED_LOW, DARK, 0.3)
        joint(c, (s * 2.0, 12.0, 0), 0.95, 1.5, DARK, LIGHT)
    bar(c, (-0.9, 13.42, 1.35), (0.9, 13.42, 1.35), 0.22, AMBER_HOT, "glow")

    # --- the belly: three rings that turn ---
    c = part("Belly", (0, 13.6, 0))
    for k in range(3):
        u = 13.45 + 0.72 * k
        loft(c, [(u, 0, 0, 1.35 + 0.22 * k, 0.95 + 0.14 * k, 0.4), (u + 0.18, 0, 0, 1.6 + 0.25 * k, 1.15 + 0.14 * k, 0.45), (u + 0.6, 0, 0, 1.65 + 0.28 * k, 1.18 + 0.15 * k, 0.45), (u + 0.72, 0, 0, 1.4 + 0.24 * k, 1.0 + 0.14 * k, 0.4)], lambda i, s: [BLACK, GREY if s == 1 else DARK, BLACK][i])
        for s in (-1, 1):
            plate(c, [(s * 0.12, u + 0.58, 1.3 + 0.15 * k), (s * (0.95 + 0.1 * k), u + 0.55, 1.28 + 0.15 * k), (s * (0.85 + 0.1 * k), u + 0.14, 1.28 + 0.15 * k), (s * 0.12, u + 0.1, 1.3 + 0.15 * k)], LIGHT if k == 1 else GREY, DARK, 0.18)
    for s in (-1, 1):
        piston(c, (s * 1.55, 13.5, 0.95), (s * 2.1, 15.8, 1.0), 0.2)
        piston(c, (s * 1.5, 13.5, -0.9), (s * 2.1, 15.8, -1.0), 0.2)

    # --- the chest: the gorilla; behind its two doors sits the cabin ---
    c = part("Chest", (0, 15.6, 0))
    loft(c, [(15.3, 0, 0, 1.9, 1.3, 0.5), (16.1, 0, 0, 3.1, 1.95, 0.7), (18.2, 0, -0.1, 3.7, 2.0, 0.7), (19.6, 0, -0.2, 3.2, 1.7, 0.6), (20.2, 0, -0.25, 2.0, 1.2, 0.5)], lambda i, s: [RED_LOW, DARK if s in (0, 1, 2) else RED, RED, DARK][i], hole=((1, 1), (2, 1)))  # open behind the doors
    plate(c, [(-2.0, 16.5, 2.15), (2.0, 16.5, 2.15), (1.3, 15.5, 1.75), (-1.3, 15.5, 1.75)], RED, RED_LOW, 0.4)
    plate(c, [(-0.65, 16.45, 2.42), (0.65, 16.45, 2.42), (0.4, 15.85, 2.25), (-0.4, 15.85, 2.25)], AMBER_LOW, DARK, 0.2)
    for s in (-1, 1):  # collar with lamps, ribs behind
        loft(c, [(19.2, s * 2.15, 0.75, 0.62, 0.95, 0.22), (20.5, s * 2.15, 0.55, 0.55, 0.85, 0.22), (20.8, s * 2.15, 0.45, 0.4, 0.6, 0.15)], lambda i, k: RED_HIGH if k == 1 else RED)
        for k in range(3):
            bar(c, (s * 1.85, 19.55 + 0.3 * k, 1.70 - 0.05 * k), (s * 2.45, 19.55 + 0.3 * k, 1.70 - 0.05 * k), 0.16, AMBER_HOT, "glow")
        plate(c, [(s * 2.9, 16.4, 1.5), (s * 3.65, 17.9, 1.3), (s * 3.75, 17.9, -1.3), (s * 3.1, 16.2, -1.4)], RED_LOW, DARK, 0.28)
        bar(c, (s * 2.1, 16.05, 2.02), (s * 2.75, 16.6, 1.95), 0.2, AMBER_HOT, "glow")
        joint(c, (s * 3.95, 18.4, -0.1), 1.05, 1.1, DARK, LIGHT)
    loft(c, [(20.0, 0, 0, 0.95, 0.9, 0.3), (20.9, 0, 0.05, 0.75, 0.75, 0.25)], DARK)

    c = part("Core", (0, 15.95, 2.35))  # the heart of light under the doors: from here comes the beam
    old = c.m
    from mathutils import Matrix
    c.m = Matrix.Translation(F(0, 16.0, 2.35)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    c.lathe([(0.0, 0.34), (0.30, 0.30), (0.42, 0.16), (0.44, 0.0)], "#fff3c4", 12, caps=False, kind="glow")
    c.lathe([(0.44, 0.26), (0.62, 0.22), (0.66, -0.1)], RED_LOW, 12, caps=False)
    c.m = old

    def door(name, s):
        c = part(name, (s * 3.35, 17.9, 1.7))
        plate(c, [(s * 0.08, 19.45, 1.75), (s * 2.2, 19.5, 1.65), (s * 3.4, 18.9, 1.45), (s * 3.55, 17.3, 1.75), (s * 2.5, 16.5, 2.25), (s * 0.08, 16.55, 2.4)], RED, RED_LOW, 0.36)
        plate(c, [(s * 0.35, 19.15, 1.98), (s * 2.1, 19.2, 1.90), (s * 2.95, 18.7, 1.78), (s * 2.9, 17.9, 1.95), (s * 0.35, 17.85, 2.20)], RED_HIGH, RED, 0.2)
        bar(c, (s * 0.06, 19.3, 2.0), (s * 0.06, 16.7, 2.5), 0.16, DARK)
        for k in range(2):
            joint(c, (s * 3.35, 17.3 + 1.2 * k, 1.62), 0.24, 0.5, DARK, LIGHT)
    door("DoorA", -1)
    door("DoorB", 1)
    c = part("Glass", (0, 17.9, 1.5))  # the window of the cabin
    for s in (-1, 1):
        bar(c, (s * 2.35, 16.7, 1.75), (s * 2.05, 19.35, 1.45), 0.26, GREY)
        bar(c, (s * 0.85, 16.7, 2.05), (s * 0.75, 19.4, 1.65), 0.14, GREY)
        bar(c, (0, 19.4, 1.6), (s * 2.15, 19.35, 1.45), 0.26, GREY)
        bar(c, (0, 16.7, 2.05), (s * 2.4, 16.7, 1.8), 0.26, GREY)

    # --- the helmet: the tiger ---
    c = part("Head", (0, 20.7, 0.1))
    ink = lambda i, s: INK if s in (1, 3, 7) else INK_LOW  # noqa: E731
    loft(c, [(20.75, 0, 0.1, 0.75, 0.85, 0.3), (21.3, 0, 0.1, 1.12, 1.2, 0.38), (22.5, 0, 0.05, 1.22, 1.28, 0.42), (23.3, 0, 0.0, 0.95, 1.0, 0.4), (23.6, 0, -0.05, 0.5, 0.6, 0.25)], ink)
    plate(c, [(-0.62, 21.7, 1.34), (0.62, 21.7, 1.34), (0.50, 20.95, 1.36), (0.25, 20.55, 1.25), (-0.25, 20.55, 1.25), (-0.50, 20.95, 1.36)], AMBER, AMBER_LOW, 0.3)
    plate(c, [(-0.16, 21.75, 1.56), (0.16, 21.75, 1.56), (0.24, 20.9, 1.58), (-0.24, 20.9, 1.58)], AMBER_HOT, AMBER_LOW, 0.16)
    panel(c, [(-1.0, 22.28, 1.22), (0, 22.02, 1.42), (1.0, 22.28, 1.22), (0.92, 21.88, 1.28), (0, 21.66, 1.46), (-0.92, 21.88, 1.28)][0:6], 0.2, "#e6ffff", CYAN, kind="glow")
    plate(c, [(-1.08, 22.66, 1.14), (0, 22.34, 1.46), (1.08, 22.66, 1.14), (0.75, 23.1, 0.95), (0, 23.1, 1.12), (-0.75, 23.1, 0.95)], INK_HIGH, INK_LOW, 0.24)
    plate(c, [(-0.22, 22.5, 1.56), (0.22, 22.5, 1.56), (0.12, 23.4, 1.05), (-0.12, 23.4, 1.05)], AMBER, AMBER_LOW, 0.14)
    for s in (-1, 1):
        for k in range(3):
            bar(c, (s * 0.36, 22.72 + 0.24 * k, 1.28 - 0.18 * k), (s * (0.95 - 0.08 * k), 22.95 + 0.2 * k, 0.86 - 0.22 * k), 0.13, AMBER_HOT, "glow")
            bar(c, (s * 1.24, 22.4 - 0.34 * k, 0.55), (s * 1.24, 22.2 - 0.34 * k, -0.35), 0.13, AMBER, tall=0.16)
        plate(c, [(s * 0.55, 23.05, 0.25), (s * 1.12, 22.7, 0.2), (s * 1.02, 24.05, 0.05)], INK, INK_LOW, 0.3)  # the ears
        plate(c, [(s * 0.68, 23.1, 0.44), (s * 1.02, 22.9, 0.40), (s * 0.97, 23.7, 0.24)], AMBER_HOT, AMBER, 0.1)
        joint(c, (s * 1.25, 21.7, 0.0), 0.42, 0.34, INK_HIGH, AMBER)
        plate(c, [(s * 1.16, 21.6, 0.9), (s * 0.72, 21.35, 1.3), (s * 0.55, 20.6, 1.1), (s * 1.0, 20.9, 0.5)], INK_HIGH, INK_LOW, 0.2)

    # --- the back: the plane ---
    c = part("Pack", (0, 18.0, -2.0))
    loft(c, [(14.6, 0, -2.3, 0.7, 0.45, 0.2), (15.8, 0, -2.6, 1.2, 0.85, 0.3), (19.4, 0, -2.7, 1.25, 0.95, 0.35), (20.9, 0, -2.5, 0.7, 0.6, 0.25), (22.0, 0, -2.25, 0.25, 0.25, 0.1)], lambda i, s: [DARK, GREY if s == 5 else DARK, BLUE if s == 5 else GREY, DARK][i])
    plate(c, [(-0.4, 18.9, -3.72), (0.4, 18.9, -3.72), (0.28, 17.5, -3.68), (-0.28, 17.5, -3.68)], CYAN, BLUE_LOW, 0.1)
    for s in (-1, 1):
        loft(c, [(15.6, s * 2.1, -2.7, 0.68, 0.72, 0.28), (16.2, s * 2.1, -2.7, 0.92, 0.95, 0.36), (19.8, s * 2.1, -2.6, 0.9, 0.9, 0.35), (20.9, s * 2.1, -2.4, 0.6, 0.55, 0.2)], lambda i, k: [BLACK, DARK if k != 5 else GREY, BLUE_LOW][i])
        for k in range(4):
            bar(c, (s * 1.5, 19.3 - 0.5 * k, -3.62), (s * 2.7, 19.3 - 0.5 * k, -3.62), 0.16, LIGHT if k % 2 else BLUE)
        bar(c, (s * 1.45, 17.1, -3.68), (s * 2.75, 17.1, -3.68), 0.3, ORANGE)
        old = c.m
        c.m = Matrix.Translation(F(s * 2.1, 14.9, -2.75))
        c.lathe([(0.0, 0.25), (0.55, 0.22), (0.58, 0.0)], "#c9ffff", 12, caps=False, kind="glow")
        c.lathe([(0.58, 0.05), (0.78, 0.0), (0.86, 0.35), (0.80, 0.9)], ORANGE, 12, caps=False)
        c.m = old

    def wing(name, s):
        c = part(name, (s * 2.7, 18.6, -2.7))
        x = lambda v: s * v  # noqa: E731
        plate(c, [(x(2.4), 19.5, -2.5), (x(5.9), 18.9, -2.9), (x(6.1), 16.9, -3.2), (x(2.5), 17.1, -2.8)], BLUE_LOW, DARK, 0.42)
        plate(c, [(x(2.6), 19.3, -2.78), (x(5.7), 18.75, -3.16), (x(5.9), 17.9, -3.28), (x(2.7), 18.3, -2.96)], BLUE, BLUE_LOW, 0.16)
        joint(c, (x(2.8), 18.5, -2.7), 0.5, 0.6, GREY, LIGHT)
        for k in range(2):
            bar(c, (x(3.5 + 1.1 * k), 17.1, -3.4), (x(3.4 + 1.1 * k), 19.0, -3.2), 0.1, LIGHT)
    wing("WingA", -1)
    wing("WingB", 1)

    def tip(name, s):
        c = part(name, (s * 5.9, 18.4, -3.0))
        x = lambda v: s * v  # noqa: E731
        plate(c, [(x(5.7), 18.9, -2.95), (x(9.6), 17.6, -3.5), (x(9.9), 15.9, -3.8), (x(9.0), 15.6, -3.8), (x(5.9), 16.9, -3.25)], GREY, DARK, 0.3)
        plate(c, [(x(5.9), 18.7, -3.14), (x(9.3), 17.5, -3.66), (x(9.4), 16.9, -3.76), (x(6.0), 17.9, -3.28)], BLUE, BLUE_LOW, 0.14)
        plate(c, [(x(9.35), 17.75, -3.5), (x(9.85), 17.45, -3.55), (x(10.1), 15.6, -3.85), (x(9.65), 15.6, -3.85)], ORANGE, AMBER_LOW, 0.42)
        bar(c, (x(7.0), 16.35, -3.55), (x(7.2), 18.2, -3.4), 0.1, LIGHT)
    tip("TipA", -1)
    tip("TipB", 1)

    def fin(name, s):
        c = part(name, (s * 2.6, 20.2, -2.6))
        x = lambda v: s * v  # noqa: E731
        plate(c, [(x(2.35), 20.0, -1.9), (x(2.7), 20.0, -3.5), (x(4.0), 24.6, -4.0), (x(3.75), 24.7, -3.1)], BLUE, BLUE_LOW, 0.3)
        plate(c, [(x(3.55), 23.9, -2.95), (x(3.85), 23.9, -3.95), (x(4.1), 25.1, -4.1), (x(3.85), 25.2, -3.3)], ORANGE, AMBER_LOW, 0.36)
    fin("FinA", -1)
    fin("FinB", 1)

    # --- the arms: the gorilla ---
    for name, s in (("A", -1), ("B", 1)):
        x = lambda v, s=s: s * v  # noqa: E731
        c = part("Shoulder" + name, (x(4.3), 18.5, -0.1))
        loft(c, [(17.2, x(5.35), -0.1, 1.05, 1.45, 0.4), (18.0, x(5.3), -0.1, 1.5, 1.95, 0.55), (19.4, x(5.1), -0.1, 1.45, 1.85, 0.6), (20.3, x(4.75), -0.1, 0.9, 1.2, 0.45)], lambda i, k: [RED_LOW, RED_HIGH if k in (1, 2, 0) else RED, RED][i])
        plate(c, [(x(6.5), 19.3, 1.1), (x(6.95), 18.0, 1.2), (x(6.95), 18.0, -1.3), (x(6.5), 19.3, -1.2)], RED_HIGH, RED_LOW, 0.3)
        for k in range(2):
            bar(c, (x(4.55 + 0.75 * k), 18.95, 1.9), (x(4.55 + 0.75 * k), 18.25, 2.0), 0.28, LIGHT)
        bar(c, (x(4.3), 17.75, 1.75), (x(6.2), 17.75, 1.75), 0.16, AMBER_HOT, "glow")

        c = part("Upper" + name, (x(5.0), 18.0, -0.1))  # to the elbow at 13.9
        loft(c, [(17.9, x(5.2), -0.1, 0.8, 0.85, 0.3), (16.6, x(5.3), -0.1, 0.95, 1.05, 0.35), (15.0, x(5.35), -0.1, 0.85, 0.95, 0.3), (14.3, x(5.4), -0.1, 0.6, 0.7, 0.25)], lambda i, k: [DARK, GREY if k in (1, 3, 5, 7) else DARK, DARK][i])
        plate(c, [(x(4.75), 16.7, 1.0), (x(5.85), 16.7, 1.0), (x(5.75), 15.2, 0.95), (x(4.9), 15.2, 0.95)], LIGHT, GREY, 0.24)
        piston(c, (x(6.3), 17.0, 0.35), (x(6.15), 14.2, 0.35), 0.2)
        piston(c, (x(6.3), 17.0, -0.55), (x(6.15), 14.2, -0.5), 0.2)

        c = part("Fore" + name, (x(5.4), 13.9, -0.1))  # to the wrist at 10.0
        joint(c, (x(5.4), 13.9, -0.1), 0.78, 1.7, DARK, LIGHT)
        loft(c, [(13.6, x(5.45), -0.05, 0.8, 0.85, 0.3), (12.9, x(5.55), 0.0, 1.25, 1.35, 0.45), (11.2, x(5.6), 0.05, 1.3, 1.4, 0.45), (10.3, x(5.6), 0.05, 0.95, 1.05, 0.35)], lambda i, k: [RED_LOW, RED_HIGH if k in (0, 1, 2) else RED, RED_LOW][i])
        plate(c, [(x(6.85), 13.0, 0.95), (x(6.95), 13.9, 0.0), (x(6.95), 13.9, -0.5), (x(6.95), 11.2, -1.0), (x(7.0), 10.6, 0.0), (x(6.95), 11.2, 1.0)], RED, RED_LOW, 0.3)
        bar(c, (x(5.55), 12.6, 1.44), (x(5.55), 11.4, 1.5), 0.5, AMBER_HOT, "glow", tall=0.16)
        bar(c, (x(7.17), 12.5, 0.0), (x(7.17), 11.3, 0.0), 0.16, LAMP, "glow", tall=0.45)

        c = part("Hand" + name, (x(5.6), 10.1, 0.0))  # a fist
        joint(c, (x(5.6), 10.05, 0.0), 0.5, 1.3, BLACK, LIGHT)
        box(c, (x(5.6), 9.2, 0.0), (1.35, 1.35, 1.6), DARK, 0.15)
        plate(c, [(x(6.35), 9.85, 0.75), (x(6.35), 9.85, -0.75), (x(6.4), 8.75, -0.7), (x(6.4), 8.75, 0.75)], RED, RED_LOW, 0.22)
        for k in range(4):
            z = 0.63 - 0.42 * k
            box(c, (x(5.95), 8.45, z), (0.85, 0.5, 0.38), GREY, 0.08)
            box(c, (x(5.1), 8.55, z), (0.6, 0.62, 0.38), LIGHT, 0.08)
        box(c, (x(4.95), 9.25, 0.95), (0.5, 0.95, 0.42), GREY, 0.08)

    # --- the sword of light: the tiger; it runs ahead through the fist ---
    c = part("Sword", (-5.55, 8.95, 0.0))
    at = (-5.45, 8.95)
    c.stick(F(*at, -1.5), F(*at, 1.5), 0.24, INK_LOW, 8)
    for k in range(4):
        joint_z = -1.2 + 0.3 * k
        box(c, (*at, joint_z), (0.6, 0.6, 0.12), AMBER_LOW, 0.0)
    box(c, (*at, -1.6), (0.7, 0.7, 0.4), AMBER, 0.12)
    for s in (-1, 1):
        plate(c, [(at[0], at[1] + s * 0.2, 1.3), (at[0], at[1] + s * 1.7, 1.9), (at[0], at[1] + s * 1.5, 2.5), (at[0], at[1] + s * 0.3, 2.3)], AMBER, AMBER_LOW, 0.55)
    box(c, (*at, 1.85), (0.8, 1.1, 1.0), INK, 0.15)
    c = part("Blade", (-5.45, 8.95, 2.3))
    for w, t, col, kind in ((0.95, 0.30, AMBER_HOT, "glow"), (0.45, 0.38, "#fffbe2", "glow")):
        ring = lambda z, k: [(at[0], at[1] + w * k, z), (at[0] + t * k, at[1], z), (at[0], at[1] - w * k, z), (at[0] - t * k, at[1], z)]  # noqa: E731
        rows = [ring(2.3, 1.0), ring(11.4, 0.86), ring(13.6, 0.02)]
        for i in range(2):
            for k in range(4):
                m = (k + 1) % 4
                q = [rows[i][k], rows[i][m], rows[i + 1][m], rows[i + 1][k]]
                out = F((q[0][0] + q[1][0]) / 2 - at[0], (q[0][1] + q[1][1]) / 2 - at[1], 0.05)
                c.face([F(*p) for p in q], col, out=out, kind=kind)

    # --- the thighs ---
    for name, s in (("A", -1), ("B", 1)):
        x = lambda v, s=s: s * v  # noqa: E731
        c = part("Thigh" + name, (x(2.3), 12.0, 0.0))  # to the knee at 7.1
        loft(c, [(11.9, x(2.4), 0, 0.8, 0.9, 0.3), (11.0, x(2.45), 0, 1.15, 1.25, 0.4), (9.0, x(2.5), 0, 1.05, 1.15, 0.4), (7.8, x(2.5), 0, 0.75, 0.85, 0.3)], lambda i, k: [DARK, LIGHT if k in (0, 1, 2) else GREY, GREY][i])
        plate(c, [(x(1.7), 11.2, 1.25), (x(3.2), 11.2, 1.25), (x(3.0), 8.7, 1.25), (x(1.95), 8.7, 1.25)], "#dfe6ef", GREY, 0.3)
        for k in range(2):
            bar(c, (x(1.95 + 0.1 * k), 10.3 - 0.5 * k, 1.44), (x(3.0 - 0.05 * k), 10.3 - 0.5 * k, 1.44), 0.12, DARK)
        piston(c, (x(3.6), 11.2, -0.2), (x(3.35), 7.6, -0.3), 0.22)
        piston(c, (x(2.5), 11.0, -1.3), (x(2.5), 7.5, -0.95), 0.26)

    # --- one shin is the rhino: its head is the knee, its horn stands ahead ---
    c = part("ShinA", (-2.5, 7.1, 0.0))
    joint(c, (-2.5, 7.1, 0.0), 0.85, 1.9, DARK, LIGHT)
    loft(c, [(6.9, -2.55, 0.1, 0.95, 1.0, 0.3), (6.0, -2.55, 0.1, 1.35, 1.45, 0.45), (3.6, -2.55, 0.0, 1.3, 1.35, 0.45), (2.3, -2.55, 0.0, 0.85, 0.95, 0.3)], lambda i, k: [GREEN_LOW, GREEN if k != 1 else GREEN_HIGH, GREEN_LOW][i])
    loft(c, [(8.1, -2.55, 1.35, 0.75, 0.45, 0.25), (7.3, -2.55, 1.6, 1.15, 0.75, 0.35), (6.0, -2.55, 1.85, 0.95, 0.75, 0.3), (5.2, -2.55, 1.75, 0.55, 0.45, 0.2)], lambda i, k: [GREEN, GREEN_HIGH if k == 1 else GREEN, GREEN_LOW][i])
    for a, b, r0, r1 in (((-2.55, 7.0, 2.2), (-2.55, 7.7, 3.1), 0.5, 0.36), ((-2.55, 7.7, 3.1), (-2.55, 8.9, 3.7), 0.36, 0.03)):  # the horn
        from mathutils import Vector
        p, q = Vector(F(*a)), Vector(F(*b))
        d = (q - p).normalized()
        u = d.cross(Vector((1, 0, 0))).normalized()
        v = Vector((1, 0, 0))
        n = 8
        R = lambda o, r, k: o + (u * math.cos(TAU * k / n) + v * math.sin(TAU * k / n)) * r  # noqa: E731
        for k in range(n):
            f = [R(p, r0, k), R(p, r0, k + 1), R(q, r1, k + 1), R(q, r1, k)]
            c.face([tuple(t) for t in f], STEEL if k % 2 else STEEL_LOW, out=tuple((f[0] + f[1]) / 2 - p))
    for s in (-1, 1):
        panel(c, [(-2.55 + s * 0.55, 7.0, 2.42), (-2.55 + s * 1.05, 7.25, 2.12), (-2.55 + s * 1.0, 6.95, 2.2), (-2.55 + s * 0.6, 6.75, 2.5)], 0.12, LAMP, LAMP, kind="glow")
        plate(c, [(-2.55 + s * 0.8, 7.9, 1.3), (-2.55 + s * 1.45, 8.3, 0.9), (-2.55 + s * 1.15, 7.3, 0.95)], GREEN_LOW, DARK, 0.22)  # ears
        plate(c, [(-2.55 + s * 1.5, 6.3, 0.9), (-2.55 + s * 1.5, 6.3, -0.9), (-2.55 + s * 1.5, 3.5, -0.8), (-2.55 + s * 1.5, 3.5, 0.8)], GREEN, GREEN_LOW, 0.34)
        joint(c, (-2.55 + s * 1.62, 5.0, 0.0), 0.55, 0.2, GREEN_LOW, STEEL)
    for k in range(3):
        plate(c, [(-3.3, 5.0 - 0.75 * k, 1.56), (-1.8, 5.0 - 0.75 * k, 1.56), (-1.9, 4.45 - 0.75 * k, 1.54), (-3.2, 4.45 - 0.75 * k, 1.54)], GREEN_HIGH if k == 1 else GREEN, GREEN_LOW, 0.26)
    plate(c, [(-3.3, 6.2, -1.45), (-1.8, 6.2, -1.45), (-2.0, 3.0, -1.35), (-3.1, 3.0, -1.35)], GREEN_LOW, DARK, 0.3)
    c = part("FootA", (-2.55, 1.9, 0.0))
    joint(c, (-2.55, 1.9, 0.0), 0.62, 1.9, DARK, LIGHT)
    loft(c, [(0.0, -2.55, 0.5, 1.6, 2.2, 0.6), (0.7, -2.55, 0.5, 1.6, 2.15, 0.6), (1.5, -2.55, 0.15, 1.3, 1.5, 0.5), (2.2, -2.55, 0.0, 0.95, 1.0, 0.35)], lambda i, k: [GREEN_LOW, GREEN, GREEN_HIGH if k == 1 else GREEN][i])
    for k in (-1, 0, 1):
        box(c, (-2.55 + k * 0.98, 0.45, 2.65 - 0.15 * abs(k)), (0.86, 0.9, 0.8), STEEL if k else LIGHT, 0.18)

    # --- the other is the shark: its nose stands up over the knee ---
    c = part("ShinB", (2.5, 7.1, 0.0))
    joint(c, (2.5, 7.1, 0.0), 0.85, 1.9, DARK, LIGHT)
    loft(c, [(2.3, 2.55, 0.0, 0.85, 0.95, 0.35), (3.4, 2.55, 0.1, 1.2, 1.35, 0.5), (5.6, 2.55, 0.2, 1.35, 1.5, 0.6), (6.9, 2.55, 0.1, 0.95, 1.0, 0.35)], lambda i, k: [TEAL_LOW, TEAL_LOW if k in (4, 5, 6) else TEAL, TEAL][i])
    loft(c, [(4.0, 2.55, 1.2, 1.0, 0.7, 0.35), (6.0, 2.55, 1.45, 1.15, 0.85, 0.42), (7.6, 2.55, 1.55, 0.95, 0.75, 0.4), (9.0, 2.55, 1.5, 0.5, 0.5, 0.25), (9.9, 2.55, 1.35, 0.1, 0.12, 0.05)], lambda i, k: TEAL if k != 1 else [WHITE, WHITE, WHITE, TEAL_HIGH][i])
    panel(c, [(1.85, 7.35, 2.42), (2.55, 7.0, 2.50), (3.25, 7.35, 2.42), (3.05, 6.65, 2.46), (2.55, 6.35, 2.50), (2.05, 6.65, 2.46)], 0.12, "#8c3040", DARK)
    for k in range(6):
        tx = 1.98 + 0.228 * k
        up = 7.28 - 0.36 * (1 - abs(tx - 2.55) / 0.62)
        for down, h in ((True, up), (False, up - 0.55)):
            w = 0.1
            y1 = h - 0.26 if down else h + 0.24
            c.face([F(tx - w, h, 2.60), F(tx + w, h, 2.60), F(tx, y1, 2.60)], "#ffffff", out=F(0, 0, 1))
    for s in (-1, 1):
        panel(c, [(2.55 + s * 0.96, 7.9, 1.95), (2.55 + s * 0.86, 8.25, 1.75), (2.55 + s * 0.98, 7.75, 1.55)], 0.16, CYAN, CYAN, kind="glow")
        for k in range(3):
            bar(c, (2.55 + s * 1.34, 5.9 - 0.45 * k, 1.1), (2.55 + s * 1.38, 5.6 - 0.45 * k, 0.5), 0.12, TEAL_LOW, tall=0.16)
        plate(c, [(2.55 + s * 1.25, 4.6, 0.6), (2.55 + s * 1.2, 3.5, -0.2), (2.55 + s * 2.55, 2.6, -0.9), (2.55 + s * 2.35, 3.3, -0.2)], TEAL, TEAL_LOW, 0.24)  # the fins
        old = c.m  # and the fans
        c.m = Matrix.Translation(F(2.55 + s * 1.35, 5.3, -0.45)) @ Matrix.Rotation(s * math.pi / 2, 4, "Y")
        c.lathe([(0.5, 0.46), (0.72, 0.5), (0.78, 0.0)], WHITE, 12, caps=False)
        c.lathe([(0.0, 0.34), (0.5, 0.30)], CYAN, 12, caps=False, kind="glow")
        c.m = old
    plate(c, [(2.45, 6.6, -1.3), (2.65, 6.6, -1.3), (2.6, 5.5, -2.9), (2.5, 4.6, -2.7), (2.5, 4.0, -1.3)], TEAL, TEAL_LOW, 0.3)
    c = part("FootB", (2.55, 1.9, 0.0))
    joint(c, (2.55, 1.9, 0.0), 0.62, 1.9, DARK, LIGHT)
    loft(c, [(0.0, 2.55, 0.6, 1.5, 2.3, 0.7), (0.55, 2.55, 0.6, 1.5, 2.3, 0.7), (0.9, 2.55, 0.5, 1.45, 2.1, 0.65), (1.6, 2.55, 0.1, 1.2, 1.4, 0.5), (2.2, 2.55, 0.0, 0.95, 1.0, 0.35)], lambda i, k: [WHITE_LOW, WHITE, TEAL_HIGH if k == 1 else TEAL, TEAL][i])
    for s in (-1, 1):
        plate(c, [(2.55 + s * 0.5, 1.3, 2.0), (2.55 + s * 1.3, 0.95, 1.6), (2.55 + s * 1.1, 0.95, 2.6), (2.55 + s * 0.45, 1.0, 2.85)], TEAL_LOW, TEAL_LOW, 0.18)

    c = part("Flame", (0, 0, 0))  # out of a jet, 5 m down
    c.lathe([(0.0, -5.0), (0.42, -2.6), (0.62, -0.7), (0.55, 0.0)], CYAN, 9, caps=False, kind="glow")
    c.lathe([(0.0, -3.0), (0.26, -1.5), (0.40, 0.02), (0.0, 0.05)], "#f4ffff", 9, caps=False, kind="glow")
    return parts


@thing
def mech_cabin():
    """The cabin: its floor is at 0, 5 m wide; only seen from inside, so from behind one looks through its walls."""
    c = Mason()
    wall = lambda pts, col, to, kind="soft": c.face([F(*p) for p in pts], col, out=F(*to), kind=kind)  # noqa: E731
    w, h, b, f = 2.45, 2.75, -2.0, 1.75
    wall([(-w, 0, b), (w, 0, b), (w, 0, f), (-w, 0, f)], "#8591a8", (0, 1, 0))
    wall([(-w, h, b), (w, h, b), (w * 0.9, h, f), (-w * 0.9, h, f)], "#6a7488", (0, -1, 0))
    wall([(-w, 0, b), (w, 0, b), (w, h, b), (-w, h, b)], "#77829a", (0, 0, 1))
    for s in (-1, 1):
        wall([(s * w, 0, b), (s * w, 0, f), (s * w * 0.9, h, f), (s * w, h, b)], "#8490a8", (-s, 0, 0))
        for k in range(3):  # screens and lamps on the walls
            z = -1.45 + 0.95 * k
            box(c, (s * (w - 0.10), 1.55, z), (0.16, 0.85, 0.78), DARK, 0.05)
            box(c, (s * (w - 0.19), 1.55, z), (0.04, 0.66, 0.60), ["#58e8ff", "#ffb347", "#8dff9d"][k], 0.0, kind="glow")
            bar(c, (s * (w - 0.27), 1.40, z - 0.22), (s * (w - 0.27), 1.66, z + 0.18), 0.05, "#ffffff", "glow")
            box(c, (s * (w - 0.16), 0.72, z), (0.3, 0.34, 0.8), GREY, 0.05)
            for j in range(3):
                box(c, (s * (w - 0.33), 0.74, z - 0.24 + 0.24 * j), (0.06, 0.12, 0.12), [RED, LAMP, CYAN][(j + k) % 3], 0.02, kind="glow")
        bar(c, (s * 1.5, h - 0.06, b + 0.3), (s * 1.3, h - 0.06, f - 0.2), 0.16, "#fff3c8", "glow")
    for k in range(5):  # back wall: a great round hatch with a sign of five stones
        a = TAU * k / 5 + math.pi / 2
        box(c, (1.25 * 0.5 * math.cos(a), 1.7 + 0.62 * math.sin(a), b + 0.08), (0.30, 0.30, 0.12), [BLUE, RED, GREEN, TEAL, AMBER][k], 0.06, kind="glow")
    # the desk under the window
    for s in (-1, 1):
        plate(c, [(0, 0.78, 1.22), (s * 2.1, 0.78, 0.95), (s * 2.2, 0.98, 1.6), (0, 0.98, 1.72)], DARK, BLACK, 0.16)
        for k in range(4):
            box(c, (s * (0.3 + 0.48 * k), 0.95, 1.38 - 0.05 * k), (0.3, 0.05, 0.22), [CYAN, AMBER_HOT, "#8dff9d", "#ff8fb0"][k], 0.0, kind="glow")
    plate(c, [(-2.2, 0.0, 1.45), (2.2, 0.0, 1.45), (2.2, 0.85, 1.35), (-2.2, 0.85, 1.35)], GREY, DARK, 0.1)
    # five seats
    for x, u, z, col in ((0, 0.0, 0.25, RED), (-1.3, 0.12, -0.35, GREEN), (1.3, 0.12, -0.35, TEAL), (-0.72, 0.42, -1.35, BLUE), (0.72, 0.42, -1.35, AMBER)):
        box(c, (x, u + 0.16, z), (0.86, 0.3, 0.72), col, 0.08)
        box(c, (x, u + 0.62, z - 0.40), (0.86, 0.9, 0.16), col, 0.08)
        box(c, (x, u * 0.5, z), (0.5, max(0.05, u), 0.5), DARK, 0.0)
    return [("Body", c, (0, 0, 0))]


if __name__ == "__main__":
    build(THINGS, "robots")
