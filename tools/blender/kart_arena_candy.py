"""The arena of sweets (docs/references/kart_arena_candy.jpg): a merry-go-round of biscuit, lollipops and gummy bears that turns, ramps of chocolate, a wafer to drive through,
a gingerbread bridge over a pond of milk, sugar canes and macarons round it, a sea of milk. The plan: kart_arena_plan.py, the kit: kart_arena.py.
Usage: tools/blender/build.sh "kart_arena.py candy" """
import random

import kart_arena_plan as plan
import kart_sweets as sweet
from kart_arena import A, TAU, Arena, Heap, ball, bow, lathe, lin, math, mix, np, polar, ring, rope, smooth, there, waves
from kart_soft import ell, melt, node, skin

ICING, ICING_LIGHT, ICING_DARK = "#ffc4d8", "#ffe2ec", "#f29cbc"
RED, WHITE, BISCUIT, CRUST, CHOCO = sweet.RED, sweet.WHITE, sweet.BISCUIT, sweet.CRUST, sweet.CHOCO
SEA = -3.0
RAMPS = (135, -135, 180)
PASTEL = ("#ff8fa8", "#ffe08a", "#8fe0bc", "#c9a8f0", "#ffb884")


def height(x, z):
    r = np.hypot(x, z)
    return plan.pond(x, z) + 0.35 * smooth(48.4, 51, r) * (0.7 + 0.3 * waves(x, z, 3, 3))


def colour(x, z, y, n):
    r, a = np.hypot(x, z), np.arctan2(x, z)
    way = r + 1.8 * np.sin(a * 3 + 1) + 1.0 * np.sin(a * 5)
    swirl = smooth(0.62, 1.0, np.sin(way * 0.62)) * (0.6 + 0.4 * np.sin(a * 4 + r * 0.3))
    c = mix(ICING, ICING_LIGHT, 0.15 + 0.75 * swirl + 0.15 * waves(x, z, 1, 6))
    c = c * (1 - 0.13 * smooth(43, 46, r) * (r < 46.5))[:, None]
    return plan.wet(c, x, z, (ICING, "#d79a5e", "#f3dcc4", "#fffaf2", "#fffdf8"))


def bear(r, colour_):
    """A gummy bear that sits, front -Y, about 2.6 r tall."""
    f = melt(0.10 * r, ell((0, 0, 0.85 * r), (0.72 * r, 0.60 * r, 0.85 * r)), ell((0, -0.08 * r, 1.95 * r), (0.60 * r, 0.52 * r, 0.55 * r)), ell((0, -0.52 * r, 1.82 * r), (0.26 * r, 0.22 * r, 0.20 * r)),
             *[ell((s * 0.45 * r, 0, 2.42 * r), (0.22 * r, 0.16 * r, 0.22 * r)) for s in (-1, 1)], *[ell((s * 0.55 * r, -0.62 * r, 0.32 * r), (0.30 * r, 0.52 * r, 0.30 * r)) for s in (-1, 1)],
             *[ell((s * 0.62 * r, -0.42 * r, 1.05 * r), (0.24 * r, 0.40 * r, 0.24 * r)) for s in (-1, 1)])
    h = Heap().pieces(skin(f, (-1.1 * r, -1.3 * r, -0.1 * r), (1.1 * r, 0.8 * r, 2.8 * r), 0.17 * r, 620, colour_), field=f)
    light = mix(colour_, "#ffffff", 0.55)
    h.paint(lambda p, n, c: c * 0.55 + (lin(colour_) * 0.30 + light * 0.32 * (0.5 + 0.5 * n[:, 2:])))
    for s in (-1, 1):
        h.pieces(ball((s * 0.20 * r, -0.56 * r, 2.06 * r), (0.065 * r, 0.05 * r, 0.085 * r), "#4a2030", None, 6, 4))
    return h.pieces(ball((0, -0.74 * r, 1.88 * r), (0.09 * r, 0.05 * r, 0.06 * r), "#4a2030", None, 6, 4))


