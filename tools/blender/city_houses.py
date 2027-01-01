"""The houses of the city of the heroes (docs/references/hero_houses.jpg, hero_scene.jpg): assets/models/city/h_<id>.glb, their solid shapes: houses.json.
The front is -Y, the origin is the middle of the ground. Usage: tools/blender/build.sh "city_houses.py [id ...]" """
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city_kit import GLASS, GLASS_DARK, GOLD, GOLD_DARK, RED, RED_DARK, SNOW, SNOW_LOW, STONE, STONE_DARK, STONE_LIGHT, STYLES, TAU, WOOD, WOOD_DARK, Mason, arch, build, disc, mix, rect  # noqa: E402

# wall, trim, dark
COLORS = {"yellow": ("#f3c563", "#fbe6b4", "#cf9a3a"), "mint": ("#7fd0b8", "#d5f2e6", "#4fa592"), "coral": ("#ee8272", "#fbd3c0", "#c75a50"), "lilac": ("#b79be0", "#e6d9f8", "#8d72bd"),
          "sky": ("#86bfe8", "#dbeefb", "#5a94c4"), "rose": ("#f3a9b8", "#fde0e4", "#cf7a90")}
THINGS = {}


def house(f):
    THINGS["h_" + f.__name__.strip("_")] = f
    return f


def spire(c, x, y, z, tall, r, color=GOLD, ball=True):
    c.at().lathe([(r, z), (r * 0.55, z + tall * 0.35), (r * 0.15, z + tall * 0.95), (0.0, z + tall)], color, 8)
    c.at()
    if ball:
        c.ball((x, y, z + tall), r * 0.5, RED, 8, 5)


# --- towers ---

@house
def star():
    """The stepped golden tower with a star."""
    c = Mason()
    w, t, d = "#f0b54a", "#ffe3a0", "#c98a2e"
    c.storey(-15, -15, 15, 15, 0, 11, w, "square", 3.0, 3.6, roof=t)
    c.belt(-15, -15, 15, 15, 10.6, 1.0, 0.4, t)
    c.cap(-15.3, -15.3, 15.3, 15.3, 11.6, 1.0, 0.45)
    for k, (r, z0, z1, n) in enumerate(((11.5, 11, 40, 3.0), (8.6, 40, 66, 2.9), (5.6, 66, 82, 2.8))):
        c.storey(-r, -r, r, r, z0, z1, w, "strip", n, 7.2, roof=t, edge=0.8)
        for x in (-1, 1):  # ribs at the corners, lower than the middle
            for y in (-1, 1):
                h = z0 + (z1 - z0) * 0.62
                c.storey(x * r - 2.2, y * r - 2.2, x * r + 2.2, y * r + 2.2, z0, h, mix(w, "#fff0c0", 0.15), "strip", 2.2, 7.2, edge=0.5, solid=False)
                c.cap(x * r - 2.5, y * r - 2.5, x * r + 2.5, y * r + 2.5, h, k + x + y, 0.4)
        c.belt(-r, -r, r, r, z1 - 0.5, 0.9, 0.35, t)
        c.cap(-r - 0.3, -r - 0.3, r + 0.3, r + 0.3, z1 + 0.4, k * 2.0, 0.4)
        c.solid(-r - 2.2, -r - 2.2, z0, r + 2.2, r + 2.2, z0 + (z1 - z0) * 0.62)
    c.storey(-3.2, -3.2, 3.2, 3.2, 82, 89, w, "strip", 2.1, 7, roof=GOLD_DARK)
    c.lathe([(3.4, 89), (2.2, 90.4), (1.5, 94), (0.45, 101), (0.25, 106)], [GOLD_DARK, GOLD, GOLD, GOLD_DARK], 8)
    out = []
    for k in range(10):
        r = 2.1 if k % 2 == 0 else 0.95
        out.append((r * math.sin(TAU * k / 10), 107.5 + r * math.cos(TAU * k / 10)))
    c.block(out, -0.45, 0.45, "#ffd84a", GOLD_DARK)
    c.solid(-1.2, -1.2, 89, 1.2, 1.2, 105)
    c.door(0, -15, 3.4, 4.4, WOOD_DARK, t, 1)
    c.box((0, -16.6, 5.6), (8, 3.2, 0.7), t, 0.0)
    c.box((0, -16.6, 6.1), (8.2, 3.4, 0.5), SNOW, 0.2)
    return c


@house
def round():
    """The round tower of glass."""
    c = Mason()
    r, n = 12.5, 24
    for z0, z1, rr in ((4.5, 70, r), (71.5, 76, 8.0)):
        floors = max(1, int((z1 - z0) / 9.3 + 0.5))
        for k in range(n):
            a, b = TAU * k / n, TAU * (k + 1) / n
            p = [(rr * math.cos(t), rr * math.sin(t)) for t in (a, b)]
            c.panes([(*p[0], z0), (*p[1], z0), (*p[1], z1), (*p[0], z1)], 1, max(1, floors * 3), "glass", "#79d0dc")
            i = len(c.faces) - 1
            f = c.faces[i]
            c.faces[i] = (f[0], [Vector((q.x, q.y, 0)).normalized() for q in f[0]], *f[2:])
        for i in range(floors + 1):
            z = z0 + (z1 - z0) * i / floors
            c.lathe([(rr + 0.05, z - 0.45), (rr + 0.55, z - 0.35), (rr + 0.55, z + 0.35), (rr + 0.05, z + 0.45)], "#dff3f6", n, caps=False)
    for k in range(10):
        a = TAU * (k + 0.5) / 10
        c.stick((11.6 * math.cos(a), 11.6 * math.sin(a), 0), (11.6 * math.cos(a), 11.6 * math.sin(a), 4.4), 0.7, "#dff3f6", 8)
    c.lathe([(9, 0), (9, 4.5)], GLASS_DARK, 16, caps=False)
    c.lathe([(r + 0.9, 70), (r + 1.0, 71.3), (r + 0.3, 71.9), (0, 72.0)], ["#dff3f6", SNOW, SNOW], n, caps=False)
    c.lathe([(8.4, 75.9), (8.9, 76.4), (8.4, 77.2), (4.0, 77.9), (0, 78.0)], [SNOW_LOW, SNOW, SNOW, SNOW], n, caps=False)
    c.solid_round(0, 0, r + 0.5, 0, 71.9).solid_round(0, 0, 8.2, 71.9, 77.6)
    return c


