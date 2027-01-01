"""What stands and drives in the streets and on the roofs of the city of the heroes (docs/references/hero_street.jpg, hero_scene.jpg): assets/models/city/<id>.glb,
sizes and solid shapes: things.json. Everything looks to -Y. Usage: tools/blender/build.sh "city_street.py [id ...]" """
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_kit import GLASS, GLASS_DARK, GOLD, GOLD_DARK, RED, RED_DARK, SNOW, SNOW_LOW, STONE, STONE_DARK, STONE_LIGHT, TAU, WOOD, WOOD_DARK, Mason, build, disc, mix, rect  # noqa: E402

THINGS = {}
TYRE, HUB, STEEL, STEEL_DARK = "#3a3f50", "#dfe6ee", "#b9c4d1", "#8290a3"
LAMP = "#fff3b8"
GREEN = "#2f7a5f"
SIDE = (0, 0, math.pi / 2)  # the length along x, the front at -x, becomes the front at -y


def thing(f):
    THINGS[f.__name__.strip("_")] = f
    return f


def wheels(c, xs, half, r=0.55, wide=0.42):
    for x in xs:
        for s in (-1, 1):
            c.at((-s * (half - wide * 0.5 + 0.06), x, r), (0, -s * math.pi / 2, 0)).lathe([(r, -wide / 2), (r, wide * 0.3), (r * 0.9, wide / 2), (r * 0.62, wide / 2), (r * 0.55, wide * 0.42), (0, wide * 0.5)], [TYRE, TYRE, TYRE, HUB, HUB], 12)
    c.at()


def hull(c, outline, half, color, side=None, bevel=0.12):
    c.at(turn=SIDE).block(outline, -half, half, color, side or color, bevel=bevel)
    c.at()


def glass(c, outline, half):
    """Side windows: a little out of the wall."""
    c.at(turn=SIDE)
    c.plate(outline, (), -half - 0.02, GLASS, (0, -1, 0))
    c.plate(outline, (), half + 0.02, GLASS, (0, 1, 0))
    c.at()


def pane(c, x, z0, z1, half, lean=0.0, out=-1, color=GLASS):
    """A window at the front (out = -1) or at the back: x = where its lower edge is."""
    c.at(turn=SIDE).face([(x, -half, z0), (x, half, z0), (x + lean, half * 0.94, z1), (x + lean, -half * 0.94, z1)], [GLASS_DARK, GLASS_DARK, color, color], out=(out, 0, 0.1))
    c.at()


def lights(c, y, x, z, r=0.2, color=LAMP, out=-1):
    for s in (-1, 1):
        c.ball((s * x, y, z), (r, r * 0.5, r), color, 8, 5)


def sedan(color, roof=None, kind=""):
    c = Mason()
    roof = roof or color
    low = [(-2.35, 0.55), (-2.45, 0.95), (-2.2, 1.35), (-1.2, 1.5), (2.0, 1.5), (2.4, 1.25), (2.4, 0.55)]
    hull(c, low, 1.05, color, bevel=0.18)
    hull(c, [(-1.15, 1.45), (-0.55, 2.3), (1.05, 2.35), (1.75, 1.45)], 0.92, roof, bevel=0.2)
    glass(c, [(-0.85, 1.55), (-0.45, 2.15), (0.2, 2.17), (0.2, 1.55)], 0.92)
    glass(c, [(0.35, 1.55), (0.35, 2.17), (0.9, 2.17), (1.4, 1.55)], 0.92)
    pane(c, -1.12, 1.55, 2.2, 0.74, 0.47)
    pane(c, 1.72, 1.55, 2.2, 0.74, -0.52, 1)
    for y in (-2.4, 2.42):
        c.box((0, y, 0.72), (2.0, 0.22, 0.3), HUB, 0.08)
    lights(c, -2.38, 0.72, 1.12, 0.22)
    lights(c, 2.38, 0.74, 1.1, 0.14, "#ee4a44")
    wheels(c, (-1.45, 1.45), 1.05, 0.5)
    if kind == "taxi":
        c.box((0, -0.1, 2.5), (0.7, 0.34, 0.34), "#ffffff", 0.06)
        for s in (-1, 1):
            for k in range(9):
                for j in range(2):
                    if (k + j) % 2 == 0:
                        y, z = -1.3 + 0.3 * k, 1.18 + 0.13 * j
                        c.face([(s * 1.07, y, z), (s * 1.07, y + 0.3, z), (s * 1.07, y + 0.3, z + 0.13), (s * 1.07, y, z + 0.13)], "#33384a", out=(s, 0, 0))
    if kind == "police":
        c.box((0, -0.1, 2.48), (1.3, 0.4, 0.26), "#ffffff", 0.05)
        for s in (-1, 1):
            c.box((s * 0.5, -0.1, 2.56), (0.5, 0.44, 0.36), "#3f9bff", 0.1, kind="glow")
            c.face([(s * 1.075, -0.8, 0.7), (s * 1.075, 0.9, 0.7), (s * 1.075, 0.9, 1.42), (s * 1.075, -0.8, 1.42)], "#ffffff", out=(s, 0, 0))
            c.face([(s * 1.085, 0.05 + 0.3 * math.cos(TAU * k / 10 + math.pi / 2) * (1 if k % 2 == 0 else 0.45), 1.06 + 0.3 * math.sin(TAU * k / 10 + math.pi / 2) * (1 if k % 2 == 0 else 0.45)) for k in range(10)], GOLD, out=(s, 0, 0))
    return c


