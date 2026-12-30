"""What stands round the building site (docs/references/site_scene.jpg), cheap: assets/models/site/{fence,house_0,house_1,house_2,pine,logs,towercrane,
mountains}.glb. The front is -Y. fence: one piece of 4 m along X. towercrane: SpinTop turns, Tip in it is the place of the hook; the arm looks to -Y.
Usage: tools/blender/build.sh "site_around.py [id ...]" """
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_clay import SNOW, SNOW_LOW, TAU, Clay, arch, build, disc, made, marker, mix, rect  # noqa: E402

WOOD, WOOD_LIGHT, WOOD_DARK = "#b27a4c", "#cf9b68", "#80512f"


def sun(p, n, c):
    return mix(mix(c, "#4b3468", 0.16 * max(0.0, -n.z)), "#fff6e0", 0.10 * max(0.0, n.z))


def fence():
    """4 m along X: two posts (the next piece brings the last one), boards on both sides, snow on top."""
    c = Clay(sun)
    n = 14
    for k in range(n):
        x0, x1 = -2 + 4 * k / n, -2 + 4 * (k + 1) / n
        col = (WOOD, "#a87044", "#bd8656")[(k * 5) % 3]
        g = 0.012
        for y, s in ((-0.05, -1), (0.05, 1)):
            c.face([(x0 + g, y, 0.0), (x1 - g, y, 0.0), (x1 - g, y, 1.30), (x0 + g, y, 1.30)], [mix(col, WOOD_DARK, 0.45)] * 2 + [col] * 2, out=(0, s, 0))
    for y, s in ((-0.045, -1), (0.045, 1)):
        c.face([(-2, y, 0), (2, y, 0), (2, y, 1.30), (-2, y, 1.30)], WOOD_DARK, out=(0, s, 0))
    for x in (-2.0, 0.0):
        c.box((x, 0, 0.75), (0.24, 0.24, 1.50), WOOD, 0.0, skip=("-z", "+z"))
        c.box((x, 0, 1.55), (0.32, 0.32, 0.16), SNOW, 0.05, skip=("-z",))
    m = 8  # wavy snow on the boards
    rows = []
    for k in range(m + 1):
        x = -2 + 4 * k / m
        high = 1.40 + 0.035 * math.sin(k * math.pi / 2 + 0.7)
        rows.append([(x, -0.13, 1.27 - 0.03 * (k % 2)), (x, -0.10, high - 0.04), (x, 0.0, high + 0.02), (x, 0.10, high - 0.04), (x, 0.13, 1.27 - 0.03 * (k % 2))])
    ns = [(0, -1, 0), (0, -1, 0.7), (0, 0, 1), (0, 1, 0.7), (0, 1, 0)]
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            c.face([a[i], b[i], b[i + 1], a[i + 1]], [SNOW_LOW if i == 0 else SNOW, SNOW_LOW if i == 0 else SNOW, SNOW_LOW if i == 3 else SNOW, SNOW_LOW if i == 3 else SNOW], [ns[i], ns[i], ns[i + 1], ns[i + 1]])
    made("Fence", [c.part()])