@house
def twist():
    """The tower that turns by a quarter on its way up."""
    c = Mason()
    n, top, h = 20, 80.0, 11.0
    def ring(k):
        t = k / n
        a = 1.25 * (t * t * (3 - 2 * t)) + 0.0
        s = h * (1 - 0.16 * math.sin(math.pi * t))
        return [(s * (x * math.cos(a) - y * math.sin(a)), s * (x * math.sin(a) + y * math.cos(a)), 6 + (top - 6) * t) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(n):
        a, b = ring(k), ring(k + 1)
        for i in range(4):
            j = (i + 1) % 4
            col = "#6fc7b2" if i % 2 == 0 else "#f0a184"
            c.panes([a[i], a[j], b[j], b[i]], 5, 1, "square", col)
    c.storey(-11.5, -11.5, 11.5, 11.5, 0, 6, "#f3cdb4", "shop", 5.6, 6, roof="#fbe9dc")
    c.belt(-11.5, -11.5, 11.5, 11.5, 5.6, 0.8, 0.5, "#fbe9dc")
    t = ring(n)
    c.face(t, SNOW)
    low = [Vector(p) * 1 for p in t]
    for i in range(4):
        j = (i + 1) % 4
        p, q = low[i], low[j]
        out = (p + q) * 0.5
        out = Vector((out.x, out.y, 0)).normalized()
        m = [p + out * 0.4 - Vector((0, 0, 0.5)), q + out * 0.4 - Vector((0, 0, 0.5)), q + out * 0.35 + Vector((0, 0, 0.6)), p + out * 0.35 + Vector((0, 0, 0.6))]
        c.face(m, [SNOW_LOW, SNOW_LOW, SNOW, SNOW], out=out)
        c.face([m[3], m[2], q * 0.8 + Vector((0, 0, top * 0.2 + 0.9)), p * 0.8 + Vector((0, 0, top * 0.2 + 0.9))], SNOW, out=(0, 0, 1))
    c.face([p * 0.8 + Vector((0, 0, top * 0.2 + 0.9)) for p in low], SNOW, out=(0, 0, 1))
    c.door(0, -11.5, 3.0, 4.0, GLASS_DARK, "#fbe9dc", 1)
    c.solid(-11.5, -11.5, 0, 11.5, 11.5, 6).solid_round(0, 0, 11.6, 6, top + 0.7)
    return c


@house
def twin():
    """Two red towers and a bridge between them."""
    c = Mason()
    w, t = "#e06a5c", "#f8e6cc"
    for s in (-1, 1):
        x = s * 13.0
        c.storey(x - 7, -7, x + 7, 7, 0, 8, w, "shop", 4.6, 8, roof=t)
        c.belt(x - 7, -7, x + 7, 7, 7.4, 0.9, 0.45, t)
        c.storey(x - 6.2, -6.2, x + 6.2, 6.2, 8, 58, w, "strip", 2.5, 8.3, roof=t, edge=0.7)
        c.belt(x - 6.2, -6.2, x + 6.2, 6.2, 57.4, 1.1, 0.6, t)
        c.cap(x - 6.8, -6.8, x + 6.8, 6.8, 58.5, s, 0.45)
        c.storey(x - 4.6, -4.6, x + 4.6, 4.6, 58, 67, w, "arch", 2.4, 4.5, roof=t)
        c.belt(x - 4.6, -4.6, x + 4.6, 4.6, 66.6, 0.9, 0.4, t)
        c.cap(x - 5, -5, x + 5, 5, 67.5, s * 2, 0.45)
        c.storey(x - 2.6, -2.6, x + 2.6, 2.6, 67, 71, w, "arch", 2.6, 4, roof=t)
        c.cap(x - 2.9, -2.9, x + 2.9, 2.9, 71, s * 3, 0.45)
        c.stick((x, 0, 71), (x, 0, 80), 0.28, "#aab4c2", 6, 0.1)
        c.ball((x, 0, 80.2), 0.5, RED, 8, 5)
        c.door(x, -7, 2.4, 3.6, WOOD_DARK, t, 1)
    c.storey(-7.2, -3, 7.2, 3, 38, 44, w, "square", 2.9, 6, sides=("front", "back"), roof=t)
    c.cap(-7.2, -3.3, 7.2, 3.3, 44, 5, 0.5)
    ring = [(-7.0, 33.0)] + [(7.0 * math.cos(math.pi - math.pi * k / 10), 32.8 + 4.6 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(7.0, 33.0), (7.0, 38.0), (-7.0, 38.0)]
    c.block(ring, -2.6, 2.6, t, mix(t, w, 0.4))
    return c


@house
def fish():
    """The tower with the golden fish on its roof."""
    c = Mason()
    w, b, t = "#f2c45e", "#5b97d0", "#fff0cc"
    c.storey(-14, -14, 14, 14, 0, 9, b, "shop", 5.6, 9, roof=t)
    c.belt(-14, -14, 14, 14, 8.4, 0.9, 0.45, t)
    c.cap(-14.4, -14.4, 14.4, 14.4, 9.3, 1, 0.45)
    c.storey(-9.5, -9.5, 9.5, 9.5, 9, 62, b, "glass", 3.1, 3.5, roof=t)
    c.cap(-10, -10, 10, 10, 62, 3, 0.5)
    for x in (-1, 1):
        for y in (-1, 1):
            c.storey(x * 9 - 3.4, y * 9 - 3.4, x * 9 + 3.4, y * 9 + 3.4, 9, 46, w, "square", 3.2, 3.7, roof=t)
            c.cap(x * 9 - 3.8, y * 9 - 3.8, x * 9 + 3.8, y * 9 + 3.8, 46, x + 2 * y, 0.45)
    c.door(0, -14, 3.4, 4.6, WOOD_DARK, t, 1)
    # the fish
    c.stick((0, 0, 62), (0, 0, 66), 1.0, "#c9d3df", 8)
    body, fin = "#f6a63a", "#ee8426"
    c.ball((0, 0, 70), (7.4, 2.9, 4.5), lambda i, k: body if i > 2 else "#fbc66a", 18, 10, rot=(0, 0.06, 0))
    for s in (-1, 1):
        c.ball((-4.3, s * 2.15, 71.2), (1.05, 0.5, 1.05), "#ffffff", 10, 6)
        c.ball((-4.7, s * 2.5, 71.2), (0.6, 0.3, 0.6), "#2b2f45", 8, 5)
        c.at((0.2, s * 2.7, 69.2), (s * 0.5, 0.3, 0)).block([(0, 0.8), (3.4, 1.7), (4.0, 0), (3.2, -1.6), (0, -0.8)], -0.2, 0.2, fin)
        c.at()
    c.block([(6.4, 70), (10.6, 75.2), (11.2, 74.8), (9.6, 70.2), (11.4, 65.8), (10.8, 65.2)], -0.45, 0.45, fin)
    c.block([(-2.6, 73.9), (-0.8, 77.6), (3.6, 76.6), (4.6, 73.2)], -0.35, 0.35, fin)
    c.ball((-7.3, 0, 69.6), (0.7, 1.1, 1.0), "#f48b6a", 8, 6)
    c.solid(-7, -2.4, 62, 9, 2.4, 74)
    return c


def tall(name, r, high, steps):
    w, t, d = COLORS[name]
    c = Mason()
    c.storey(-r, -r, r, r, 0, 7, w, "shop", 5.0, 7, roof=t)
    c.belt(-r, -r, r, r, 6.4, 0.9, 0.45, t)
    c.storey(-r + 0.8, -r + 0.8, r - 0.8, r - 0.8, 7, high, w, "strip", 2.7, 9.0, roof=t, edge=0.9)
    c.belt(-r + 0.8, -r + 0.8, r - 0.8, r - 0.8, high - 0.6, 1.1, 0.55, t)
    c.cap(-r + 0.3, -r + 0.3, r - 0.3, r - 0.3, high + 0.5, r, 0.5)
    z = high
    for k in range(steps):
        q = r * (0.66 - 0.24 * k)
        c.storey(-q, -q, q, q, z, z + 6, w, "arch", 2.8, 6, roof=t)
        c.belt(-q, -q, q, q, z + 5.6, 0.8, 0.4, t)
        z += 6
        c.cap(-q - 0.3, -q - 0.3, q + 0.3, q + 0.3, z + 0.4, k, 0.45)
    c.stick((0, 0, z), (0, 0, z + 9), 0.3, "#9aa7b8", 6, 0.12)
    c.ball((0, 0, z + 9.2), 0.6, RED, 8, 5)
    c.door(0, -r, 2.6, 3.8, WOOD_DARK, t, 1)
    return c


THINGS["h_tall_yellow"] = lambda: tall("yellow", 10.5, 52, 2)
THINGS["h_tall_mint"] = lambda: tall("mint", 11.0, 62, 1)
THINGS["h_tall_lilac"] = lambda: tall("lilac", 10.0, 74, 2)


# --- houses of a street ---

def flat(name, r, floors, style, shop, deep=None, seed=0.0, sign=None):
    """A town house: a shop below, floors above, snow on the roof."""
    w, t, d = COLORS[name]
    deep = deep or r
    c = Mason()
    high = 5 + 3.9 * floors
    c.storey(-r, -deep, r, deep, 0, 5, mix(w, t, 0.25), "shop", 4.0, 5, sides=("front", "right", "left") if shop else ("front",))
    c.storey(-r, -deep, r, deep, 5, high, w, style, 3.5, 3.9)
    c.belt(-r, -deep, r, deep, 4.7, 0.55, 0.28, t)
    c.belt(-r, -deep, r, deep, high - 0.8, 0.8, 0.45, t)
    c.flat_roof(-r, -deep, r, deep, high, t, 1.1, 0.8, 0.45, seed)
    c.solid(-r, -deep, high, r, deep, high + 0.05)
    if shop:
        half = r - 0.9
        c.awning(-half, -1.3, -deep - 0.1, 4.5, 2.4, shop)
        c.awning(1.3, half, -deep - 0.1, 4.5, 2.4, shop)
        c.solid(-half, -deep - 2.4, 3.4, half, -deep, 4.5)
    c.door(0, -deep, 1.9, 3.1, WOOD, t, 1)
    c.chimney(r * 0.5, deep * 0.45, high, "#c9694e")
    if sign == "fish":
        fishy(c, 0, -deep - 0.5, 6.6, 1.0)
    elif sign == "bread":
        c.ball((0, -deep - 0.5, 6.6), (2.2, 0.5, 0.85), "#d9913f", 12, 6)
        for k in (-1, 0, 1):
            c.at((k * 1.1, -deep - 0.98, 6.75), (0, 0.5, 0)).box((0, 0, 0), (0.22, 0.12, 0.9), "#f6d08c", 0.0)
        c.at()
    elif sign == "apple":
        c.ball((-0.9, -deep - 0.6, 6.6), (1.1, 0.8, 1.05), "#e2453c", 12, 8)
        c.stick((-0.9, -deep - 0.6, 7.5), (-0.7, -deep - 0.6, 8.2), 0.1, WOOD_DARK)
        c.ball((-0.3, -deep - 0.6, 8.0), (0.45, 0.12, 0.2), "#5db25a", 8, 5)
        c.ball((1.1, -deep - 0.5, 6.3), (1.0, 0.7, 1.0), "#f59a2f", 12, 8)
    return c


def fishy(c, x, y, z, k, body="#6fa8dc", fin="#4a80bd"):
    c.ball((x, y, z), (2.0 * k, 0.5 * k, 1.0 * k), body, 14, 7)
    c.block([(x + 1.6 * k, z), (x + 2.9 * k, z + 1.0 * k), (x + 2.6 * k, z), (x + 2.9 * k, z - 1.0 * k)], y - 0.15, y + 0.15, fin)
    c.block([(x - 0.7 * k, z + 0.8 * k), (x + 0.2 * k, z + 1.5 * k), (x + 1.0 * k, z + 0.6 * k)], y - 0.12, y + 0.12, fin)
    c.ball((x - 1.2 * k, y - 0.42 * k, z + 0.25 * k), (0.24 * k, 0.1, 0.24 * k), "#ffffff", 8, 5)
    c.ball((x - 1.25 * k, y - 0.5 * k, z + 0.25 * k), (0.12 * k, 0.08, 0.12 * k), "#2b2f45", 8, 5)


for i, (name, r, floors, style, shop, sign) in enumerate((
        ("yellow", 8.4, 4, "arch", "#e2513f", None), ("mint", 8.0, 5, "arch", "#f2a83a", None), ("coral", 8.4, 4, "square", "#4f9fd6", "fish"), ("lilac", 7.8, 3, "arch", "#4fb07a", "bread"),
        ("sky", 8.2, 5, "square", "#f0c040", None), ("rose", 8.0, 4, "square", "#8d6fd0", "apple"))):
    THINGS["h_flat_" + name] = lambda a=(name, r, floors, style, shop), s=sign, k=i: flat(*a, seed=k * 1.3, sign=s)


@house
def brick():
    """Red bricks and stairs for the firemen on the side."""
    c = Mason()
    w, t = "#c66a4c", "#f0d9b8"
    c.storey(-8, -8, 8, 8, 0, 19.5, w, "square", 3.9, 4.0)
    c.belt(-8, -8, 8, 8, 0, 1.0, 0.25, STONE)
    c.belt(-8, -8, 8, 8, 18.6, 0.9, 0.5, t)
    c.flat_roof(-8, -8, 8, 8, 19.5, t, 1.1, 0.8, 0.5, 2.0)
    c.solid(-8, -8, 0, 8, 8, 19.5)
    c.door(0, -8, 2.0, 3.2, WOOD_DARK, t, 3)
    iron = "#5a6478"
    for k in range(4):
        z = 4.4 + 4.0 * k
        c.box((9.2, 0, z), (2.4, 7.0, 0.18), iron, 0.0)
        for y in (-3.4, 3.4):
            c.box((10.3, y, z + 0.6), (0.14, 0.14, 1.2), iron, 0.0)
        c.box((10.35, 0, z + 1.15), (0.12, 7.0, 0.12), iron, 0.0)
        c.box((10.35, 0, z + 0.6), (0.12, 7.0, 0.08), iron, 0.0)
        if k < 3:
            s = 1 if k % 2 else -1
            c.stick((9.3, -2.8 * s, z), (9.3, 2.8 * s, z + 4.0), 0.14, iron, 4)
            c.stick((10.0, -2.8 * s, z), (10.0, 2.8 * s, z + 4.0), 0.14, iron, 4)
        c.solid(8, -3.5, z - 0.1, 10.4, 3.5, z + 0.1)
    c.chimney(3.6, 3.6, 19.5)
    return c


@house
def hotel():
    """Pink, with balconies and round awnings."""
    c = Mason()
    w, t, b = "#f4afbb", "#fdeef0", "#6f9fca"
    c.storey(-9, -8.5, 9, 8.5, 0, 5.6, mix(w, t, 0.4), "shop", 4.4, 5.6)
    c.storey(-9, -8.5, 9, 8.5, 5.6, 28, w, "arch", 3.6, 4.48)
    for z in (5.2, 27.2):
        c.belt(-9, -8.5, 9, 8.5, z, 0.8, 0.45, b)
    c.flat_roof(-9, -8.5, 9, 8.5, 28, b, 1.2, 0.8, 0.5, 4.0)
    c.solid(-9, -8.5, 28, 9, 8.5, 28.05)
    for k in range(1, 5):
        for i in range(5):
            x, z = -7.2 + 3.6 * i, 5.6 + 4.48 * k + 0.4
            c.at((x, -8.5, z)).lathe([(1.25, 0), (1.3, 0.2), (1.25, 1.1)], [b, mix(b, "#ffffff", 0.35)], 8, math.pi, TAU, caps=False)
            c.face([(1.3 * math.cos(math.pi + math.pi * j / 8), 1.3 * math.sin(math.pi + math.pi * j / 8), 0.15) for j in range(9)], t, out=(0, 0, 1))
            c.at()
    c.box((0, -11, 5.0), (6, 5, 0.5), b, 0.1)
    c.box((0, -11, 5.45), (6.2, 5.2, 0.5), SNOW, 0.2)
    for x in (-2.6, 2.6):
        c.stick((x, -13.1, 0), (x, -13.1, 4.9), 0.16, GOLD, 6)
    c.solid(-3, -13.5, 4.7, 3, -8.5, 5.6)
    c.door(0, -8.5, 3.0, 3.8, WOOD_DARK, t, 1)
    return c


@house
def restaurant():
    """Ship windows, lamps and a blue fish over the door."""
    c = Mason()
    w, t, b = "#f6efe0", "#4aa9a4", "#2f7f84"
    c.storey(-9, -7, 9, 7, 0, 5.2, w, "arch", 30, 30, sides=())
    c.storey(-9, -7, 9, 7, 5.2, 9.6, t, "arch", 30, 30, sides=())
    c.belt(-9, -7, 9, 7, 0, 0.9, 0.2, b).belt(-9, -7, 9, 7, 5.0, 0.5, 0.2, b)
    c.flat_roof(-9, -7, 9, 7, 9.6, b, 1.0, 0.8, 0.4, 1.0)
    c.solid(-9, -7, 9.6, 9, 7, 9.65)
    for x in (-5.8, 5.8):
        c.at((x, -7, 2.9), (math.pi / 2, 0, 0)).lathe([(1.35, 0), (1.35, 0.3), (1.0, 0.35)], ["#c9a24e", "#e8c46a"], 14, caps=False)
        c.face([(1.02 * math.cos(TAU * k / 14), 1.02 * math.sin(TAU * k / 14), 0.2) for k in range(14)], GLASS, out=(0, 0, 1))
        c.at()
    for s in (-1, 1):
        for y in (-3, 2):
            c.at((s * 9, y, 2.9), (math.pi / 2, 0, s * math.pi / 2)).lathe([(1.2, 0), (1.2, 0.3), (0.9, 0.35)], ["#c9a24e", "#e8c46a"], 12, caps=False)
            c.face([(0.92 * math.cos(TAU * k / 12), 0.92 * math.sin(TAU * k / 12), 0.2) for k in range(12)], GLASS, out=(0, 0, 1))
            c.at()
    c.door(0, -7, 2.0, 3.3, WOOD, "#c9a24e", 1)
    fishy(c, 0, -7.7, 7.6, 1.5)
    for k in range(9):
        x = -8 + 2 * k
        c.ball((x, -7.35, 4.55 - 0.3 * math.sin(math.pi * (k % 4) / 4)), 0.24, ("#ffd860", "#ff8a6a", "#8fe0c0")[k % 3], 6, 4)
    for x in (-5.5, 5.5):  # a little terrace
        c.box((x, -9.4, 0.16), (5.6, 4.2, 0.3), WOOD, 0.0)
        c.box((x, -11.4, 0.95), (5.6, 0.14, 0.16), WOOD_DARK, 0.0)
        for k in range(5):
            c.box((x - 2.7 + 1.35 * k, -11.4, 0.6), (0.14, 0.14, 0.9), WOOD_DARK, 0.0)
        c.lathe([(0, 0)], WOOD, 3) if False else None
        c.at((x, -9.4, 0.3)).lathe([(0.15, 0), (0.15, 0.9), (1.0, 0.95), (1.0, 1.05), (0, 1.06)], [WOOD_DARK, "#fdf6ea", "#fdf6ea", "#fdf6ea"], 10, caps=False)
        c.at()
    c.at((9.9, -7.6, 0)).lathe([(0.6, 0), (0.78, 0.7), (0.6, 1.4), (0, 1.42)], [WOOD, WOOD, WOOD_DARK], 10, caps=False)
    c.at()
    c.chimney(5, 3, 9.6, "#aab4c0", 2.0)
    return c


@house
def cinema():
    """A colourful fan over a lit sign."""
    c = Mason()
    w, y, r = "#f2c46c", "#f7dd9a", "#cf5770"
    c.storey(-10, -7.5, 10, 8, 0, 6, w, "shop", 5, 6, sides=("front",))
    c.storey(-10, -7.5, 10, 8, 6, 13, r, "square", 5, 6, sides=())
    c.belt(-10, -7.5, 10, 8, 5.8, 0.5, 0.25, "#4f93b5").belt(-10, -7.5, 10, 8, 10.2, 0.4, 0.2, y)
    c.flat_roof(-10, -7.5, 10, 8, 13, y, 1.1, 0.8, 0.45, 3.0)
    c.solid(-10, -7.5, 13, 10, 8, 13.05)
    for k, (x, h, col) in enumerate(((-4.4, 3.5, "#f2b04a"), (-2.8, 6.2, "#5fbcc4"), (-1.0, 8.4, "#e8705c"), (1.0, 8.4, "#f2b04a"), (2.8, 6.2, "#5fbcc4"), (4.4, 3.5, "#e8705c"))):
        c.block(arch(x - 0.95, 8.0, x + 0.95, 12 + h), -8.3 - 0.1 * (k % 2), -7.2, col, mix(col, "#3a2a4e", 0.2))
    c.box((0, -9.6, 7.2), (13, 4.2, 2.2), "#8f3550", 0.15)
    c.box((0, -11.75, 7.2), (12, 0.2, 1.6), "#fff6dc", 0.0)
    for k in range(13):
        for z in (6.25, 8.15):
            c.ball((-6 + k, -11.8, z), 0.2, "#ffd860" if k % 2 else "#ff9a5a", 6, 4)
    c.box((0, -9.6, 8.5), (13.2, 4.4, 0.45), SNOW, 0.2)
    c.solid(-6.5, -11.7, 6.1, 6.5, -7.5, 8.6).solid(-5.3, -8.4, 8, 5.3, -7.2, 17)
    for x in (-1.8, 1.8):
        c.door(x, -7.5, 2.2, 3.6, GLASS_DARK, r)
    return c


# --- places everybody knows ---

@house
def fire():
    """The fire station: three gates, a bell tower, a siren."""
    c = Mason()
    w, t = "#dc4d42", "#f6ead2"
    c.storey(-16, -10, 9, 10, 0, 7, w, "arch", 30, 30, sides=())
    c.storey(-16, -10, 9, 10, 7, 13, w, "arch", 3.1, 6, sides=("front", "back", "left"))
    c.belt(-16, -10, 9, 10, 0, 0.9, 0.2, STONE).belt(-16, -10, 9, 10, 6.8, 0.6, 0.3, t)
    c.flat_roof(-16, -10, 9, 10, 13, t, 1.1, 0.8, 0.45, 2.5)
    c.solid(-16, -10, 13, 9, 10, 13.05)
    for x in (-12, -3.6, 4.8):
        c.block(arch(x - 3.3, 0, x + 3.3, 6.3), -10.35, -10, t)
        c.block(arch(x - 2.7, 0, x + 2.7, 5.7), -10.45, -10.3, "#b83a34", back=False)
        for z in (1.4, 2.8, 4.2):
            c.box((x, -10.5, z), (4.8, 0.1, 0.14), "#8f2b2a", 0.0)
        for k in (-1, 0, 1):
            c.box((x + k * 1.5, -10.52, 3.5), (1.1, 0.1, 0.9), GLASS, 0.0)
    c.at((-3.6, -10.2, 0)).block([(5 * math.cos(math.pi * k / 10), 13 + 3.0 * math.sin(math.pi * k / 10)) for k in range(11)], 0, 0.9, t)
    c.at((-3.6, -10.35, 14.6), (math.pi / 2, 0, 0)).lathe([(1.1, 0), (1.1, 0.25), (0, 0.3)], [GOLD_DARK, GOLD], 12, caps=False)
    c.at()
    c.storey(9, -9, 16, -2, 0, 20, w, "arch", 3.2, 6.6)  # the tower
    c.belt(9, -9, 16, -2, 15.2, 0.6, 0.3, t).belt(9, -9, 16, -2, 20, 0.6, 0.5, t)
    for x in (9.7, 15.3):
        for y in (-8.3, -2.7):
            c.box((x, y, 22.4), (1.0, 1.0, 3.8), w, 0.0)
    c.lathe([(0, 0)], w, 3) if False else None
    c.at((12.5, -5.5, 21.6)).lathe([(1.3, 0), (0.95, 0.5), (0.7, 1.6), (0, 2.0)], [GOLD, GOLD, GOLD_DARK], 12, caps=False)
    c.at((12.5, -5.5, 24.3)).lathe([(5.6, 0), (5.7, 0.5), (0.3, 4.4), (0, 4.5)], [SNOW_LOW, SNOW, SNOW], 4, TAU / 8, TAU * 9 / 8, sharp=20)
    c.at()
    c.solid(8.8, -9.2, 20, 16.2, -1.8, 24.4).solid(10.5, -7.5, 24, 14.5, -3.5, 26.5)
    c.stick((-8, 0, 13), (-8, 0, 15.5), 0.35, "#8b96a8", 6)
    c.ball((-8, 0, 16.2), 0.9, RED, 10, 6)
    for s in (-1, 1):
        c.at((-8 + s * 0.6, 0, 15.4), (0, s * math.pi / 2, 0)).lathe([(0.4, 0), (0.55, 1.2), (1.3, 2.6), (1.1, 2.6), (0.3, 1.4)], "#b4bfcc", 10, caps=False)
    c.at()
    return c


@house
def hospital():
    """White, with a big red heart."""
    c = Mason()
    w, t = "#f4f8fb", "#5cc0b8"
    c.storey(-7, -8, 9, 10, 0, 20, w, "square", 4.0, 4.0, roof="#eef4fb")
    c.storey(-18, -6, -7, 10, 0, 12.4, w, "square", 3.6, 4.1)
    c.storey(9, -6, 19, 10, 0, 12.4, w, "square", 3.3, 4.1)
    for a in ((-7, -8, 9, 10, 20), (-18, -6, -7, 10, 12.4), (9, -6, 19, 10, 12.4)):
        c.flat_roof(*a, t, 1.1, 0.8, 0.35, a[0])
        c.solid(a[0], a[1], a[4], a[2], a[3], a[4] + 0.05)
    c.belt(-18, -6, 19, 10, 0, 1.0, 0.15, t)
    heart = []
    for k in range(22):
        a = TAU * k / 22
        heart.append((-3.0 + 0.24 * 16 * math.sin(a) ** 3, 15.2 + 0.24 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))))
    c.block(heart, -9.2, -8.1, "#ee4a4f", "#b93440", bevel=0.35)
    c.box((1, -11.2, 5.2), (14, 6.4, 0.9), "#e2524e", 0.1)
    c.box((1, -11.2, 5.85), (14.2, 6.6, 0.55), SNOW, 0.22)
    for x in (-5, 7):
        c.box((x, -13.6, 2.4), (0.8, 0.8, 4.8), w, 0.0)
    c.solid(-6, -14.4, 4.7, 8, -8, 6.0)
    c.door(1, -8, 5.0, 3.8, GLASS, t, 1)
    return c


