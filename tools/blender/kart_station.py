"""The space station of the kart racing -> assets/models/kart/world_station.glb and .json (docs/references/kart_tracks_space.jpg, on the right): a road on white decks with
glowing edges, between rooms, sun wings, dishes and rockets, through tubes of glass; in the middle the great tower of the station. The shortcut: through a purple portal
onto a road of light among the stars, and through another one back. Roads: kart_road.py, things: kart_orbit.py. Usage: tools/blender/build.sh kart_station.py"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_orbit as orbit  # noqa: E402
import kart_planets as planets  # noqa: E402
import kart_road as kit  # noqa: E402
import kart_space as space  # noqa: E402
import kart_valley as valley  # noqa: E402
from kart_orbit import CYAN, NAVY, ORANGE, P, SILVER, STEEL, WHITE  # noqa: E402
from kart_soft import A, TAU, Heap, ball, lathe, lin, mix, node, ringed, rope, smooth, star  # noqa: E402
from shapes import reset  # noqa: E402

ASPHALT = "#4b5272"
NIGHT, VIOLET, TEAL, ROSE = "#0c0a2c", "#2a1a5e", "#1f7f9a", "#8a3a8c"
TUBES = ((186, 218), (328, 356), (942, 974))    # where the road runs through glass
PORTALS = [0.0, 0.0]                            # metres of the shortcut, found by portals()


def asphalt(lane, light=CYAN):
    return lambda s, u, h: orbit.halo(lane, s, u, h, mix(ASPHALT, "#596184", 0.5 + 0.5 * math.sin(s * 0.13 + u * 0.7)), light, 0.36)


def light_road(track):
    """Before and behind the portals asphalt with a purple glow, between them a road of light: night blue with soft waves of colour."""
    c = track.cut
    plain = asphalt(c, "#c07aff")

    def f(s, u, h):
        k = float(smooth(PORTALS[0] - 1, PORTALS[0] + 1, s) * (1 - smooth(PORTALS[1] - 1, PORTALS[1] + 1, s)))
        warm = float(smooth(c.split_ - 14, c.split_ + 2, s) * (1 - smooth(c.join_ - 2, c.join_ + 12, s)))
        w = 0.5 + 0.5 * math.sin(s * 0.42 + 1.6 * math.sin(u * 0.9 + s * 0.2))
        deep = mix(mix("#3a2bb0", "#8a3ff0", w), "#ff7ae0", 0.75 * abs(u / h) ** 2.5)
        deep = mix(deep, "#59e0ff", 0.45 * float(smooth(0.72, 1.0, 0.5 + 0.5 * math.sin(s * 0.42 + 2.4 - u * 0.5))))
        return mix(mix(plain(s, u, h), "#7a4fd8", 0.6 * warm), deep, k)
    return f


def deck(world):
    """The thick white decks below the road: a bright edge, a band with coloured plates and windows, a dark belly with a pipe."""
    track, c = world.track, world.track.cut
    tones = [WHITE, "#e4e9f8", "#8d98bd", "#5a6590"]

    def colour(k, j, side, lane):
        c_ = lin(tones[j])
        if j == 1:
            c_ = lin({0: "#ffa04a", 3: "#d3dbf0", 5: "#c4cfea"}.get((k + (3 if side > 0 else 0)) % 7, "#eef2fc"))
        return c_ * (1.0 if k % 2 or j == 0 else 0.93)

    def section(h):
        return [(h + 0.95, 0.03), (h + 1.10, -0.34), (h + 1.0, -1.75), (h * 0.66, -2.7), (0, -2.9)]
    # the shortcut has a deck only outside of the portals
    orbit.belly(world, section, colour, 4.6, [track])
    n = round(c.n / 4.6)
    for k in range(n):
        s = (c.n * k / n, c.n * (k + 1) / n)
        if s[1] > PORTALS[0] + 1.5 and s[0] < PORTALS[1] - 1.5:
            continue
        v, f, col = [], [], []
        for side in (-1, 1):
            rows = []
            for q in s:
                row = section(c.half(q))
                if side != c.side and not c.split_ < q < c.join_:
                    row = [(min(u, c.half(q) - 0.8), min(y, -0.16)) for u, y in row]
                rows.append(row)
            for j in range(4):
                b = len(v)
                v += [P(c, s[i], side * rows[i][q][0], rows[i][q][1]) for i, q in ((0, j), (1, j), (1, j + 1), (0, j + 1))]
                f.append((b, b + 1, b + 2, b + 3) if side > 0 else (b + 3, b + 2, b + 1, b))
                col.append(lin(colour(k, j, side, c)))
        world.set(Heap().faces(v, f, A(col), "paint_both", flat=True), (0, 0, 0), s=c.on(s[0]), hush=True)
    for piece in range(world.pieces):  # windows and lamps in the side
        h = Heap()
        for k in range(round(track.n / 9.2)):
            s = 9.2 * k + 2.0
            if world.piece(s) != piece:
                continue
            for side in (-1, 1):
                if track.opened(s, side) or track.opened(s + 5, side):
                    continue
                col = (CYAN, ORANGE, CYAN, "#ffe07a")[(k + side) % 4]
                q = [P(track, s + a, side * (track.half(s + a) + 1.14 - 0.03 * (y < -1)), y) for a, y in ((0, -0.75), (3.4, -0.75), (3.4, -1.3), (0, -1.3))]
                h.faces(q, [(0, 1, 2, 3)], [mix(col, "#ffffff", 0.35)] * 2 + [col] * 2, "glow_both")
        world.set(h, (0, 0, 0), s=(piece + 0.5) * track.n / world.pieces, hush=True)


def barrier(world, long=4.7, high=0.92):
    """White walls with a line of light on their upper edge: cyan outside, orange inside of the bends, purple along the shortcut."""
    track, c = world.track, world.track.cut
    for lane, side, gone in kit._walls(world, (), [(PORTALS[0], PORTALS[1])]):
        n = orbit.spans(lane, long, gone)
        for a, b, k in n:
            m = (a + b) / 2
            glow = "#c88aff" if lane is c else ORANGE if side * lane.bend(m) > 0.004 else CYAN
            plate = lin(WHITE if k % 2 else "#dfe6f7") if k % 6 else lin("#ffb066" if glow == ORANGE else "#8fd8f2" if glow == CYAN else "#c9a4ff")
            v, f, col = [], [], []
            e = 0.05
            for s in (a + e, b - e):
                h = lane.half(s) + 0.06
                v += [P(lane, s, side * (h + q), y) for q, y in ((0.0, -0.06), (0.02, high * 0.62), (0.10, high * 0.66), (0.12, high * 0.86), (0.24, high), (0.62, high), (0.74, high * 0.8), (0.78, -0.3))]
            for j, tone in enumerate((plate, lin(STEEL), None, lin(WHITE), lin("#ffffff"), lin(WHITE), plate * 0.8)):
                if tone is None:
                    continue
                q = (j, 8 + j, 9 + j, j + 1)
                f.append(q if side < 0 else q[::-1])
                col.append(tone)
            fine = Heap().faces(v, f, A(col), "paint_both", flat=True, shade=0.2)
            low = Heap().faces([v[i] for i in (0, 4, 6, 7, 8, 12, 14, 15)], [q if side < 0 else q[::-1] for q in ((0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3))], [plate, lin(WHITE), plate * 0.8], "paint_both", flat=True)
            world.set(fine, (0, 0, 0), s=lane.on(m), hush=True, low=low)
            world.set(Heap().faces([v[2], v[10], v[11], v[3]], [(0, 1, 2, 3)], [glow, glow, mix(glow, "#ffffff", 0.4), mix(glow, "#ffffff", 0.4)], "glow_both"), (0, 0, 0), s=lane.on(m), hush=True)


# --- tubes of glass ---

def tube(world, a, b, which):
    """White ribs with glowing rings, thin bars and bright streaks of glass between them, a thick orange collar at both ends."""
    track = world.track
    n = round((b - a) / 6.4)
    angles = np.linspace(-0.16, math.pi + 0.16, 17)

    def at(s, q, out=0.0, up=0.0):
        r = track.half(s) + 2.0 + out
        return P(track, s, r * math.cos(q), r * math.sin(q) * 0.98 + up)
    for i in range(n + 1):
        s = a + (b - a) * i / n
        end = i in (0, n)
        wide, thick = (1.15, 1.15) if end else (0.42, 0.42)
        shift = 0 if not end else (0.9 if i == 0 else -0.9)
        h, low = Heap(), Heap()
        for step, home in ((1, h), (2, low)):
            v, f, col = [], [], []
            arc = angles[::step]
            for q in arc:
                v += [at(s + shift - wide, q, 0.0), at(s + shift - wide, q, thick), at(s + shift + wide, q, thick), at(s + shift + wide, q, 0.0)]
            for k in range(len(arc) - 1):
                tone = ORANGE if end and k * step not in (0, 1, 7, 8, 14, 15) else WHITE
                for j in range(4):
                    f.append((4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j))
                    col.append(lin(tone) * (0.80 if j == 3 else 1.0))
            home.faces(v, f, A(col), "paint_both", flat=True, shade=0.25)
        glow = CYAN if (i + which) % 2 else "#ffb04a"
        v = []
        for q in angles[::2]:
            v += [at(s + shift - 0.16, q, -0.07), at(s + shift + 0.16, q, -0.07)]
        h.faces(v, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(8)], [mix(glow, "#ffffff", 0.25)] * len(v), "glow_both")
        world.set(h, (0, 0, 0), s=s, hush=True, low=low)
    h = Heap()
    m = 2 * n
    for q in (0.42, 0.95, math.pi / 2, math.pi - 0.95, math.pi - 0.42):  # long bars
        v = []
        for i in range(m + 1):
            s = a + (b - a) * i / m
            v += [at(s, q - 0.012), at(s, q + 0.012), at(s, q, 0.22)]
        h.faces(v, [(3 * i + j, 3 * i + (j + 1) % 3, 3 * i + 3 + (j + 1) % 3, 3 * i + 3 + j) for i in range(m) for j in range(3)], ["#dff6ff"] * len(v), "paint_both")
    world.set(h, (0, 0, 0), s=(a + b) / 2, hush=True)
    h = Heap()
    rnd = random.Random(which)
    for i in range(n):  # tinted panes low on both sides, thin lines and a few streaks of light above
        s0, s1 = a + (b - a) * (i + 0.07) / n, a + (b - a) * (i + 0.93) / n
        for side in (0, 1):
            turned = (lambda q: math.pi - q) if side else (lambda q: q)
            slant = rnd.uniform(0.2, 0.6)
            h.faces([at(s, turned(q), 0.12) for q in (-0.12, 0.17, 0.40) for s in (s0, s1)], [(0, 1, 3, 2), (2, 3, 5, 4)], ["#1c3f7a", "#1c3f7a", "#2f78b0", "#2f78b0", "#6fd0ee", "#6fd0ee"], "glow_both")
            h.faces([at(s0 + (s1 - s0) * p, turned(q), 0.10) for p, q in ((slant, 0.0), (slant + 0.14, 0.0), (slant + 0.30, 0.38), (slant + 0.16, 0.38))], [(0, 1, 2, 3)], ["#5fb4de", "#5fb4de", "#d8f8ff", "#d8f8ff"], "glow_both")
            for q, wide, tone in ((0.46, 0.012, "#b8f0ff"), (0.90, 0.010, "#7ad4f2"), (1.22, 0.022, "#4f8fc8"), (1.30, 0.008, "#9fe6fa")):
                h.faces([at(s0, turned(q - wide), 0.1), at(s1, turned(q - wide), 0.1), at(s1, turned(q + wide), 0.1), at(s0, turned(q + wide), 0.1)], [(0, 1, 2, 3)], [tone] * 4, "glow_both")
    world.set(h, (0, 0, 0), s=(a + b) / 2, hush=True)


# --- the portals ---

def swirl(arms=5, seed=1):
    """A turning ring in the plane of Blender's X and Y: a bright hoop, whirls round it and wisps that reach inwards; free inside."""
    h = Heap()
    ring = orbit.hoop(6.7, 0.34, lambda a: mix("#8a5cff", "#59e6ff", 0.5 + 0.5 * math.sin(a * arms)), 40, 5, "glow")
    h.set(ring, tilt=math.pi / 2)
    h.set(orbit.hoop(6.35, 0.13, "#ffffff", 32, 3, "glow"), tilt=math.pi / 2)
    rnd = random.Random(seed)
    for k in range(arms * 3):
        a0 = TAU * k / (arms * 3)
        long, r0, out = rnd.uniform(0.9, 1.4), 6.9 + 0.35 * (k % 3), rnd.uniform(0.9, 2.0)
        v, c = [], []
        n = 7
        for i in range(n + 1):
            t = i / n
            r = r0 + out * t ** 1.4
            w = 0.34 * math.sin(math.pi * min(1, t * 0.9 + 0.1)) + 0.02
            a = a0 + long * t
            for q in (-w, w):
                v.append(((r + q) * math.cos(a), (r + q) * math.sin(a), 0.25 * math.sin(k * 2.0)))
                c.append(mix(("#b06cff", "#ff7ae8", "#6ad8ff")[k % 3], "#3a1f8a", 0.75 * t))
        h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c, "glow_both")
    for k in range(arms):  # wisps inside, thin
        a0 = TAU * k / arms + 0.3
        v, c, n = [], [], 6
        for i in range(n + 1):
            t = i / n
            r, w, a = 6.2 - 0.85 * t, 0.15 * (1 - t) + 0.01, a0 + 0.9 * t
            for q in (-w, w):
                v.append(((r + q) * math.cos(a), (r + q) * math.sin(a), 0))
                c.append(mix("#d8a8ff", "#8a5cff", t))
        h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c, "glow_both")
    return h