def house(wall, light, door, w, d, tall, peak, round_top, chimney):
    """A cosy house: the gable looks to the front, thick snow on the roof."""
    c = Clay(sun)
    hw, hd = w / 2, d / 2
    dark = mix(wall, "#6b4a55", 0.25)
    for s in (-1, 1):
        c.face([(s * hw, -hd, 0), (s * hw, hd, 0), (s * hw, hd, tall), (s * hw, -hd, tall)], [dark, dark, wall, wall], out=(s, 0, 0))
        c.face([(-hw, s * hd, 0), (hw, s * hd, 0), (hw, s * hd, tall), (0, s * hd, tall + peak), (-hw, s * hd, tall)], [dark, dark, wall, light, wall], out=(0, s, 0))
        c.box((s * hw, -hd, tall / 2), (0.22, 0.22, tall), light, 0.0, skip=("-z", "+z")) if round_top else None
    c.box((0, 0, 0.12), (w + 0.24, d + 0.24, 0.24), "#a8a3ad", 0.05, "#c9c5cd", skip=("-z",))
    # the roof: wood under, snow over it
    a = math.atan2(peak, hw)
    over, front = 0.55, hd + 0.50
    for s in (-1, 1):
        n = Vector((s * math.sin(a), 0, math.cos(a)))
        low, high = Vector((s * (hw + over), 0, tall - over * math.tan(a))), Vector((0, 0, tall + peak))
        t = n * 0.16
        for y, o in ((-front, -1), (front, 1)):
            Y = Vector((0, y, 0))
            c.face([low + Y, low + t + Y, high + Vector((0, 0, 0.16 / math.cos(a))) + Y, high + Y], WOOD_DARK, out=(0, o, 0))
        Y0, Y1 = Vector((0, -front, 0)), Vector((0, front, 0))
        c.face([low + Y0, low + Y1, high + Y1, high + Y0], WOOD_DARK, out=-n)
        c.face([low + Y0, low + Y1, low + t + Y1, low + t + Y0], WOOD, out=(s, 0, 0))
        # the snow: a thick quilt with a wavy border
        m, rows = 8, []
        for k in range(m + 1):
            y = -front - 0.06 + (2 * front + 0.12) * k / m
            q = 0.10 * math.sin(k * 1.9 + s) + 0.06
            edge = low + (low - high).normalized() * q
            Y = Vector((0, y, 0))
            thick = 0.30 if 0 < k < m else 0.24
            rows.append([edge + t * 0.9 + Y, edge + t + n * thick * 0.8 + Y, low + (high - low) * 0.12 + t + n * thick + Y, high + Vector((0, 0, 0.16 / math.cos(a) + thick * 1.05)) + Y])
        ns = [Vector((s, 0, -0.1)), n + Vector((s * 0.8, 0, 0)), n, n + Vector((-s * math.sin(a), 0, 0.1))]
        for r0, r1 in zip(rows, rows[1:]):
            for i in range(3):
                col = [SNOW_LOW, SNOW_LOW, SNOW, SNOW] if i == 0 else SNOW
                c.face([r0[i], r1[i], r1[i + 1], r0[i + 1]], col, [ns[i], ns[i], ns[i + 1], ns[i + 1]])
        for row, o in ((rows[0], -1), (rows[-1], 1)):
            top = high + Vector((0, 0, 0.16 / math.cos(a))) + Vector((0, row[0].y, 0))
            c.face([row[0], row[1], row[2], row[3], top - Vector((0, 0, 0.02))], [SNOW_LOW, SNOW, SNOW, SNOW, SNOW_LOW], out=(0, o, 0))
    cx, cy = chimney * hw * 0.5, hd * 0.25
    c.box((cx, cy, tall + peak + 0.05), (0.75, 0.75, 1.7), "#d5735a", 0.0, skip=("-z",))
    for turn in (0, math.pi / 2, math.pi, -math.pi / 2):
        c.at((cx, cy, tall + peak), (0, 0, turn))
        for k, (x, z) in enumerate(((-0.18, 0.15), (0.16, 0.38), (-0.14, 0.62))):
            c.face([(x - 0.13, -0.381, z), (x + 0.13, -0.381, z), (x + 0.13, -0.381, z + 0.13), (x - 0.13, -0.381, z + 0.13)], ("#ee9a7e", "#b9563f")[k % 2], out=(0, -1, 0))
    c.at().box((cx, cy, tall + peak + 0.98), (0.98, 0.98, 0.26), SNOW, 0.09)
    # the door and the windows
    y = -hd
    q = arch(-0.62 + door, 0.24, 0.62 + door, 2.25, 6)
    c.plate(q, (), y - 0.03, "#a9623a")
    big = arch(-0.80 + door, 0.24, 0.80 + door, 2.45, 6)
    for i in range(1, len(q) - 1):
        c.face([(q[i][0], y - 0.09, q[i][1]), (big[i][0], y - 0.09, big[i][1]), (big[i + 1][0], y - 0.09, big[i + 1][1]), (q[i + 1][0], y - 0.09, q[i + 1][1])], "#e9e6ea" if i % 2 else "#d5d1d8", out=(0, -1, 0))
        c.face([(big[i][0], y - 0.09, big[i][1]), (big[i][0], y, big[i][1]), (big[i + 1][0], y, big[i + 1][1]), (big[i + 1][0], y - 0.09, big[i + 1][1])], SNOW if big[i][1] > 1.6 else "#c4bfca", out=(big[i][0] - door, 0, big[i][1] - 1.2))
    c.face([(door - 0.01, y - 0.035, 0.24), (door + 0.01, y - 0.035, 0.24), (door + 0.01, y - 0.035, 2.2), (door - 0.01, y - 0.035, 2.2)], "#7a4226", out=(0, -1, 0))
    c.ball((door + 0.36, y - 0.08, 1.15), 0.07, "#ffd76a", 5, 3)
    c.box((door, y - 0.35, 0.10), (1.9, 0.7, 0.2), "#cfcbd2", 0.0, skip=("-z", "+y"))

    def window(turn, half, x, z, ww=0.8, hh=0.95):
        c.at(turn=(0, 0, turn))
        c.box((x, -half - 0.02, z), (ww + 0.2, 0.08, hh + 0.2), light if turn else "#8a5a38", 0.0, skip=("+y",))
        for i in (0, 1):
            for k in (0, 1):  # warm light in four panes
                x0, z0 = x - ww / 2 + i * ww / 2 + 0.03, z - hh / 2 + k * hh / 2 + 0.03
                c.face([(x0, -half - 0.065, z0), (x0 + ww / 2 - 0.06, -half - 0.065, z0), (x0 + ww / 2 - 0.06, -half - 0.065, z0 + hh / 2 - 0.06), (x0, -half - 0.065, z0 + hh / 2 - 0.06)], ["#ffd36b", "#ffc552", "#fff0b0", "#ffe48c"], out=(0, -1, 0), kind="lit")
        c.box((x, -half - 0.10, z - hh / 2 - 0.12), (ww + 0.35, 0.22, 0.12), SNOW, 0.0, skip=("+y",))
        c.at()
    for s in (-1, 1):
        if abs(s * hw * 0.62 - door) > 1.25:
            window(0.0, hd, s * hw * 0.62, 1.45)
        if round_top:
            window(0.0, hd, s * hw * 0.42, tall - 0.55)
        for yy in (-0.25, 0.25):
            window(s * math.pi / 2, hw, yy * d, 1.45)
            if round_top:
                window(s * math.pi / 2, hw, yy * d, tall - 0.75)
    window(math.pi, hd, 0.0, 1.6)
    ring, out = disc(0, tall + peak * 0.36, 0.36, 10), disc(0, tall + peak * 0.36, 0.48, 10)
    c.plate(out, (), y - 0.02, "#8a5a38")
    c.face([(x, y - 0.03, z) for x, z in ring], ["#ffe48c"] * 5 + ["#ffc552"] * 5, out=(0, -1, 0), kind="lit")
    c.box((0, y - 0.04, tall + peak * 0.36), (0.06, 0.05, 0.72), "#8a5a38", 0.0, skip=("+y", "-z", "+z"))
    c.box((0, y - 0.04, tall + peak * 0.36), (0.72, 0.05, 0.06), "#8a5a38", 0.0, skip=("+y", "-x", "+x"))
    # bushes under the snow
    for x, r in ((hw * 0.62, 0.62), (hw * 0.98, 0.48), (-hw * 0.95, 0.55)):
        if abs(x - door) > 1.4:
            c.ball((x, y - 0.45, r * 0.45), (r, r * 0.8, r * 0.8), lambda i, k: "#4f9a68" if i < 2 else SNOW, 7, 4)
    made("House", [c.part()])


