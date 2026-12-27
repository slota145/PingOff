"""The space world of the kart racing -> assets/models/kart/world_space.glb and .json (docs/references/kart_tracks.jpg, below on the right): a rainbow road
between planets, with blocks of coloured glass on both sides; it crosses above itself. What floats around: kart_planets.py, the road: kart_road.py.
Usage: tools/blender/build.sh kart_space.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_planets as planets  # noqa: E402
import kart_road as kit  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lin, mix, node, one_kind, ringed, smooth, star, wild  # noqa: E402
from shapes import reset  # noqa: E402

RAINBOW = ["#ff8fae", "#ffad7a", "#ffdf80", "#9fe8a0", "#86dcf0", "#93adfa", "#c49bf5"]
GLASS = ["#c47dff", "#ffe45c", "#55dcf5", "#ff82cb"]
NIGHT, VIOLET, PINK, BLUE = "#17103f", "#3a1f78", "#8a3f9f", "#2b4aa8"


def rainbow(s, u, h):
    k = (u / h + 1) / 2 * 6
    i = int(min(5, max(0, k)))
    c = mix(RAINBOW[i], RAINBOW[i + 1], smooth(0.1, 0.9, k - i))
    return c * (0.95 + 0.05 * math.sin(s * 0.12 + u * 0.3))


def bars(world):
    """Thin bright lines across the road, like in a net, every 12 metres."""
    track = world.track
    n = round(track.n / 12)
    verts, faces, colors = [], [], []
    for k in range(1, n):
        s = track.n * k / n
        if track.rise(s) or track.rise(s + 2) or track.rise(s - 2):
            continue
        h, base = track.half(s) - 0.3, len(verts)
        for j in range(8):
            u = -h + 2 * h * j / 7
            verts += [track.at(s, u, 0.03), track.at(s + 0.13, u, 0.03)]
            colors += [mix(rainbow(s, u, h), "#ffffff", 0.75)] * 2
        faces += [(base + j * 2, base + j * 2 + 1, base + j * 2 + 3, base + j * 2 + 2) for j in range(7)]
    world.floor(verts, faces, colors)


def hull(world):
    """The side and the round belly of the road with glowing stripes; seen where it passes over itself."""
    track = world.track
    step = 5.0
    n = round(track.n / step)
    for k in range(n):
        rows = []
        for s in (track.n * k / n, track.n * (k + 1) / n):
            h = track.half(s)
            rows.append([(h + 0.80, 0.02), (h + 0.86, -0.38), (h * 0.62, -1.05), (h * 0.2, -1.35), (-h * 0.2, -1.35), (-h * 0.62, -1.05), (-h - 0.86, -0.38), (-h - 0.80, 0.02)])
        s = (track.n * k / n, track.n * (k + 1) / n)
        v, f, c = [], [], []
        colors = ["#f2e6ff", "#6a4fc8", "#5a7ae8", "#e88fd8", "#5a7ae8", "#6a4fc8", "#f2e6ff"]
        for j in range(7):
            b = len(v)
            for i, q in ((0, j), (0, j + 1), (1, j + 1), (1, j)):
                u, y = rows[i][q]
                x, yy, z = track.at(s[i], u, y)
                v.append((x, -z, yy))
            f.append((b, b + 1, b + 2, b + 3))
            c.append(lin(colors[j]) * (1.0 if j in (0, 6) else 1.15 if k % 2 else 0.85))
        world.set(Heap().faces(v, f, A(c), "paint_both", flat=True), (0, 0, 0), s=s[0])


def glass(world, long=2.7, gap=0.16, high=0.92, thick=0.80, out=0.06):
    """Thick glowing blocks with bright edges. From far away: three plain faces."""
    track = world.track
    n = round(track.n / long / 4) * 4
    for side in (-1, 1):
        for k in range(n):
            a, b = track.n * k / n + gap / 2, track.n * (k + 1) / n - gap / 2
            c = lin(GLASS[(k + (2 if side > 0 else 0)) % 4])
            pale, deep, heart = mix(c, "#ffffff", 0.80), c * 0.94, mix(c, "#ffffff", 0.35)

            def at(p, q, y):
                s = a + (b - a) * p
                x, yy, z = track.at(s, side * (track.half(s) + out + thick * q), y)
                return x, -z, yy
            e, g, t = 0.16 / (b - a), 0.18, high - 0.15
            v, col, f = [], [], []

            def quad(points, colors):
                base = len(v)
                v.extend(at(*p) for p in points)
                col.extend(colors)
                f.append(tuple(range(base, base + len(points))) if side > 0 else tuple(range(base + len(points) - 1, base - 1, -1)))
            # front: a darker heart that gets lighter upwards, inside a bright frame
            quad([(e, 0, 0.12), (1 - e, 0, 0.12), (1 - e, 0, t), (e, 0, t)], [deep, deep, heart, heart])
            quad([(0, 0, -0.04), (1, 0, -0.04), (1 - e, 0, 0.12), (e, 0, 0.12)], [pale] * 4)
            quad([(0, g, high * 0.9), (0, 0, -0.04), (e, 0, 0.12), (e, 0, t)], [pale] * 4)
            quad([(1, 0, -0.04), (1, g, high * 0.9), (1 - e, 0, t), (1 - e, 0, 0.12)], [pale] * 4)
            quad([(e, 0, t), (1 - e, 0, t), (1, g, high), (0, g, high)], [pale] * 4)
            quad([(0, g, high), (1, g, high), (1, 1 - g, high), (0, 1 - g, high)], [mix(c, "#ffffff", 0.30)] * 4)
            quad([(0, 1 - g, high), (1, 1 - g, high), (1, 1, 0), (0, 1, 0)], [pale, pale, deep, deep])
            quad([(0, 1, -0.04), (0, 0, -0.04), (0, g, high), (0, 1 - g, high)], [deep] * 4)
            quad([(1, 0, -0.04), (1, 1, -0.04), (1, 1 - g, high), (1, g, high)], [deep] * 4)
            fine, near = Heap().faces(v, f, A(col), flat=True), (v, col, f)
            v, col, f = [], [], []
            quad([(0, 0, 0), (1, 0, 0), (1, 0, high), (0, 0, high)], [c, c, pale, pale])
            quad([(0, 0, high), (1, 0, high), (1, 1, high), (0, 1, high)], [mix(c, "#ffffff", 0.5)] * 4)
            quad([(1, 1, 0), (0, 1, 0), (0, 1, high), (1, 1, high)], [c, c, pale, pale])
            world.set(fine, (0, 0, 0), s=(a + b) / 2, low=Heap().faces(v, f, A(col), flat=True))


def arch(world, s, stars=True):
    """A small rainbow over the road, 10 metres high, with a star on top."""
    track = world.track
    h = track.half(s) + 1.7
    v, c, f = [], [], []
    x0, y0, z0 = track.at(s)
    wx, wz = track.way(s)
    n = 22
    for side in (-0.35, 0.35):
        for j in range(6):
            for i in range(n + 1):
                a = math.pi * i / n
                r = h + 0.42 * j
                u, y = r * math.cos(a), r * math.sin(a) * 1.13 - 0.2
                v.append((x0 - wz * u + wx * side, -(z0 + wx * u + wz * side), y0 + y))
    m = 6 * (n + 1)
    for j in range(5):
        for i in range(n):
            a = j * (n + 1) + i
            f += [(a, a + 1, a + n + 2, a + n + 1), (m + a, m + a + n + 1, m + a + n + 2, m + a + 1)]
            c += [RAINBOW[j if j < 3 else j + 1]] * 2
    for j in (0, 5):
        for i in range(n):
            a = j * (n + 1) + i
            f.append((a, m + a, m + a + 1, a + 1))
            c.append("#fff4d8")
    world.set(Heap().faces(v, f, [c[i] for i in range(len(c))], "paint_both", flat=True), (0, 0, 0), s=s)
    yaw = track.yaw(s) + math.pi
    if stars:
        world.set(one_kind(star(1.5, "#ffc93c", "#fff0a0"), "paint_both"), (x0, y0 + h * 1.13 + 3.0, z0), yaw, s=s)
    for side in (-1, 1):  # little clouds at both ends
        for k, (d, e, r) in enumerate(((0, 0, 1.5), (1.5, 0.5, 1.1), (0.6, -1.4, 1.1), (0.5, 1.6, 1.0))):
            x, y, z = track.at(s + e, side * (h + 1.4 + d))
            b = ball((x, -z, y - 0.4), (r, r, r * 0.8), "#ffffff", None, 8, 5)
            b.shade = np.array([lin("#cfc0ff") * (1 - q) + q for q in 0.5 + 0.5 * b.n[:, 2]])
            b.soft = []
            world.set(Heap().pieces(b), (0, 0, 0), s=s, low=False)


def sky(a, up):
    """Dark violet with bright clouds of colour, also below."""
    x, y, z = math.sin(a) * math.cos(up), math.sin(up), math.cos(a) * math.cos(up)
    n = 0.5 + 0.5 * math.sin(x * 2.6 + 1.7 * math.sin(y * 3.1 + 1.0) + z * 1.9)
    m = 0.5 + 0.5 * math.sin(z * 3.0 - 1.5 * math.sin(x * 2.7) + y * 4.0 + 2.0)
    q = 0.5 + 0.5 * math.sin(x * 7 + z * 5 + 3 * math.sin(y * 5 + x * 2))
    band = math.exp(-((y - 0.32 * math.sin(a + 0.6) - 0.05) / 0.30) ** 2)
    c = mix(NIGHT, VIOLET, 0.75 * band + 0.25 * n)
    c = mix(c, PINK, 0.62 * band * float(smooth(0.45, 1.0, n * (0.6 + 0.4 * q))))
    c = mix(c, BLUE, 0.60 * band * float(smooth(0.5, 1.0, m * (0.6 + 0.4 * q))))
    return c


def heaven(world, radius=430.0):
    """The dome, all round and below, and the stars in it."""
    rows = [-1.57, -1.25, -0.95, -0.7, -0.5, -0.34, -0.2, -0.08, 0.04, 0.16, 0.28, 0.42, 0.58, 0.78, 1.0, 1.25, 1.57]
    world.horizon(kit.dome(sky, radius, 44, rows=rows))
    rnd = random.Random(9)
    v, c, f = [], [], []

    def spark(points, big, thin, color):
        up = math.asin(rnd.uniform(-0.75, 0.95))
        a = rnd.uniform(0, TAU)
        d = A((math.sin(a) * math.cos(up), -math.cos(a) * math.cos(up), math.sin(up)))
        side = np.cross(d, (0, 0, 1.0))
        side /= np.linalg.norm(side)
        high = np.cross(side, d)
        base = len(v)
        n = points * 2 if points > 2 else 4
        for i in range(n):
            r = big if i % 2 == 0 or points == 2 else big * thin
            b = TAU * i / n
            v.append(d * (radius - 12) + side * r * math.sin(b) + high * r * math.cos(b) * (1.25 if points == 4 else 1))
            c.append(lin(color))
        f.append(tuple(range(base, base + n)))
    for _ in range(700):
        spark(2, rnd.uniform(0.8, 1.7), 1, rnd.choice(("#ffffff", "#d8e4ff", "#ffe9c0", "#e6d0ff")))
    for _ in range(90):
        spark(4, rnd.uniform(3.0, 6.0), 0.16, rnd.choice(("#ffffff", "#dff2ff", "#fff3cf")))
    # fans of triangles would leave the thin arms: every star is cut from its middle
    h = Heap()
    v2, f2, c2 = list(v), [], list(c)
    for one in f:
        m = len(v2)
        v2.append(np.mean([v[i] for i in one], axis=0))
        c2.append(c[one[0]])
        f2 += [(m, one[i], one[(i + 1) % len(one)]) for i in range(len(one))] if len(one) > 4 else []
        if len(one) == 4:
            f2.append(one)
    world.distance(h.faces(v2, f2, A(c2), "glowfar", normals=[(0, 0, 1)] * len(v2)))


def planets_(world):
    P = planets
    stripes = lambda *c: P.planet(P.bands(list(c)), 24, 14)  # noqa: E731
    lilac = stripes("#7d5fd0", "#a98af0", "#e6b8ff", "#b48bf5", "#f0c8ff", "#8a6ae0", "#c9a4ff").set(ringed(1.35, 2.05, ["#8f7ff0", "#ffb8e8", "#a8e8ff", "#c9b0ff"], 44, "glow"))
    teal = stripes("#2fa8a8", "#6fe0cf", "#3fc0b8", "#a8f5e0", "#4fd0c0", "#8fecd8", "#35b0b0").set(ringed(1.3, 1.75, ["#bfeaff", "#7fc8f0", "#dff6ff"], 44, "glow"))
    orange = stripes("#e8703c", "#ffb05a", "#ffd890", "#f08a4a", "#ffc070", "#e8703c")
    home = P.planet(P.islands("#4aa0f0", "#7ae08a"), 26, 16)
    pink = stripes("#ff8fc8", "#ffc0e0", "#ff9fd0", "#ffe0f0", "#ff8fc8").set(ringed(1.3, 1.6, ["#fff0a8", "#ffd86b"], 40, "glow"))
    blue = stripes("#3f6fe0", "#5a9af5", "#8fc8ff", "#4f86ee")
    for one, at, size, tilt, roll in ((lilac, (-215, 34, 4), 34, 0.35, 0.25), (orange, (130, 38, -165), 26, 0.2, 0.3), (teal, (-2, 34, 205), 30, 0.30, -0.35), (home, (46, -6, 18), 15, 0.3, 0.2),
                                      (pink, (-66, -8, -70), 12, 0.35, 0.2), (blue, (-200, 6, 128), 20, 0.1, 0.4), (orange, (205, -34, 120), 18, 0.4, 0.0), (teal, (165, 70, -80), 13, 0.35, 0.3),
                                      (pink, (-175, 52, -215), 25, 0.4, -0.3), (blue, (-20, -90, -20), 34, 0.0, 0.0), (home, (-120, 78, 190), 15, 0.2, 0.1), (lilac, (60, 92, -235), 17, 0.5, -0.3)):
        world.distance(P.lit(Heap().set(one, at, 0.0, size, tilt=tilt, roll=roll)))
    # the cheese moon has its own light and turns slowly
    moon = Heap().set(P.cheese(), size=1.0)
    moon.set(one_kind(ringed(1.28, 1.95, ["#7fe8d8", "#9f86f5", "#ff9fd8", "#8fd8ff", "#c0a8ff"], 56), "paint_both"))
    obj = node("SpinMoon", Heap().set(moon, size=36.0), (192, 34, 30))
    obj.rotation_euler = (0.30, -0.34, 0.0)


def floating(world):
    """Stones with crystals, stars and a few machines beside the road; the speed is felt by them."""
    track = world.track
    rnd = random.Random(5)
    P = planets
    stones = [P.stone(k) for k in range(5)]
    plain = [P.stone(k, 0) for k in range(5)]
    gold = [star(1, *c) for c in (("#ffc42e", "#fff0a0"), ("#ffd86b", "#fff8d0"), ("#ff9fd8", "#ffe0f4"))]
    done = []

    def free(x, y, z, r):
        d = np.hypot(track.xz[:, 0] - x, track.xz[:, 1] - z) - track.half_
        over = y - track.y
        return not bool(((d < r + 1.6) & (over < 6.5 + r)).any() or ((d < r + 0.5)).any()) and all(math.dist((x, y, z), q[:3]) > r + q[3] + 1.5 for q in done)
    for k in range(4000):
        if len(done) >= 118:
            break
        s, side, out = rnd.uniform(0, track.n), rnd.choice((-1, 1)), rnd.uniform(3.5, 26)
        x, z = track.beside(s, side, out)
        kind = len(done) % 5
        r = rnd.uniform(0.9, 1.7) * (1 + out / 24) if kind in (0, 1, 2) else rnd.uniform(0.7, 1.1) * (1 + out / 30)
        y = track.all[int(s) % track.n][1] + (rnd.uniform(-3.0, 1.2) if kind in (0, 1, 2) else rnd.uniform(1.5, 8.0))
        if not free(x, y, z, r):
            continue
        done.append((x, y, z, r))
        if kind in (0, 1, 2):
            i = rnd.randrange(5)
            world.set(stones[i], (x, y, z), rnd.uniform(0, TAU), r, s=s, low=plain[i])
        else:
            world.set(gold[k % 3], (x, y, z), track.yaw(s) + math.pi + rnd.uniform(-0.5, 0.5), r, s=s, roll=rnd.uniform(-0.4, 0.4))
    for s, side, out, up, size, turn, make in ((70, 1, 9, 5.5, 4.0, 0.5, P.satellite), (246, -1, 9, 6, 3.6, -0.6, P.satellite), (500, 1, 10, 6, 4.0, 0.6, P.satellite)):
        x, z = track.beside(s, side, out)
        world.set(make(), (x, track.y[s] + up, z), track.yaw(s, side) + turn, size, s=s, roll=0.3)


def main():
    reset()
    track = kit.Track("space")
    world = wild(track, "shiny_both", pieces=8, floors=3)
    marks = [("edge", 0.28, 0.20, "#ffffff", 0, 0)] + [("mid", u, 0.09, "#ffffff", 0, 0) for u in (-4.6, -2.75, -0.92, 0.92, 2.75, 4.6)]
    kit.road(world, rainbow, marks=marks, columns=9, step=3.0, shoulder="#e9dcff", checks=("#ffffff", "#4a3a8a"), sides=("#ff7ac0", "#ffd84a", "#5ad0ff"), lip="#ffffff", arrows="#ffffff")
    bars(world)
    hull(world)
    glass(world)
    for s in (118, 395, 520, 762):
        arch(world, s)
    planets_(world)
    floating(world)
    heaven(world)
    node("DriveRocket0", Heap().set(planets.rocket(), size=5.0), (60, 30, 10))
    node("DriveComet0", Heap().set(planets.comet(), size=2.2), (-100, 70, 60))
    node("BobSaucer", Heap().set(planets.saucer(), size=4.2), (track.at(655, 17)[0], 7.0, track.at(655, 17)[2]))
    world.save({"sky": {"top": NIGHT, "horizon": VIOLET, "ground": NIGHT}, "sun": {"color": "#fff4e6", "energy": 0.50, "yaw": 0.7, "pitch": -0.85},
                "ambient": {"color": "#e2dcff", "energy": 0.90}, "dust": "#ffe9a8", "spin": {"SpinMoon": 0.12},
                "paths": {"Rocket": {"points": [[60, 26, 100], [120, 30, 80], [150, 32, 20], [130, 34, -40], [70, 34, -70], [0, 32, -80], [-60, 34, -125], [-130, 32, -120], [-145, 30, -60], [-120, 28, 10], [-115, 26, 80], [-40, 24, 105]], "speed": 24.0},
                          "Comet": {"points": [[-260, 120, 160], [-60, 150, 280], [200, 130, 220], [310, 110, 0], [220, 130, -230], [-20, 150, -300], [-250, 125, -190], [-320, 110, 0]], "speed": 45.0}}})


if __name__ == "__main__":
    main()