def portals(world):
    """Both rings stand where the two roads have left each other; a dark stand holds each of them."""
    c = world.track.cut
    for k, end in enumerate(("split", "join")):
        _, _, m = valley.between(world.track, 4.4, end)
        PORTALS[k] = m
        x, y, z = c.at(m)
        for j, (name, size) in enumerate((("SpinPortal%d" % k, 1.0), ("SpinWhirl%d" % k, 1.16))):
            obj = node(name, Heap().set(swirl(5 - j, k * 2 + j), size=size) if j == 0 else Heap().set(whirl(), size=size), (x, y + 1.9, z))
            wx, wz = c.way(m)
            obj.rotation_euler = (math.pi / 2, 0, math.atan2(wx, wz))  # its axis lies along the road
        h = Heap()
        for side in (-1, 1):  # claws that hold the ring
            for q in (0.35, 0.8):
                a = q * side
                r = 7.0
                h.set(orbit.block(1.0, 1.9, 1.7, WHITE if q < 0.5 else ORANGE, at=(0, 0, 0), cham=0.3), (r * math.sin(a * 1.9 + 0), 1.9 - 0.8 - r * math.cos(a * 1.9), 0), roll=0)
        h.set(orbit.block(7.0, 2.2, 1.6, SILVER, WHITE, at=(0, 0, -7.0), cham=0.5))
        h.set(orbit.bar((-3.2, 0, -6), (-5.6, 0, -3), 0.5, STEEL)).set(orbit.bar((3.2, 0, -6), (5.6, 0, -3), 0.5, STEEL))
        world.set(h, (x, y, z), c.yaw(m), s=c.on(m), hush=True)