def house_0():
    house("#f2bd62", "#ffdd96", 0.0, 5.6, 5.0, 2.9, 2.5, False, -1)


def house_1():
    house("#6fbfa6", "#a8e0cb", 0.0, 5.4, 4.8, 4.5, 2.4, True, -1)


def house_2():
    house("#ee9a94", "#ffc7bf", 0.35, 5.2, 4.6, 2.7, 2.3, False, 1)


def pine():
    """5.2 m, snow on every storey."""
    c = Clay(sun)
    c.lathe([(0.34, 0.0), (0.24, 0.9)], "#8a5a38", 7, caps=False)
    n = 12
    for r, z0, z1 in ((1.65, 0.75, 2.45), (1.32, 1.85, 3.45), (0.98, 2.90, 4.35), (0.62, 3.90, 5.25)):
        def at(k, t, wave=True, r=r, z0=z0, z1=z1):
            a = TAU * k / n
            w = 1 + (0.10 if k % 2 == 0 else -0.10) * (1 - t) if wave else 1
            q = r * (1 - t) ** 0.85 * w
            return Vector((q * math.cos(a), q * math.sin(a), z0 + (z1 - z0) * t - (0.12 if k % 2 == 0 else 0.0) * (1 - t)))

        def nn(k):
            a = TAU * k / n
            return Vector((math.cos(a), math.sin(a), 0.75))
        for k in range(n):
            c.face([at(k, 0), at(k + 1, 0), at(k + 1, 0.30), at(k, 0.30)], ["#2f7d58", "#2f7d58", "#4fa574", "#4fa574"], [nn(k), nn(k + 1), nn(k + 1), nn(k)])
            up = Vector((0, 0, 0.06))
            c.face([at(k, 0.24 + 0.10 * (k % 2)) * 1.0 + up, at(k + 1, 0.24 + 0.10 * ((k + 1) % 2)) + up, (0, 0, z1 + 0.05)], ["#e2edf9", "#e2edf9", SNOW], [nn(k), nn(k + 1), nn(k) + nn(k + 1)])
        c.face([at(k, 0) for k in range(n)], "#215a44", out=(0, 0, -1)) if r > 1.5 else None
    made("Pine", [c.part()])


