"""The space of the belly slide (assets/models/slide/space.glb, docs/references/slide_worlds.jpg, second from the left, and slide_world_things.jpg, the second
column); scripts/world/slide/space.gd puts the things along the track. Planets, rockets and stones come from the space of the karts (kart_planets.py,
kart_orbit.py). The penguin slides towards +Y and sees the front (-Y). tools/blender/build.sh slide_space.py"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_orbit as orbit  # noqa: E402
import kart_planets as planets  # noqa: E402
import shapes  # noqa: E402
import slide_paint  # noqa: E402
from kart_beasts import body_, smile as grin  # noqa: E402
from kart_soft import A, TAU, Heap, ball, cone, ell, lathe, lin, lump, melt, mix, ringed, rope, smooth, star  # noqa: E402
from slide_dino import ship  # noqa: E402

BLUE, DEEP, GOLD, LAMP = "#7f9fd0", "#4a62a0", "#e8a53c", "#fff0a8"


def alien():
    """Green, about 1.7 high, with great dark eyes and two feelers."""
    parts = [ell((0, 0, 1.12), (0.50, 0.44, 0.42)), ell((0, 0.02, 0.52), (0.31, 0.27, 0.34))]
    parts += [ell((s * 0.17, -0.06, 0.10), (0.15, 0.21, 0.11)) for s in (-1, 1)] + [cone((s * 0.24, 0, 0.68), (s * 0.50, -0.10, 0.44), 0.10, 0.085) for s in (-1, 1)]
    f = melt(0.07, *parts)
    h = Heap().pieces(body_(f, (-0.75, -0.65, -0.05), (0.75, 0.65, 1.65), 0.055, 560, "#76d044", [(lambda p: np.maximum(p[:, 1] + 0.1, ((p[:, 0] / 0.2) ** 2 + ((p[:, 2] - 0.5) / 0.24) ** 2) - 1), "#a5ea6c")]), field=f,
                      soft=[((s * 0.34, -0.33, 0.98), (0.09, 0.08, 0.06), "#ff9fae") for s in (-1, 1)])
    for s in (-1, 1):
        h.pieces(ball((s * 0.205, -0.375, 1.16), (0.125, 0.085, 0.155), "#1d2c3a", None, 12, 8), ball((s * 0.205 - 0.04, -0.455, 1.22), (0.042, 0.022, 0.048), "#ffffff", None, 7, 4),
                 ball((s * 0.205 + 0.045, -0.452, 1.10), (0.022, 0.014, 0.026), "#8fd8c8", None, 5, 3))
        h.pieces(rope([(s * 0.20, 0, 1.46), (s * 0.28, 0, 1.62), (s * 0.36, 0, 1.74)], [0.05, 0.035, 0.035], "#5fb838", 4, 5))
        h.pieces(ball((s * 0.38, 0, 1.79), (0.095, 0.095, 0.095), "#d8ff8a", None, 8, 5), kind="glow")
    grin(f, [(-0.13, -0.42, 0.95), (-0.06, -0.44, 0.905), (0.06, -0.44, 0.905), (0.13, -0.42, 0.95)], h, 0.024)
    return h


def shining(heap):
    """The same, but it needs no light."""
    out = Heap()
    for parts in heap.parts.values():
        out.parts.setdefault("glow", []).extend(parts)
    return out


def yellow_moon():
    """Round and yellow, with shallow rings and a kind face."""
    h = planets.planet(planets.bands(["#ffd45a", "#ffe27a", "#ffeb9a", "#ffe27a"], 0.2, 2, 0.2), 20, 12)
    for lon, lat, size in ((-0.75, 0.75, 0.24), (0.25, 0.95, 0.17), (0.95, 0.45, 0.20), (-1.25, -0.2, 0.22), (0.75, -0.65, 0.20), (-0.45, -0.85, 0.16), (1.5, -0.2, 0.25)):
        d = A((math.sin(lon) * math.cos(lat), -math.cos(lon) * math.cos(lat), math.sin(lat)))
        a = np.cross(d, A((0.0, 0.0, 1.0)))
        a = a / np.linalg.norm(a)
        b = np.cross(d, a)
        for k, color in ((1.0, "#f2b23e"), (0.72, "#f9c652")):
            v = [d * (1.02 + 0.01 * (k < 1))] + [(lambda p: p / np.linalg.norm(p) * (1.012 + 0.01 * (k < 1)))(d + (a * math.cos(q) + b * math.sin(q)) * size * k) for q in np.arange(10) * TAU / 10]
            h.faces(v, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], [color] * 11, "glow_both")
    return planets.lit(h).set(orbit.smile())


def aliens():
    ship("Snowman", alien())
    # after a bump it flies home on its saucer
    h = Heap().set(lathe([(0.25, -0.30), (0.75, -0.20), (1.20, 0.02), (1.12, 0.12), (0.62, 0.22), (0.0, 0.24)], ["#8a7be0", "#a99cf5", "#e6e2ff", "#ffffff", "#c9c0ff", "#ffd257"], 16))
    for k in range(9):
        a = TAU * k / 9
        h.pieces(ball((1.02 * math.cos(a), 1.02 * math.sin(a), 0.08), (0.11, 0.11, 0.09), ("#ff8fc0", "#ffe05a", "#7af0b0")[k % 3], None, 6, 4), kind="glow")
    ship("Hatchling", h.set(alien(), (0, 0.15, 0), 0, 0.85))
    ship("Saucer", planets.lit(shining(planets.saucer())))


def gate():
    """A round star gate, open below: feet 4 m from the middle, 6 m high."""
    h = Heap()
    low, high, mid = -0.62, math.pi + 0.62, 2.35

    def band(r0, r1, front, back, colors, kind="paint", n=30):
        v, c, f = [], [], []
        for i in range(n + 1):
            a = low + (high - low) * i / n
            for (r, y), q in zip(((r0, front), (r1, front), (r1, back), (r0, back)), colors):
                v.append((r * math.cos(a), y, mid + r * math.sin(a)))
                c.append(lin(q))
        f = [(4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4) for i in range(n) for k in range(4)]
        h.faces(v, f, A(c), "glow_both" if kind == "glow" else "paint_both", flat=True, shade=0.3 if kind != "glow" else 0)
    band(3.45, 4.55, -0.42, 0.42, (BLUE, "#a9c4ee", DEEP, DEEP))
    band(3.28, 3.50, -0.52, 0.52, (GOLD, "#ffd257", GOLD, GOLD), "glow")
    band(4.45, 4.62, -0.50, 0.50, (DEEP, "#5f7cc0", DEEP, DEEP))
    for k in range(11):
        a = low + 0.14 + (high - low - 0.28) * k / 10
        for y in (-0.45, 0.45):
            h.pieces(ball((4.0 * math.cos(a), y, mid + 4.0 * math.sin(a)), (0.24, 0.09, 0.24), LAMP, None, 9, 5), kind="glow")
    for k in range(5):  # golden pads round it
        a = math.pi * k / 4
        x, z = math.cos(a), math.sin(a)
        h.pieces(ball((4.70 * x, 0, mid + 4.70 * z), (0.62 * abs(z) + 0.24, 0.52, 0.62 * abs(x) + 0.24), "#ffc65a", None, 8, 5))
    for s in (-1, 1):
        h.set(orbit.block(1.5, 1.7, 0.75, BLUE, "#a9c4ee"), (s * 3.75, -0.35, 0)).set(orbit.block(1.15, 1.5, 2.3, BLUE, "#a9c4ee"), (s * 4.95, -0.3, 0))
        h.faces([(s * 4.95 - 0.28, -0.79, 0.35), (s * 4.95 + 0.28, -0.79, 0.35), (s * 4.95 + 0.28, -0.79, 1.55), (s * 4.95 - 0.28, -0.79, 1.55)], [(0, 1, 2, 3)], [LAMP] * 4, "glow_both")
    ship("Arch", h)


def hoops():
    """Glowing hoops over the way with stars on them, radius 5.4 from the ice up."""
    for name, a, b in (("HoopA", "#46e6ff", "#ff9fe8"), ("HoopB", "#ff8fd8", "#ffe27a"), ("HoopC", "#ffe05a", "#7af0ff")):
        h = Heap().set(orbit.hoop(5.5, 0.17, a, 40, 5, "glow"), (0, 1.5, 0))
        for k in range(9):
            q = -0.1 + (math.pi + 0.2) * k / 8
            h.set(star(0.62 if k % 2 else 0.42, b, "#ffffff"), (5.5 * math.cos(q), 1.5 + 5.5 * math.sin(q), 0.1))
        ship(name, h)


def posts():
    h = Heap().set(lathe([(0.16, -0.2), (0.15, 0.05), (0.07, 0.12), (0.06, 0.62)], [DEEP, BLUE, "#c9d8f6", "#c9d8f6"], 8)).set(star(0.24, "#ffd84a", "#fff6b8"), (0, 0.82, 0))
    ship("Post", h)
    h = Heap().pieces(rope([(0, t, 0.63 - 0.8 * t * (1 - t)) for t in np.linspace(0, 1, 6)], [0.03] * 6, "#8f9fe0", 6, 4))
    for k in range(3):
        t = 0.2 + 0.3 * k
        h.pieces(ball((0, t, 0.57 - 0.8 * t * (1 - t)), (0.07, 0.035, 0.09), ("#59e6ff", "#ff9fe0", "#ffe45c")[k], None, 6, 4), kind="glow")
    ship("Rope", h)


def ground():
    """What stands on the narrow ice beside the way."""
    gems = planets.GEMS
    for name, first in (("GemsA", 0), ("GemsB", 2)):
        h = Heap()
        for k, (x, z, tall, wide, lean, yaw) in enumerate(((0, 0, 2.3, 0.36, 0.05, 0), (0.55, 0.15, 1.5, 0.28, 0.35, 1.5), (-0.5, 0.2, 1.25, 0.26, 0.4, -1.4), (0.1, 0.55, 0.9, 0.22, 0.5, 0.2))):
            color, light = gems[(first + k % 2) % 4]
            c = planets.crystal(tall, wide, color, light)
            glowing = Heap()
            for parts in c.parts.values():
                glowing.parts.setdefault("glow", []).extend(parts)
            h.set(glowing, (x, 0, z), yaw, tilt=lean)
        ship(name, h.set(lump((0.9, 0.75, 0.3), "#a99cf0", "#5d55b8", 3, 7, 3, 0.14)))
    ship("Rocket", Heap().set(orbit.pad(), (0, 0.30, 0), 0, 1.25).set(orbit.rocket(), (0, 0.32, 0), 0, 4.6))
    ship("Dish", Heap().set(orbit.dish(), (0, 0.2, 0)))
    ship("Rover", orbit.rover())
    ship("Flag", orbit.flag(3.4))
    h = Heap()
    for x, z, r, seed in ((0, 0, 1.0, 1), (1.25, 0.3, 0.55, 2), (-0.95, 0.5, 0.45, 5)):
        h.set(lump((r, r * 0.9, r * 0.75), "#b9bfe2", "#6a6aa8", seed, 8, 4, 0.13), (x, 0, z))
    for x, y, z, r in ((-0.25, -0.72, 0.42, 0.24), (0.35, -0.66, 0.30, 0.16), (0.05, -0.45, 0.66, 0.15), (1.2, -0.72, 0.25, 0.13)):
        h.pieces(ball((x, y, z), (r, 0.10, r * 0.8), "#7f82bc", None, 8, 4))
    ship("Rocks", h)


def floating():
    ship("StoneA", planets.stone(1))
    ship("StoneB", planets.stone(2))
    # a grey one with holes
    h = Heap().pieces(ball((0, 0, 0), (1.0, 0.92, 0.95), "#b4b8d2", None, 12, 8))
    for a, b, r in ((-0.4, 0.3, 0.30), (0.5, -0.1, 0.24), (-0.2, -0.5, 0.20), (0.9, 0.6, 0.22), (2.4, 0.2, 0.32), (3.8, -0.2, 0.28)):
        d = A((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
        h.pieces(ball(tuple(d * 0.90), (r, r, r), "#8386ae", None, 8, 5))
    ship("StoneC", h)
    ship("Satellite", planets.satellite())
    ship("Star", star(1, "#ffd23f", "#fff2a0"))
    ship("RocketFly", planets.rocket())
    ship("Comet", planets.comet())

    def ring_planet(colors, ring, tilt=0.35, face=True, n=(22, 13)):
        big = planets.planet(planets.bands(colors), *n)
        big.set(ringed(1.35, 2.05, ring, kind="glow"))
        big = planets.lit(Heap().set(big, tilt=tilt))
        return big.set(orbit.smile()) if face else big
    warm, teal = ["#e8703c", "#ffb05a", "#ffd890", "#f59ab0", "#f08a4a", "#ffc070", "#e8703c"], ["#2fb0a4", "#7fe8d0", "#4fd0c0", "#b8f8e0", "#3fc0b4"]
    ship("Planet", ring_planet(warm, ["#4fd0c4", "#b8f0dc", "#ffe0a0", "#4fc8bc"]))
    ship("PlanetTeal", ring_planet(teal, ["#e8c890", "#fff0c8", "#d8b070"], -0.3))
    ship("PlanetBlue", planets.lit(planets.planet(planets.islands("#4aa0f0", "#7ae08a"), 20, 12)).set(orbit.smile()))
    ship("Moon", yellow_moon())
    # round the camera, in the haze of the distance
    for name, h in (("FarPlanet", ring_planet(warm, ["#4fd0c4", "#b8f0dc", "#ffe0a0", "#4fc8bc"], 0.4, False, (30, 18))), ("FarTeal", ring_planet(teal, ["#e8c890", "#fff0c8", "#d8b070"], -0.35, False, (24, 14)))):
        h.paint(lambda v, n, c: c * 0.88 + A(lin("#5a48b0")) * 0.12)
        ship(name, h)
    ship("FarMoon", yellow_moon())


if __name__ == "__main__":
    shapes.reset()
    aliens()
    gate()
    hoops()
    posts()
    ground()
    floating()
    slide_paint.ramp("#8f7ff0", "#ffd84a", "#6a5ad0", "#463a9c", bump=lambda p, n, c: slide_paint.mix(c, "#59e6ff", 0.8 * slide_paint.smooth(1.08, 1.28, abs(p.x))))
    slide_paint.boost("#4a5a9c", "#2a2f66", "#59e6ff", "#c9d8f6")
    slide_paint.merged(["Ramp"])
    shapes.export("slide/space")
    slide_paint.count()