THINGS["car_red"] = lambda: sedan("#e8564c", "#fdf1dc")
THINGS["car_mint"] = lambda: sedan("#5cbf9f")
THINGS["car_blue"] = lambda: sedan("#5a9be0", "#eef5fb")
THINGS["car_orange"] = lambda: sedan("#f39a3c")
THINGS["taxi"] = lambda: sedan("#ffc933", kind="taxi")
THINGS["police"] = lambda: sedan("#35447a", "#ffffff", "police")


@thing
def bus():
    c = Mason()
    hull(c, [(-4.6, 0.6), (-4.7, 2.2), (-4.45, 5.0), (-4.1, 5.35), (4.4, 5.35), (4.7, 5.0), (4.7, 0.6)], 1.35, "#dd4038", bevel=0.25)
    for z0, z1 in ((1.75, 2.75), (3.6, 4.5)):
        for k in range(6):
            x = -3.9 + 1.37 * k
            glass(c, [(x, z0), (x + 1.12, z0), (x + 1.12, z1), (x, z1)], 1.35)
        pane(c, -4.70 if z0 < 2 else -4.62, z0, z1, 1.08, 0.04)
        pane(c, 4.72, z0, z1, 1.0, 0.0, 1)
    for z in (1.35, 3.1):
        for s in (-1, 1):
            c.face([(s * 1.37, -4.5, z), (s * 1.37, 4.5, z), (s * 1.37, 4.5, z + 0.2), (s * 1.37, -4.5, z + 0.2)], "#ffe2a8", out=(s, 0, 0))
    c.box((0, -4.72, 0.95), (1.1, 0.2, 0.8), STEEL, 0.06)
    lights(c, -4.74, 0.95, 1.15, 0.26)
    lights(c, 4.72, 1.0, 1.0, 0.16, "#ffb0a0")
    c.box((0, -4.74, 3.2), (1.9, 0.1, 0.42), "#2f3550", 0.0)
    c.box((0, 0, 5.4), (2.2, 8.2, 0.2), SNOW, 0.08)
    wheels(c, (-3.0, 2.9), 1.35, 0.62)
    return c


@thing
def tram():
    c = Mason()
    b, w = "#3f7fc4", "#ffe6b0"
    hull(c, [(-5.6, 0.5), (-5.85, 1.0), (-5.85, 1.75), (5.85, 1.75), (5.85, 1.0), (5.6, 0.5)], 1.35, b, bevel=0.15)
    hull(c, [(-5.8, 1.75), (-5.45, 3.5), (5.45, 3.5), (5.8, 1.75)], 1.3, w, bevel=0.12)
    hull(c, [(-5.7, 3.45), (-5.2, 3.95), (5.2, 3.95), (5.7, 3.45)], 1.45, "#9aa8b8", bevel=0.15)
    hull(c, [(-4.0, 3.9), (-3.8, 4.3), (3.8, 4.3), (4.0, 3.9)], 0.8, STEEL, bevel=0.1)
    for k in range(8):
        x = -5.0 + 1.27 * k
        glass(c, [(x, 2.0), (x + 1.0, 2.0), (x + 1.0, 3.25), (x, 3.25)], 1.3)
    for o in (-1, 1):
        for s in (-1, 0, 1):
            c.at(turn=SIDE).face([(o * 5.78, s * 0.8 - 0.35, 2.05), (o * 5.78, s * 0.8 + 0.35, 2.05), (o * 5.54, s * 0.8 + 0.35, 3.2), (o * 5.54, s * 0.8 - 0.35, 3.2)], GLASS, out=(o, 0, 0.1))
            c.at()
        c.ball((0, o * 5.88, 1.35), (0.34, 0.14, 0.34), LAMP, 10, 6)
        for s in (-1, 1):
            c.face([(s * 1.37, o * 0.3, 1.2), (s * 1.37, o * 5.5, 1.2), (s * 1.37, o * 5.5, 1.38), (s * 1.37, o * 0.3, 1.38)], GOLD, out=(s, 0, 0))
    for a, d in (((0, -0.9, 4.3), (0, 0.5, 5.2)), ((0, 0.5, 5.2), (0, -0.6, 6.0))):
        for s in (-0.4, 0.4):
            c.stick((s, a[1], a[2]), (s, d[1], d[2]), 0.07, STEEL_DARK, 5)
    c.box((0, -0.6, 6.05), (2.0, 0.2, 0.1), STEEL_DARK, 0.0)
    wheels(c, (-3.6, -2.4, 2.4, 3.6), 1.2, 0.5)
    return c


@thing
def icecream():
    c = Mason()
    hull(c, [(-2.9, 0.55), (-2.95, 1.6), (-2.45, 2.75), (-2.2, 3.0), (2.9, 3.0), (2.9, 0.55)], 1.2, "#fff3dd", bevel=0.2)
    for s in (-1, 1):
        c.face([(s * 1.22, -2.7, 0.6), (s * 1.22, 2.75, 0.6), (s * 1.22, 2.75, 1.25), (s * 1.22, -2.7, 1.25)], "#f79fb5", out=(s, 0, 0))
    glass(c, [(-2.5, 1.7), (-2.15, 2.6), (-1.3, 2.6), (-1.3, 1.7)], 1.2)
    glass(c, [(0.0, 1.5), (0.0, 2.55), (2.2, 2.55), (2.2, 1.5)], 1.2)
    pane(c, -2.97, 1.7, 2.65, 0.95, 0.46)
    for s in (-1, 1):
        for k in range(6):
            y = -0.1 + 0.42 * k
            c.face([(s * 1.2, y, 2.85), (s * 1.2, y + 0.42, 2.85), (s * 1.95, y + 0.42, 2.45), (s * 1.95, y, 2.45)], "#f27f9d" if k % 2 else "#ffffff", out=(s * 0.5, 0, 1))
    c.at((0, 0.2, 3.0), (0, -0.35, 0)).lathe([(0.08, 0), (0.75, 1.75), (0.8, 1.9)], ["#e0a050", "#c98538"], 12)
    c.at()
    for x, y, z, col in ((-0.95, 0.0, 4.95, "#ff9dbb"), (-0.3, 0.3, 5.1, "#fff0d0"), (-0.75, 0.3, 5.6, "#8fe0d0")):
        c.ball((x, y, z), 0.62, col, 10, 7)
    c.ball((-0.65, 0.2, 6.3), 0.18, RED, 6, 4)
    lights(c, -2.97, 0.85, 1.05, 0.22)
    c.box((0, -2.97, 0.7), (2.2, 0.2, 0.28), HUB, 0.07)
    wheels(c, (-1.75, 1.85), 1.2, 0.55)
    return c


