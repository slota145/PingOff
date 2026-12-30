"""More machines of the penguin building site (docs/references/site_machines_2.jpg and _3.jpg): roller, mixer, drill, tank. How they are made: site_machines.py.
tools/blender/build.sh "site_machines_2.py [id ...]"   (writes only these; machines.json keeps the rest)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_machines import *  # noqa: E402,F401,F403
from site_machines import _hang  # noqa: E402
import site_machines  # noqa: E402

PURPLE, TEAL = "#8f58cb", "#22a6ae"
SKY, STONE, CREST, BRASS = "#c6dcea", "#7ba5cb", "#e0423f", "#f0b83a"

MACHINES = {}


def machine(make):
    MACHINES[make.__name__] = make
    return make


# --- the roller ---

@machine
def roller():
    main = PURPLE
    dark = deeper(main, 0.20)
    drum_at, drum_r = (0, -1.62, 0.92), 0.92
    back_at, back_r = (1.02, 1.36, 0.74), 0.74
    dy = -0.25
    parts = post_cabin(main, dy)
    # what carries the cabin, the nose behind it
    parts.append(plate(rounded([(-0.52, 0.78), (1.0, 0.70), (1.0, 1.32), (-0.52, 1.32)], 0.08, 2), -0.60, 0.60, dark, 0.05))
    parts.append(plate(rounded([(0.72, 0.78, 0.04), (0.72, 2.10, 0.05), (1.25, 2.06, 0.3), (2.02, 1.72, 0.35), (2.22, 1.15, 0.2), (2.10, 0.78, 0.1)], n=4), -0.68, 0.68, main, 0.14, 3))
    parts.append(box((0, 0.42, 1.27), (1.62, 1.1, 0.12), main, 0.035))
    for s in (-1, 1):
        bow = arch(back_at[1], back_at[2], 0.80, 0.97, 2, 178, 10)
        parts.append(plate(bow, min(s * 0.60, s * 1.30), max(s * 0.60, s * 1.30), main, 0.07, 2))
        parts += lamp((s * 0.50, -0.575, 1.70), 0.165, GREY, 0.10)
        # the fork that holds the drum
        a, b = s * 1.19, s * 1.33
        parts.append(plate(rounded([(-1.96, 0.60, 0.26), (-0.42, 0.60, 0.08), (-0.42, 1.22, 0.08), (-1.96, 1.22, 0.26)], n=4), min(a, b), max(a, b), main, 0.04))
        parts += pin((s * 1.30, drum_at[1], drum_at[2]), 0.15, 0.10, GREY, GREY, around=14)
        for y in (-1.82, -1.38, -0.58):
            for z in (0.73, 1.09):
                parts.append(bolt((s * 1.33, y, z), 0.045, dark))
        # the steps
        for y in (-0.10, 0.34):
            parts.append(box((s * 0.92, y, 0.86), (0.09, 0.07, 0.66), GREY, 0.025))
        for z in (0.62, 0.86, 1.10):
            parts.append(box((s * 0.92, 0.12, z), (0.12, 0.42, 0.06), GREY, 0.02))
        parts.append(box((s * 0.72, 0.12, 0.94), (0.44, 0.40, 0.14), DARK, 0.03))
        parts.append(box((s * 0.80, 2.37, 1.02), (0.20, 0.06, 0.15), TAIL, 0.03))
        parts.append(stick((0, back_at[1], back_at[2]), (s * 0.95, back_at[1], back_at[2]), 0.12, DARK, around=8))
    for y, z in ((2.045, 1.64), (2.10, 1.51), (2.145, 1.38)):
        parts.append(box((0, y, z), (0.74, 0.06, 0.055), BLACK, 0.015, (0.36, 0, 0)))
    parts.append(box((0, -0.46, 0.91), (2.62, 0.26, 0.56), main, 0.06))
    parts.append(board(rounded([(-1.08, 1.98, 0.04), (1.08, 1.98, 0.04), (1.08, 2.30, 0.12), (0.8, 2.36), (-0.8, 2.36), (-1.08, 2.30, 0.12)], n=3), 0.80, 1.18, "#9a9ea8", 0.06, 2))
    pipe, end = chimney((-0.34, 1.12, 2.02), 0.62)
    parts += pipe
    body = made("Body", parts)
    marker("Seat", (0, dy + 0.36, 1.38), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    # the drum: metal, with worn stripes and dents that show how it rolls
    half, around = 1.14, 32
    rows = [(-half, drum_r * 0.90), (-half, drum_r - 0.015), (-half + 0.03, drum_r), (-half * 0.4, drum_r), (half * 0.4, drum_r), (half - 0.03, drum_r), (half, drum_r - 0.015), (half, drum_r * 0.90)]
    skin = spun([(x, r, "#b3b8c1") for x, r in rows], around)
    dye(skin, lambda p, n, c: mix(c, "#5f646e" if math.sin(3 * math.atan2(p.y, p.z)) < 0 else "#ffffff", 0.34 * abs(math.sin(3 * math.atan2(p.y, p.z))) ** 1.5 + 0.10 * abs(math.sin(8 * math.atan2(p.y, p.z)))))
    parts = [skin]
    for k in range(9):
        a, x = TAU * k / 9 + 0.2, (k * 5 % 9 - 4) * 0.23
        o = ball((0, 0, 0), (0.13, 0.13, 0.012), "#8b909a", around=9, rings=4)
        parts.append(place(place(o, (0, 0, drum_r)), (x, 0, 0), (-a, 0, 0)))
    for s in (-1, 1):
        rim = spun([(0.0, drum_r * 0.92, "#8a8f99"), (-0.09, drum_r * 0.86, "#767b86"), (-0.09, 0.26, "#8a8f99"), (0.02, 0.22, DARK), (0.02, 0.10, DARK)], 24)
        parts.append(place(rim, (s * half, 0, 0), (0, 0, 0 if s > 0 else math.pi)))
        for k in range(5):
            a = TAU * k / 5
            parts.append(ball((s * (half - 0.09), 0.55 * math.cos(a), 0.55 * math.sin(a)), (0.012, 0.13, 0.13), BLACK, around=10, rings=4))
    drum = made("WheelDrum", parts)
    drum.location = drum_at
    spots = {"BL": (*back_at, 1.0), "BR": (-back_at[0], *back_at[1:], 1.0)}
    wheels(spots, tyre(back_r, 0.56, GREY, 12, 0.22, high=0.06))
    return {"wheels": {"Drum": drum_r, "B": back_r}}


# --- the mixer ---

def gutter(a, b, r, color, thick=0.045, n=8, lift=0.05):
    """An open half pipe from a to b (points in the plane x = 0)."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    up = np.array((0, -d[2], d[1]))
    up *= 1 if up[2] > 0 else -1
    ring_ = [(q * math.cos(t), q * math.sin(t)) for q, way in ((r, 1), (r - thick, -1)) for t in np.linspace(math.pi, TAU, n + 1)[::way]]
    ring_ = [(ring_[0][0], lift)] + ring_[:n + 1] + [(ring_[n][0], lift), (ring_[n + 1][0], lift)] + ring_[n + 1:] + [(ring_[-1][0], lift)]
    m = len(ring_)
    v = [tuple(c + np.array((x, 0, 0)) + up * h) for c in (a, b) for x, h in ring_]
    f = [[i, (i + 1) % m, (i + 1) % m + m, i + m] for i in range(m)] + [list(range(m)), list(range(m, 2 * m))[::-1]]
    o = mesh_of("gutter", v, f, look(color))
    site_machines.fix_loop(o, 0, 0)
    o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(45)
    return o