def logs():
    """A heap of logs, 3.4 m long, 1.5 m high, two beams hold it."""
    c = Clay(sun)
    r = 0.26
    for row, count in enumerate((5, 4, 3)):
        for k in range(count):
            y, z = (k - (count - 1) / 2) * 2 * r * 1.02, r + row * r * 1.76
            a, b = -1.6 - 0.08 * ((k * 3 + row) % 3), 1.6 + 0.09 * ((k + row * 2) % 3)
            c.tube([(a, y, z), (b, y, z)], r, (WOOD, "#a56d42", "#bf8856")[(k + row) % 3], 8, caps=False)
            for x, s in ((a, -1), (b, 1)):
                for q, col, off in ((1.0, "#8a5a38", 0.0), (0.86, "#e9bd86", 0.006), (0.45, "#cf9a62", 0.012)):
                    c.face([(x + s * off, y + r * q * math.cos(TAU * i / 8), z + r * q * math.sin(TAU * i / 8)) for i in range(8)], col, out=(s, 0, 0))
    for x in (-0.95, 0.95):
        for s in (-1, 1):
            c.box((x, s * 1.02, 0.80), (0.20, 0.13, 1.85), WOOD_LIGHT, 0.03, turn=(s * 0.50, 0, 0))
    c.snow((-0.2, 0.0, 3 * r + r * 1.76 * 1.42 - 0.10), (1.2, 0.55, 0.16), 0.8, 12)
    made("Logs", [c.part()])