def columns(c, xs, y, z0, z1, r, color=STONE_LIGHT):
    for x in xs:
        c.at((x, y, 0)).lathe([(r * 1.35, z0), (r * 1.35, z0 + 0.4), (r, z0 + 0.6), (r * 0.86, z1 - 0.7), (r * 1.3, z1 - 0.3), (r * 1.3, z1)], [STONE, STONE, color, color, STONE], 10, caps=False)
    c.at()


def gable(c, x0, x1, y0, y1, z, tall, wall=STONE, snow=True):
    """A temple roof along y."""
    m = (x0 + x1) / 2
    c.block([(x0, z), (x1, z), (x1, z + 0.8), (m, z + tall), (x0, z + 0.8)], y0, y1, wall, STONE_DARK)
    for s, x in ((-1, x0), (1, x1)):
        a, b = Vector((x + s * 0.5, 0, z + 0.9)), Vector((m, 0, z + tall + 0.25))
        n = Vector(((b - a).z * s, 0, abs((b - a).x))).normalized()
        q = [a, b, b + n * 0.55, a + n * 0.55]
        c.face([(q[3].x, y0 - 0.5, q[3].z), (q[2].x, y0 - 0.5, q[2].z), (q[2].x, y1 + 0.3, q[2].z), (q[3].x, y1 + 0.3, q[3].z)], SNOW, out=n)
        for yy, o in ((y0 - 0.5, -1), (y1 + 0.3, 1)):
            c.face([(p.x, yy, p.z) for p in q], [SNOW_LOW, SNOW_LOW, SNOW, SNOW], out=(0, o, 0))
        c.face([(q[0].x, y0 - 0.5, q[0].z), (q[3].x, y0 - 0.5, q[3].z), (q[3].x, y1 + 0.3, q[3].z), (q[0].x, y1 + 0.3, q[0].z)], SNOW_LOW, out=(s, 0, 0))


