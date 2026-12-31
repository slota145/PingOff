"""The giants who want to hug, too (docs/references/hug_giants.jpg): assets/models/hugs/giant_<id>.glb: granny, cook, octopus, dj, bear, cake. About 4.5 m.
Soft skins of football_keepers.py with painted points. Built about 2.6 units tall in Blender axes (front -Y), blown up by BIG; the nodes stand in Godot axes.
Nodes, each round its own joint: Body with Head, ArmL (-x), ArmR, LegL, LegR, Leg1..6 (tentacles), Prop in it (or in ArmR), Lamp* = glowing bits.
Moved by scripts/world/hugs/hugs_giant.gd. Usage: tools/blender/build.sh "hugs_giants.py [id ...]" """
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory_parts  # noqa: E402
from factory_parts import A, NONE, TAU, Heap, aim, ball, mix, pin, place, put, rbox, rot, spun  # noqa: E402
from flock_things import one, soft  # noqa: E402
from football_keepers import ball as egg, cone, cut, ell, grow, melt, onto, skin, slope, sticker  # noqa: E402
from kart_soft import dots, lin  # noqa: E402
from kart_soft import rope as tube  # noqa: E402
from sea_creatures import grin  # noqa: E402

BIG = 1.72
SNOW, DARK, BLUSH = "#f0f7ff", "#22304a", "#ff9aa0"
CARROT = "#ff7a18"


def save(name, nodes, big=BIG):
    """nodes = {name: (heap, joint, parent)} in Godot axes."""
    done = {}
    for k, q in nodes.items():
        h, at, parent = q if len(q) == 3 else (*q, None if k == "Body" else "Body")
        done[k] = (Heap().set(h if k.startswith("Lamp") else one(h), (0, 0, 0), 0, big), tuple(float(w) * big for w in at), parent)
    factory_parts.save("giant_" + name, done, 0.45, "hugs")


def lift(h, by):
    """Moves a heap (Godot axes)."""
    return Heap().set(h, tuple(by))


def cold(h, low=0.0, high=1.6, much=0.30):
    """Bluer towards the ground."""
    def f(p, n, c):
        k = np.clip((high - p[:, 2]) / (high - low), 0, 1)[:, None] * much
        return c * (1 - k * A((0.62, 0.36, 0.10)))
    return h.paint(f)


def face(h, f, eye=0.20, z=0.10, size=0.062, laugh=False, mouth=(0.0, -0.13, 0.17, 0.17), brows=0.115, nose=0.0, cheeks=0.33):
    """A face on the skin f round the height z; mouth = (x, below the eyes, how wide, how deep)."""
    for s in (-1, 1):
        if laugh:
            k = np.linspace(-1, 1, 7)
            p = onto(f, s * eye + k * size * 1.35, z + (0.45 - k * k) * size * 1.0, -2.5)
            soft(h, tube(p - A((0, 0.006, 0)), [0.008, 0.020, 0.024, 0.020, 0.008], DARK, 9, 5, (0, 0, 1)))
        else:
            at = onto(f, [s * eye], [z], -2.5)[0]
            n = slope(f, at[None])[0]
            yaw = math.atan2(n[0], -n[1]) * 0.6
            r = A([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1.0]])
            shine = lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] + 0.22 * size, p[:, 2] - 0.50 * size) - 0.33 * size, 1.0)  # noqa: E731
            soft(h, egg(at, (size, size * 0.45, size * 1.32), DARK, r, 14, 8, [(shine, "#ffffff")]))
        if brows:
            k = np.linspace(-1, 1, 5)
            p = onto(f, s * (eye + 0.01) + k * 0.062, z + brows + (0.5 - k * k) * 0.028, -2.5)
            soft(h, tube(p, [0.008, 0.020, 0.022, 0.020, 0.008], "#8fa9c8", 7, 5, (0, 0, 1)))
        at = onto(f, [s * cheeks], [z - 0.085], -2.5)[0]
        soft(h, sticker(f, lambda x, w, s=s: np.hypot((x - s * cheeks) / 0.085, (w - z + 0.085) / 0.060) - 1, (s * cheeks - 0.1, s * cheeks + 0.1, z - 0.16, z - 0.01), 0.05, [(None, BLUSH)], 0.004))
    grin(f, h_ := Heap(), mouth[0], z + mouth[1], mouth[2], mouth[3], 0.22, 0.05, "#7c2436", "#ff8088", 0.008)
    h.set(one(h_))
    if nose:
        at = onto(f, [0.0], [z - 0.055], -2.5)[0]
        tip = at + A((0.10, -nose, -0.01))
        soft(h, tube([at + A((0, 0.05, 0)), at * 0.5 + tip * 0.5, tip], [0.075, 0.055, 0.012], CARROT, 7, 8, (0, 0, 1)))
        for t in (0.35, 0.6):
            q = at * (1 - t) + tip * t
            soft(h, tube([q + A((-0.045 * (1.2 - t), -0.03, 0.050 * (1.25 - t))), q + A((0.02, -0.035, 0.062 * (1.25 - t)))], 0.006, "#d4560a", 3, 3, (0, 1, 0)))


def buttons(h, f, places, r=0.062):
    for x, z in places:
        at = onto(f, [x], [z], -2.5)[0]
        n = slope(f, at[None])[0]
        tilt = math.asin(np.clip(n[2], -1, 1))
        c, s = math.cos(tilt), math.sin(tilt)
        soft(h, egg(at, (r, r * 0.45, r), "#2c3850", A([[1, 0, 0], [0, c, s], [0, -s, c]]), 12, 7, [(lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] + 0.3 * r, p[:, 2] - 0.35 * r) - 0.2 * r, 1.0), "#7d8dab")]))


def snow_arm(s, thick=0.20, long=0.62, up=0.20, hold=False, triangles=340):
    """From the shoulder (0, 0, 0) out to the side and up, with a mitten: the thumb is up."""
    w = A((s * long, -0.10, up))
    u = w / np.linalg.norm(w)
    f = melt(0.10, cone((0, 0, 0), w * 0.86, thick, thick * 0.80), ell(w + u * 0.07 + A((0, 0, 0.0)), (0.215, 0.165, 0.175)))
    f = melt(0.045, f, cone(w + A((-s * 0.02, -0.06, 0.08)), w + A((-s * 0.05, -0.10, 0.30)), 0.085, 0.072))
    if hold:  # a fist round something
        f = melt(0.03, f, *[ell(w + A((s * (0.10 + 0.02 * q), -0.13, -0.09 + 0.08 * q)), (0.085, 0.075, 0.05)) for q in range(3)])
    h = Heap()
    m = long + 0.45
    soft(h, skin(f, (-0.3 if s > 0 else -m, -0.45, -0.40), (m if s > 0 else 0.3, 0.35, 0.75), 0.055, triangles, SNOW), field=f)
    return cold(h, -0.4, 0.4, 0.35), w