def truss(c, a, b, half, steps, color, thin, light, up=(0, 0, 1), sides=(0, 1, 2, 3), diagonal=True):
    """A square lattice mast from a to b, half its width: four corner beams, bars and slanting bars on every side."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = d.cross(Vector(up)).normalized()
    t = s.cross(d)
    corners = [s * half * i + t * half * k for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for q in corners:
        c.tube([a + q, b + q], thin * 1.5, color, 4, caps=False, up=up)
    for i in sides:
        p, q = corners[i], corners[(i + 1) % 4]
        out = (p + q).normalized()
        for k in range(steps):
            m0, m1 = a + (b - a) * k / steps, a + (b - a) * (k + 1) / steps
            for u, v, col in ((m0 + p, m1 + q, light), (m0 + p, m0 + q, color)) if k % 2 == 0 else ((m0 + q, m1 + p, light), (m0 + p, m0 + q, color)):
                w = (v - u).normalized().cross(out) * thin
                for o in (1, -1):
                    c.face([u - w + out * thin * o * 0.5, v - w + out * thin * o * 0.5, v + w + out * thin * o * 0.5, u + w + out * thin * o * 0.5], col, out=out * o)


def towercrane():
    """16 m: the mast stands still, the top turns round Z with a cabin, the arm 9 m to the front (-Y) and the weights behind."""
    yellow, light, dark = "#f7b52c", "#ffd566", "#d18a16"
    grey, grey_light = "#7d8594", "#a9b1bf"
    c = Clay(sun)
    c.box((0, 0, 0.62), (3.6, 3.6, 0.42), "#6b7382", 0.08, grey_light)
    c.box((0, 0, 1.10), (2.2, 2.2, 0.60), yellow, 0.10, light)
    for x in (-1, 1):
        for y in (-1, 1):
            c.at((x * 1.75, y * 1.45, 0.62), (0, math.pi / 2, 0))
            c.lathe([(0.40, -0.24), (0.58, -0.20), (0.62, -0.12), (0.62, 0.12), (0.58, 0.20), (0.40, 0.24)], ["#3a3c46", "#4a4c58", "#33343e", "#4a4c58", "#3a3c46"], 14, caps=False)
            for s in (-1, 1):
                c.lathe([(0.40, 0.24 * s), (0.30, 0.20 * s), (0.0, 0.26 * s)][::s], [grey, grey_light][::s], 10, caps=False)
    c.at()
    truss(c, (0, 0, 1.4), (0, 0, 10.2), 0.72, 7, yellow, 0.075, light, up=(0, 1, 0))
    c.box((0, 0, 10.35), (1.9, 1.9, 0.40), dark, 0.08, yellow)
    body = made("Body", [c.part()])
    c = Clay(sun)
    c.lathe([(0.80, 10.55), (0.80, 10.85)], grey, 14, caps=False)
    # the cabin with painted windows of light
    c.box((0, 0, 11.75), (1.75, 1.75, 1.85), yellow, 0.16, light)
    c.box((0, 0, 12.74), (1.95, 1.95, 0.18), dark, 0.05, yellow)
    for turn in (0.0, math.pi / 2, -math.pi / 2):
        c.at(turn=(0, 0, turn))
        q = rect(-0.62, 11.40, 0.62, 12.42, 0.10)
        c.face([(x, -0.885, z) for x, z in q], ["#3f6f8f"] * 3 + ["#a8dcf0"] * 4 + ["#3f6f8f"], out=(0, -1, 0))
        c.box((0, -0.89, 11.91), (0.07, 0.05, 1.04), light, 0.0, skip=("+y",))
        for i in range(8):
            a, b = q[i], q[(i + 1) % 8]
            c.tube([(a[0], -0.89, a[1]), (b[0], -0.89, b[1])], 0.05, light, 4, caps=False, up=(0, 1, 0))
    c.at()
    z = 13.15
    # the arm and the one behind
    truss(c, (0, -0.6, z), (0, -8.2, z), 0.40, 8, yellow, 0.055, light)
    tip = [Vector((0, -9.0, z - 0.30))]
    for x in (-1, 1):
        c.stick((x * 0.40, -8.2, z + 0.40), tuple(tip[0]), 0.08, yellow, 4, caps=False)
        c.stick((x * 0.40, -8.2, z - 0.40), tuple(tip[0]), 0.08, yellow, 4, caps=False)
    c.box((0, -8.98, z - 0.30), (0.34, 0.20, 0.24), dark, 0.04)
    c.box((0, 2.0, z - 0.25), (0.95, 4.2, 0.30), yellow, 0.06, light)
    c.box((0, 3.35, z - 0.62), (1.35, 1.25, 1.50), grey, 0.12, grey_light)
    c.box((0, 3.35, z - 0.62), (1.43, 0.16, 1.58), "#626a79", 0.03, grey)
    c.box((0, 3.30, z + 0.28), (1.0, 0.9, 0.40), "#626a79", 0.08, grey)
    # the point of the crane
    for x in (-1, 1):
        for y in (-1, 1):
            c.stick((x * 0.62, y * 0.62, 12.8), (x * 0.12, y * 0.12, 15.75), 0.10, yellow, 5, caps=False)
    for k in range(4):
        w = 0.62 - 0.50 * (k + 0.6) / 4.2
        zz = 12.8 + 2.95 * (k + 0.6) / 4.2
        for turn in range(4):
            c.at(turn=(0, 0, turn * math.pi / 2)).stick((-w, -w, zz), (w, -w, zz + 0.0), 0.05, light, 4, caps=False)
            if k < 3:
                w2 = 0.62 - 0.50 * (k + 1.6) / 4.2
                c.stick((-w if k % 2 else w, -w, zz), (w2 if k % 2 else -w2, -w2, zz + 2.95 / 4.2), 0.045, light, 4, caps=False)
    c.at()
    c.ball((0, 0, 15.82), 0.22, "#ff6a4d", 8, 6)
    for x in (-0.12, 0.12):  # cables
        c.stick((x, 0, 15.65), (x * 2.5, -5.6, z + 0.42), 0.035, "#5b616e", 4, caps=False)
        c.stick((x, 0, 15.65), (x * 3.2, 3.3, z + 0.45), 0.035, "#5b616e", 4, caps=False)
    c.box((0, -7.0, z - 0.50), (0.90, 0.62, 0.24), grey, 0.05, grey_light)  # the trolley
    for y in (-0.2, 0.2):
        c.at((0, -7.0 + y, z - 0.66), (0, math.pi / 2, 0)).lathe([(0.13, -0.10), (0.13, 0.10)], "#4a4c58", 8)
    c.at()
    top = made("SpinTop", [c.part()], (0, 0, 10.55), body)
    marker("Tip", (0, -7.0, z - 0.75), to=top)


def mountains():
    """Far snowy hills: half a circle of 150 m behind the site (+Y), from the left to the right; three rows, the last one the highest."""
    c = Clay()
    violet, haze = "#a9a3d6", "#d3d5ee"

    def ridge(a, seed, peaks):
        z = 0.0
        for middle, wide, tall in peaks:
            z = max(z, tall * (max(0.0, 1 - abs(a - middle) / wide)) ** 1.15)
        return z + 1.6 * math.sin(a * 9 + seed) + 1.0 * math.sin(a * 21 + seed * 2)
    n = 44
    rows = ((150, violet, 0.0, [(0.42, 0.34, 40), (0.85, 0.30, 30), (1.35, 0.34, 27), (1.95, 0.42, 38), (2.45, 0.34, 34), (2.85, 0.30, 26), (0.12, 0.3, 24)], 5.0),
            (134, "#cfd3ec", 1.7, [(0.20, 0.35, 15), (0.75, 0.40, 17), (1.45, 0.42, 12), (2.10, 0.38, 16), (2.75, 0.42, 18)], 3.0),
            (120, "#eef3fb", 3.1, [(0.10, 0.45, 7), (0.95, 0.50, 8), (1.75, 0.55, 6), (2.55, 0.5, 8.5)], 2.5))
    for r, rock, seed, peaks, low in rows:
        points = []
        for k in range(n + 1):
            a = -0.12 + (math.pi + 0.24) * k / n
            z = max(ridge(a, seed, peaks), low)
            cap = z * (0.66 + 0.13 * (k % 2)) if z > 14 else z * 0.35
            way = Vector((-math.cos(a), math.sin(a), 0))
            points.append((way * r, way * (r + z * 0.25), way * (r + z * 0.45), z, cap, way))
        for p, q in zip(points, points[1:]):
            slope = Vector((0, 0, 0.9)) + (q[5] - p[5]).normalized() * (p[3] - q[3]) * 0.05
            np_, nq = -p[5] + slope, -q[5] + slope
            c.face([p[0] - Vector((0, 0, 4)), q[0] - Vector((0, 0, 4)), q[1] + Vector((0, 0, q[4])), p[1] + Vector((0, 0, p[4]))], [haze, haze, rock, rock] if r > 125 else ["#f7fafe", "#f7fafe", rock, rock], [np_, nq, nq, np_])
            light = "#fdfeff" if q[3] < p[3] else "#e4ebf8"
            c.face([p[1] + Vector((0, 0, p[4])), q[1] + Vector((0, 0, q[4])), q[2] + Vector((0, 0, q[3])), p[2] + Vector((0, 0, p[3]))], light, [np_, nq, nq, np_])
    made("Mountains", [c.part()])


AROUND = {f.__name__: f for f in (fence, house_0, house_1, house_2, pine, logs, towercrane, mountains)}

if __name__ == "__main__":
    build(AROUND)