@thing
def firetruck():
    c = Mason()
    r = "#e0413a"
    hull(c, [(-4.1, 0.6), (-4.2, 1.7), (-3.9, 2.95), (-3.6, 3.15), (-1.7, 3.15), (-1.7, 0.6)], 1.3, r, bevel=0.2)
    hull(c, [(-1.7, 0.6), (-1.7, 2.8), (4.1, 2.8), (4.1, 0.6)], 1.3, r, bevel=0.15)
    for s in (-1, 1):
        c.face([(s * 1.32, -4.0, 1.25), (s * 1.32, 4.0, 1.25), (s * 1.32, 4.0, 1.5), (s * 1.32, -4.0, 1.5)], "#ffe27a", out=(s, 0, 0))
        for k in range(3):
            y = -1.3 + 1.75 * k
            c.face([(s * 1.33, y, 1.65), (s * 1.33, y + 1.5, 1.65), (s * 1.33, y + 1.5, 2.55), (s * 1.33, y, 2.55)], STEEL, out=(s, 0, 0))
    glass(c, [(-3.75, 1.75), (-3.5, 2.75), (-2.9, 2.75), (-2.9, 1.75)], 1.3)
    glass(c, [(-2.75, 1.75), (-2.75, 2.75), (-1.95, 2.75), (-1.95, 1.75)], 1.3)
    pane(c, -4.22, 1.75, 2.8, 1.05, 0.26)
    for s in (-1, 1):
        c.box((s * 0.6, -3.0, 3.3), (0.6, 0.4, 0.34), "#4aa8ff" if s > 0 else "#ff6a4a", 0.1, kind="glow")
        c.tube([(s * 0.45, -2.4, 3.55), (s * 0.45, 4.3, 3.25)], 0.09, HUB, 5)
    for k in range(11):
        y = -2.1 + 0.6 * k
        c.stick((-0.45, y, 3.54 - 0.045 * k), (0.45, y, 3.54 - 0.045 * k), 0.06, HUB, 4)
    c.at((0, 3.0, 2.8)).lathe([(0.9, 0), (0.8, 0.35)], STEEL_DARK, 12)
    c.at()
    lights(c, -4.2, 0.95, 1.1, 0.24)
    c.box((0, -4.25, 0.72), (2.5, 0.25, 0.35), HUB, 0.08)
    wheels(c, (-2.9, 1.6, 2.9), 1.3, 0.62)
    return c


# --- along the streets ---

@thing
def lamp():
    c = Mason()
    c.lathe([(0.42, 0), (0.42, 0.25), (0.26, 0.5), (0.2, 1.1), (0.11, 1.3), (0.09, 5.2), (0.13, 5.3)], GREEN, 8)
    c.tube([(0, 0, 5.2), (0, -0.25, 5.8), (0, -0.9, 5.95), (0, -1.35, 5.6)], 0.07, GREEN, 5, steps=3)
    c.at((0, -1.35, 4.75))
    c.lathe([(0.2, 0), (0.34, 0.7)], LAMP, 6, kind="glow", caps=False)
    c.lathe([(0.42, 0.7), (0.12, 0.95), (0, 1.0)], GREEN, 6)
    c.lathe([(0.12, -0.12), (0.22, 0.0)], GREEN, 6)
    c.at()
    c.ball((0, -0.75, 6.02), (0.2, 0.55, 0.14), SNOW, 8, 4)
    return c


@thing
def light():
    """The traffic light."""
    c = Mason()
    c.lathe([(0.35, 0), (0.35, 0.2), (0.1, 0.35), (0.1, 3.0)], "#454d60", 8)
    c.box((0, 0, 3.9), (0.75, 0.6, 1.9), "#454d60", 0.12)
    for k, col in enumerate(("#4fd06a", "#ffc23c", "#f2493f")):
        for s in (-1, 1):
            c.ball((0, s * 0.3, 3.33 + 0.57 * k), (0.2, 0.08, 0.2), col, 8, 4, kind="glow")
    c.ball((0, 0, 4.9), (0.45, 0.4, 0.18), SNOW, 8, 4)
    return c


@thing
def bench():
    c = Mason()
    for k in range(3):
        c.box((0, -0.35 + 0.28 * k, 0.55), (2.3, 0.22, 0.1), WOOD, 0.03)
        c.box((0, 0.42 + 0.05 * k, 0.85 + 0.26 * k), (2.3, 0.1, 0.2), WOOD, 0.03)
    for s in (-0.95, 0.95):
        c.tube([(s, -0.45, 0), (s, -0.4, 0.5), (s, 0.35, 0.5), (s, 0.5, 1.5)], 0.07, GREEN, 5)
        c.tube([(s, 0.4, 0), (s, 0.35, 0.5)], 0.07, GREEN, 5)
        c.tube([(s, -0.42, 0.5), (s, -0.45, 0.85), (s, 0.4, 0.95)], 0.05, GREEN, 5)
    c.ball((0.3, -0.1, 0.62), (0.7, 0.35, 0.12), SNOW, 10, 4)
    return c