def snowman_body(chest=(0.58, 0.52, 0.44), belly=(0.86, 0.80, 0.70), triangles=680, top=1.32):
    f = melt(0.14, ell((0, 0, 0.66), belly), ell((0, 0, top), chest))
    f = cut(0.08, f, lambda p: 0.02 - p[:, 2])
    h = Heap()
    soft(h, skin(f, (-1.05, -1.0, -0.05), (1.05, 1.0, 1.95), 0.07, triangles, SNOW), field=f)
    return cold(h), f


def round_head(size=(0.47, 0.45, 0.45), chin=0.0, triangles=380):
    f = ell((0, 0, 0.36), size)
    if chin:
        f = melt(0.12, f, ell((0, -0.03, 0.22), (size[0] * 0.97, size[1] * 0.95, chin)))
    h = Heap()
    soft(h, skin(f, (-0.65, -0.65, -0.2), (0.65, 0.65, 1.0), 0.055, triangles, SNOW), field=f)
    return h, f


def clothes(f, by, clip, box, color, triangles, paints=(), step=0.06):
    """A cloth lying on the skin: the part of it where clip is below zero, a little thicker."""
    return skin(grow(f, by), box[0], box[1], step, triangles, color, paints, clip)


def shell(f, z, n=28, y=0.0):
    """How far the skin reaches round the height z(a), a = 0 in front, to +x."""
    out = []
    for i in range(n):
        a = TAU * i / n
        h = z(a) if callable(z) else z
        lo, hi = 0.0, 2.0
        for _ in range(20):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if f(A([[math.sin(a) * m, -math.cos(a) * m + y, h]]))[0] < 0 else (lo, m)
        out.append((math.sin(a) * lo, -math.cos(a) * lo + y, h))
    return out


def flat(points, color, up=0.0):
    """A tiny polygon seen from both sides."""
    h = Heap()
    v = A(points, float)
    n = np.cross(v[1] - v[0], v[2] - v[0])
    n /= max(np.linalg.norm(n), 1e-9)
    if n[1] > 0:
        n = -n
    k = len(v)
    return h.faces(np.concatenate([v, v]), [tuple(range(k)), tuple(range(k, 2 * k))[::-1]], [color] * (2 * k), normals=[n] * k + [-n] * k, shade=0.1)


# --- the six ---