@house
def bank():
    """Columns all round and a golden coin."""
    c = Mason()
    for k in range(3):
        c.box((0, 0, 0.3 + 0.6 * k), (31 - 2 * k, 25 - 2 * k, 0.6), STONE_LIGHT if k % 2 == 0 else STONE, 0.0, skip=("-z",))
        c.solid(-15.5 + k, -12.5 + k, 0.6 * k, 15.5 - k, 12.5 - k, 0.6 * k + 0.6)
    c.storey(-10.5, -7.5, 10.5, 9, 1.8, 11.5, STONE, "arch", 4.2, 9.7, sides=("left", "right", "back"))
    columns(c, [-12 + 4.8 * k for k in range(6)], -10, 1.8, 11.5, 0.95)
    for x in (-12, 12):
        for y in (-5.2, -0.4, 4.4, 9.2):
            columns(c, [x], y, 1.8, 11.5, 0.95)
            c.solid(x - 0.9, y - 0.9, 1.8, x + 0.9, y + 0.9, 11.5)
    for k in range(6):
        c.solid(-12.9 + 4.8 * k, -10.9, 1.8, -11.1 + 4.8 * k, -9.1, 11.5)
    c.box((0, -0.3, 12.2), (27, 22, 1.4), STONE_LIGHT, 0.0)
    gable(c, -13.5, 13.5, -11.3, 10.7, 12.9, 6.2)
    c.at((0, -11.4, 15.7), (math.pi / 2, 0, 0)).lathe([(1.9, 0), (1.9, 0.3), (1.5, 0.4), (1.5, 0.3), (0, 0.3)], [GOLD_DARK, GOLD, GOLD_DARK, GOLD], 18, caps=False)
    c.at()
    fishy(c, -0.1, -11.75, 15.7, 0.42, "#ffe08a", GOLD_DARK)
    c.door(0, -7.6, 3.4, 5.4, WOOD_DARK, STONE_LIGHT)
    for k in range(5):  # a roof one can stand on
        c.solid(-13.5 + 2.7 * k, -11.3, 11.5 if k == 0 else 12.9 + 1.25 * k - 1.25, 13.5 - 2.7 * k, 10.7, 12.9 + 1.25 * k)
    return c


