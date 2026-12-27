"""The player's ships (docs/references/sea_ships.jpg, sea_galleon.jpg, sea_voyage.jpg): assets/models/sea/ship_{boat,sloop,galleon,royal}.glb and ships.json.
Usage: tools/blender/build.sh "sea_ships.py [name ...]" . Axes and parts: sea_hull.py."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea_hull import BUNTING, TAU, A, Hull, Mesh, Ship, ball, block, box, lathe, lin, mix, slab, sweep, torus, tube, unit  # noqa: E402,F401

RIGHT = math.pi / 2  # looking to port (+x)


def galleon():
    main, back, fore = 2.0, 3.45, 2.55
    wall, step = -3.7, 3.9  # where the back deck ends and the fore deck begins
    hull = Hull(16.0, 6.5, [(-8, 3.62), (-3.6, 3.62), (-2.3, 2.62), (3.1, 2.62), (4.2, 3.12), (6, 3.16), (8, 3.42)])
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
    for x in (-2.12, 2.12):
        s.stairs(x, wall, wall + 1.75, main, back, 1.45)
    for x in (-1.45, 1.45):
        s.stairs(x, step, step - 0.42, main, fore, 1.4)
    s.grating(0, 2.55, main)
    # the rail of the back deck: on the walls, round the stern and in front between the stairs
    ss = [q for q in hull.columns() if hull.back + 16 * q <= wall + 0.3]
    side = [hull.rim(q, 1, up=0.10) for q in ss]
    side[0][2] += 0.1
    s.balustrade([p for p in side[::-1]] + [p * A((-1, 1, 1)) for p in side], 0.58)
    s.balustrade([(-1.33, back, wall - 0.02), (1.33, back, wall - 0.02)], 0.66, 0.5)
    crest(s, hull, 4.05)
    helm = s.wheel(-4.95, back)
    s.chest((-1.75, back, -7.1), 0.5)
    # masts
    z = 1.15
    s.mast(0, z, main, 12.3)
    s.rungs(0, z, main + 0.3, 8.6)
    s.yard(8.55, z + 0.36, 6.0, 0.115)
    s.yard(5.1, z + 0.36, 6.2, 0.115)
    s.sail("Sail0", z + 0.36, 8.5, 5.2, 5.3, 5.7, 0.95, emblem=2.7)
    nest = s.nest(0, z, 9.0)
    s.flag("Flag0", (0, 12.2, z - 0.12), 2.1, 0.9)
    y = 4.45
    s.mast(0, y, fore, 10.9, 0.24, 0.11)
    s.yard(9.7, y + 0.32, 3.9, 0.09)
    s.yard(7.75, y + 0.32, 4.6, 0.10)
    s.yard(5.45, y + 0.32, 4.9, 0.10)
    s.sail("Sail1", y + 0.32, 7.7, 5.55, 4.1, 4.5, 0.75, emblem=2.0)
    s.sail("Sail1", y + 0.32, 9.65, 7.9, 3.4, 4.0, 0.6, panels=4, rows=6)
    # bowsprit and what hangs on it
    tip = A((0, 4.75, 10.9))
    s.add("Hull", tube([(0, 3.05, 6.7), (0, 3.6, 8.0), tip], [0.21, 0.19, 0.12], s.color("mast"), 8), tube([(0, 3.45, 7.65), (0, 3.6, 8.0)], 0.24, s.color("rope"), 8), ball(0.17, tip, s.color("trim"), 7, 5))
    s.spars.append((A((0, 3.75, 8.2)), A((0, 4.75, 10.7)), 0.14))
    s.fish_head((0, 2.55, 8.35), 1.25)
    s.jib("Sail2", (0, 8.6, 5.55), (0, 5.0, 10.4), (0, 4.5, 7.2))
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
            s.gun(q, i, g, main)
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
    s.finish({"helm": helm, "nest": nest, "nest_foot": [0, 0, z - 0.95, 0], "bow": [0, 0, 6.2, 0],
              "fish": [[2.35, 0, 1.0, RIGHT], [-2.35, 0, 1.0, -RIGHT], [1.55, 0, 5.4, RIGHT], [-1.55, 0, 5.4, -RIGHT]],
              "stand": [[1.6, 0, -6.4, 0.4], [-1.2, 0, -5.9, -0.4], [1.9, 0, -4.7, 0.3], [-1.9, 0, -4.6, -0.3], [0, 0, -2.6, 0], [1.2, 0, 1.0, 0.6], [-1.2, 0, 1.0, -0.6], [0, 0, 3.0, 0], [-1.0, 0, 5.3, -0.4], [0.9, 0, 5.0, 0.4]]})


def crest(s, hull, y, wide=1.5, high=0.95, color="wood"):
    """The rounded board in the middle of the stern rail with a wheel carved on it."""
    n = 9
    z = hull.back + 0.1
    arc = [(wide / 2 * math.cos(a), high * 0.35 + high * 0.65 * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    s.add("Hull", slab([(-wide / 2, 0), (wide / 2, 0)] + arc, 0.12, s.color(color)).move((0, y - 0.35, z)))
    s.add("Hull", sweep([(x * 1.02, y - 0.35 + q, z) for x, q in arc], [(-0.13, -0.05), (0.13, -0.05), (0.13, 0.08), (-0.13, 0.08)], s.color("trim")))
    for q in (-1, 1):
        o = A((0, y + 0.08, z + q * 0.08))
        s.add("Hull", torus(o, 0.24, 0.035, s.color("trim"), (0, 0, 1), 10, 4))
        for k in range(4):
            a = TAU * k / 8
            d = A((math.cos(a), math.sin(a), 0)) * 0.36
            s.add("Hull", tube([o - d, o + d], 0.025, s.color("trim"), 4))


SHIPS = {"galleon": galleon}

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for ship in names or SHIPS:
        SHIPS[ship]()