def granny():
    body, f = snowman_body((0.56, 0.52, 0.42))
    cream, edge = "#f7e6bf", "#c9a783"
    # an apron: its big round part and the bib
    wavy = lambda x, z: np.hypot(x / 0.60, (z - 0.80) / 0.62) - 1 - 0.035 * np.sin(np.arctan2(x, z - 0.80) * 26)  # noqa: E731
    drawn = lambda x, z: np.minimum(np.maximum(wavy(x, z), z - 1.02), np.maximum(np.abs(x) - 0.30, np.abs(z - 1.16) - 0.20) * 2)  # noqa: E731
    soft(body, sticker(f, drawn, (-0.66, 0.66, 0.15, 1.38), 0.085, [(None, edge), (lambda x, z: np.minimum(np.maximum(np.hypot(x / 0.56, (z - 0.80) / 0.58) - 1, z - 1.02), np.maximum(np.abs(x) - 0.28, np.abs(z - 1.16) - 0.20) * 2), cream)], 0.022))
    for x, z, c in ((-0.36, 0.70, "#f0609a"), (-0.13, 0.46, "#f58ab4"), (0.16, 0.36, "#f0609a"), (0.36, 0.60, "#f58ab4"), (0.02, 0.70, "#f0609a"), (-0.38, 0.42, "#f58ab4")):
        at = onto(f, [x], [z], -2.5)[0]
        n = slope(f, at[None])[0]
        a = np.cross(n, (0, 0, 1.0))
        a /= np.linalg.norm(a)
        b = np.cross(a, n)
        ring = [at + n * 0.034 + (a * math.sin(TAU * i / 10) + b * math.cos(TAU * i / 10)) * (0.070 if i % 2 == 0 else 0.036) for i in range(10)]
        body.faces([at + n * 0.034] + ring, [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], [c] * 11, normals=[n] * 11, shade=0.1)
        body.faces([at + n * 0.040 + (a * math.sin(TAU * i / 6) + b * math.cos(TAU * i / 6)) * 0.024 for i in range(6)], [tuple(range(6))], ["#ffd24a"] * 6, normals=[n] * 6, shade=0)
        q = [at + n * 0.03 + a * (x_ + 0.085) + b * z_ for x_, z_ in ((0, 0), (0.035, 0.03), (0.075, 0.0), (0.035, -0.02))]
        body.faces(q, [(0, 1, 2, 3)], ["#7dbb5a"] * 4, normals=[n] * 4, shade=0)
    ring = A(shell(grow(f, 0.015), 1.0, 26))
    soft(body, tube(np.concatenate([ring, ring[:2]]), 0.034, edge, 28, 5, (0, 0, 1)))
    back = A(shell(f, 1.0, 4)[2])  # the bow behind
    for s in (-1, 1):
        soft(body, tube([back, back + A((s * 0.16, 0.08, 0.13)), back + A((s * 0.30, 0.08, 0.02)), back + A((s * 0.15, 0.08, -0.05)), back], [0.03, 0.05, 0.06, 0.05, 0.03], edge, 9, 5, (0, 1, 0)))
        soft(body, tube([back, back + A((s * 0.12, 0.10, -0.2)), back + A((s * 0.17, 0.14, -0.38))], [0.03, 0.05, 0.055], edge, 4, 5, (0, 1, 0)))
    # the shawl
    low = lambda p: 1.33 - 0.16 * np.clip(-p[:, 1] / 0.6, -0.4, 1) - p[:, 2] + 0.05 * np.abs(p[:, 0])  # noqa: E731
    wool, wool_dark, wool_light = "#b57fd6", "#8d55b5", "#dfa6dc"
    g = melt(0.12, f, ell((0, 0, 1.52), (0.42, 0.40, 0.20)), *[ell((s * 0.50, 0.0, 1.40), (0.24, 0.27, 0.22)) for s in (-1, 1)])
    soft(body, clothes(g, 0.045, low, ((-1, -1, 0.9), (1, 1, 2.0)), wool, 300), field=None)
    for k in range(2):  # knitted rows
        ring = A(shell(grow(g, 0.045), lambda a, k=k: 1.42 + 0.10 * k - 0.15 * max(-0.4, min(1, math.cos(a) * 0.9)), 22))
        soft(body, tube(np.concatenate([ring, ring[:2]]), 0.026, wool_light, 24, 4, (0, 0, 1)))
    rim = shell(grow(g, 0.05), lambda a: 1.33 - 0.16 * max(-0.4, min(1, math.cos(a) * 0.9)) + 0.03 * abs(math.sin(a)), 34)
    for i, p in enumerate(rim):  # fringe
        p = A(p)
        n = A((p[0], p[1], 0)) / max(np.linalg.norm(p[:2]), 1e-6)
        q = A(rim[(i + 1) % len(rim)])
        body.set(flat([p * 0.75 + q * 0.25 + A((0, 0, 0.02)), p * 0.25 + q * 0.75 + A((0, 0, 0.02)), p * 0.4 + q * 0.6 + n * 0.035 - A((0, 0, 0.13)), p * 0.6 + q * 0.4 + n * 0.035 - A((0, 0, 0.13))], wool_dark if i % 2 else wool))
    at = A((0, rim[0][1] - 0.02, rim[0][2] + 0.06))
    soft(body, egg(at, (0.10, 0.075, 0.095), wool, None, 10, 7))
    for s in (-1, 1):
        soft(body, tube([at, at + A((s * 0.09, -0.02, -0.12)), at + A((s * 0.15, 0.0, -0.27))], [0.05, 0.085, 0.045], wool_light if s < 0 else wool, 5, 6, (0, 1, 0)))
    head, g = round_head((0.47, 0.45, 0.44), 0.30)
    # hair: a shell without the face, parted in the middle, and a bun
    grey, grey_light = "#7d879d", "#b9c1cf"
    hair = melt(0.04, ell((0.19, 0.03, 0.42), (0.36, 0.49, 0.45)), ell((-0.19, 0.03, 0.42), (0.36, 0.49, 0.45)))
    face_hole = lambda p: np.maximum(np.where(p[:, 1] < 0.06, 0.345 - np.hypot(p[:, 0] * 0.93, (p[:, 2] - 0.26) * 0.98), -1.0), 0.08 - p[:, 2])  # noqa: E731
    soft(head, skin(hair, (-0.7, -0.6, -0.2), (0.7, 0.7, 1.0), 0.06, 330, grey_light, (), face_hole), field=hair)
    for s in (-1, 1):  # strands combed to the sides
        for k in range(4):
            line = [(s * (0.02 + 0.44 * math.sin(t) * (1 - 0.0 * k)), -0.42 + 0.17 * k + 0.10 * math.sin(t) + 0.12 * (1 - math.cos(t)), 0) for t in np.linspace(0.15, 1.5, 6)]
            v = []
            for i, (x, y, _) in enumerate(line):
                d = A((x, y - 0.03, 0.62 - 0.42 * (i / 5) ** 1.6))
                d /= np.linalg.norm(d)
                r = 0.2
                for _ in range(24):
                    r -= float(hair((A((0, 0.03, 0.42)) + d * r)[None])[0]) * 0.8
                v.append(A((0, 0.03, 0.42)) + d * r)
            soft(head, tube(v, [0.006, 0.020, 0.022, 0.012], grey, 7, 3, (0, 0.1, 1)))
    bun = ell((-0.05, 0.16, 0.94), (0.25, 0.22, 0.20))
    soft(head, skin(bun, (-0.5, -0.3, 0.6), (0.4, 0.6, 1.3), 0.06, 140, grey_light))
    curl = [(-0.05 + 0.235 * q * math.sin(q * 9), 0.16 - 0.225 * math.sqrt(max(0.0, 1 - q * q * 0.9)), 0.94 + 0.19 * q * math.cos(q * 9)) for q in np.linspace(0.12, 0.98, 14)]
    soft(head, tube(curl, [0.010, 0.018, 0.018, 0.010], grey, 14, 3, (0, 1, 0)))
    face(head, g, 0.185, 0.34, 0.066, True, (0.0, -0.17, 0.16, 0.16), 0.20, 0.24, 0.33)
    for s in (-1, 1):  # glasses
        c = onto(g, [s * 0.19], [0.34], -2.5)[0] + A((0, -0.07, 0))
        soft(head, tube([c + A((0.135 * math.sin(a), 0.035 * math.sin(a) * s, 0.135 * math.cos(a))) for a in np.linspace(0, TAU, 13)] + [c + A((0.135 * math.sin(0.5), 0, 0.135 * math.cos(0.5)))], 0.015, "#e0962a", 15, 4, (0, 1, 0)))
        soft(head, tube([c + A((s * 0.135, 0.03, 0.02)), (s * 0.44, -0.10, 0.36)], 0.013, "#e0962a", 3, 4, (0, 0, 1)))
    soft(head, tube([(-0.06, -0.50, 0.36), (0, -0.52, 0.385), (0.06, -0.50, 0.36)], 0.014, "#e0962a", 5, 4, (0, 0, 1)))
    tray = Heap()  # in front of the belly
    w, d = 0.46, 0.27
    rbox((2 * w, 0.03, 2 * d), (0, 0, 0), "#8b95a5", 0.012, h=tray, top="#aeb7c5", bottom=True)
    for sx, sz, size in ((0, 1, (2 * w + 0.06, 0.085, 0.045)), (0, -1, (2 * w + 0.06, 0.085, 0.045)), (1, 0, (0.045, 0.085, 2 * d)), (-1, 0, (0.045, 0.085, 2 * d))):
        rbox(size, (sx * w, 0.03, sz * d), "#7a8494", 0.014, h=tray, top="#d5dce6", bottom=True)
    for s in (-1, 1):
        rbox((0.11, 0.035, 0.26), (s * (w + 0.06), 0.06, 0), "#9aa4b3", 0.012, h=tray, top="#d5dce6", bottom=True)
    for i in range(6):
        at = ((i % 3 - 1) * 0.27, 0.02, (i // 3 - 0.5) * 0.245)
        spun([(0.100, 0, "#a8662c"), (0.112, 0.022, "#c98a44"), (0.085, 0.048, "#e0a458"), (0, 0.055, "#e0a458")], 8, at, h=tray)
        for k in range(5):
            a = k * 2.4 + i
            r = 0.065 * (0.3 + 0.7 * ((k * 3 + i) % 5) / 4)
            ball((at[0] + r * math.sin(a), 0.068, at[2] + r * math.cos(a)), 0.016, "#5a3018", around=4, rings=1, h=tray, cut=0.0)
    tray = place(Heap(), tray, (0, 0, 0), rot(-0.10, 0.20, 0.0))
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 1.60, 0)), "Prop": (tray, (0.05, 1.02, 0.96))}
    arms(nodes, 1.34, 0.46)
    save("granny", nodes)