@thing
def tree():
    c = Mason()
    c.tube([(0, 0, 0), (0.1, 0, 1.2), (0, 0, 2.6)], [0.42, 0.28, 0.24], WOOD_DARK, 7)
    for x, y, z, r in ((0, 0, 4.0, 1.9), (-1.2, 0.2, 3.5, 1.25), (1.2, -0.2, 3.6, 1.3), (0.1, -1.0, 3.5, 1.2), (0.1, 1.1, 3.6, 1.2)):
        c.ball((x, y, z), (r, r, r * 0.88), lambda i, k: "#4f9a58" if i < 1 else "#68b866" if i < 3 else "#84cf78", 8, 4)
    c.ball((0, 0, 4.65), (1.75, 1.65, 1.25), SNOW, 9, 4, low=0.45)
    c.ball((-1.35, 0.2, 4.0), (1.0, 1.0, 0.75), SNOW, 7, 3, low=0.5)
    c.ball((1.35, -0.2, 4.1), (1.05, 1.05, 0.75), SNOW, 7, 3, low=0.5)
    c.ball((0, 0, 0), (0.95, 0.95, 0.3), SNOW, 10, 4)
    return c


@thing
def fir():
    c = Mason()
    c.stick((0, 0, 0), (0, 0, 1.2), 0.3, WOOD_DARK, 7)
    for k, (z, r, h) in enumerate(((0.9, 1.95, 2.2), (2.3, 1.55, 2.0), (3.6, 1.1, 1.9))):
        c.at((0, 0, z), (0, 0, k * 0.4)).lathe([(r * 0.75, 0.1), (r, 0), (r * 0.5, h * 0.52), (0.0, h)], ["#2f7a56", "#3f9468", "#4aa675"], 9, sharp=60)
        c.lathe([(r * 0.90, h * 0.10), (r * 0.72, h * 0.34), (r * 0.5, h * 0.60), (0, h * 1.05)], [SNOW_LOW, SNOW, SNOW], 9, sharp=60, caps=False)
    c.at()
    c.ball((0, 0, 0), (1.1, 1.1, 0.3), SNOW, 10, 4)
    return c


@thing
def hydrant():
    c = Mason()
    r = "#e2453c"
    c.lathe([(0.42, 0), (0.42, 0.12), (0.3, 0.16), (0.3, 0.75), (0.38, 0.78), (0.38, 0.88), (0.3, 0.92), (0.22, 1.12), (0, 1.2)], r, 10)
    c.stick((0, 0, 1.15), (0, 0, 1.3), 0.09, r, 6)
    for s in (-1, 1):
        c.stick((0, 0, 0.6), (s * 0.5, 0, 0.6), 0.14, RED_DARK, 8)
    c.at((0, -0.3, 0.6), (math.pi / 2, 0, 0)).lathe([(0.2, 0), (0.2, 0.14), (0, 0.16)], RED_DARK, 8)
    c.at()
    return c


@thing
def fountain():
    """A penguin of stone; the water comes from the game."""
    c = Mason()
    c.lathe([(5.4, 0), (5.4, 0.9), (5.6, 0.95), (5.6, 1.25), (4.9, 1.25), (4.8, 0.55), (0, 0.55)], [STONE, STONE_LIGHT, STONE_LIGHT, STONE_LIGHT, STONE_DARK, "#6cc6e6"], 24, caps=False)
    c.lathe([(1.0, 0.5), (0.6, 1.0), (0.5, 2.0), (1.0, 2.3), (2.5, 2.9), (2.6, 3.2), (2.3, 3.15), (0, 2.9)], [STONE_DARK, STONE, STONE, STONE, STONE_LIGHT, STONE, "#8fdcf2"], 20, caps=False)
    g, l = "#cfc8bd", "#ebe5da"
    c.ball((0, 0, 4.2), (0.95, 0.85, 1.25), g, 14, 9)
    c.ball((0, -0.25, 4.1), (0.72, 0.68, 1.0), l, 12, 8)
    c.ball((0, 0, 5.7), (0.8, 0.75, 0.72), g, 14, 8)
    c.ball((0, -0.3, 5.6), (0.6, 0.52, 0.5), l, 12, 7)
    c.at((0, -0.78, 5.6), (math.pi / 2, 0, 0)).lathe([(0.2, 0), (0.0, 0.4)], "#b5ac9e", 8)
    c.at()
    for s in (-1, 1):
        c.ball((s * 0.27, -0.72, 5.8), (0.09, 0.06, 0.12), "#6a6570", 6, 4)
        c.ball((s * 1.25, 0, 4.9), (0.26, 0.2, 0.85), g, 9, 6, rot=(0, s * 0.95, 0))
        c.ball((s * 0.4, -0.3, 3.05), (0.35, 0.5, 0.15), g, 8, 4)
    c.ball((0, 0, 6.3), (0.5, 0.48, 0.2), SNOW, 10, 4)
    c.solid_round(0, 0, 5.5, 0, 1.25).solid_round(0, 0, 1.6, 0, 6.3)
    return c


