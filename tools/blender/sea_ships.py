"""The player's ships (docs/references/sea_ships.jpg, sea_galleon.jpg, sea_voyage.jpg): assets/models/sea/ship_{boat,sloop,galleon,royal}.glb and ships.json.
Usage: tools/blender/build.sh "sea_ships.py [name ...]" . Axes and parts: sea_hull.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_hull import BUNTING, TAU, A, Hull, Mesh, Ship, ball, block, box, lathe, lin, mix, slab, sweep, torus, tube, unit  # noqa: E402,F401

Ship.planks, Ship.figures = "Planks", "Figure"
RIGHT = math.pi / 2  # looking to port (+x)


def galleon():
    main, back, fore = 2.0, 3.45, 2.55
    wall, step = -3.7, 3.9  # where the back deck ends and the fore deck begins
    hull = Hull(16.0, 6.5, [(-8, 3.62), (-3.6, 3.62), (-2.3, 2.62), (3.1, 2.62), (4.2, 3.12), (6, 3.16), (8, 3.42)], bow=0.52, rake=(3.0, 1.6))
    s = Ship("galleon", hull)
    s.shell(inside_from=main)
    s.rim()
    s.stem()
    s.wale(0.42)
    s.wale(2.42, z1=-3.3, rise=0.0, high=0.17)
    s.deck(main, wall, step)
    s.deck(back, -7.85, wall)
    s.deck(fore, step, 7.5)
    s.bulkhead(wall, main, back)
    s.bulkhead(step, main, fore, -1)
    s.door(0, wall, main, 0.98, 1.26)
    s.keep_free = [(-3.7, -1.5, main)]
    for x in (-2.0, 2.0):
        s.stairs(x, wall, wall + 1.75, main, back, 1.65)
    for x in (-1.45, 1.45):
        s.stairs(x, step, step - 0.55, main, fore, 1.5)
    s.grating(0, 2.55, main)
    # the rail of the back deck: on the walls, round the stern and in front between the stairs
    ss = [q for q in hull.columns() if hull.back + 16 * q <= wall + 0.3]
    side = [hull.rim(q, 1, up=0.10) for q in ss]
    side[0][2] += 0.1
    s.balustrade([p for p in side[::-1]] + [p * A((-1, 1, 1)) for p in side], 0.58)
    s.balustrade([(-1.1, back, wall - 0.02), (1.1, back, wall - 0.02)], 0.66, 0.5)
    crest(s, hull, 4.05)
    helm = s.wheel(-4.95, back)
    s.chest((-1.75, back, -7.1), 0.5)
    # masts
    z = 1.15
    s.big(1.9, 1.5, 4.3, 4.45)
    s.mast(0, z, main, 12.3)
    s.rungs(0, z, main + 0.3, 8.6)
    s.yard(8.55, z + 0.36, 6.0, 0.115)
    s.yard(5.1, z + 0.36, 6.2, 0.115)
    s.sail("Sail0", z + 0.36, 8.5, 5.2, 5.3, 5.7, 0.95, emblem=3.3)
    nest = s.nest(0, z, 9.0)
    s.flag("Flag0", (0, 12.2, z - 0.12), 2.1, 0.9)
    y = 4.45
    s.mast(0, y, fore, 10.9, 0.24, 0.11)
    s.yard(9.7, y + 0.32, 3.9, 0.09)
    s.yard(7.75, y + 0.32, 4.6, 0.10)
    s.yard(5.45, y + 0.32, 4.9, 0.10)
    s.sail("Sail1", y + 0.32, 7.7, 5.55, 4.1, 4.5, 0.75, emblem=2.5)
    s.sail("Sail1", y + 0.32, 9.65, 7.9, 3.4, 4.0, 0.6, panels=4, rows=6)
    # bowsprit and what hangs on it
    tip = A((0, 4.75, 10.9))
    s.add("Hull", tube([(0, 3.05, 6.7), (0, 3.6, 8.0), tip], [0.21, 0.19, 0.12], s.color("mast"), 8), tube([(0, 3.45, 7.65), (0, 3.6, 8.0)], 0.24, s.color("rope"), 8), ball(0.17, tip, s.color("trim"), 7, 5))
    s.spars.append((A((0, 3.75, 8.2)), A((0, 4.75, 10.7)), 0.14))
    s.fish_head((0, 2.55, 8.35), 1.25)
    s.jib("Sail2", (0, 8.2, 5.8), (0, 5.0, 10.4), (0, 4.5, 7.2))
    s.rope((0, 10.6, y + 0.1), tip)
    s.rope((0, 4.5, 7.2), (0, 3.1, 6.4))
    s.bunting((0, 10.8, y), (0, 11.9, z), 0.55)
    for q in (-1, 1):
        s.rope((q * 2.8, 8.6, z + 0.36), (0, 9.05, z + 0.2))
        s.rope((q * 1.8, 9.75, y + 0.32), (0, 10.5, y))
        s.ratlines((q * 3.0, 2.8, 0.15), (q * 0.16, 8.3, z - 0.05), 1.2, 9)
    # fighting
    for i, g in enumerate((2.45, -0.45)):
        for q in (1, -1):
            s.gun(q, i, g, main, 1.08)
    for g in (3.2, 1.0, -1.2):
        s.port_gun(g, 1.22)
    # lights
    for g in (-6.9, -5.3):
        s.window(g, 2.62, 0.52, 0.66)
    for q in (-1, 0, 1):
        s.porthole((q * 1.35, 1.9, hull.ends(1.9)[0] - 0.03), math.pi, 0.25)
    for q in (-1, 1):
        s.lantern((q * 3.25, 3.3, -8.25), 1.0, (q * 2.4, 3.3, -7.9))
    s.barrel((1.95, fore, 4.55 + 0.1), 0.3, 0.6, "#ffffff")
    s.rudder()
    s.snow()
    s.finish({"helm": helm, "nest": nest, "nest_foot": [0, 0, z - 0.95, 0], "bow": [0, 0, 5.75, 0],
              "fish": [[2.1, 0, 1.1, RIGHT], [-2.1, 0, 1.1, -RIGHT], [1.55, 0, 5.4, RIGHT], [-1.55, 0, 5.4, -RIGHT]],
              "stand": [[1.6, 0, -6.4, 0.4], [-1.2, 0, -5.9, -0.4], [1.9, 0, -4.7, 0.3], [-1.9, 0, -4.6, -0.3], [0, 0, -2.6, 0], [1.2, 0, 1.0, 0.6], [-1.2, 0, 1.0, -0.6], [0, 0, 3.0, 0], [-1.0, 0, 5.3, -0.4], [0.9, 0, 5.0, 0.4]]})


def crest(s, hull, y, wide=1.5, high=0.95, color="wood"):
    """The rounded board in the middle of the stern rail with a wheel carved on it."""
    n = 9
    z = hull.back + 0.1
    arc = [(wide / 2 * math.cos(a), high * 0.35 + high * 0.65 * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    s.add("Hull", slab([(-wide / 2, 0), (wide / 2, 0)] + arc, 0.12, s.color(color)).move((0, y - 0.35, z)))
    s.add("Hull", sweep([(x * 1.02, y - 0.35 + q, z) for x, q in arc], [(-0.13, -0.05), (0.13, -0.05), (0.13, 0.08), (-0.13, 0.08)], s.color("trim")))
    for q in (-1,):  # the camera is behind the ship
        o = A((0, y + 0.08, z + q * 0.08))
        s.add("Hull", torus(o, 0.24, 0.035, s.color("trim"), (0, 0, 1), 9, 3))
        for k in range(4):
            a = TAU * k / 8
            d = A((math.cos(a), math.sin(a), 0)) * 0.36
            s.add("Hull", tube([o - d, o + d], 0.027, s.color("trim"), 3, False))


def boat():
    deck = 0.75
    hull = Hull(9.0, 4.0, [(-4.5, 1.62), (-2.6, 1.38), (2.0, 1.38), (4.5, 1.86)], keel=-1.55, planks=5, line=(1.0, 0.25), stern=0.72, bow=0.55, rake=(2.2, 1.0))
    s = Ship("boat", hull, {"trim": "#c98a54", "trim_dark": "#a56a3a", "hull": "#cf935e", "fish": "#e3b06c", "fish_dark": "#b07a40", "emblem": "#d08a55", "sail": "#f8ebcd"}, 8)
    s.shell(inside_from=deck)
    s.rim(0.30, 0.18)
    s.stem("trim", 0.3)
    s.wale(0.62, high=0.15)
    s.deck(deck, -4.35, 3.95)
    for z, w in ((3.2, 0.5), (-3.95, 0.5)):  # benches at both ends
        x = hull.half(z, deck + 0.45) - 0.12
        s.add("Hull", block((2 * x, 0.12, w), (0, deck + 0.42, z), s.color("wood"), 0.04))
    helm = s.wheel(-2.0, deck, 0.42, up=0.86)
    z = 1.05
    s.big(1.85, 1.5, 2.7, z)
    s.mast(0, z, deck, 7.9, 0.2, 0.12, knob="mast")
    s.yard(6.75, z + 0.3, 3.9, 0.09)
    s.yard(3.4, z + 0.3, 4.1, 0.09)
    shape, o = s.sail("Sail0", z + 0.3, 6.7, 3.5, 3.4, 3.6, 0.65, panels=4)
    for u, v, q, c in ((-0.45, 0.30, 0.17, "#c98d58"), (0.42, 0.62, 0.15, "#b87a4a")):
        s.patch("Sail0", shape, o, [(u + q * a, v + 1.35 * q * b) for a, b in ((-1, -0.8), (0.1, -1), (1, -0.7), (0.9, 0.2), (1, 0.9), (0, 0.8), (-0.9, 1), (-0.8, 0))], s.color(c), 0.065)
        for k in range(8):  # stitches
            a = TAU * (k + 0.5) / 8
            d = A((math.cos(a), 1.35 * math.sin(a))) * q
            s.decal("Sail0", shape, o, [[A((u, v)) + d * 0.8, A((u, v)) + d * 1.35]], s.color("#8a5a35"), 0.016)
    s.flag("Flag0", (0, 7.85, z - 0.12), 1.0, 0.5, tails=False)
    tip = A((0, 2.65, 5.9))
    s.add("Hull", tube([(0, 1.75, 3.7), tip], [0.15, 0.09], s.color("mast"), 7))
    s.fish_head((0, 1.62, 4.75), 0.72, "fish")
    s.rope((0, 7.4, z + 0.05), tip)
    for q in (-1, 1):
        s.rope((q * 1.75, 6.75, z + 0.3), (0, 7.5, z))
        s.rope((q * 1.85, 1.6, 0.75), (0, 6.6, z - 0.1))
    for q in (1, -1):
        s.gun(q, 0, -0.25 - 0.4 * q, deck, 0.8, 0.3)  # one behind the other: the gunners need room
    s.lantern((0, 1.55, -5.05), 0.7, (0, 1.6, -4.5))
    s.barrel((1.0, deck, -3.35), 0.28, 0.62, "#ffffff")
    s.rudder(1.0, 0.8)
    s.snow(6, 0.2)
    s.finish({"helm": helm, "bow": [0, 0, 2.35, 0], "fish": [[1.0, 0, 1.6, RIGHT], [-1.0, 0, 1.6, -RIGHT], [-1.0, 0, -2.0, -RIGHT]],
              "stand": [[1.05, 0, -1.6, 0.3], [-1.05, 0, -1.6, -0.3], [-1.0, 0, -2.75, -0.4], [0, 0, -0.9, 0], [1.1, 0, 0.75, 0.5], [-1.1, 0, 0.75, -0.5], [0.55, 0, 2.1, 0.3], [-0.55, 0, 2.1, -0.3]]})


def sloop():
    main, back, wall = 1.7, 2.75, -2.45
    hull = Hull(12.0, 5.0, [(-6, 2.92), (-2.35, 2.92), (-1.3, 2.28), (3.2, 2.28), (4.3, 2.75), (6, 2.98)], keel=-1.65, planks=6, line=(1.45, 0.4), bow=0.52, rake=(2.6, 1.3))
    s = Ship("sloop", hull, {"trim": "#c57f49", "trim_dark": "#a0632f", "hull": "#cf925c", "fish": "#e3b06c", "fish_dark": "#b07a40", "sail": "#fbf0d6"}, 6)
    s.shell(inside_from=main)
    s.rim(0.34, 0.2)
    s.stem()
    s.wale(0.45, high=0.18)
    s.deck(main, wall, 5.5)
    s.deck(back, -5.88, wall)
    s.bulkhead(wall, main, back)
    s.keep_free = [(-2.45, -0.8, main)]
    s.stairs(-1.3, wall, wall + 1.5, main, back, 1.7)
    s.door(0.3, wall, main, 0.85, 0.98)
    ss = [q for q in hull.columns() if hull.back + 12 * q <= wall + 0.2]
    side = [hull.rim(q, 1, up=0.10) for q in ss]
    side[0][2] += 0.1
    s.balustrade([p for p in side[::-1]] + [p * A((-1, 1, 1)) for p in side], 0.52, 0.62)
    s.balustrade([(-0.35, back, wall), (2.0, back, wall)], 0.62, 0.55)
    helm = s.wheel(-3.55, back, 0.48)
    z = 1.35
    s.big(1.9, 1.5, 3.4, z)
    s.mast(0, z, main, 10.7, 0.24, 0.11)
    s.rungs(0, z, main + 0.3, 7.3, 0.24)
    s.yard(7.45, z + 0.34, 5.0, 0.105)
    s.yard(4.15, z + 0.34, 5.2, 0.105)
    s.sail("Sail0", z + 0.34, 7.4, 4.25, 4.4, 4.8, 0.85, lambda p, u, v: "#e2564a" if p % 2 == 0 else "sail", panels=7)
    nest = s.nest(0, z, 7.9, 1.0, 0.68)
    s.flag("Flag0", (0, 10.6, z - 0.12), 1.7, 0.75, tails=False)
    tip = A((0, 4.05, 8.4))
    s.add("Hull", tube([(0, 2.7, 4.9), (0, 3.15, 6.0), tip], [0.19, 0.17, 0.10], s.color("mast"), 8), tube([(0, 3.05, 5.75), (0, 3.18, 6.05)], 0.22, s.color("rope"), 8, False), ball(0.15, tip, s.color("trim"), 7, 5))
    s.spars.append((A((0, 3.3, 6.2)), A((0, 4.0, 8.2)), 0.12))
    s.fish_head((0, 2.35, 6.15), 0.95, "fish")
    s.jib("Sail1", (0, 6.9, 3.1), (0, 4.25, 7.9), (0, 4.0, 5.2))
    s.rope((0, 9.0, z + 0.05), tip)
    s.rope((0, 4.0, 5.2), (0, 2.6, 4.7))
    for q in (-1, 1):
        s.rope((q * 2.3, 7.5, z + 0.34), (0, 7.95, z + 0.1))
        s.ratlines((q * 2.35, 2.42, 0.95), (q * 0.15, 7.2, z - 0.05), 1.0, 8)
    for q in (1, -1):
        s.gun(q, 0, 0.2, main, 1.0)
    for g in (1.9, -1.0):
        s.port_gun(g, 1.02, 0.9)
    for g in (-3.4, -4.7):
        for q in (1, -1):
            p, n = hull.skin(g, 1.95, 1)
            s.porthole(p * A((q, 1, 1)), q * math.atan2(n[0], n[2]), 0.23)
    for q in (-1, 1):
        s.porthole((q * 0.95, 1.75, hull.ends(1.75)[0] - 0.03), math.pi, 0.25)
    s.lantern((2.9, 2.75, -5.6), 0.95, (2.0, 2.75, -5.6))
    s.barrel((1.75, main, -1.95), 0.32, 0.7, "#ffffff")
    s.rudder(1.1, 0.85)
    s.snow(8)
    s.finish({"helm": helm, "nest": nest, "nest_foot": [0, 0, z - 0.95, 0], "bow": [0, 0, 4.0, 0], "fish": [[1.5, 0, 2.2, RIGHT], [-1.5, 0, 2.2, -RIGHT], [-1.35, 0, -5.0, -RIGHT]],
              "stand": [[1.3, 0, -3.3, 0.3], [-1.3, 0, -3.4, -0.3], [1.35, 0, -5.1, 0.6], [-1.35, 0, -5.0, -0.5], [0.2, 0, -1.5, 0], [1.3, 0, 0.75, 0.6], [-1.3, 0, 0.75, -0.6], [0, 0, 2.7, 0], [1.0, 0, 3.3, 0.4], [-1.0, 0, 3.3, -0.4]]})


def royal():
    main, back, fore = 2.2, 3.7, 2.8
    wall, step = -4.7, 5.0
    gold = {"hull": "#d3964a", "hull_low": "#a8712c", "seam": "#83531d", "inside": "#b87d3c", "trim": "#ffba4c", "trim_dark": "#dc8f35", "mast": "#e39c48", "wood": "#cf9445", "wood_dark": "#8a5726",
            "sail": "#9350cf", "sail_fold": "#5f2f9c", "emblem": "#ffc858", "flag": "#8a48c8", "rope": "#e3c48d"}
    hull = Hull(19.0, 7.5, [(-9.5, 4.05), (-7, 3.87), (-4.6, 3.87), (-3.2, 2.84), (4.0, 2.84), (5.2, 3.4), (7, 3.45), (9.5, 3.85)], keel=-1.8, planks=6, line=(1.9, 0.6), bow=0.52, rake=(3.4, 1.8))
    s = Ship("royal", hull, gold, 4)
    s.shell(9, main, 0.75)
    s.rim(0.40, 0.22)
    s.stem(wide=0.4)
    s.wale(0.45, high=0.22)
    s.wale(2.6, z1=-4.3, rise=0.0, high=0.2)
    s.deck(main, wall, step, 0.6)
    s.deck(back, -9.35, wall, 0.6)
    s.deck(fore, step, 8.9, 0.6)
    s.bulkhead(wall, main, back)
    s.bulkhead(step, main, fore, -1)
    s.door(0, wall, main, 1.1, 1.3)
    s.keep_free = [(-4.7, -2.4, main)]
    for x in (-2.3, 2.3):
        s.stairs(x, wall, wall + 1.8, main, back, 1.9)
    for x in (-1.6, 1.6):
        s.stairs(x, step, step - 0.75, main, fore, 1.7)
    ss = [q for q in hull.columns() if hull.back + 19 * q <= wall + 0.3]
    side = [hull.rim(q, 1, up=0.12) for q in ss]
    side[0][2] += 0.1
    s.balustrade([p for p in side[::-1]] + [p * A((-1, 1, 1)) for p in side], 0.58, 0.95, around=5)
    for q in (-1, 1):
        s.balustrade([(q * 1.25, back, wall), (q * 0.3, back, wall)], 0.66, 0.6)
    crest(s, hull, 4.5, 1.9, 1.15)
    s.crystal((0, 4.5 + 0.85, hull.back + 0.1), 0.42)
    helm = s.wheel(-6.1, back, 0.56)
    # masts
    z = 1.0
    s.big(1.85, 1.4, 4.6, 5.55)
    s.mast(0, z, main, 13.9, 0.30, 0.13, knob=None)
    s.rungs(0, z, main + 0.3, 8.6, 0.3, 0.5)
    s.yard(8.65, z + 0.38, 6.6, 0.12)
    s.yard(5.35, z + 0.38, 6.8, 0.12)
    s.yard(13.2, z + 0.38, 4.6, 0.10, ties=False)
    s.sail("Sail0", z + 0.38, 8.6, 5.45, 5.9, 6.3, 0.95, emblem=3.2, border="emblem")
    s.sail("Sail0", z + 0.38, 13.15, 11.0, 3.9, 4.6, 0.65, panels=3, rows=4, border="emblem")
    nest = s.nest(0, z, 9.05)
    crown(s, s.up((0, 14.0, z)), 1.2)
    y = 5.55
    s.mast(0, y, fore, 11.9, 0.26, 0.11, knob="trim")
    s.yard(8.5, y + 0.34, 5.0, 0.10)
    s.yard(5.95, y + 0.34, 5.2, 0.10)
    s.yard(11.0, y + 0.34, 4.0, 0.09, ties=False)
    s.sail("Sail1", y + 0.34, 8.45, 6.05, 4.5, 4.9, 0.8, panels=3, border="emblem")
    s.sail("Sail1", y + 0.34, 10.95, 8.75, 3.5, 4.3, 0.6, panels=3, rows=4, border="emblem")
    s.flag("Flag9", (0, 11.8, y - 0.12), 1.3, 0.6, still=True)
    w = wall - 0.05
    s.mast(0, w, back, 11.3, 0.22, 0.10, collar=False, knob="trim")
    s.yard(9.35, w + 0.3, 3.7, 0.09, ties=False)
    s.yard(6.95, w + 0.3, 3.9, 0.09, ties=False)
    s.sail("Sail2", w + 0.3, 9.3, 7.05, 3.2, 3.5, 0.6, panels=3, rows=4, border="emblem")
    s.flag("Flag0", (0, 11.2, w - 0.12), 1.6, 0.7)
    tip = A((0, 5.4, 12.9))
    s.add("Hull", tube([(0, 3.5, 8.0), (0, 4.1, 9.5), tip], [0.24, 0.21, 0.12], s.color("mast"), 8), ball(0.19, tip, s.color("trim"), 7, 5))
    s.spars.append((A((0, 4.3, 9.8)), A((0, 5.3, 12.6)), 0.15))
    s.jib("Sail3", (0, 9.2, 7.0), (0, 5.55, 12.4), (0, 5.2, 9.2), border="emblem")
    s.jib("Sail3", (0, 7.7, 6.9), (0, 5.0, 11.0), (0, 4.9, 8.2), border="emblem")
    s.rope((0, 11.6, y + 0.1), tip)
    s.rope((0, 5.2, 9.2), (0, 3.9, 8.6))
    s.bunting((0, 11.7, y), (0, 13.5, z), 0.6, 7, 0.45)
    s.bunting((0, 13.5, z), (0, 11.0, w), 0.8, 8, 0.45)
    for q in (-1, 1):
        s.ratlines((q * 3.5, 3.05, 0.1), (q * 0.18, 8.4, z - 0.05), 1.3, 8)
    dragon(s, (0, 3.0, 10.0), 1.3)
    # fighting
    for i, g in enumerate((2.6, -0.75)):
        for q in (1, -1):
            s.gun(q, i, g, main, 1.12)
    for g in (3.8, 1.2, -1.5):
        s.port_gun(g, 1.3, 1.0, "sail")
    # jewels
    for g in (6.0, -2.6):
        for q in (1, -1):
            u = (g - hull.back) / hull.length
            s.crystal(hull.rim(u, q, up=0.16), 0.36)
    for q in (1, -1):
        s.crystal(hull.rim(0, q, up=0.68) + A((0, 0, 0.1)), 0.42)
    s.gem(1.0, 2.35, 0.34)
    s.gem(4.6, 2.35, 0.26)
    s.gem(-4.1, 2.2, 0.26)
    # carving at the bow: an S with two curls
    t = np.linspace(-2.3, 2.3, 47)
    way = [np.cumsum(f(math.pi / 2 * t * np.abs(t) * np.sign(t))) * 0.1 for f in (np.cos, np.sin)]
    z_, y_ = (q - q.mean() for q in way)
    a = math.atan2(y_[-1] - y_[0], z_[-1] - z_[0])
    s.scroll([(6.1 + 1.25 * (z_[k] * math.cos(a) + y_[k] * math.sin(a)), 1.9 + 1.15 * (y_[k] * math.cos(a) - z_[k] * math.sin(a))) for k in list(range(0, 12, 2)) + list(range(12, 34, 5)) + list(range(35, 47, 2))], 0.075, around=3)
    stained = ("#ff7fb0", "#8fe06a", "#6fd3ff", "#ffd45e", "#c58bff")
    for g in (-8.0, -6.4):
        s.window(g, 2.78, 0.56, 0.72, colors=stained)
    for q in (-1, 0, 1):
        s.porthole((q * 1.6, 2.0, hull.ends(2.0)[0] - 0.03), math.pi, 0.28)
    for q in (-1, 1):
        s.lantern((q * 3.75, 3.7, -9.75), 1.05, (q * 2.9, 3.7, -9.4), (lin("#ffd9ff"), lin("#c779ff")))
    s.rudder(1.4, 1.05)
    s.snow(8, gap=1.15)
    s.finish({"helm": helm, "nest": nest, "nest_foot": [0, 0, z - 1.0, 0], "bow": [0, 0, 7.1, 0],
              "fish": [[2.5, 0, 1.0, RIGHT], [-2.5, 0, 1.0, -RIGHT], [1.7, 0, 6.6, RIGHT], [-1.7, 0, 6.6, -RIGHT], [2.2, 0, -7.0, RIGHT]],
              "stand": [[1.9, 0, -8.1, 0.4], [-1.4, 0, -7.4, -0.4], [2.0, 0, -5.8, 0.3], [-2.0, 0, -5.8, -0.3], [0, 0, -3.4, 0], [1.3, 0, 1.0, 0.6], [-1.3, 0, 1.0, -0.6], [0, 0, 3.4, 0], [-1.2, 0, 6.2, -0.4], [1.2, 0, 6.2, 0.4], [2.3, 0, 3.9, 0.5], [-2.3, 0, 3.9, -0.5]]})


def crown(s, at, size=1.0):
    """The golden crown on top of the main mast, a star of crystal on it."""
    gold, m = s.color("trim"), []
    m.append(lathe([(0.12, -0.12), (0.62, 0.0), (0.66, 0.05), (0.66, 0.34), (0.62, 0.38), (0.55, 0.36)], (0, 0, 0), gold, around=10))
    m.append(ball((0.48, 0.42, 0.48), (0, 0.62, 0), "#a63ad0", 8, 5))
    for k in range(5):
        a = TAU * k / 5
        d = A((math.cos(a), 0, math.sin(a)))
        m.append(tube([d * 0.60 + A((0, 0.3, 0)), d * 0.80 + A((0, 0.72, 0)), d * 0.62 + A((0, 1.12, 0)), A((0, 1.22, 0))], [0.075, 0.085, 0.075, 0.06], gold, 4, False))
        m.append(ball(0.09, d * 0.86 + A((0, 0.74, 0)), "#fff3c4", 5, 3))
        a += TAU / 10
        s.crystal(A(at) + size * A((0.67 * math.cos(a), 0.10, 0.67 * math.sin(a))), 0.15 * size, ("#ff5c86", "#4fd8e8", "#6fe08a")[k % 3])
    m.append(ball(0.17, (0, 1.32, 0), gold, 8, 5))
    for q in m:
        s.add("Hull", q.move(at, size=size))
    s.crystal(A(at) + A((0, 1.42, 0)) * size, 0.42 * size, "#ff6fa8")


def dragon(s, at, size=1.0):
    """A friendly golden sea dragon under the bowsprit: a curled neck, a snout, little fins like a crown."""
    gold, dark, light = lin(s.color("trim")), lin(s.color("trim_dark")), lin("#ffe39a")
    neck = [(0, -2.5, -1.45), (0, -1.9, -0.75), (0, -1.15, -0.12), (0, -0.45, 0.22), (0, 0.15, 0.28), (0, 0.62, 0.42)]
    m = [tube(neck, [0.16, 0.32, 0.44, 0.44, 0.38, 0.34], [dark, gold, gold, gold, gold, gold], 8, False)]
    for k in range(5):  # belly plates
        a, b = A(neck[k]), A(neck[k + 1])
        for t in (0.3, 0.85) if 0 < k < 3 else (0.5,):
            p = a + (b - a) * t
            m.append(ball((0.26, 0.10, 0.12), p + A((0, -0.06, 0.36 if k > 0 else 0.2)), light, 5, 3))
    m += [ball((0.42, 0.40, 0.46), (0, 0.78, 0.48), gold, 8, 6), ball((0.27, 0.22, 0.42), (0, 0.66, 0.95), gold * 1.05, 8, 5), ball((0.25, 0.10, 0.34), (0, 0.47, 0.86), dark, 8, 4)]
    for q in (-1, 1):
        m += [ball((0.09, 0.15, 0.14), (q * 0.31, 0.92, 0.70), "#ffffff", 8, 5), ball((0.06, 0.095, 0.08), (q * 0.375, 0.93, 0.76), "#3a2a4a", 6, 4), ball(0.04, (q * 0.12, 0.78, 1.31), dark, 5, 4)]
        ear = slab([(0, -0.10), (0.18, 0.34), (-0.16, 0.30), (-0.36, 0.52), (-0.42, 0.16), (-0.66, 0.06), (-0.34, -0.16)], 0.09, light, gold)
        ear.v = np.stack([ear.v[:, 2], ear.v[:, 1], ear.v[:, 0]], 1)
        m.append(ear.move((q * 0.40, 0.80, 0.34), yaw=-q * 0.6))
        wing = slab([(0.1, -0.35), (0.05, 0.35), (-0.5, 0.75), (-0.55, 0.35), (-1.0, 0.35), (-0.85, 0.0), (-1.15, -0.25), (-0.6, -0.35)], 0.10, gold, dark)
        wing.v = np.stack([wing.v[:, 2], wing.v[:, 1], wing.v[:, 0]], 1)
        m.append(wing.move((q * 0.42, -0.75, -0.05), yaw=-q * 0.5))
    for k, (y, z, h) in enumerate(((1.12, 0.35, 0.5), (0.78, 0.02, 0.42), (0.35, -0.10, 0.36))):
        c = slab([(0.18, -0.1), (0.05, h), (-0.28, h * 0.6), (-0.2, -0.15)], 0.10, light, gold)
        c.v = np.stack([c.v[:, 2], c.v[:, 1], c.v[:, 0]], 1)
        m.append(c.move((0, y, z), pitch=-0.35 * k))
    s.bow_figure(at, size)
    for q in m:
        s.add(s.figures, q.move(at, size=size))


SHIPS = {"boat": boat, "sloop": sloop, "galleon": galleon, "royal": royal}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for ship in names or SHIPS:
        SHIPS[ship]()