def arms(nodes, y, x, hold=False, **more):
    for s, tag in ((-1, "L"), (1, "R")):
        h, hand = snow_arm(s, hold=hold and s > 0, **more)
        nodes["Arm" + tag] = (h, (s * x, y, 0.02))
    return hand


def kerchief(body, f, y, color, dark):
    ring = A(shell(grow(f, 0.0), lambda a: y - 0.05 * math.cos(a), 24))
    soft(body, tube(np.concatenate([ring, ring[:2]]), 0.070, color, 26, 6, (0, 0, 1)))
    ring[:, 2] -= 0.075
    at = ring[0] + A((0, -0.05, 0.05))
    # a three-cornered cloth on the back
    b = [ring[i] + A((0, 0.03, 0)) for i in range(7, 18)]
    v = b + [A((0, 0.60, y - 0.42))]
    n = [A((q[0] * 0.6, 0.5, 0.35)) for q in v]
    body.faces(v, [(i, i + 1, len(b)) for i in range(len(b) - 1)], [color] * len(b) + [dark], normals=[q / np.linalg.norm(q) for q in n], shade=0.2)
    soft(body, egg(at, (0.085, 0.07, 0.085), color, None, 10, 7))
    for s in (-1, 1):
        t = [at, at + A((s * 0.11, -0.02, -0.13)), at + A((s * 0.21, 0.0, -0.28))]
        soft(body, tube(t, [0.045, 0.085, 0.030], color if s < 0 else dark, 5, 6, (0, 1, 0)))


def cook():
    body, f = snowman_body((0.60, 0.55, 0.46))
    red, red_dark = "#e23a3e", "#b7262e"
    buttons(body, f, ((0.02, 1.30), (0.03, 0.98), (0.03, 0.68)), 0.070)
    neck = melt(0.12, f, ell((0, 0, 1.55), (0.40, 0.38, 0.2)))
    kerchief(body, neck, 1.60, red, red_dark)
    head, g = round_head((0.46, 0.44, 0.45), 0.30)
    face(head, g, 0.18, 0.40, 0.056, False, (0.0, -0.14, 0.19, 0.20), 0.16, 0.24, 0.33)
    hat = Heap()
    band = [(0.40, 0.0, "#dfe6ef"), (0.415, 0.02, "#ffffff"), (0.405, 0.16, "#ffffff"), (0.40, 0.17, "#cfd8e4"), (0.38, 0.17, "#cfd8e4"), (0.41, 0.42, "#f7fafd")]
    spun(band, 24, h=hat, hard=50, wobble=lambda a, y: 1 + (0.018 * math.sin(a * 12) if y > 0.2 else 0))
    puff = melt(0.07, ell((0, 0, 0.52), (0.40, 0.38, 0.20)), *[ell((0.36 * math.sin(a), -0.34 * math.cos(a), 0.50 + 0.03 * math.sin(3 * a)), (0.21, 0.21, 0.19)) for a in (TAU * i / 7 for i in range(7))],
                ell((0.04, 0, 0.72), (0.33, 0.31, 0.20)), ell((-0.16, 0.05, 0.68), (0.22, 0.22, 0.18)))
    soft(hat, skin(puff, (-0.75, -0.75, 0.2), (0.75, 0.75, 1.1), 0.065, 620, "#ffffff"), field=puff)
    place(head, hat, (0, 0.60, -0.02), rot(0, -0.10, 0.05))
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 1.60, 0))}
    hand = arms(nodes, 1.36, 0.50, True)
    ladle = Heap()  # its handle in the fist, the bowl above
    pin((0, -0.46, 0), (0, 0.10, 0), 0.055, "#b8753c", 9, "#8a5230", ladle, 0.02, True)
    pin((0, 0.08, 0), (0, 0.62, 0), 0.030, "#8a94a4", 7, h=ladle)
    pin((0, 0.06, 0), (0, 0.13, 0), 0.062, "#c6cedb", 9, h=ladle, both=True)
    bowl = Heap()
    spun([(0.0, -0.10, "#7e8898"), (0.13, -0.075, "#8e98a8"), (0.225, 0.02, "#aab3c1"), (0.250, 0.11, "#c6cedb"), (0.262, 0.13, "#eef2f7"), (0.235, 0.135, "#eef2f7"), (0.20, 0.03, "#8a94a4"), (0.11, -0.05, "#6e7888"), (0, -0.07, "#667080")], 18, h=bowl)
    place(ladle, bowl, (0, 0.84, 0.04), rot(0, 1.25, 0) , (0.95, 1.1, 1.15))
    nodes["Prop"] = (place(Heap(), ladle, (0, 0, 0), rot(0, 0.05, -0.20)), (0.50 + hand[0] + 0.10, 1.36 + hand[2] + 0.0, 0.02 - hand[1] + 0.13), "ArmR")
    save("cook", nodes)