def whirl():
    """Loose sparks round a portal."""
    h = Heap()
    for k in range(22):
        a = k * 2.399
        r = 6.9 + 1.7 * ((k * 0.37) % 1)
        q = 0.10 + 0.13 * ((k * 0.61) % 1)
        h.pieces(ball((r * math.cos(a), r * math.sin(a), 0.7 * math.sin(k * 1.7)), (q, q, q), ("#ffffff", "#ffb0f4", "#8ff0ff")[k % 3], None, 4, 2), kind="glow")
    return h


def star_road(world):
    """Between the portals: glowing rails without a wall, stars on the road and around it, and a ribbon of light below."""
    track, c = world.track, world.track.cut
    a, b = PORTALS
    n = max(6, round((b - a) / 3))
    h = Heap()
    for side in (-1, 1):
        for up, r, col in ((0.25, 0.22, "#ff8af0"), (0.95, 0.13, "#8ff0ff")):
            pts = [P(c, a + (b - a) * i / n, side * (c.half(0) + 0.35), up) for i in range(n + 1)]
            h.pieces(rope(pts, [r, r], col, n * 1 + 1, 5, (0, 0, 1)), kind="glow")
        for i in range(0, n + 1, 2):
            s = a + (b - a) * i / n
            x, y, z = c.at(s, side * (c.half(s) + 0.35), 1.25)
            h.set(star(0.55, *(("#ffd84a", "#fffbe0"), ("#ff9fe8", "#ffffff"))[(i // 2) % 2]), (x, y, z), c.yaw(s) + math.pi)
    v = []
    for i in range(n + 1):
        s = a + (b - a) * i / n
        v += [P(c, s, u, y) for u, y in ((-c.half(s) - 0.4, 0.05), (-2.2, -0.9), (2.2, -0.9), (c.half(s) + 0.4, 0.05))]
    h.faces(v, [(4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j) for i in range(n) for j in range(3)], [mix("#ff7ae0", "#5a3fe0", 0.2 + 0.8 * (j in (1, 2))) for _ in range(n + 1) for j in range(4)], "glow_both")
    rnd = random.Random(8)
    for k in range(26):  # stars painted on the road
        s, u, r = rnd.uniform(a + 2, b - 2), rnd.uniform(-3.8, 3.8), rnd.uniform(0.2, 0.5)
        pts = [P(c, s + (r if q % 2 == 0 else r * 0.36) * math.cos(TAU * q / 8), u + (r if q % 2 == 0 else r * 0.36) * math.sin(TAU * q / 8), 0.05) for q in range(8)]
        m = len(pts)
        h.faces(pts + [P(c, s, u, 0.05)], [(m, q, (q + 1) % m) for q in range(m)], [("#ffffff", "#fff3b0", "#c8f6ff")[k % 3]] * (m + 1), "glow_both")
    world.set(h, (0, 0, 0), s=c.on((a + b) / 2), hush=True)


# --- the station ---

def tower(x, z, foot, high, seed=1):
    """The heart of the station: round rooms one above the other with rows of lit windows, wings and a crown of dishes."""
    h = Heap()
    prof, cols = [], []
    for r, y, col in ((0.8, -34, "#ffb84a"), (2.6, -33, ORANGE), (3.2, -30, STEEL), (6.0, -27, SILVER), (9.5, -20, STEEL), (13.5, -14, SILVER), (15.5, -10, WHITE), (15.5, -6, WHITE), (14.6, -5, ORANGE), (14.6, -3.6, ORANGE), (15.0, -3, WHITE), (13.0, 0, WHITE),
                      (6.5, 1.6, SILVER), (5.6, 3, STEEL), (5.6, 10, WHITE), (6.0, 10.6, ORANGE), (6.0, 12, ORANGE), (9.5, 13.5, WHITE), (10.6, 16, WHITE), (10.6, 19, WHITE), (9.2, 21, SILVER), (5.0, 22.5, WHITE), (4.4, 24, STEEL), (4.4, 29, WHITE), (5.4, 30, ORANGE), (5.4, 31.4, ORANGE), (3.8, 33.4, WHITE), (0.0, 34.2, WHITE)):
        prof.append((r, y * high / 34 if y > 0 else y))
        cols.append(col)
    h.set(lathe(prof, cols, 18, shade=0.45))
    k_ = high / 34
    for r, y, n, wide, tall in ((15.7, -8, 20, 1.5, 1.1), (5.75, 7 * k_, 8, 1.2, 2.0), (10.8, 17.5 * k_, 16, 1.3, 1.3), (4.55, 26.5 * k_, 7, 1.0, 1.8)):
        for i in range(n):
            col = ("#ffe08a", CYAN, "#ffe08a", "#bff4ff", "#ffb45a")[(i * 3 + seed) % 5]
            h.set(Heap().faces([(-wide / 2, -r, y - tall / 2), (wide / 2, -r, y - tall / 2), (wide / 2, -r, y + tall / 2), (-wide / 2, -r, y + tall / 2)], [(0, 1, 2, 3)], [col, col, mix(col, "#ffffff", 0.5), mix(col, "#ffffff", 0.5)], "glow_both"), turn=TAU * i / n)
    h.set(orbit.hoop(15.2, 0.35, CYAN, 30, 3, "glow"), (0, -1.6, 0), tilt=math.pi / 2)
    h.set(orbit.hoop(10.2, 0.3, "#ffb04a", 24, 3, "glow"), (0, 20.4 * k_, 0), tilt=math.pi / 2)
    h.set(orbit.dish(1.2), (0, high * 1.0, 0), 0.6, 3.4)
    for a, y in ((0.4, 24), (2.0, 11.5)):
        for way in (-1, 1):
            r = way * (4.6 if y > 20 else 5.8)
            h.set(orbit.solar(4, 3.4, 5.5, way), (r * math.cos(a), y * k_ + 1.5, -r * math.sin(a)), a)
    for a, tall in ((1.2, 11), (4.0, 8)):
        h.set(orbit.bar((4.0 * math.cos(a), 4.0 * math.sin(a), 32 * k_), (4.0 * math.cos(a), 4.0 * math.sin(a), 32 * k_ + tall), 0.18, SILVER, 5))
        h.pieces(ball((4.0 * math.cos(a), 4.0 * math.sin(a), 32 * k_ + tall), (0.5, 0.5, 0.5), "#ff6a5a", None, 8, 5), kind="glow")
    return Heap().set(h, (x, foot, z))


def tower_far(high):
    k = high / 34
    h = lathe([(3, -30), (13.5, -14), (15.5, -8), (14.6, -4), (13, 0), (5.6, 2), (5.6, 11 * k), (10.6, 15 * k), (10.6, 19 * k), (4.4, 23 * k), (4.4, 29 * k), (3.8, 33 * k), (0, 34 * k)], [STEEL, SILVER, WHITE, ORANGE, WHITE, SILVER, ORANGE, WHITE, WHITE, SILVER, WHITE, ORANGE, WHITE], 10)
    return h.set(orbit.dish_far(1.2), (0, high, 0), 0.6, 3.4)


def platform(world, x, y, z, wide, deep, turn, s, link=None, hue=ORANGE):
    """A deck beside the road with a glowing edge; a strong pipe leads to the road at sample link."""
    h = orbit.block(wide, deep, 1.7, "#e6ebf8", "#f6f8ff", STEEL, (0, 0, -1.7), min(wide, deep) * 0.22, 0.3)
    for r, col in ((0.92, hue), (0.82, "#dde4f5")):  # painted fields
        w, d, q = wide / 2 * r, deep / 2 * r, min(wide, deep) * 0.2
        h.faces([(e, f, 0.03 if r > 0.9 else 0.05) for e, f in ((w - q, -d), (w, -d + q), (w, d - q), (w - q, d), (-w + q, d), (-w, d - q), (-w, -d + q), (-w + q, -d))], [tuple(range(8))], [col] * 8, "paint_both")
    for i in range(4):
        a = math.pi / 2 * i
        half, far = (wide / 2, deep / 2) if i % 2 == 0 else (deep / 2, wide / 2)
        e = Heap().faces([(-half * 0.45, -far - 0.03, -1.1), (half * 0.45, -far - 0.03, -1.1), (half * 0.45, -far - 0.03, -0.6), (-half * 0.45, -far - 0.03, -0.6)], [(0, 1, 2, 3)], [(CYAN, "#ffb04a")[i % 2]] * 4, "glow_both")
        h.set(e, turn=a)
    h.set(lathe([(0.3, -5.6), (1.0, -5.0), (min(wide, deep) * 0.30, -2.6), (min(wide, deep) * 0.38, -1.7)], ["#ffb84a", STEEL, "#8d98bd", SILVER], 10))
    world.set(h, (x, y, z), turn, s=s, hush=True)
    if link is not None:
        a, b = (x, -z, y - 1.4), P(world.track, link, 0, -2.0)
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, min(a[2], b[2]) - 2.2)
        h = Heap().pieces(rope([a, m, b], [0.85, 0.85, 0.85], SILVER, 8, 8, (0, 0, 1)))
        for t in (0.34, 0.66):
            q = [a[i] * (1 - t) ** 2 + 2 * m[i] * t * (1 - t) + b[i] * t ** 2 for i in range(3)]
            h.pieces(ball(q, (1.25, 1.25, 1.25), ORANGE, None, 8, 5))
        world.set(h, (0, 0, 0), s=s, hush=True)


def rooms(world):
    """Everything beside the road; returns the clear places (x, y, z, radius)."""
    track = world.track
    clear = [(*q.at(m), 8.0) for q in track.ways for m in range(8, q.n - 8, 5)]

    def beside(s, side, out):
        x, z = track.beside(s, side, out)
        return x, track.at(s)[1], z

    # the towers: the great one in the middle, a smaller one in the upper bend
    for x, z, foot, high, s in ((-36, 40, 2, 46, 960), (-46, -46, -2, 34, 800), (64, -97, 0, 22, 440)):
        world.set(tower(0, 0, 0, high, int(high)), (x, foot, z), 0.5, 1.0 if high > 30 else 0.72 if high > 30 or z > -90 else 0.55, s=s, hush=True, low=tower_far(high))
        clear.append((x, foot + 10, z, 19 if high > 30 else 14))
    # arms from the towers to the road
    for (x, y, z), s in (((-36, -4, 40), 986), ((-36, -4, 40), 226), ((-36, -6, 40), 846), ((-46, -8, -46), 292), ((-46, -8, -46), 790)):
        q = P(track, s, 0, -2.6)
        a = A((x, -z, y))
        d = A(q) - a
        long = np.linalg.norm(d)
        h = Heap()
        h.pieces(rope([a, a + d * 0.98], [1.7, 1.7], WHITE, 2, 9, (0, 0, 1)))
        for t in (0.35, 0.55, 0.75, 0.93):
            for w, tone in ((2.05, ORANGE),):
                h.pieces(rope([a + d * t - d / long * 0.7, a + d * t + d / long * 0.7], [w, w], tone, 2, 9, (0, 0, 1)))
        world.set(h, (0, 0, 0), s=s, hush=True)
    # rockets on their decks
    for s, side, out, tall, k in ((62, -1, 17, 25, 0), (142, 1, 17, 22, 1), (452, 1, 16, 21, 2), (700, 1, 16, 20, 3), (884, 1, 36, 19, 4)):
        x, y, z = beside(s, side, out)
        y += 0.2
        size = tall * 0.42
        platform(world, x, y, z, size * 2.6, size * 2.6, track.yaw(s), s, s, (ORANGE, "#59c8f0")[k % 2])
        world.set(orbit.pad(1.0), (x, y + size * 0.15, z), 0, (size, size, size * 0.5), s=s, hush=True)
        world.set(orbit.rocket(), (x, y + size * 0.13, z), track.yaw(s, side) - side * 0.7, tall, s=s, hush=True, low=orbit.rocket_far())
        for a in (0.8, 2.9, 5.0):
            world.set(orbit.lamp(CYAN if k % 2 else "#ffe07a", 2.2), (x + math.sin(a) * size * 1.12, y, z + math.cos(a) * size * 1.12), s=s, hush=True, low=False)
        clear.append((x, y + 4, z, size * 1.7))
    # rooms like tins, lying along the road on their own small decks
    for k, (s, side, out, long) in enumerate(((100, 1, 7.5, 13), (172, -1, 7.5, 12), (252, 1, 7, 12), (276, -1, 7, 11), (318, 1, 7, 12), (400, -1, 7.5, 13), (486, -1, 7, 12), (520, 1, 7.5, 14), (560, -1, 7, 12), (636, 1, 7.5, 13), (676, 1, 7.5, 12), (738, 1, 7.5, 12), (796, -1, 7, 12), (836, 1, 7.5, 13), (958, 1, 7.5, 13))):
        x, y, z = beside(s, side, out)
        if any(math.hypot(x - q[0], z - q[2]) < q[3] + 6 for q in clear):
            continue
        turn = track.yaw(s) + math.pi / 2
        platform(world, x, y - 0.4, z, long + 2, 7.6, turn, s, None, ("#59c8f0", ORANGE)[k % 2])
        h = Heap().set(orbit.module(long, 2.5, 2, (CYAN, "#ffe08a")[k % 2]), (0, 2.7, 0))
        top = k % 4
        if top == 0:
            h.set(orbit.dish(), (long * 0.2, 5.2, 0), 0.6, 1.7)
        elif top == 1:
            for q in (-1, 1):
                h.set(orbit.solar(2, 2.6, 2.6, q), (q * 0.4, 6.6, 0))
            h.set(orbit.bar((0, 0, 5), (0, 0, 6.8), 0.25, STEEL))
        elif top == 2:
            h.set(orbit.mast(7.0, True, "#ff7a5a"), (-long * 0.2, 5.0, 0))
        else:
            h.set(orbit.block(5.0, 3.6, 2.2, WHITE, ORANGE, at=(0, 0, 4.8), cham=0.6, bevel=0.3)).set(orbit.bar((1.4, 0, 6.9), (1.4, 0, 10.5), 0.12, SILVER)).pieces(ball((1.4, 0, 10.6), (0.35, 0.35, 0.35), "#ff6a5a", None, 7, 4), kind="glow")
        low = lathe([(1.2, -long / 2 - 0.4), (2.5, -long / 2 + 0.6), (2.5, long / 2 - 0.6), (1.2, long / 2 + 0.4)], [STEEL, WHITE, WHITE, STEEL], 8)
        world.set(h, (x, y - 0.4, z), turn, s=s, hush=True, low=Heap().set(low, (0, 2.7, 0), roll=math.pi / 2))
        clear.append((x, y + 2, z, long * 0.62))
    # sun wings and dishes on tall poles
    for k, (s, side, out) in enumerate(((36, -1, 9), (118, 1, 9), (238, -1, 9), (296, 1, 9), (424, 1, 9), (470, 1, 9), (540, 1, 9), (584, 1, 9), (720, 1, 9), (760, 1, 9), (814, -1, 9), (858, -1, 9), (930, -1, 9), (1000, 1, 10))):
        x, y, z = beside(s, side, out)
        if any(math.hypot(x - q[0], z - q[2]) < q[3] + 3.5 for q in clear):
            continue
        h = orbit.bar((0, 0, -3), (0, 0, 5.0), 0.32, SILVER, 7)
        h.set(lathe([(0.4, -6), (1.3, -4.6), (1.5, -3.4), (0.9, -2.6)], ["#ffb84a", STEEL, WHITE, ORANGE], 9))
        if k % 3 == 2:
            h.set(orbit.dish(), (0, 4.6, 0), 0.0, 2.4)
        else:
            for q in (-1, 1):
                h.set(orbit.solar(3, 2.7, 3.4, q), (0, 5.0, 0))
        h.set(orbit.bar((0, 0, -1.6), (0, -out - 1.0, -1.6), 0.35, STEEL, 6))
        world.set(h, (x, y, z), track.yaw(s, side), s=s, hush=True)
        clear.append((x, y + 3, z, 5.5))
    return clear


def flags(world):
    cloth = [orbit.flag(4.4, *q) for q in (("#38c6ea", "#ffb03c"), ("#ff9238", "#ffffff"), ("#8a5cf0", "#ffe07a"))]
    track = world.track
    for i, (s, side) in enumerate(((8, 1), (8, -1), (30, 1), (52, 1), (74, 1), (160, 1), (268, -1), (330, 1), (392, 1), (512, 1), (548, -1), (650, 1), (690, 1), (782, 1), (850, 1), (896, -1), (976, 1), (1008, -1))[:17]):
        x, y, z = track.at(s, side * (track.half(s) + 1.02))
        world.set(cloth[i % 3], (x, y - 0.2, z), track.yaw(s) + (math.pi if side > 0 else 0), 1.1, s=s, hush=True, low=False)


def sky(a, up):
    """Night blue and violet with a band of teal and rose clouds, also below."""
    x, y, z = math.sin(a) * math.cos(up), math.sin(up), math.cos(a) * math.cos(up)
    n = 0.5 + 0.5 * math.sin(x * 2.9 + 1.6 * math.sin(y * 2.8 + 2.0) - z * 2.1)
    m = 0.5 + 0.5 * math.sin(z * 3.4 - 1.7 * math.sin(x * 2.3 + 1) + y * 3.6)
    q = 0.5 + 0.5 * math.sin(x * 6 - z * 6 + 3 * math.sin(y * 5 - x * 3))
    band = math.exp(-((y + 0.30 * math.sin(a + 2.0) - 0.12) / 0.34) ** 2)
    c = mix(NIGHT, VIOLET, 0.70 * band + 0.25 * n)
    c = mix(c, TEAL, 0.62 * band * float(smooth(0.42, 1.0, m * (0.6 + 0.4 * q))))
    return mix(c, ROSE, 0.55 * band * float(smooth(0.5, 1.0, n * (0.6 + 0.4 * q))))


def heaven(world):
    pl = planets
    space.heaven(world, 430.0, sky, 33, many=(520, 70))
    ball_ = lambda *c: pl.planet(pl.bands(list(c)), 22, 14)  # noqa: E731
    big = pl.planet(pl.bands(["#2f8fb8", "#5fc4dc", "#a8ecf0", "#4fb0d0", "#8fe0ec", "#3a9cc4", "#c8f6f4", "#58bcd8", "#2f8fb8"], 0.12, 2), 40, 26).set(ringed(1.32, 1.95, ["#ffd9a0", "#ffb86b", "#fff0c8", "#ffc98a"], 56, "glow"))
    rose = ball_("#d85a8a", "#ff94b0", "#ffc4cc", "#f07a9c", "#ffb0c0", "#d85a8a").set(ringed(1.3, 1.6, ["#e6d0ff", "#b99cff"], 40, "glow"))
    gold = ball_("#e89a3c", "#ffc868", "#ffe6a0", "#f5b04c", "#ffd888")
    home = pl.planet(pl.islands("#4aa0f0", "#7ae08a"), 26, 16)
    for one, at, size, tilt, roll in ((big, (60, -230, -60), 110, 0.25, 0.3), (rose, (290, 70, 60), 30, 0.35, 0.3), (gold, (-280, 60, -190), 26, 0.1, 0.3), (home, (-240, 90, 190), 24, 0.3, 0.2), (gold, (150, 110, -330), 18, 0.2, 0.0), (rose, (10, 120, 330), 24, 0.3, -0.3),
                                      (home, (330, 40, -200), 22, 0.2, 0.1)):
        world.distance(pl.lit(Heap().set(one, at, 0.0, size, tilt=tilt, roll=roll)))


def main():
    reset()
    track = kit.Track("station")
    world = valley.valley(track, pieces=10, floors=4)
    c = track.cut
    portals(world)
    kit.road(world, asphalt(track), marks=[], columns=8, step=3.0, shoulder="#c9d2ea", checks=("#ffffff", "#262c44"), sides=("#ff9238", "#ffffff", "#59c8f0"), lip="#ffffff", arrows="#ffe07a", cut_colour=light_road(track), cut_marks=[])
    orbit.neon(world, track, ("edge", 0.36), 0.26, "#6aeaff", step=4.0)
    orbit.neon(world, track, 0.0, 0.30, "#ffb45a", 4.2, 4.8)
    orbit.neon(world, c, ("edge", 0.30), 0.22, "#d89aff", step=2.5)
    deck(world)
    barrier(world)
    star_road(world)
    for k, (a, b) in enumerate(TUBES):
        tube(world, a, b, k)
    valley.chevrons(world, "#fff0ff", "#a03ff0", c.split_ - 9, 5, 5.0)
    sx, sz, _ = orbit.fork(world, ("#a04cf0", "#ffe45c"), ("#a04cf0", "#ffffff", "#59e6ff"), plate="#dfe5f6", size=1.15)
    seats = []
    clear = [orbit.stand(world, s, side, seats, colors=("#59d8ff", "#ff9238", "#b48cff")) for s, side in ((26, 1), (20, -1), (1006, 1), (990, -1))]
    clear = [(x, 1.0, z, r) for x, z, r in clear]
    clear += rooms(world)
    flags(world)
    for s, color in ((90, CYAN), (262, "#ffb04a"), (500, CYAN), (778, "#ffb04a")):
        orbit.light_gate(world, track, s, color)
    space.floating(world, 26, (), clear + [(sx, track.level(sx, sz) + 3, sz, 6)], 12, "#a9a4c4")
    heaven(world)
    node("DriveRocket0", Heap().set(planets.rocket(), size=5.0), (60, 30, 10))
    node("DriveComet0", Heap().set(planets.comet(), size=2.2), (-100, 70, 60))
    x, y, z = track.at(150, 42)
    node("BobSaucer", Heap().set(planets.saucer(), size=4.4), (x, y + 9, z))
    orbit.late_moon("LateMoon", (215, -10, 118), 40, (60, 90))
    orbit.late_ring("LateStars", track, 232, 12.0)
    orbit.late_ring("LateStars2", track, 930, 12.0)
    orbit.late_comets("LateComets", (-70, 62, -215), 6, 4, 3.8, 0.9)
    orbit.late_fireworks("LateFireworks", (-205, 40, 40))
    spin = {"SpinPortal0": 1.3, "SpinPortal1": 1.3, "SpinWhirl0": -0.8, "SpinWhirl1": -0.8}
    world.save({"seats": seats, "fans": 0.16, "fan_size": 1.3, "sky": {"top": NIGHT, "horizon": VIOLET, "ground": NIGHT}, "sun": {"color": "#fff2e0", "energy": 0.62, "yaw": 2.4, "pitch": -0.80},
                "ambient": {"color": "#d4dcff", "energy": 0.72}, "dust": "#c8e8ff", "spin": spin,
                "paths": {"Rocket": {"points": [[0, 34, 130], [90, 38, 120], [150, 40, 50], [130, 44, -20], [150, 48, -100], [60, 52, -160], [-60, 48, -150], [-160, 44, -120], [-165, 40, 0], [-160, 36, 100], [-80, 34, 135]], "speed": 24.0},
                          "Comet": {"points": [[-260, 120, 160], [-60, 150, 280], [200, 130, 220], [310, 110, 0], [220, 130, -230], [-20, 150, -300], [-250, 125, -190], [-320, 110, 0]], "speed": 45.0}}})


if __name__ == "__main__":
    main()