@thing
def kiosk():
    """Kites, balloons and hot cocoa."""
    c = Mason()
    c.box((0, 0, 0.75), (4.2, 2.2, 1.5), WOOD, 0.05)
    for k in range(6):
        c.box((-1.9 + 0.76 * k, -1.13, 0.75), (0.08, 0.06, 1.4), WOOD_DARK, 0.0)
    c.box((0, -0.2, 1.55), (4.6, 2.8, 0.14), "#d19a58", 0.04)
    for x in (-1.95, 1.95):
        for y in (-1.0, 1.0):
            c.box((x, y, 2.4), (0.16, 0.16, 1.9), WOOD_DARK, 0.0)
    for k in range(8):
        a, b = -2.5 + 0.625 * k, -1.875 + 0.625 * k
        col = "#f5893a" if k % 2 else "#fff3da"
        c.face([(a, -1.9, 2.95), (b, -1.9, 2.95), (b, 0, 3.9), (a, 0, 3.9)], col, out=(0, -1, 1))
        c.face([(a, 1.6, 3.0), (b, 1.6, 3.0), (b, 0, 3.9), (a, 0, 3.9)], col, out=(0, 1, 1))
        c.face([(a, -1.9, 2.95), (b, -1.9, 2.95), ((a + b) / 2, -1.92, 2.6)], col, out=(0, -1, 0))
    c.box((0, 0.1, 3.95), (5.0, 1.5, 0.28), SNOW, 0.13)
    for k, (x, y, z, col) in enumerate(((2.9, -0.6, 4.6, "#f2564c"), (3.5, -0.3, 4.1, "#5aa9e6"), (2.5, -0.3, 5.1, "#ffc93c"), (3.2, 0.2, 5.3, "#8fd06a"), (3.8, 0.2, 4.8, "#a77be0"))):
        c.ball((x, y, z), (0.45, 0.45, 0.55), col, 10, 7)
        c.stick((x, y, z - 0.5), (2.5, -0.9, 1.7), 0.02, "#8a8f9c", 3, caps=False)
    for s, col in ((-1, "#4fb0ff"), (-0.55, "#5fd08a")):
        x = s * 2.3
        c.face([(x, -1.5, 2.5), (x + 0.45, -1.45, 1.85), (x, -1.4, 0.9), (x - 0.45, -1.45, 1.85)], [col, "#ffd23c", "#f2564c", "#ffffff"], out=(0, -1, 0))
    c.solid(-2.3, -1.6, 0, 2.3, 1.1, 1.6).solid(-2.5, -1.9, 2.9, 2.5, 1.6, 3.6)
    return c


# --- on the roofs ---

@thing
def watertower():
    c = Mason()
    for x in (-1.6, 1.6):
        for y in (-1.6, 1.6):
            c.box((x, y, 1.5), (0.32, 0.32, 3.0), WOOD_DARK, 0.0)
    for s in (-1, 1):
        c.stick((-1.6, s * 1.6, 0.3), (1.6, s * 1.6, 2.7), 0.1, WOOD_DARK, 4)
        c.stick((s * 1.6, -1.6, 2.7), (s * 1.6, 1.6, 0.3), 0.1, WOOD_DARK, 4)
    c.box((0, 0, 3.05), (4.4, 4.4, 0.3), WOOD, 0.05)
    c.lathe([(1.95, 3.2), (2.0, 6.4)], lambda i, k: ("#c08748", "#b0773c")[k % 2], 16, sharp=10)
    for z in (3.7, 4.8, 5.9):
        c.lathe([(2.06, z), (2.06, z + 0.14)], STEEL_DARK, 16, caps=False)
    c.lathe([(2.35, 6.3), (2.3, 6.45), (0, 8.3)], ["#8a5630", "#9a6338"], 16, caps=False)
    c.lathe([(1.5, 7.15), (1.0, 7.72), (0, 8.5)], [SNOW_LOW, SNOW], 12, caps=False)
    for s in (-0.25, 0.25):
        c.stick((s + 1.2, -2.15, 0), (s + 1.2, -2.15, 6.4), 0.05, STEEL, 4)
    for k in range(12):
        c.stick((0.95, -2.15, 0.5 + 0.5 * k), (1.45, -2.15, 0.5 + 0.5 * k), 0.04, STEEL, 4)
    c.solid(-2.2, -2.2, 2.9, 2.2, 2.2, 3.2).solid_round(0, 0, 2.0, 3.2, 6.5).solid_round(0, 0, 1.2, 6.5, 7.6)
    return c


@thing
def fan():
    c = Mason()
    c.box((0, 0, 0.4), (4.4, 4.4, 0.8), STEEL, 0.12)
    c.lathe([(1.9, 0.8), (1.95, 1.25), (1.7, 1.3), (1.65, 0.9), (0, 0.85)], [STEEL_DARK, HUB, STEEL_DARK, "#4a5468"], 20, caps=False)
    for r in (0.6, 1.1):
        c.lathe([(r, 1.24), (r + 0.06, 1.28), (r + 0.1, 1.24)], HUB, 16, caps=False)
    for k in range(8):
        a = TAU * k / 8
        c.stick((0.2 * math.cos(a), 0.2 * math.sin(a), 1.25), (1.75 * math.cos(a), 1.75 * math.sin(a), 1.25), 0.04, HUB, 4, caps=False)
    for s in (-1, 1):
        c.box((s * 2.22, 0, 0.4), (0.06, 2.6, 0.4), "#ffd23c", 0.0)
    b = Mason()
    for k in range(5):
        b.at((0, 0, 1.05), (0, 0, TAU * k / 5)).face([(0.2, -0.12, -0.08), (1.55, -0.45, -0.1), (1.6, 0.35, 0.08), (0.2, 0.12, 0.06)], "#8fa0b5", out=(0, 0, 1))
    b.at().ball((0, 0, 1.08), (0.3, 0.3, 0.14), "#ffd23c", 8, 4)
    c.solid(-2.2, -2.2, 0, 2.2, 2.2, 0.8)
    return [("Body", c, (0, 0, 0)), ("Spin", b, (0, 0, 0))]