def dj():
    body, f = snowman_body((0.60, 0.54, 0.45), top=1.30)
    buttons(body, f, ((0.0, 1.42), (0.03, 1.20), (0.10, 0.42)), 0.068)
    head, g = round_head((0.47, 0.45, 0.44), 0.30)
    face(head, g, 0.185, 0.36, 0.068, True, (0.0, -0.17, 0.19, 0.19), 0.15, 0.24, 0.33)
    blue, blue_dark = "#3b86c6", "#27619c"
    level = lambda p: 0.53 - 0.13 * p[:, 1] - p[:, 2]  # noqa: E731
    hole = lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] / 0.17, (p[:, 2] - 0.58) / 0.10) - 1, 1.0)  # noqa: E731
    soft(head, clothes(g, 0.035, level, ((-0.7, -0.7, 0.3), (0.7, 0.7, 1.0)), blue, 300, [(hole, "#dfeaf6")]))
    ring = A(shell(grow(g, 0.035), lambda a: 0.53 + 0.13 * math.cos(a) * 0.45, 24))
    soft(head, tube(np.concatenate([ring, ring[:2]]), 0.026, blue_dark, 26, 4, (0, 0, 1)))
    soft(head, egg((0, 0.0, 0.845), (0.045, 0.045, 0.03), blue_dark, None, 8, 5))
    v, n = [], []
    for i in range(9):  # the peak behind
        a = (i / 8 - 0.5) * 2.0
        for r in (0.40, 0.72 - 0.14 * abs(a) ** 2):
            v.append((0.92 * math.sin(a) * r, math.cos(a) * r, 0.49 - 0.35 * (r - 0.40) + 0.03 * math.cos(a)))
    fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)]
    head.faces([A(q) + A((0, 0, 0.02)) for q in v], fs, [blue] * 18, normals=[(0, 0.35, 0.93)] * 18, shade=0.2)
    head.faces([A(q) - A((0, 0, 0.02)) for q in v], fs, [blue_dark] * 18, normals=[(0, -0.35, -0.93)] * 18, shade=0.2)
    head.faces([A(v[2 * i + 1]) + A((0, 0.012, k)) for i in range(9) for k in (-0.02, 0.02)], fs, [blue_dark] * 18, normals=[(0, 1, 0)] * 18, shade=0.2)
    lilac, lilac_dark = "#8d63cf", "#5d3b9b"
    arc = [(0.555 * math.cos(a), -0.02, 0.36 + 0.60 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 13)]
    soft(head, tube(arc, 0.055, lilac, 15, 7, (0, 1, 0)))
    lamp = Heap()
    for s in (-1, 1):
        cup = Heap()
        spun([(0.13, -0.09, "#23283a"), (0.205, -0.075, "#343b52"), (0.215, -0.01, "#23283a"), (0.19, 0.0, lilac_dark), (0.20, 0.07, lilac), (0.165, 0.115, lilac), (0.12, 0.125, lilac_dark), (0.0, 0.125, lilac_dark)], 14, h=cup, hard=35)
        place(head, cup, (s * 0.505, 0.34, 0.02), rot(0, 0, -s * math.pi / 2), (1, 1, 1.12))
        ringed = Heap()
        spun([(0.108, 0.13, "#58f0f0"), (0.0, 0.135, "#a8ffff")], 14, h=ringed, kind="glow")
        place(lamp, ringed, (s * 0.505, 0.34, 0.02), rot(0, 0, -s * math.pi / 2), (1, 1, 1.12))
    # his desk
    desk, lights = Heap(), Heap()
    rbox((1.36, 0.20, 0.52), (0, 0, 0), "#4a5166", 0.03, h=desk, top="#626b83", bottom=True, low="#363c4e")
    for s, c in ((-1, "#ff7fb4"), (1, "#4fc8ee")):
        spun([(0.205, 0.10, "#1f2433"), (0.205, 0.128, "#2a3042"), (0.19, 0.132, "#1b1f2c"), (0.13, 0.132, "#1b1f2c"), (0.125, 0.132, "#394058"), (0.115, 0.132, "#1b1f2c"), (0.075, 0.133, "#1b1f2c"), (0.075, 0.134, c), (0.02, 0.137, c), (0.02, 0.137, "#ffffff"), (0, 0.139, "#ffffff")], 16, (s * 0.42, 0, 0.0), h=desk)
        pin((s * 0.42 + 0.19, 0.12, -0.17), (s * 0.42 + 0.12, 0.155, 0.05), 0.012, "#dfe5ee", 5, h=desk)
    for i in range(4):
        rbox((0.018, 0.012, 0.22), (-0.105 + i * 0.07, 0.105, 0.05), "#22273a", 0.004, h=desk)
        rbox((0.050, 0.035, 0.035), (-0.105 + i * 0.07, 0.115, 0.05 + 0.07 * math.sin(i * 2.2)), "#dfe5ee", 0.008, h=desk)
        ball((-0.105 + i * 0.07, 0.105, -0.15), 0.024, ("#ffcf40", "#ff5a62", "#6fe06a", "#ffcf40")[i], around=7, rings=3, h=lights, cut=0.0, kind="glow")
    for s, c in ((-1, "#54d8ff"), (1, "#8a8cff")):
        put(lights, [(s * 0.40 - 0.13, -0.03, 0.262), (s * 0.40 + 0.13, -0.03, 0.262), (s * 0.40 + 0.13, 0.01, 0.262), (s * 0.40 - 0.13, 0.01, 0.262)], [(0, 1, 2, 3)], [c] * 4, normals=[(0, 0, 1)] * 4, kind="glow")
    tilt = rot(-0.06, 0.16, 0.0)
    desk, lights = place(Heap(), desk, (0, 0, 0), tilt), place(Heap(), lights, (0, 0, 0), tilt)
    at = (0.0, 0.98, 0.90)
    # a cable, and a chain of lights round his belly
    soft(body, tube([(0.50, -0.02, 1.75), (0.47, -0.42, 1.50), (0.38, -0.66, 1.25), (0.42, -0.74, 1.06)], 0.018, "#2a3042", 10, 4, (1, 0, 0)))
    ring = A(shell(grow(f, 0.02), lambda a: 0.84 - 0.13 * math.cos(a), 24))
    soft(body, tube(np.concatenate([ring, ring[:2]]), 0.014, "#2a3042", 26, 4, (0, 0, 1)))
    bulbs = [Heap(), Heap()]
    for i in range(16):
        a = TAU * i / 16
        p = A(shell(grow(f, 0.05), lambda b: 0.84 - 0.13 * math.cos(b) - 0.075, 16)[i])
        ball((p[0], p[2], -p[1]), 0.062, ("#4fe0ff", "#ffc93a", "#ff5fd0", "#66ee7a")[i % 4], around=6, rings=3, h=bulbs[i % 2], kind="glow")
        ball((p[0] * 0.99, p[2] + 0.062, -p[1] * 0.99), 0.03, "#2a3042", around=5, rings=2, h=body)
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 1.58, 0)), "Prop": (desk, at), "LampDesk": (lights, at, "Prop"), "LampCups": (lamp, (0, 1.58, 0), "Head"), "LampA": (bulbs[0], (0, 0, 0)), "LampB": (bulbs[1], (0, 0, 0))}
    arms(nodes, 1.34, 0.50)
    save("dj", nodes)