@machine
def mixer():
    main = TEAL
    dark = deeper(main, 0.18)
    parts, end = lorry(main)
    start, lean = np.array((0, 0.13, 1.86)), math.radians(13)
    d = np.array((0, math.cos(lean), math.sin(lean)))
    at = lambda t: tuple(start + d * t)  # noqa: E731
    for s in (-1, 1):
        deck = rounded([(-0.12, 1.12), (0.0, 1.26), (2.20, 1.26, 0.1), (2.52, 0.90, 0.05), (2.44, 0.84, 0.03), (2.12, 1.14, 0.1)], 0.04, 2)
        parts.append(plate(deck, min(s * 0.62, s * 1.24), max(s * 0.62, s * 1.24), main, 0.03))
        # the frame that holds the drum behind
        leg = rounded([(1.42, 1.22), (2.38, 1.22), (2.30, 1.62), (2.16, 2.52, 0.15), (1.96, 2.52, 0.12), (2.04, 1.72, 0.2)], 0.04, 3)
        parts.append(plate(leg, s * 0.76 - 0.06, s * 0.76 + 0.06, main, 0.03))
        parts.append(stick((s * 0.70, 2.28, 1.80), (s * 0.22, 2.72, 1.52), 0.045, main, around=6))
    parts.append(box((0, 1.1, 1.08), (1.1, 2.3, 0.14), dark, 0.03))
    parts.append(plate(rounded([(-0.10, 1.10), (0.42, 1.10), (0.20, 1.66), (0.16, 1.98, 0.08), (-0.06, 1.98, 0.08), (-0.08, 1.66)], 0.05, 3), -0.26, 0.26, main, 0.05))
    collar = turned([(0.70, -0.07), (0.79, -0.07), (0.79, 0.07), (0.70, 0.07)], (0, 0, 0), main, around=26)
    parts.append(place(collar, at(1.86), (-(math.pi / 2 - lean), 0, 0)))
    parts.append(turned([(0.20, 2.62), (0.20, 2.78), (0.44, 3.18), (0.46, 3.22), (0.42, 3.23), (0.36, 3.14), (0.14, 2.84)], (0, 2.50, 0), main, around=18))
    parts.append(plate(rounded([(2.16, 2.12), (2.62, 2.12), (2.80, 2.66), (2.16, 2.66)], 0.06, 3), -0.36, 0.36, main, 0.05))
    parts.append(plate(rounded([(2.34, 1.78), (2.58, 1.78), (2.62, 2.16), (2.24, 2.16)], 0.05, 2), -0.26, 0.26, dark, 0.04))
    tip = (0, 3.02, 1.22)
    parts.append(gutter((0, 2.38, 1.92), tip, 0.21, main))
    body = made("Body", parts)
    marker("Seat", (0, -0.98, 1.30), 0.0, body)
    marker("Exhaust", end, 0.0, body)
    marker("Tip", tip, 0.0, body)
    # the drum: its stripes wind round it
    keys = [(0.0, 0.30), (0.0, 0.44), (0.05, 0.50), (0.42, 0.74), (0.78, 0.925), (0.86, 0.945), (0.96, 0.95), (1.22, 0.94), (1.55, 0.83), (1.94, 0.67), (2.02, 0.60), (2.02, 0.44)]
    around, rows = 30, len(keys)
    v, f, white = [], [], []
    for t, r in keys:
        for k in range(around):
            a = TAU * k / around + 1.15 * t
            v.append((r * math.cos(a), r * math.sin(a), t))
    for i in range(rows - 1):
        for k in range(around):
            f.append((i * around + k, i * around + (k + 1) % around, (i + 1) * around + (k + 1) % around, (i + 1) * around + k))
            white.append(k % 15 < 5 and 1 < i < rows - 2)
    f += [tuple(reversed(range(around))), tuple((rows - 1) * around + k for k in range(around))]
    white += [False, False]
    skin = mesh_of("drum", v, f, look(main))
    skin.data.materials.append(look("#eef6f8"))
    for p, w in zip(skin.data.polygons, white):
        p.material_index = int(w)
    skin.data.use_auto_smooth, skin.data.auto_smooth_angle = True, math.radians(38)
    hub = turned([(0.16, -0.16), (0.24, -0.14), (0.24, -0.04), (0.30, 0.01)], (0, 0, 0), dark, around=14)
    for o in (skin, hub):
        dye(o, lambda p, n, c: c)
    drum = made("SpinDrum", [skin, hub])
    drum.location, drum.rotation_euler = at(0), (-(math.pi / 2 - lean), 0, 0)
    _hang(drum, body)
    return {"wheels": lorry_wheels()}