def scallops(r, z0, thick, tone, count=22, light=None):
    """A round biscuit with a wavy edge and small holes."""
    light = light or mix(tone, "#ffffff", 0.28)
    h = lathe([(0.90 * r, z0), (r, z0 + 0.22 * thick), (r, z0 + 0.72 * thick), (0.94 * r, z0 + thick), (0.55 * r, z0 + thick), (0, z0 + thick)], [CRUST, tone, tone, light, light, light], count * 4,
              lambda a, k: 1 + (0.028 * math.cos(count * a) if k < 4 else 0))
    for k in range(26):
        a, q = k * 2.4, r * (0.35 + 0.53 * math.sqrt((k % 13 + 0.5) / 13))
        h.faces([(q * math.cos(a) + 0.13 * math.cos(e), q * math.sin(a) + 0.13 * math.sin(e), z0 + thick + 0.015) for e in np.linspace(0, TAU, 7)[:-1]], [tuple(range(6))], ["#b5793f"] * 6, "paint_both")
    return h


def carousel(arena):
    low = scallops(8.0, -0.1, 0.75, BISCUIT)
    low.set(lathe([(7.4, 0.6), (7.75, 0.85), (7.4, 1.15)], lambda a, k: lin("#ff9fbe") if int((a / TAU * 40 + k * 0.7)) % 2 else lin("#fff2f4"), 80))
    arena.set(low, (0, 0, 0), part=4)
    arena.disc(0, 0, 8.2, 20.0, "carousel", 0.5)
    h = scallops(7.7, 1.1, 0.75, BISCUIT)
    top = 1.85
    h.set(sweet.cane(1.35, 7.4, (RED, WHITE), 1.15, 16), (0, top, 0))
    # the roof: golden biscuit with lollipops, cream, a cherry
    h.set(lathe([(0, 8.55), (5.4, 8.6), (5.9, 8.8), (6.0, 9.2), (5.75, 10.5), (5.2, 10.9), (0, 11.0)], ["#c88a48", "#c88a48", "#f2b84a", "#ffd76a", "#f2b84a", BISCUIT, BISCUIT], 40))
    cream = [(5.35, 10.5), (5.7, 11.05), (5.4, 11.75), (4.55, 11.95), (4.7, 12.35), (4.2, 13.0), (3.2, 13.15), (3.3, 13.55), (2.5, 14.25), (1.5, 14.5), (0, 14.6)]
    h.set(lathe(cream, lambda a, k: mix("#f58cb4", "#ffd2e2", 0.12 + 0.05 * k + 0.55 * (0.5 + 0.5 * math.cos(7 * a + k * 0.9))), 42, lambda a, k: 1 + 0.045 * math.cos(7 * a + k * 0.9)))

    def spot(rnd):
        a, k = rnd.uniform(0, TAU), rnd.choice((1.5, 4.6, 7.6, 8.4))
        r, z = np.interp(k, range(len(cream)), [q[0] for q in cream]), np.interp(k, range(len(cream)), [q[1] for q in cream])
        return ((r + 0.1) * math.cos(a), (r + 0.1) * math.sin(a), z + 0.05), (math.cos(a), math.sin(a), 0.8)
    sweet.shake(h, 34, spot, long=0.75, r=0.13)
    h.pieces(ball((0, 0, 15.6), (1.5, 1.5, 1.4), "#dc2438", None, 18, 12), ball((-0.5, -0.8, 16.25), (0.30, 0.22, 0.30), "#ffc4cc", None, 7, 5), rope([(0, 0, 16.9), (0.25, 0, 17.8), (1.1, 0, 18.9)], [0.13, 0.11, 0.17], "#5f9a3c", 6, 6, (0, 1, 0)))
    colours = ((RED, WHITE), ("#5fd0a8", WHITE, "#ffd75a", WHITE), ("#5ab4f0", WHITE, "#ff9fc4", WHITE), ("#ff8fb8", WHITE))
    for k in range(8):
        a = TAU * k / 8
        x, z = math.sin(a), math.cos(a)
        two = colours[k % 4]
        h.set(sweet.disc(1.15, 0.24, two, len(two) * (6 if len(two) == 2 else 3), 0.7, 24, 4), (6.15 * x, 9.65, 6.15 * z), a)
        h.pieces(ball((6.0 * math.sin(a + TAU / 16), -6.0 * math.cos(a + TAU / 16), 9.6), (0.30, 0.30, 0.36), "#ff6f9c", None, 7, 5))
        h.pieces(rope([(5.9 * x, -5.9 * z, top - 0.1), (5.9 * x, -5.9 * z, 8.8)], [0.12, 0.12], "#fff6ea", 2, 6, (0, 1, 0)))
        if k % 2:
            h.set(sweet.disc(1.25, 0.26, colours[(k + 1) % 4], 12 if k % 4 == 3 else 8, 0.7, 24, 4), (5.9 * x, 5.4, 5.9 * z), a)
        else:
            h.set(bear(1.0, ("#f0323e", "#3fc04a", "#ffb01e", "#ff7ab0")[k // 2]), (4.75 * x, top - 0.05, 4.75 * z), a)
    node("SpinCarousel", h)


def ramps(arena):
    dark, piece = "#5a301f", "#8a5236"
    for k, angle in enumerate(RAMPS):
        x, z = polar(angle, 32.0)
        arena.ramp(x, z, math.radians(angle + 90), lambda u, t, y: np.repeat(lin(dark)[None], len(u), 0), lambda t, v: mix("#4a2618", BISCUIT, 0.0 if v > 0.6 else 0.9) * (0.8 + 0.2 * v), levels=(0, 0.55, 0.62, 1))
        for i in range(3):
            for j in range(6):
                u, t = -4.0 + i * 2.72, -0.97 + j * 0.325
                plan.patch(arena, k, u, u + 2.56, t, t + 0.30, mix(piece, "#b87850", 0.25 * ((i + j) % 2)), 0.05, 0.06)
                plan.patch(arena, k, u + 0.32, u + 2.24, t + 0.045, t + 0.255, mix(piece, "#d09468", 0.42), 0.07, 0.10)


def walls(arena):
    for k, angle in enumerate(plan.WALLS):
        x, z = polar(angle, 34.3)
        h, rnd = Heap(), random.Random(k)
        for row in range(3):
            for i in range(5 - (row == 1)):
                tone = ("#fffaf6", "#ffd0e0", "#fff0bc", "#e6d4fa")[(i + row * 2 + k) % 4]
                h.set(sweet.marshmallow(0.88, tone), ((i - (4 - (row == 1)) / 2) * 1.78, row * 1.02, rnd.uniform(-0.05, 0.05)), i, (1, 1, 0.76))
        yaw = math.radians(angle)
        arena.set(h, (x, 0, z), yaw)
        arena.box(x, z, 4.4, 0.95, yaw, 3.0, 0.8, "wall%d" % k)
    for k, angle in enumerate(plan.WALLS):
        x, z = polar(angle, plan.SMALL)
        arena.set(sweet.gumdrop(1.75, ("#58c83c", "#ff962e")[k], 20), (x, 0, z), k)
        arena.disc(x, z, 1.8, 2.5, "drop%d" % k)


def wafer(arena):
    def colour_(e, t, p):
        band = (t * 3.1 + e * 0.42) % 1.0
        return mix(CHOCO, "#8a5236", 0.3) if band < 0.24 else mix("#e8b46c", "#c98a48", 0.55 if abs((e * 7 + t * 9) % 2 - 1) < 0.14 or abs((e * 7 - t * 9) % 2 - 1) < 0.14 else 0.10)
    plan.tunnel(arena, lambda e, t: 5.65, colour_, lambda e, t: mix("#b87a40", "#d8a060", 0.5 + 0.5 * math.sin(e * 9)), "#f0c484", around=30, rows=37)


def ginger(arena):
    def sides(level, out):
        h = plan.arch_side(level, out, 0.55, "#b8713a", "#d08c4e", 1.5, 0.75)
        ts = np.linspace(-0.96, 0.96, 34)
        for s in (-1, 1):
            h.pieces(rope([(s * out, -t * plan.HALF, level(t) + 0.86 + 0.10 * abs(math.sin(i * 1.3))) for i, t in enumerate(ts)], [0.30] * len(ts), "#fffaf6", 44, 7, (1, 0, 0)))
            for d in (-0.31, 0.31):  # a wavy line of icing on its cheeks
                h.pieces(rope([(s * out + d, -t * plan.HALF, level(t) + 0.32 + 0.13 * math.sin(i * 1.6)) for i, t in enumerate(ts)], [0.07] * len(ts), "#fffaf6", 44, 4, (1, 0, 0)))
            for i, t in enumerate((-0.94, -0.56, -0.19, 0.19, 0.56, 0.94)):
                big = 0.46 if abs(t) > 0.9 else 0.32
                if abs(t) > 0.9:
                    h.pieces(rope([(s * out, -t * plan.HALF, -0.3), (s * out, -t * plan.HALF, level(t) + 1.35)], [0.36, 0.36], "#b8713a", 2, 8, (1, 0, 0)))
                h.set(sweet.gumdrop(big, ("#f0405a", "#ffc83a", "#58c84a", "#a878e8", "#ff9a3a", "#ff7ab0")[(i + (s > 0) * 2) % 6], 10), (s * out, level(t) + (1.3 if big > 0.4 else 1.05), t * plan.HALF))
        return h
    plan.bridge(arena, lambda k, t: mix("#c98448", "#dfa062", 0.7 * (k % 2)), sides)


def hook(tall=4.6, r=0.42):
    """An upright sugar cane with its crook along x."""
    n, m = 34, 9
    path = []
    for i in range(n + 1):
        q = i / n
        if q < 0.6:
            path.append(A((0, 0, -0.3 + (tall - 0.9) * q / 0.6)))
        else:
            e = math.pi - (q - 0.6) / 0.4 * 3.5
            path.append(A((1.0 + 1.0 * math.cos(e), 0, tall - 1.2 + 1.0 * math.sin(e))))
    h = Heap()
    for i in range(0, n, 2):
        part = path[i:i + 3]
        h.pieces(rope(part, [r] * len(part), (RED, WHITE)[(i // 2) % 2], 3, m, (0, 1, 0)))
    return h.pieces(ball(path[-1], (r, r, r), WHITE, None, 8, 5))


def barrier(arena):
    one = hook()
    shapes = [sweet.macaron(1.42, c, 11) for c in PASTEL]
    parts = 14
    for k in range(parts):
        a, step = 360 / parts * k, 360 / parts
        arena.set(one, (*polar(a, 47.2)[:1], 0.1, polar(a, 47.2)[1]), math.radians(a) + (0 if k % 4 < 2 else math.pi))
        lo, hi = a + 0.85, a + step - 0.85
        if k % 2:
            way = bow(47.05, lo, hi, 0.55)
            arena.round(plan.tube(way, 1.0, lambda i, j: RED if (i // 2) % 2 else WHITE, 12, 0.0, 4.0))
        else:
            for i in range(7):
                q = lo + 1.5 + (hi - lo - 3.0) * i / 6
                x, z = polar(q, 47.35)
                arena.set(shapes[(i + k) % 5], (x, 0, z), i)
    plan.shade_round(arena)


def rim(a):
    return plan.shape(a, 52.2)


def island(arena):
    """Icing that runs over the edge of a huge biscuit."""
    n = 150
    rows = [(-0.6, 0.0, ICING), (0.35, -0.05, ICING_LIGHT), (0.95, -0.55, ICING), (0.9, None, ICING_DARK), (0.35, None, "#d98aa6"), (0.3, -1.7, BISCUIT), (0.5, -2.4, "#cc8f4e"), (0.2, SEA - 0.4, CRUST)]
    v, c, f = [], [], []
    for i in range(n):
        a = TAU * i / n
        r = rim(a)
        top = float(height(A([r * math.sin(a)]), A([r * math.cos(a)]))[0])
        drip = -1.05 - 0.38 * math.sin(a * 15 + math.sin(a * 4) * 2) - 0.18 * math.sin(a * 37)
        for j, (out, y, tone) in enumerate(rows):
            w = r + out
            v.append((w * math.sin(a), -w * math.cos(a), (y if y is not None else drip - 0.25 * (j == 4)) + top * (1 - j / 8) * (j < 3)))
            c.append(lin(tone))
        for j in range(len(rows) - 1):
            m = (i + 1) % n
            f.append((i * len(rows) + j, i * len(rows) + j + 1, m * len(rows) + j + 1, m * len(rows) + j))
    arena.round(Heap().faces(v, f, A(c), "paint_both"))


def surroundings(arena):
    rnd = random.Random(4)
    v, f, n = [], [], 48
    for r in (40.0, 80.0, 160.0, 420.0):
        v += [(r * math.sin(TAU * i / n), -r * math.cos(TAU * i / n), 0) for i in range(n)]
    for j in range(3):
        f += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    node("Sea", Heap().faces(v, f, ["#fff6ee"] * len(v), "paint", normals=[(0, 0, 1)] * len(v)), (0, SEA, 0))
    trees = [sweet.cotton(1, c, k) for k, c in enumerate(("#ffa8cc", "#a8d8f8", "#ceb4f4"))]
    for k, a in enumerate(range(18, 378, 30)):  # islands of whipped cream with trees of cotton candy
        x, z = polar(a + rnd.uniform(-4, 4), rnd.uniform(70, 84))
        q = rnd.uniform(7, 10)
        arena.set(lathe([(q, -0.6), (0.97 * q, 0.5), (0.8 * q, 1.1), (0, 1.5)], ["#e8d8d0", WHITE, WHITE, "#ffffff"], 18, lambda e, j, k=k: 1 + 0.09 * math.sin(3 * e + k)), (x, SEA, z))
        for j in range(3 if k % 2 else 2):
            e = TAU * j / 3 + k
            arena.set(trees[(j + k) % 3], (x + 0.48 * q * math.cos(e), SEA + 0.8, z + 0.48 * q * math.sin(e)), e, (4.4, 3.2, 2.6)[j])
        arena.set(sweet.cookie(1.8, 0.3, 6, k), (x + 0.75 * q * math.cos(k + 2.0), SEA + 1.0, z + 0.75 * q * math.sin(k + 2.0)), k, tilt=0.35)
    for k in range(22):  # what swims in the milk
        x, z = polar(360 * (k + rnd.uniform(-0.3, 0.3)) / 22, rnd.uniform(58, 66))
        thing = (sweet.marshmallow(1.2, "#ffffff"), sweet.chocolate(2, 2, 1.1), sweet.cookie(1.6, 0.3, 6, k), sweet.marshmallow(1.0, "#ffd0e0"))[k % 4]
        arena.set(thing, (x, SEA - 0.35, z), k, tilt=rnd.uniform(-0.2, 0.2))
    done = 0  # sprinkles on the icing: flat, no obstacles
    while done < 150:
        x, z = polar(rnd.uniform(0, 360), math.sqrt(rnd.uniform(11 ** 2, 51 ** 2)))
        if abs(math.hypot(x, z) - 47) < 2 or float(arena.clear(x, z)) < 0.9 and math.hypot(x, z) < 46 or float(plan.inwards(x, z)) > -1.2 \
                or any(abs(u) < p[3] + 0.8 and abs(w) < p[4] + 0.8 for p in arena.ramps + arena.bridges for u, w in [plan_local(p, x, z)]):
            continue
        a, l, w = rnd.uniform(0, TAU), rnd.uniform(0.5, 0.75), 0.17
        pts = [(x + math.cos(a) * p - math.sin(a) * q, z + math.sin(a) * p + math.cos(a) * q) for p, q in ((-l, -w), (-l - 0.12, 0), (-l, w), (l, w), (l + 0.12, 0), (l, -w))]
        arena.round(Heap().faces([(p, -q, float(height(A([p]), A([q]))[0]) + 0.05) for p, q in pts], [tuple(range(5, -1, -1))], [sweet.SPRINKLES[done % 7]] * 6, "paint_both", normals=[(0, 0, 1)] * 6))
        done += 1
    sky = plan.Around()
    sweet.horizon(sky, ("#ffd4e6", "#f2b4d8"), "#fff0d8", "#b9a4e8")
    sky.into(arena)


def plan_local(p, x, z):
    c, s = math.cos(p[2]), math.sin(p[2])
    return (x - p[0]) * c - (z - p[1]) * s, (x - p[0]) * s + (z - p[1]) * c


def build():
    arena = Arena("candy")
    carousel(arena)
    ramps(arena)
    walls(arena)
    wafer(arena)
    ginger(arena)
    barrier(arena)
    surroundings(arena)
    arena.ground(height, colour, rim, [ring(46.0, 120)] + plan.shores(), 2.0, 1.4)
    island(arena)
    arena.places(22.5, prizes=(0, 1))
    arena.save({"sky": {"top": "#b9a4e8", "horizon": "#fff0d8", "ground": "#ffd0e4"}, "sun": {"color": "#fff2de", "energy": 0.74, "yaw": -0.7, "pitch": -0.85}, "spin": {"SpinCarousel": 0.7},
                "ambient": {"color": "#f2e6f4", "energy": 0.70}, "fog": {"color": "#fbe6ee", "density": 0.28, "begin": 90, "end": 430},
                "sea": {"deep": "#f7e6d8", "shallow": "#fff6ec", "foam": "#ffffff"}, "dust": "#ffdce8", "road": "candy"})