@house
def museum():
    """Columns, two wings, and the bones of a dinosaur in front of them."""
    c = Mason()
    for s in (-1, 1):
        a = (-19, -6, -8, 11) if s < 0 else (8, -6, 19, 11)
        c.storey(*a, 0, 13, STONE, "square", 3.6, 6.2)
        c.belt(*a, 0, 1.2, 0.25, STONE_DARK).belt(*a, 12.2, 0.8, 0.4, STONE_LIGHT)
        c.flat_roof(*a, 13, STONE_LIGHT, 1.0, 0.8, 0.4, s * 2.0)
        c.solid(a[0], a[1], 13, a[2], a[3], 13.05)
    c.storey(-8, -5, 8, 11, 0, 13, STONE, "arch", 5, 12, sides=("back",))
    for k in range(4):
        c.box((0, -8.6 + 0.9 * k / 2, 0.25 + 0.5 * k), (18, 7.5 - 0.9 * k, 0.5), STONE_LIGHT if k % 2 else STONE, 0.0, skip=("-z",))
    c.solid(-9, -12, 0, 9, -5, 1.0).solid(-9, -10.5, 1, 9, -5, 2.0)
    columns(c, [-7.2, -2.6, 2.6, 7.2], -8.6, 2, 13, 1.0)
    for x in (-7.2, -2.6, 2.6, 7.2):
        c.solid(x - 0.9, -9.5, 2, x + 0.9, -7.7, 13)
    c.box((0, 0.5, 13.7), (18.4, 21.5, 1.4), STONE_LIGHT, 0.0)
    gable(c, -9.2, 9.2, -10.3, 11.2, 14.4, 5.2)
    for k in range(4):
        c.solid(-9.2 + 2.3 * k, -10.3, 13 if k == 0 else 14.4 + 1.3 * k - 1.3, 9.2 - 2.3 * k, 11.2, 14.4 + 1.3 * k)
    c.door(0, -5, 3.4, 5.4, WOOD_DARK, STONE_LIGHT)
    # the dinosaur
    bone, dark = "#fbf3dc", "#d8c9a0"
    X, Y = 13.5, -13.5
    c.box((X, Y, 0.8), (7.5, 4.4, 1.6), STONE, 0.1)
    c.box((X, Y - 2.25, 0.8), (3.0, 0.15, 0.7), GOLD, 0.0)
    c.at((X, Y, 1.6))
    spine = [(-4.6, 0, 3.0), (-3.2, 0, 2.3), (-1.6, 0, 2.3), (0, 0, 2.9), (1.3, 0, 3.9), (2.1, 0, 5.1), (2.9, 0, 5.9)]
    c.tube(spine, [0.10, 0.18, 0.25, 0.32, 0.30, 0.24, 0.24], bone, 6, steps=3)
    for k in range(6):
        t = -1.2 + 0.52 * k
        for s in (-1, 1):
            z = 2.5 + 0.28 * k
            c.tube([(t, 0, z), (t + 0.1, s * 0.85, z - 0.35), (t + 0.25, s * 0.75, z - 1.15), (t + 0.3, s * 0.2, z - 1.45)], 0.09, bone, 4, steps=2)
    for s in (-1, 1):
        c.tube([(-0.9, s * 0.5, 2.3), (0.1, s * 0.75, 1.4), (-0.5, s * 0.75, 0.6), (-0.4, s * 0.75, 0.05), (0.5, s * 0.8, 0.05)], [0.2, 0.17, 0.14, 0.14, 0.12], bone, 6)
        c.tube([(1.3, s * 0.5, 3.3), (1.9, s * 0.6, 2.7), (2.4, s * 0.5, 2.9)], 0.09, bone, 5)
    c.ball((3.6, 0, 6.3), (1.15, 0.62, 0.66), bone, 12, 7)
    c.box((4.35, 0, 6.05), (1.5, 0.9, 0.55), bone, 0.15)
    c.box((4.05, 0, 5.45), (1.7, 0.7, 0.26), dark, 0.08, turn=(0, 0.2, 0))
    for k in range(5):
        for s in (-1, 1):
            c.at((X + 3.75 + 0.3 * k, Y + s * 0.4, 7.35)).lathe([(0.0, -0.32), (0.09, 0)], "#ffffff", 5, caps=False)
    c.at((X, Y, 1.6))
    for s in (-1, 1):
        c.ball((3.55, s * 0.55, 6.5), (0.27, 0.12, 0.27), "#4a3f4f", 8, 5)
    c.at()
    c.solid(X - 3.75, Y - 2.2, 0, X + 3.75, Y + 2.2, 1.6)
    return c