def bear():
    fur, pad = "#f7fafe", "#b9cbe2"
    f = melt(0.16, ell((0, 0, 0.95), (0.70, 0.62, 0.62)), ell((0, 0, 1.45), (0.52, 0.46, 0.38)))
    body = Heap()
    soft(body, skin(f, (-0.95, -0.9, 0.2), (0.95, 0.9, 2.0), 0.07, 700, fur), field=f)
    cold(body, 0.2, 1.7)
    soft(body, egg((0, 0.62, 0.70), (0.15, 0.14, 0.14), fur, None, 12, 8))  # a tail
    buttons(body, f, ((0, 1.36), (0, 1.10), (0, 0.84)), 0.068)
    red, red_dark = "#e23a3e", "#b7262e"
    neck = melt(0.1, f, ell((0, 0, 1.68), (0.38, 0.36, 0.2)))
    ring = A(shell(neck, lambda a: 1.67 - 0.10 * math.cos(a), 22))
    soft(body, tube(np.concatenate([ring, ring[:2]]), 0.045, red_dark, 24, 5, (0, 0, 1)))
    at = ring[0] + A((0, -0.07, -0.02))
    for s in (-1, 1):  # his bow tie
        w = melt(0.05, ell(at + A((s * 0.21, 0, 0.055)), (0.15, 0.085, 0.10)), ell(at + A((s * 0.21, 0, -0.055)), (0.15, 0.085, 0.10)), cone(at, at + A((s * 0.16, 0, 0)), 0.05, 0.08))
        soft(body, skin(w, at - A((0.45, 0.2, 0.25)), at + A((0.45, 0.2, 0.25)), 0.045, 200, red, [(lambda p, s=s: np.where(p[:, 1] < at[1], np.maximum(np.abs(p[:, 2] - at[2] - 0.02) - 0.012, np.abs(p[:, 0] - at[0] - s * 0.15) - 0.07), 1.0), red_dark)]), field=w)
    soft(body, egg(at, (0.075, 0.09, 0.085), red_dark, None, 10, 7))
    g = melt(0.10, ell((0, 0, 0.38), (0.53, 0.47, 0.45)), ell((0, -0.12, 0.22), (0.46, 0.40, 0.28)))
    muz = ell((0, -0.44, 0.24), (0.235, 0.17, 0.165))
    both = melt(0.06, g, muz)
    for s in (-1, 1):
        both = melt(0.05, both, ell((s * 0.37, 0.04, 0.78), (0.165, 0.10, 0.165)))
    head = Heap()
    ears = lambda p: np.where(p[:, 1] < 0.0, np.minimum(*[np.hypot(p[:, 0] - s * 0.375, p[:, 2] - 0.79) - 0.095 for s in (-1, 1)]), 1.0)  # noqa: E731
    soft(head, skin(both, (-0.75, -0.8, -0.2), (0.75, 0.7, 1.15), 0.055, 950, fur, [(ears, "#a7bcd8")]), field=both)
    face_parts(head, both)
    soft(head, egg((0, -0.605, 0.315), (0.085, 0.055, 0.060), DARK, None, 12, 8, [(lambda p: np.where(p[:, 1] < 0, np.hypot(p[:, 0] + 0.02, (p[:, 2] - 0.03) * 1.6) - 0.02, 1.0), "#8fa3c4")]))
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 1.77, -0.02))}
    for s, tag in ((-1, "L"), (1, "R")):
        w = A((s * 0.58, -0.12, 0.22))
        hand = w + A((s * 0.08, 0.0, 0.05))
        a = melt(0.10, cone((0, 0, 0), w * 0.9, 0.20, 0.17), ell(hand, (0.20, 0.15, 0.20)))
        toes = [hand + A((s * 0.24 * math.sin(q), -0.01, 0.24 * math.cos(q))) for q in (-0.55, 0.15, 0.85, 1.5)]
        a = melt(0.035, a, *[ell(t, (0.075, 0.085, 0.075)) for t in toes])
        pads = lambda p, hand=hand, toes=toes: np.where(p[:, 1] < hand[1] - 0.02, np.minimum(np.hypot((p[:, 0] - hand[0]) / 1.15, p[:, 2] - hand[2] + 0.02) - 0.088, np.min([np.hypot(p[:, 0] - t[0], p[:, 2] - t[2]) - 0.040 for t in toes], 0)), 1.0)  # noqa: E731
        h = Heap()
        soft(h, skin(a, (-1.05 if s < 0 else -0.3, -0.45, -0.35), (0.3 if s < 0 else 1.05, 0.35, 0.70), 0.045, 560, fur, [(pads, pad)]), field=a)
        nodes["Arm" + tag] = (h, (s * 0.44, 1.46, 0.02))
        q = melt(0.10, cone((0, 0, 0), (s * 0.05, 0, -0.30), 0.27, 0.25), ell((s * 0.07, -0.14, -0.38), (0.26, 0.34, 0.19)))
        q = melt(0.03, q, *[ell((s * 0.07 + k * 0.13, -0.43, -0.39), (0.085, 0.09, 0.10)) for k in (-1, 0, 1)])
        q = cut(0.03, q, lambda p: -0.545 - p[:, 2])
        h = Heap()
        soft(h, skin(q, (-0.6, -0.7, -0.7), (0.6, 0.5, 0.4), 0.055, 420, fur), field=q)
        nodes["Leg" + tag] = (cold(h, -0.6, 0.6), (s * 0.35, 0.55, 0.0))
    save("bear", nodes)