# --- the drill ---

@machine
def drill():
    main = "#f58322"
    chassis(main)
    cab = upper(main, lamps=True)
    boom, fore, hip = arm(main, cab)
    wy, wz = WRIST
    lean = math.radians(9)
    d = np.array((-math.sin(lean), -math.cos(lean)))   # along the drill, down and a little to the front
    at = lambda t: (SIDE, wy + 0.0 + d[0] * t, wz + d[1] * t)  # noqa: E731
    pull = (wy - 0.42, wz + 0.10)
    parts = lug(main, pull, 0.215) + pin((SIDE, *pull), 0.09, 0.26, main, GREY) + pin((SIDE, *WRIST), 0.11, 0.27, main, GREY)
    for s in (-1, 1):
        parts.append(plate(rounded([(wy - 0.20, wz + 0.10), (wy + 0.16, wz + 0.12), (wy + 0.20, wz - 0.24), (wy - 0.26, wz - 0.24)], 0.08, 3), SIDE + s * 0.215 - 0.04, SIDE + s * 0.215 + 0.04, main, 0.02))
    head = turned([(0.24, 0.0), (0.36, -0.03), (0.38, -0.08), (0.38, -0.17), (0.34, -0.20)][::-1], (0, 0, 0), main, around=20)
    parts.append(place(head, at(0.16), (-lean, 0, 0)))
    tool = made("Drill", parts, (SIDE, *WRIST), fore)
    # the screw: a cone with a blade wound round it
    long, turns, steps = 1.66, 4.6, 14
    core = lambda t: float(np.interp(t, (0, 0.12, 0.7, 0.92, 1.0), (0.36, 0.34, 0.20, 0.10, 0.008)))  # noqa: E731
    edge = lambda t: float(np.interp(t, (0, 0.04, 0.12, 0.7, 0.93, 0.96), (0.36, 0.44, 0.56, 0.38, 0.17, 0.10)))  # noqa: E731
    parts = [turned([(core(t), -t * long) for t in (1.0, 0.92, 0.7, 0.4, 0.12, 0.0)], (0, 0, 0), "#aab0ba", around=16, sharp=60)]
    v, f = [], []
    n = int(turns * steps)
    for i in range(n + 1):
        t = 0.96 * i / n
        a = -TAU * turns * i / n
        c, e, thick = core(t) * 0.92, edge(t), 0.060 - 0.035 * t
        for r, z in ((c, thick), (e, 0.018), (e, -0.018), (c, -thick)):
            v.append((r * math.cos(a), r * math.sin(a), -t * long - 0.03 + z))
        if i:
            b = 4 * i
            f += [(b - 4 + k, b - 3 + k, b + 1 + k, b + k) for k in range(3)]
    f += [(0, 1, 2, 3), (4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n)]
    screw = mesh_of("screw", v, f, look("#d3d8df"))
    if sum(p.normal.z * p.area for p in screw.data.polygons if p.index % 3 == 0) < 0:
        screw.data.flip_normals()
    screw.data.use_auto_smooth, screw.data.auto_smooth_angle = True, math.radians(40)
    parts.append(screw)
    for o in parts:   # painted shine, so that it glitters when it turns
        dye(o, lambda p, m, c: mix(mix(c, "#ffffff", 0.45 * max(0.0, math.cos(2 * math.atan2(p.y, p.x) + 5 * p.z))), "#6d737e", 0.35 * max(0.0, -m.z) + 0.30 * max(0.0, -math.cos(2 * math.atan2(p.y, p.x) + 5 * p.z))))
    spin = made("SpinDrill", parts)
    spin.location, spin.rotation_euler = at(0.34), (-lean, 0, 0)
    _hang(spin, tool)
    end = at(0.34 + long)
    ram("Bucket", hip, (SIDE, *pull), fore, tool, main, 0.075)
    marker("Tip", end, 0.0, tool)
    return {"tracks": TRACK, **lengths("Bucket", end[1:])}