@thing
def trampoline():
    c = Mason()
    for k in range(6):
        a = TAU * k / 6
        c.stick((2.5 * math.cos(a), 2.5 * math.sin(a), 0), (2.35 * math.cos(a), 2.35 * math.sin(a), 1.0), 0.1, STEEL_DARK, 6)
    colors = ("#4f9fe8", "#ffc93c", "#f27f9d")
    c.lathe([(2.8, 0.95), (2.8, 1.12), (2.0, 1.16), (2.0, 1.0)], lambda i, k: colors[(k // 4) % 3], 24, caps=False)
    c.lathe([(2.05, 1.03), (0, 1.0)], "#4b5268", 24, caps=False)
    c.at((0, 0, 1.06))
    c.face([(0.95 * (1 if k % 2 == 0 else 0.45) * math.sin(TAU * k / 10), 0.95 * (1 if k % 2 == 0 else 0.45) * math.cos(TAU * k / 10), 0) for k in range(10)], "#ffd84a", out=(0, 0, 1))
    c.at()
    return c


@thing
def dish():
    c = Mason()
    for k in range(3):
        a = TAU * k / 3 + 0.5
        c.stick((1.1 * math.cos(a), 1.1 * math.sin(a), 0), (0, 0, 1.2), 0.1, STEEL_DARK, 5)
    c.stick((0, 0, 0.9), (0, 0.2, 2.0), 0.16, STEEL, 6)
    c.at((0, 0, 2.6), (0.9, 0, 0)).lathe([(0.3, -0.35), (1.0, -0.22), (1.6, 0.12), (1.9, 0.5), (1.82, 0.55), (1.5, 0.2), (0.9, -0.1), (0, -0.2)], [STEEL, STEEL, STEEL, HUB, "#eef3f8", "#dfe7ef", "#eef3f8"], 18, caps=False)
    for k in range(3):
        a = TAU * k / 3
        c.stick((1.5 * math.cos(a), 1.5 * math.sin(a), 0.2), (0, 0, 1.5), 0.05, STEEL_DARK, 4)
    c.ball((0, 0, 1.55), 0.22, RED, 8, 5)
    c.at()
    return c


@thing
def garden():
    c = Mason()
    c.box((0, 0, 0.4), (4.2, 2.6, 0.8), WOOD, 0.06)
    c.box((0, 0, 0.78), (3.9, 2.3, 0.12), "#6b4a36", 0.0)
    colors = ("#f2564c", "#ffc93c", "#f59ac0", "#ffffff", "#a77be0", "#ff8a3c")
    for k in range(18):
        x, y = -1.7 + 0.68 * (k % 6), -0.75 + 0.75 * (k // 6)
        x += 0.12 * math.sin(k * 5.1)
        z = 1.35 + 0.18 * math.sin(k * 3.3)
        c.stick((x, y, 0.8), (x, y, z), 0.035, "#4f9a58", 4, caps=False)
        c.ball((x, y, 0.95), (0.26, 0.26, 0.14), "#5fb362", 5, 2)
        c.ball((x, y, z), (0.21, 0.21, 0.13), colors[k % 6], 5, 2)
    return c


@thing
def hedge():
    c = Mason()
    c.box((0, 0, 0.55), (4.0, 1.0, 1.1), "#4f9a58", 0.22, edge="#68b866")
    c.box((0, 0, 1.15), (4.05, 1.05, 0.3), SNOW, 0.14)
    return c


@thing
def snowman():
    """Stands about in the streets until a hero comes flying."""
    c = Mason()
    c.ball((0, 0, 0.6), (0.72, 0.72, 0.64), lambda i, k: SNOW_LOW if i < 1 else SNOW, 12, 7)
    c.ball((0, 0, 1.5), (0.5, 0.5, 0.47), SNOW, 12, 7)
    c.ball((0, 0, 2.15), (0.37, 0.37, 0.35), SNOW, 12, 7)
    for s in (-1, 1):
        c.ball((s * 0.13, -0.33, 2.24), 0.05, "#2f3446", 6, 4)
        c.tube([(s * 0.45, 0, 1.6), (s * 0.85, -0.1, 1.95), (s * 1.0, -0.1, 2.2)], [0.045, 0.035, 0.025], WOOD_DARK, 4)
    c.at((0, -0.34, 2.13), (math.pi / 2, 0, 0)).lathe([(0.07, 0), (0, 0.38)], "#f5893a", 6)
    c.at()
    for z in (1.4, 1.62):
        c.ball((0, -0.47, z), 0.05, "#2f3446", 6, 4)
    c.lathe([(0.36, 1.82), (0.42, 1.88), (0.38, 1.98)], "#e2453c", 12, caps=False)
    c.at((0, 0, 2.42)).lathe([(0.36, 0), (0.34, 0.06), (0.26, 0.08), (0.3, 0.42), (0, 0.44)], ["#4f9fe8", "#4f9fe8", "#4f9fe8", "#6fb5f2"], 10)
    c.at()
    return c


@thing
def ring():
    """A ring to fly through: inside 3.2 m."""
    c = Mason()
    R, r = 3.5, 0.34
    n, m = 32, 8
    for k in range(n):
        for j in range(m):
            q = []
            for a, b in ((k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)):
                u, v = TAU * a / n, TAU * b / m
                q.append((Vector(((R + r * math.cos(v)) * math.cos(u), r * math.sin(v), (R + r * math.cos(v)) * math.sin(u))), Vector((math.cos(v) * math.cos(u), math.sin(v), math.cos(v) * math.sin(u)))))
            c.face([p for p, _ in q], "#ffffff", [x for _, x in q])
    return c


@thing
def goldfish():
    c = Mason()
    b, l, f = "#ffc62e", "#ffe27a", "#f5a51e"
    c.ball((0, 0, 0), (0.95, 0.42, 0.66), lambda i, k: l if i < 3 else b, 16, 9)
    for s in (-1, 1):
        c.ball((-0.55, s * 0.32, 0.14), (0.16, 0.08, 0.16), "#ffffff", 9, 5)
        c.ball((-0.60, s * 0.37, 0.14), (0.09, 0.06, 0.09), "#3a2f2a", 7, 4)
        c.at((-0.05, s * 0.38, -0.12), (s * 0.5, 0.2, 0)).block([(0, 0.16), (0.5, 0.26), (0.58, 0), (0.45, -0.24), (0, -0.14)], -0.05, 0.05, f)
        c.at()
    c.block([(0.8, 0), (1.45, 0.72), (1.6, 0.62), (1.32, 0), (1.6, -0.62), (1.45, -0.72)], -0.08, 0.08, f)
    c.block([(-0.35, 0.55), (-0.1, 1.0), (0.5, 0.86), (0.6, 0.45)], -0.07, 0.07, f)
    c.ball((-0.95, 0, -0.04), (0.12, 0.2, 0.15), "#f58a4a", 7, 5)
    return c


# --- the bay ---

@thing
def lighthouse():
    c = Mason()
    c.lathe([(16, -3), (15, -0.5), (11.5, 1.2), (7.5, 2.2), (0, 2.6)], ["#8f9db0", "#a9b6c6", SNOW, SNOW], 14, sharp=60, caps=False)
    for k in range(6):
        a = TAU * k / 6 + 0.3
        c.ball((11 * math.cos(a), 11 * math.sin(a), 0.2), (3.2 + k % 2, 2.4, 1.9), "#9aa8ba", 7, 4, rot=(0, 0, a))
        c.ball((11 * math.cos(a), 11 * math.sin(a), 1.2), (2.4 + k % 2, 1.9, 1.3), SNOW, 8, 4, rot=(0, 0, a))
    rows = [(4.3, 2.2), (3.9, 7.5), (3.6, 12.8), (3.3, 18.1), (3.0, 23.4)]
    c.lathe(rows, ["#e2453c", "#ffffff", "#e2453c", "#ffffff"], 18, caps=False)
    c.lathe([(3.0, 23.2), (4.2, 23.5), (4.2, 24.0), (0, 24.0)], [STEEL_DARK, STEEL, STEEL], 18, caps=False)
    for k in range(12):
        a = TAU * k / 12
        c.stick((4.0 * math.cos(a), 4.0 * math.sin(a), 24), (4.0 * math.cos(a), 4.0 * math.sin(a), 25.3), 0.07, STEEL_DARK, 4)
    c.lathe([(4.05, 25.2), (4.05, 25.4)], STEEL_DARK, 18, caps=False)
    c.lathe([(2.1, 24), (2.1, 27.6)], LAMP, 12, kind="glow", caps=False)
    for k in range(6):
        a = TAU * k / 6
        c.stick((2.15 * math.cos(a), 2.15 * math.sin(a), 24), (2.15 * math.cos(a), 2.15 * math.sin(a), 27.6), 0.12, STEEL_DARK, 4)
    c.lathe([(2.7, 27.5), (2.6, 27.9), (0.2, 30.2), (0, 30.3)], ["#c93a34", "#e2453c", "#e2453c"], 16, caps=False)
    c.ball((0, 0, 29.6), (1.3, 1.3, 0.9), SNOW, 10, 5, low=0.5)
    c.ball((0, 0, 30.8), 0.35, GOLD, 8, 5)
    c.door(0, -4.1, 1.7, 3.0, WOOD, "#ffffff")
    c.solid_round(0, 0, 14, -3, 0.9).solid_round(0, 0, 9, 0.9, 2.3).solid_round(0, 0, 3.8, 2.3, 23.4).solid_round(0, 0, 4.2, 23.4, 24).solid_round(0, 0, 2.3, 24, 28.6)
    return c


@thing
def bridge():
    """A red hanging bridge 250 m long, along Y from 0 (the shore) to -250... the deck 9 m over the water."""
    c = Mason()
    r, d = "#e2604c", "#b9463c"
    c.box((0, -125, 8.5), (15, 250, 1.2), d, 0.0)
    c.face([(-6.6, -250, 9.15), (6.6, -250, 9.15), (6.6, 0, 9.15), (-6.6, 0, 9.15)], "#6d7688", out=(0, 0, 1))
    for k in range(25):
        c.face([(-0.2, -246 + 10 * k, 9.19), (0.2, -246 + 10 * k, 9.19), (0.2, -241 + 10 * k, 9.19), (-0.2, -241 + 10 * k, 9.19)], "#ffffff", out=(0, 0, 1))
    for s in (-1, 1):
        c.box((s * 7.1, -125, 9.9), (0.35, 250, 0.3), r, 0.0)
        for k in range(50):
            c.box((s * 7.1, -2.5 - 5 * k, 9.5), (0.25, 0.25, 1.0), r, 0.0, skip=("-z", "+z"))
    for y in (-60, -190):
        for s in (-1, 1):
            c.box((s * 8.2, y, 20), (2.6, 3.6, 52), r, 0.15)
            c.box((s * 8.2, y, 46.4), (3.2, 4.2, 0.9), SNOW, 0.3)
            c.box((s * 8.2, y, -4), (5, 8, 5), STONE_DARK, 0.0)
            c.solid(s * 8.2 - 1.3, y - 1.8, -6, s * 8.2 + 1.3, y + 1.8, 46.5)
        for z in (20, 32, 43):
            c.box((0, y, z), (14.5, 2.2, 2.0), r, 0.0)
            c.solid(-7, y - 1.1, z - 1, 7, y + 1.1, z + 1)
    def cable(y):
        if y > -60:
            t = -y / 60
            return 10 + 35 * t * t
        if y > -190:
            t = (y + 125) / 65
            return 13 + 32 * t * t
        t = (y + 250) / 60
        return 10 + 35 * t * t
    for s in (-1, 1):
        ys = [-250 + 10 * k for k in range(26)]
        c.tube([(s * 7.6, y, cable(y)) for y in ys], 0.32, d, 5)
        for y in ys[1:-1]:
            if cable(y) > 11:
                c.stick((s * 7.6, y, 9.8), (s * 7.6, y, cable(y)), 0.09, d, 3, caps=False)
    c.solid(-7.5, -250, 7.9, 7.5, 0, 9.15)
    # the street going up to it, over the road along the shore
    n = 13
    for k in range(n):
        a, b = 52 * k / n, 52 * (k + 1) / n
        za, zb = 9.15 * (1 - a / 52), 9.15 * (1 - b / 52)
        c.face([(-6, a, za), (6, a, za), (6, b, zb), (-6, b, zb)], "#6d7688", out=(0, 0, 1))
        for s in (-1, 1):
            c.face([(s * 6, a, za - 1.0), (s * 6, b, zb - 1.0), (s * 6, b, zb + 0.5), (s * 6, a, za + 0.5)], r, out=(s, 0, 0))
            c.face([(s * 5.7, a, za), (s * 5.7, b, zb), (s * 5.7, b, zb + 0.5), (s * 5.7, a, za + 0.5)], r, out=(-s, 0, 0))
            c.face([(s * 6, a, za + 0.5), (s * 6, b, zb + 0.5), (s * 5.7, b, zb + 0.5), (s * 5.7, a, za + 0.5)], SNOW, out=(0, 0, 1))
        c.face([(-6, a, za - 1.0), (-6, b, zb - 1.0), (6, b, zb - 1.0), (6, a, za - 1.0)], d, out=(0, 0, -1))
    for y in (0.6, 20, 30):
        for s in (-1, 1):
            z = 9.15 * (1 - y / 52) - 0.9
            c.box((s * 4.8, y, z / 2), (1.2, 1.2, z), STONE, 0.0, skip=("-z", "+z"))
            c.solid(s * 4.8 - 0.6, y - 0.6, 0, s * 4.8 + 0.6, y + 0.6, z)
    return c


@thing
def iceplate():
    """A floe in the bay."""
    c = Mason()
    edge = [(6.2 * (1 + 0.14 * math.sin(k * 2.4)) * math.cos(TAU * k / 11), 5.0 * (1 + 0.16 * math.cos(k * 1.9)) * math.sin(TAU * k / 11)) for k in range(11)]
    top = [(x * 0.94, y * 0.94) for x, y in edge]
    for k in range(11):
        j = (k + 1) % 11
        c.face([(*edge[k], -1.0), (*edge[j], -1.0), (*edge[j], 0.6), (*edge[k], 0.6)], ["#7fcbe6", "#7fcbe6", "#c8ecf8", "#c8ecf8"])
        c.face([(*edge[k], 0.6), (*edge[j], 0.6), (*top[j], 0.92), (*top[k], 0.92)], SNOW_LOW)
    c.face([(*p, 0.92) for p in top], SNOW, out=(0, 0, 1))
    c.ball((-2.5, 1.5, 0.9), (1.8, 1.4, 1.0), SNOW, 8, 4)
    c.solid_round(0, 0, 4.9, -1, 0.93)
    return c


@thing
def boat():
    """A little sailing boat."""
    c = Mason()
    c.at(turn=(0, 0, 0))
    rows = []
    for k in range(7):
        t = k / 6
        y = -4.2 + 8.4 * t
        w = 1.7 * math.sin(math.pi * min(1, 0.12 + t * 0.95)) ** 0.6 if k else 0.05
        rows.append((y, w, 1.5 + 0.7 * (1 - t) ** 2))
    for a, b in zip(rows, rows[1:]):
        for s in (-1, 1):
            c.face([(s * a[1] * 0.55, a[0], -0.5), (s * b[1] * 0.55, b[0], -0.5), (s * b[1], b[0], b[2]), (s * a[1], a[0], a[2])], ["#d8483f", "#d8483f", "#ffffff", "#ffffff"], out=(s, 0, 0.1))
            c.face([(s * a[1], a[0], a[2]), (s * b[1], b[0], b[2]), (0, b[0], b[2] - 0.15), (0, a[0], a[2] - 0.15)], WOOD, out=(0, 0, 1))
    c.face([(-rows[-1][1] * 0.55, 4.2, -0.5), (rows[-1][1] * 0.55, 4.2, -0.5), (rows[-1][1], 4.2, 1.5), (-rows[-1][1], 4.2, 1.5)], "#ffffff", out=(0, 1, 0))
    c.stick((0, -0.6, 1.4), (0, -0.6, 9.6), 0.12, WOOD_DARK, 6)
    c.stick((0, -0.6, 2.6), (0, 3.6, 2.6), 0.08, WOOD_DARK, 5)
    for s in (-1, 1):
        c.face([(0.03 * s, -0.4, 2.8), (0.03 * s, 3.5, 2.8), (0.03 * s, -0.4, 9.4)], ["#ffd66a", "#ff9d4a", "#ffe7a8"], out=(s, 0, 0))
        c.face([(0.03 * s, -0.8, 2.4), (0.03 * s, -3.8, 2.3), (0.03 * s, -0.8, 8.6)], "#fdf6ea", out=(s, 0, 0))
    c.solid(-1.4, -3.2, -0.5, 1.4, 4.0, 1.5)
    return c


build(THINGS, "things")