def face_parts(head, f):
    face(head, f, 0.20, 0.475, 0.062, False, (0.0, -0.285, 0.105, 0.12), 0.145, 0.0, 0.335)


def octopus():
    skin_ = "#eaf3fd"
    hub = melt(0.12, ell((0, 0, 0.46), (0.60, 0.56, 0.34)), ell((0, 0, 0.72), (0.46, 0.42, 0.30)))
    body = Heap()
    soft(body, skin(hub, (-0.8, -0.8, 0.0), (0.8, 0.8, 1.3), 0.075, 340, skin_), field=hub)
    cold(body, 0.0, 1.2)
    g = melt(0.18, ell((0, 0.02, 0.84), (0.76, 0.70, 0.72)), ell((0, 0, 0.16), (0.63, 0.58, 0.38)))
    head = Heap()
    soft(head, skin(g, (-1, -0.95, -0.25), (1, 0.95, 1.75), 0.08, 700, skin_), field=g)
    head.set(dots(g, [(0.52, -0.20, 1.30, 0.035), (0.60, -0.14, 1.20, 0.045), (0.63, -0.22, 1.08, 0.03), (-0.50, -0.25, 1.28, 0.035), (-0.60, -0.15, 1.12, 0.03), (0.25, 0.55, 1.2, 0.05), (-0.3, 0.55, 1.0, 0.06), (0.1, 0.6, 0.85, 0.045)], "#c9dcef", 0.006, 8))
    face(head, g, 0.29, 0.62, 0.082, False, (0.0, -0.13, 0.185, 0.18), 0.215, 0.0, 0.42)
    hat = Heap()
    white, navy = "#ffffff", "#2b67b0"
    spun([(0.285, 0.0, navy), (0.31, 0.0, navy), (0.325, 0.085, navy), (0.326, 0.085, white), (0.334, 0.12, white), (0.335, 0.12, navy), (0.340, 0.15, navy), (0.341, 0.15, white), (0.352, 0.20, white), (0.354, 0.20, navy), (0.360, 0.225, navy), (0.335, 0.225, navy), (0.325, 0.20, white), (0.28, 0.12, "#d5e0ee")], 24, h=hat, hard=30)
    ball((0, 0.13, 0), 0.265, white, "#d5e0ee", 16, 6, (1, 0.75, 1), hat, cut=0.0)
    for k, (dx, dz) in enumerate(((0.16, -0.05), (0.05, -0.12))):  # ribbons behind
        p = A((0.27, 0.05, -0.20))
        v = [p + A((0, 0.045, 0)), p + A((0, -0.045, 0)), p + A((dx * 1.4, -0.10 - 0.04 * k, dz * 1.4)), p + A((dx * 2.0, 0.0 - 0.10 * k, dz * 2.0)), p + A((dx * 1.4, -0.0 - 0.06 * k, dz * 1.4))]
        for s in (-1, 1):
            put(hat, [q + A((0, 0, 0.006 * s)) for q in v], [(0, 1, 2, 4), (2, 3, 4)], [navy if s > 0 else "#1f4f8c"] * 5, normals=[(0, 0.3, s)] * 5, shade=0.1)
    place(head, hat, (0.40, 1.42, -0.04), rot(0, -0.05, -0.44), 1.12)
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 0.66, 0))}
    # six behind and beside him, two in front
    ways = {"Leg1": -1.35, "Leg2": 1.35, "Leg3": -2.15, "Leg4": 2.15, "Leg5": -2.85, "Leg6": 2.85, "ArmL": -0.50, "ArmR": 0.50}
    for name, a in ways.items():
        d, side = A((math.sin(a), -math.cos(a), 0)), A((math.cos(a), math.sin(a), 0))
        root = d * 0.36 + A((0, 0, 0.42))
        front = name.startswith("Arm")
        s = 1 if a > 0 else -1
        k = 0.95 if front else 1.12
        high = 0.62 if front else 1.0 if name in ("Leg3", "Leg4") else 0.80
        line = [(0, 0), (0.26, -0.15), (0.55, -0.22), (0.80, -0.19), (0.92, 0.06 * high), (0.86, 0.36 * high), (0.93, 0.62 * high), (1.10, 0.66 * high)]
        path = [d * r * k + A((0, 0, z)) + side * s * (0.05 if front else 0.0) * r for r, z in line]
        rad = [0.245, 0.225, 0.19, 0.16, 0.13, 0.105, 0.08, 0.035]
        h = Heap()
        soft(h, tube(path, rad, skin_, 14, 8, side))
        from football_keepers import curve
        pts = curve(path, 40)
        t = np.gradient(pts, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        for i in range(13, 38, 5):  # suckers on the outer, lower side
            r = np.interp(i / 39, np.linspace(0, 1, 8), rad)
            down = np.cross(t[i], side)
            down = down if down @ (d - A((0, 0, 1.0))) > 0 else -down
            for q in (-1, 1):
                n = down * 0.86 + side * 0.50 * q
                n /= np.linalg.norm(n)
                c = pts[i] + n * r * 0.96
                m = A([c[0], c[2], -c[1]])
                spun([(r * 0.40, -0.01, "#c3d9ee"), (r * 0.30, 0.022, "#eaf3fb"), (0, 0.024, "#8fadcf")], 6, m, aim((0, 0, 0), (n[0], n[2], -n[1]), (0.1, 0.2, 1)), h)
        nodes[name] = (cold(h, -0.4, 0.7, 0.22), (root[0], root[2], -root[1]))
    save("octopus", nodes, 1.85)


def drip(h, r, top, low, color, dark, drops, seed=0.0, thick=0.035):
    """Icing: a round lid on a tier with drops running down its side."""
    n = drops * 4
    v, m, c, f = [], [], [], []

    def ring(q, y, normal, col):
        for i in range(n):
            a = TAU * i / n
            v.append((q * math.sin(a), y(i) if callable(y) else y, q * math.cos(a)))
            k = A((normal[0] * math.sin(a), normal[1], normal[0] * math.cos(a)))
            m.append(k / np.linalg.norm(k))
            c.append(lin(col))
    fall = [0.0, 0.35, 1.0, 0.35]
    y = lambda i: top - (top - low) * (0.35 + 0.65 * fall[i % 4] * (0.72 + 0.28 * math.sin(i // 4 * 2.3 + seed)))  # noqa: E731
    ring(r + 0.004, y, (0.8, -0.6), dark)
    ring(r + thick, lambda i: y(i) + 0.03, (1, -0.1), color)
    ring(r + thick, top - 0.02, (1, 0.3), color)
    ring(r - 0.01, top + 0.028, (0.35, 1), color)
    ring(r * 0.5, top + 0.032, (0.05, 1), color)
    for k in range(4):
        f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    f.append(tuple(range(4 * n, 5 * n)))
    put(h, v, f, A(c), normals=m, shade=0.25)


def dollop(h, at, r, color, twist=0.0):
    """A swirl of cream."""
    spun([(r, 0, mix(color, "#8a7a9a", 0.25)), (r * 1.05, r * 0.35, color), (r * 0.62, r * 0.75, color), (r * 0.5, r * 0.9, mix(color, "#ffffff", 0.4)), (0, r * 1.55, "#ffffff")], 6, at, rot(twist), h, 80)


def sprinkle(h, r0, r1, y, count, seed):
    rnd = np.random.RandomState(seed)
    for i in range(count):
        a, q = rnd.uniform(0, TAU), rnd.uniform(r0, r1)
        c = ("#4aa8f0", "#ffd23a", "#f0509a", "#7a5ad8", "#58c86a", "#ff8a3a")[i % 6]
        m, at = rot(rnd.uniform(0, 3)), A((q * math.sin(a), y, q * math.cos(a)))
        put(h, [at + m @ A(p) for p in ((-0.05, 0, 0), (0, 0, 0.018), (0.05, 0, 0), (0, 0, -0.018), (0, 0.02, 0))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [c] * 5, normals=[(0, 1, 0)] * 5, shade=0.1)


def cake():
    cream, pink, blue, mint = "#f8ecc9", "#f58fb6", "#8fdcea", "#ffffff"
    body = Heap()
    r = 0.80
    spun([(r, 0.02, "#e4d3a6"), (r, 0.30, cream), (r, 0.30, pink), (r + 0.012, 0.345, pink), (r, 0.39, pink), (r, 0.39, cream), (r, 0.66, cream), (0, 0.67, cream)], 34, h=body, hard=30)
    drip(body, r, 0.68, 0.46, pink, "#d96a96", 12)
    for i in range(22):  # shells of cream round its foot
        a = TAU * i / 22
        ball((0.83 * math.sin(a), 0.055, 0.83 * math.cos(a)), 0.105, (pink, cream, blue, "#ffd9e6")[i % 4], mix((pink, cream, blue, "#ffd9e6")[i % 4], "#6a6a90", 0.3), 7, 3, (1, 0.85, 1.05), body, cut=0.0)
    for i in range(13):
        a = TAU * (i + 0.5) / 13
        dollop(body, (0.70 * math.sin(a), 0.70, 0.70 * math.cos(a)), 0.085, ("#ffffff", cream, blue, pink)[i % 4])
    sprinkle(body, 0.62, 0.78, 0.70, 26, 3)
    # the face: a tier of snow
    head = Heap()
    f = cut(0.07, lambda p: np.hypot(p[:, 0], p[:, 1]) - 0.605, lambda p: np.abs(p[:, 2] - 0.29) - 0.34)
    soft(head, skin(f, (-0.75, -0.75, -0.15), (0.75, 0.75, 0.75), 0.07, 300, SNOW), field=f)
    drip(head, 0.60, 0.64, 0.45, blue, "#5fb6cc", 11, 1.0)
    face(head, f, 0.20, 0.33, 0.066, False, (0.0, -0.13, 0.155, 0.16), 0.0, 0.0, 0.33)
    for i in range(11):
        a = TAU * (i + 0.5) / 11
        if i % 3 == 0:
            ball((0.54 * math.sin(a), 0.715, 0.54 * math.cos(a)), 0.058, "#e23a4a", "#a32038", 9, 5, h=head, light="#ff9aa0")
        else:
            dollop(head, (0.535 * math.sin(a), 0.665, 0.535 * math.cos(a)), 0.075, (pink, "#ffffff", cream)[i % 3])
    q = 0.40
    top = Heap()
    spun([(q, 0.0, "#e4d3a6"), (q, 0.14, cream), (q, 0.14, "#ffffff"), (q + 0.01, 0.17, "#ffffff"), (q, 0.20, "#ffffff"), (q, 0.20, cream), (q, 0.40, cream), (0, 0.41, cream)], 26, h=top, hard=30)
    drip(top, q, 0.42, 0.24, pink, "#d96a96", 9, 2.0)
    sprinkle(top, 0.05, 0.36, 0.458, 16, 5)
    flames = Heap()
    for i, (x, z, c) in enumerate(((0, 0.0, pink), (0.22, 0.10, "#7fd0ea"), (-0.22, 0.10, "#ffd86a"), (0.12, -0.20, pink), (-0.13, -0.19, "#7fd0ea"))):
        tall = 0.30 + 0.05 * (i == 0)
        for k in range(5):
            y0 = 0.44 + tall * k / 5
            spun([(0.038, y0, c if k % 2 else "#ffffff"), (0.038, y0 + tall / 5, c if k % 2 else "#ffffff")] + ([(0, y0 + tall / 5, "#ffffff")] if k == 4 else []), 8, (x, 0, z), h=top)
        y0 = 0.44 + tall
        pin((x, y0, z), (x, y0 + 0.035, z), 0.008, "#4a3a3a", 4, h=top)
        spun([(0.0, y0 + 0.015, "#ff8a1e"), (0.045, y0 + 0.055, "#ffab2e"), (0.050, y0 + 0.085, "#ffd24a"), (0.028, y0 + 0.14, "#ffe98a"), (0, y0 + 0.21, "#fff6c8")], 8, (x, 0, z), h=flames, kind="glow", hard=80)
    place(head, top, (0, 0.65, 0))
    lamps = place(Heap(), flames, (0, 0.65, 0))
    nodes = {"Body": (body, (0, 0, 0)), "Head": (head, (0, 0.70, 0)), "LampFlames": (lamps, (0, 0.70, 0), "Head")}
    arms(nodes, 0.98, 0.52, thick=0.17, long=0.62, up=0.24)
    save("cake", nodes, 2.05)


if __name__ == "__main__":
    factory_parts.main({f.__name__: f for f in (granny, cook, octopus, dj, bear, cake)})