@house
def station():
    """The railway station: a hall of glass and a clock."""
    c = Mason()
    w, t, b = "#f3e2bd", "#fff6e0", "#5a94b8"
    c.storey(-21, -10, 21, 10, 5.5, 8.6, w, "arch", 30, 30, sides=())
    for k in range(11):  # arches
        x = -19 + 3.8 * k
        for y in (-9.3, 9.3):
            if abs(x) < 6 and y < 0:
                continue
            c.box((x, y, 2.75), (1.3, 1.3, 5.5), t, 0.0, skip=("-z",))
            c.solid(x - 0.65, y - 0.65, 0, x + 0.65, y + 0.65, 5.5)
    c.storey(-17, -6, 17, 7, 0, 5.5, mix(w, "#b08a5a", 0.25), "arch", 3.8, 5.5)
    c.belt(-21, -10, 21, 10, 8.4, 0.6, 0.4, b)
    for a in ((-21.4, -10.4, -11, 10.4), (11, -10.4, 21.4, 10.4)):
        c.cap(*a, 9.0, a[0], 0.5)
    c.solid(-21, -10, 8.6, 21, 10, 9.2)
    R, n = 11.0, 14
    for k in range(n):
        a, d = math.pi * k / n, math.pi * (k + 1) / n
        p, q = (R * math.cos(a), 8.8 + R * math.sin(a)), (R * math.cos(d), 8.8 + R * math.sin(d))
        col = "#8ad0e0" if 3 <= k < n - 3 or True else SNOW
        c.panes([(p[0], -11, p[1]), (p[0], 11, p[1]), (q[0], 11, q[1]), (q[0], -11, q[1])], 7, 1, "glass", col)
        i = len(c.faces) - 1
        f = c.faces[i]
        c.faces[i] = (f[0], [Vector((v.x, 0, v.z - 8.8)).normalized() for v in f[0]], *f[2:])
    half = [(R * math.cos(math.pi * k / n), 8.8 + R * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for y, o in ((-11, -1), (11, 1)):
        c.face([(x, y, z) for x, z in half], GLASS, out=(0, o, 0))
        for a in range(1, 6):
            x = -R + 2 * R * a / 6
            z = math.sqrt(R * R - x * x)
            c.box((x, y + o * 0.1, 8.8 + z / 2), (0.35, 0.3, z), b, 0.0)
        c.box((0, y + o * 0.1, 13.0), (20, 0.3, 0.35), b, 0.0)
        ring = [((R + 0.7) * math.cos(math.pi * k / n), 8.8 + (R + 0.7) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [((R - 0.5) * math.cos(math.pi * k / n), 8.8 + (R - 0.5) * math.sin(math.pi * k / n)) for k in range(n, -1, -1)]
        for k in range(n):
            quad = [ring[k], ring[k + 1], ring[2 * n - k], ring[2 * n + 1 - k]]
            c.face([(x, y + o * 0.35, z) for x, z in quad], b, out=(0, o, 0))
            c.face([(ring[k][0], y + o * 0.35, ring[k][1]), (ring[k + 1][0], y + o * 0.35, ring[k + 1][1]), (ring[k + 1][0], y - o * 0.3, ring[k + 1][1]), (ring[k][0], y - o * 0.3, ring[k][1])], SNOW, out=(ring[k][0], 0, ring[k][1] - 8.8))
    for k in range(7):  # steps of the round roof to stand on
        a = math.pi / 2 * k / 7
        x = R * math.cos(a)
        c.solid(-x, -11, 9.2, x, 11, 8.8 + R * math.sin(a + math.pi / 28))
    c.box((0, -10.4, 4.3), (12, 1.2, 9.0), t, 0.0)
    for x in (-3.9, 0, 3.9):
        c.block(arch(x - 1.5, 0, x + 1.5, 6.2), -11.15, -11.0, "#4a5f7e", back=False)
    c.solid(-6, -11, 0, 6, -9.8, 9)
    c.at((0, -11.6, 15.0), (math.pi / 2, 0, 0)).lathe([(2.5, 0), (2.5, 0.5), (2.05, 0.65), (2.05, 0.5), (0, 0.5)], [GOLD_DARK, GOLD, GOLD_DARK, "#ffffff"], 20, caps=False)
    c.at((0, -12.15, 15.0))
    c.box((0, 0, 0.7), (0.24, 0.1, 1.5), "#2f3a55", 0.0)
    c.box((0.5, 0, 0.35), (0.24, 0.1, 1.2), "#2f3a55", 0.0, turn=(0, 1.0, 0))
    c.at()
    return c


build(THINGS, "houses")