# --- the tank ---

def patch(at, wide, high, side, color=STONE, turn=(0, 0, 0)):
    """A plate with four rivets on a side wall."""
    parts = [box((0, 0, 0), (0.06, wide, high), color, 0.025)]
    parts += [bolt((side * 0.032, a * (wide / 2 - 0.065), b * (high / 2 - 0.065)), 0.032, deeper(color, 0.12)) for a in (-1, 1) for b in (-1, 1)]
    return [place(o, at, turn) for o in parts]


@machine
def tank():
    main, blue = SKY, STONE
    dark = deeper(blue, 0.25)
    track = {"x": 1.02, "half": 1.50, "r": 0.49, "z": 0.58, "y": 0.0, "wide": 0.60}
    parts = crawler(track, blue, road=3)
    # the hull
    parts.append(plate(rounded([(-1.86, 0.62, 0.12), (-2.10, 0.92, 0.12), (-1.96, 1.22, 0.05), (1.98, 1.22, 0.05), (2.02, 0.80, 0.12), (1.80, 0.50, 0.12), (-1.6, 0.42, 0.1)], n=3), -0.69, 0.69, blue, 0.07, 2))
    slope = lambda y, z: float(np.interp(z, (1.1, 1.75), (1.0, 0.86)))  # noqa: E731
    parts.append(plate(rounded([(-2.04, 1.10, 0.05), (-1.42, 1.72, 0.25), (1.50, 1.72, 0.30), (2.00, 1.10, 0.10)], n=4), -1.06, 1.06, main, 0.09, 2, narrow=slope))
    for s in (-1, 1):
        a, b = s * 0.66, s * 1.36
        guard = rounded([(-2.24, 0.86, 0.04), (-2.16, 1.10, 0.2), (-1.86, 1.27, 0.3), (1.86, 1.27, 0.3), (2.16, 1.10, 0.2), (2.24, 0.86, 0.04), (2.15, 0.84, 0.03), (2.06, 1.06, 0.2), (1.80, 1.165, 0.3), (-1.80, 1.165, 0.3), (-2.06, 1.06, 0.2), (-2.15, 0.84, 0.03)], n=2)
        parts.append(plate(guard, min(a, b), max(a, b), blue, 0.035))
        parts += lamp((s * 1.02, -1.98, 1.40), 0.17, blue, 0.20)
        parts.append(stick((s * 1.02, -1.88, 1.20), (s * 1.02, -1.88, 1.40), 0.06, dark, around=6))
        parts += patch((s * 0.985, -0.95, 1.50), 0.44, 0.32, s, turn=(0, -0.22 * s, 0))
        roll = turned([(0.10, -0.40), (0.15, -0.38), (0.165, -0.30), (0.165, 0.30), (0.15, 0.38), (0.10, 0.40)], (0, 0, 0), blue, around=12)
        parts.append(place(roll, (s * 1.11, 0.85, 1.43), (math.pi / 2, 0, 0)))
        for y in (0.62, 1.08):
            parts.append(place(turned([(0.15, -0.035), (0.182, -0.03), (0.182, 0.03), (0.15, 0.035)], (0, 0, 0), DARK, around=12), (s * 1.11, y, 1.43), (math.pi / 2, 0, 0)))
        parts.append(ring((s * 0.42, -2.10, 0.86), 0.085, 0.032, blue, count=10, around=5, flat="x"))
        parts.append(box((s * 1.02, 1.98, 1.26), (0.17, 0.10, 0.12), TAIL, 0.03))
        parts.append(place(turned([(0.075, 0.0), (0.095, 0.02), (0.095, 0.26), (0.06, 0.27), (0.06, 0.20)], (0, 0, 0), DARK, around=10), (s * 0.36, 1.92, 0.95), (-1.25, 0, 0)))
    for k in range(7):
        parts.append(ball(((k - 3) * 0.19, -2.055, 1.07), 0.034, main, around=6, rings=4))
    # a letter box to look through, and a golden roll behind
    parts.append(place(box((0, 0, 0), (0.44, 0.10, 0.26), blue, 0.045), (0, -1.76, 1.44), (-0.79, 0, 0)))
    parts.append(place(box((0, 0, 0), (0.28, 0.10, 0.07), BLACK, 0.02), (0, -1.80, 1.46), (-0.79, 0, 0)))
    gold = spun([(-0.44, 0.10, BRASS), (-0.44, 0.18, BRASS), (-0.40, 0.20, BRASS), (0.40, 0.20, BRASS), (0.44, 0.18, BRASS), (0.44, 0.10, BRASS)], 14)
    parts.append(place(gold, (-0.20, 1.87, 1.44)))
    for x in (-0.46, 0.06):
        parts.append(place(spun([(-0.04, 0.19, dark), (-0.03, 0.215, dark), (0.03, 0.215, dark), (0.04, 0.19, dark)], 14), (x, 1.87, 1.44)))
    parts.append(turned([(0.90, 1.68), (0.94, 1.72), (0.94, 1.78), (0.84, 1.80)], (0, 0.05, 0), dark, around=24))
    parts.append(turned([(0.13, 1.66), (0.13, 1.76), (0.07, 1.80), (0.06, 1.86)], (0.74, 1.42, 0), blue, around=10))
    body = made("Body", parts)
    marker("Exhaust", (0.36, 2.17, 1.03), 0.0, body)
    # the turret: a round bun, open on top
    ty, tz = 0.05, 1.79
    parts = [turned([(0.84, 0.0), (0.98, 0.05), (1.07, 0.16), (1.10, 0.30), (1.09, 0.48), (1.00, 0.66), (0.84, 0.78), (0.68, 0.83), (0.52, 0.835), (0.51, 0.70), (0.51, 0.10)], (0, ty, tz), main, around=30, sharp=50)]
    dye(parts[0], lambda p, n, c: mix(mix(c, "#3c4a66", 0.85 * min(1.0, max(0.0, (tz + 0.92 - p.z) / 0.35))), "#3c4a66", 0.2) if math.hypot(p.x, p.y - ty) < 0.515 else mix(c, "#4a5e86", 0.20 * (0.5 - 0.5 * n.z)))
    parts.append(turned([(1.085, 0.295), (1.108, 0.30), (1.108, 0.46), (1.085, 0.47)], (0, ty, tz), CREST, around=30))
    parts.append(ring((0, ty, tz + 0.84), 0.58, 0.065, blue, count=26, around=8))
    for s in (-1, 1):
        parts += patch((s * 1.10, ty + 0.12, tz + 0.38), 0.36, 0.40, s)
        for a in (-0.95, 0.75, 1.15):
            parts.append(bolt((s * 1.03 * math.cos(a), ty + 1.03 * math.sin(a), tz + 0.60), 0.035, blue, (0, 0, 0)))
            parts.append(bolt((s * 1.06 * math.cos(a), ty + 1.06 * math.sin(a), tz + 0.16), 0.035, blue, (0, 0, 0)))
    root = (0, -1.02, tz + 0.38)
    parts.append(place(plain_shield(blue), (0, root[1] + 0.08, root[2])))
    for x in (-0.36, 0.36):
        for z in (-0.18, 0.18):
            parts.append(ball((x, root[1] - 0.085, root[2] + z), 0.035, main, around=6, rings=4))
    # the lid stands open beside the penguin: the camera behind sees only its edge
    lid = [turned([(0.30, -0.02), (0.52, -0.02), (0.58, 0.02), (0.58, 0.06), (0.50, 0.10), (0.20, 0.13), (0.05, 0.135)], (0, 0, 0), blue, around=22), turned([(0.46, -0.035), (0.44, -0.015)], (0, 0, 0), deeper(blue, 0.18), around=22), ring((0, 0, 0.16), 0.10, 0.025, dark, count=10, around=5, flat="x")]
    turn = math.radians(152)    # to the right side and a little back
    for o in lid:
        place(o, (0.0, 0.0, 0.60))   # stands on its hinge
    for o in lid:
        o.data.transform(Matrix.Translation((0, 0, -0.60)))
        o.data.transform(Matrix.Rotation(math.radians(82), 4, "Y"))
        o.data.transform(Matrix.Translation((0.10, 0, 0.62)))
        o.data.transform(Matrix.Rotation(turn, 4, "Z"))
        o.data.transform(Matrix.Translation((0.62 * math.cos(turn), ty + 0.62 * math.sin(turn), tz + 0.84)))
    parts += lid
    hinge = np.array((0.70 * math.cos(turn), ty + 0.70 * math.sin(turn), tz + 0.86))
    side = np.array((-math.sin(turn), math.cos(turn), 0)) * 0.13
    parts.append(stick(tuple(hinge - side), tuple(hinge + side), 0.055, dark, around=8))
    turret = made("Turret", parts, (0, ty, tz), body)
    marker("Seat", (0, ty, tz + 0.36), 0.0, turret)
    # the barrel: thick, short, with a golden ring
    parts = [turned([(0.20, -0.10), (0.27, -0.02), (0.27, 0.62), (0.25, 0.64)], (0, 0, 0), main, around=20)]
    parts.append(turned([(0.24, 0.58), (0.335, 0.61), (0.345, 0.66), (0.345, 1.12), (0.30, 1.16)], (0, 0, 0), blue, around=20))
    parts.append(turned([(0.30, 1.08), (0.405, 1.10), (0.43, 1.15), (0.43, 1.32), (0.40, 1.37), (0.33, 1.38), (0.285, 1.34), (0.27, 1.20)], (0, 0, 0), BRASS, around=22, sharp=50))
    parts.append(turned([(0.275, 1.21), (0.02, 1.215)], (0, 0, 0), BLACK, around=16))
    for o in parts:
        place(o, root, (math.pi / 2, 0, 0))
    barrel = made("Barrel", parts, root, turret)
    marker("Tip", (0, root[1] - 1.38, root[2]), 0.0, barrel)
    # the flag with the fish of the coins; the pole bends a little back
    base = np.array((0.74, 1.42, 1.84))
    pole = lambda t: base + np.array((0, 0.16 * t * t, 1.45 * t))  # noqa: E731
    parts = [rope([tuple(pole(t)) for t in (0, 0.35, 0.7, 1.0)], 0.032, DARK, around=6, steps=2, up=(1, 0, 0)), ball(tuple(pole(1.0) + np.array((0, 0, 0.03))), 0.062, DARK, around=8, rings=6)]
    y0, z0 = float(pole(0.95)[1]), float(pole(0.95)[2])
    wave = lambda y: 0.03 * math.sin((y - y0) * 6.5)  # noqa: E731
    v, f = [], []
    cols = 9
    for i in range(cols + 1):
        u = i / cols
        y = y0 + u * 0.80
        notch = 0.0
        for k in range(3):
            q = k / 2
            yy = y - (0.17 if i == cols and k == 1 else 0.0) + notch
            v.append((0.74 + wave(yy), yy, z0 - q * 0.52 - 0.05 * u))
    for i in range(cols):
        for k in range(2):
            f.append((3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3))
    flag = mesh_of("flag", v + [(x, y, z) for x, y, z in v], f + [tuple(i + len(v) for i in q[::-1]) for q in f], look("#e2413c"))
    parts.append(flag)
    fish = [(0.17 * math.cos(a), 0.125 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]]
    tail = [(0.13, 0.0), (0.27, 0.12), (0.23, 0.0), (0.27, -0.12)]
    my, mz = y0 + 0.31, z0 - 0.28
    for s in (-1, 1):
        for shape, out, color in ((fish, 0.026, "#ffffff"), (tail, 0.026, "#ffffff"), ([(-0.095 + 0.022 * math.cos(a), 0.035 + 0.022 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], 0.034, BLACK)):
            pts = [(0.74 + wave(my + y) + s * out, my + y, mz + z) for y, z in shape]
            o = mesh_of("fish", pts, [tuple(range(len(pts)))], look(color))
            if o.data.polygons[0].normal.x * s < 0:
                o.data.flip_normals()
            parts.append(o)
    made("SwayFlag", parts, tuple(base), body)
    return {"tracks": track}


def plain_shield(color):
    """The rounded shield the barrel comes out of."""
    return facing(middle_rect(0.50, -0.31, 0.31, 0.16, 3), -0.16, 0.20, color, 0.07, 2)


if __name__ == "__main__":
    run(MACHINES, sys.argv)
