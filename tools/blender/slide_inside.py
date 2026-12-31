"""The places behind the gates of the forks on the belly slide, first half: a huge igloo, a cave full of lava, a space station, the hold of a ship and a
submarine (docs/references/slide_inside_1.jpg, slide_gates.jpg). Models assets/models/slide/inside_<climate>.glb: Hall and HallB (pieces 12 m long that the
game bends along the way), Gate, and things; where they stand: assets/models/slide/inside.json. Common: inside_kit.py. Used by scripts/world/slide/slide_inside.gd.
Usage: tools/blender/build.sh slide_inside.py   or   tools/blender/build.sh "slide_inside.py dino" """
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inside_kit import *  # noqa: F401,F403


# --- mountain: a huge igloo ---

ICE = ["#dcefff", "#cfe6fb", "#e6f4ff", "#c6e0f8", "#d6ebfd"]


def bricks(c, prof, seed, wide=2.0):
    """Blocks of snow on the wall, every other row moved by half a block."""
    for i in range(1, len(prof) - 2):
        (x0, z0), (x1, z1) = prof[i], prof[i + 1]
        shift = 0.5 * (i % 2)
        n = round(LONG / wide)
        for j in range(n + (1 if shift else 0)):
            a, b = max((j - shift) * wide, 0), min((j + 1 - shift) * wide, LONG)
            g, d = 0.07, 0.16
            dx, dz = x1 - x0, z1 - z0
            long = math.hypot(dx, dz)
            nx, nz = dz / long, -dx / long
            if nx * (x0 + x1) + nz * (z0 + z1 - 4) > 0:
                nx, nz = -nx, -nz
            ends = [(0 if a == 0 else g), (0 if b == LONG else g)]
            tx, tz = dx / long * g, dz / long * g
            back = [(x0, a, z0), (x1, a, z1), (x1, b, z1), (x0, b, z0)]
            front = [(x0 + tx + nx * d, a + ends[0], z0 + tz + nz * d), (x1 - tx + nx * d, a + ends[0], z1 - tz + nz * d), (x1 - tx + nx * d, b - ends[1], z1 - tz + nz * d), (x0 + tx + nx * d, b - ends[1], z0 + tz + nz * d)]
            tone = ICE[int(lot(i, j, seed) * 5)]
            c.face(front, tone, out=(nx, 0, nz))
            for k in range(4):
                m = (k + 1) % 4
                if (k == 0 and a > 0) or (k == 2 and b < LONG) or k in (1, 3):
                    c.face([back[k], back[m], front[m], front[k]], mix(tone, "#7fb2e4", 0.8), out=((front[k][0] + front[m][0] - front[(k + 2) % 4][0] - front[(k + 3) % 4][0]), (front[k][1] + front[m][1] - front[(k + 2) % 4][1] - front[(k + 3) % 4][1]), (front[k][2] + front[m][2] - front[(k + 2) % 4][2] - front[(k + 3) % 4][2])))


def igloo_hall(b):
    lamps = [((-3.6, 6, 5.2), "#ffb84a", 6.0), ((3.6, 6, 5.2), "#ffb84a", 6.0)] if not b else [((-7.0, 6.4, -1.4), "#ffb04a", 5.0), ((7.0, 3.0, -1.4), "#ffb04a", 5.0)]
    c = Room(lamps, 0.12)
    prof = bow(8.4, 8.6, -3.0, 13)
    shell(c, prof, lambda i, j: "#74a8dc", 6)
    bricks(c, prof, 3 + b)
    skin(c, prof, lambda i, j: ("#e8f4ff", "#d8ebfc")[(i + j) % 2])
    ground(c, 8.5, -2.9, lambda i, j: ("#f2f8ff", "#e6f1fc")[(i + j) % 2], 8, 6, 0.35)
    for k, (x, y, s) in enumerate(((-7.2, 1.5, 1.5), (7.3, 5.0, 1.3), (-6.6, 8.5, 1.1), (6.7, 10.4, 1.5))):
        c.ball((x, y, -3.1), (1.5 * s, 1.2 * s, 0.9 * s), "#f6fbff", 10, 5, low=0.45)
    c.stick((0, 6, -3), (0, 6, -0.7), 0.8, "#d8ecfc", 10, 0.6)
    if not b:
        wood = "#9a6a3e"
        c.box((0, 6, 6.55), (15.4, 0.55, 0.6), wood, 0.08, "#b98552")
        for s in (-1, 1):
            plank(c, (s * 7.4, 6, 3.4), (s * 4.6, 6, 6.4), 0.42, 0.42, "#8a5c34")
            c.tube([(s * 3.6, 6, 6.3), (s * 3.6, 6, 5.75)], 0.05, "#5a5048", 5)
            lantern(c, (s * 3.6, 6, 5.25), 1.25)
        for s in (-1, 1):  # a window, warm light behind it
            c.on_wall(s, 7.75, 9.6, 2.2, 0.25)
            c.block(disc(0, 0, 0.95, 14), -0.2, 0.3, "#a9773f", holes=[disc(0, 0, 0.72, 14)])
            c.plate(disc(0, 0, 0.74, 14), y=0.05, color="#ffcf5a", kind="glow")
            c.box((0, -0.05, 0), (1.44, 0.14, 0.12), "#a9773f", 0)
            c.box((0, -0.05, 0), (0.12, 0.14, 1.44), "#a9773f", 0)
            c.at()
    else:
        for s, y in ((-1, 6.4), (1, 3.0)):  # little houses in the wall
            c.on_wall(s, 7.5, y, -2.7)
            c.block(arch(-1.5, 0, 1.5, 2.6, 8), -0.9, 1.0, "#e2f1ff", "#c2dcf4", holes=[arch(-0.85, 0.02, 0.85, 1.8, 8)], bevel=0.0)
            c.plate(arch(-0.86, 0, 0.86, 1.82, 8), y=0.3, color="#ffc04e", kind="glow")
            c.snow((0, -0.1, 2.5), (1.5, 0.9, 0.45), 1.0)
            c.at()
        rope = [(-7.2 + 14.4 * k / 12, 9.5, 6.0 - 1.1 * math.sin(math.pi * k / 12)) for k in range(13)]
        c.tube(rope, 0.04, "#8a6a4a", 4, caps=False)
        for k, col in ((2, "#e2574c"), (3, "#3f8fc4"), (4, "#f0b03c"), (5, "#58b06a"), (7, "#e2574c"), (8, "#9a6fd0"), (9, "#3f8fc4"), (10, "#f08ab0")):
            x, y, z = rope[k]
            if k % 2:  # a mitten
                c.ball((x, y, z - 0.42), (0.26, 0.12, 0.34), col, 8, 5)
                c.ball((x + 0.24, y, z - 0.36), (0.12, 0.09, 0.17), col, 6, 4)
                c.box((x, y, z - 0.08), (0.42, 0.22, 0.18), SNOW, 0.05)
            else:  # a scarf
                c.box((x, y, z - 0.65), (0.42, 0.10, 1.3), col, 0.03)
                for i in range(3):
                    c.box((x, y, z - 0.35 - i * 0.32), (0.44, 0.12, 0.10), "#fff2dc", 0)
    return c


def igloo_gate():
    c = Room()
    c.inside = False
    hole = door(6.3, -1.8, 7.2)
    prof = bow(10.0, 10.2, -7.0, 14, 0.7, 0.9)
    c.block(prof, 0.0, 1.0, "#b8d8f4", holes=[hole])
    for ring, (r0, r1, out) in enumerate(((1.02, 1.26, 1.5), (1.27, 1.50, 0.7))):  # bricks round the door
        pts = hole[2:]
        for k in range(len(pts) - 1):
            a, b = pts[k], pts[k + 1]
            mid = (0, 1.5)
            q = [(mid[0] + (p[0] - mid[0]) * r, mid[1] + (p[1] - mid[1]) * r) for p, r in ((a, r0), (b, r0), (b, r1), (a, r1))]
            c.block(q, -out, 0.2, ICE[(k * 2 + ring) % 5], "#a8cdee", back=False, bevel=0.10)
    for s in (-1, 1):
        for i in range(5):
            for ring, (x, w, out) in enumerate(((7.2, 1.5, 1.5), (8.9, 1.7, 0.7))):
                c.box((s * x, -out / 2 + 0.1, 1.9 - i * 1.5), (w, out + 0.2, 1.42), ICE[(i * 3 + ring) % 5], 0.12, "#eef7ff")
        c.box((s * 8.3, -3.4, 0.6), (0.4, 0.4, 7.0), "#94663c", 0.06)
        c.box((s * 7.6, -3.4, 3.7), (1.9, 0.3, 0.3), "#94663c", 0.05)
        c.tube([(s * 6.95, -3.4, 3.6), (s * 6.95, -3.4, 3.2)], 0.05, "#5a5048", 5)
        lantern(c, (s * 6.95, -3.4, 2.7), 1.35)
        c.ball((s * 8.3, -3.0, -3.0), (2.2, 1.8, 1.0), SNOW, 12, 5, low=0.4)
    c.snow((0, 0.2, 9.4), (5.6, 1.5, 1.2), 2.0, 18)
    c.snow((0, -1.0, 8.45), (3.6, 0.7, 0.6), 1.0, 16)
    return c


def stool():
    c = Room()
    c.lathe([(0.55, 0.62), (0.60, 0.68), (0.60, 0.80), (0.52, 0.85)], "#b07a48", 12)
    for k in range(3):
        a = TAU * k / 3
        c.stick((0.34 * math.cos(a), 0.34 * math.sin(a), 0.65), (0.5 * math.cos(a), 0.5 * math.sin(a), 0), 0.08, "#8a5c34", 6)
    return c


def mountain():
    return {"Hall": igloo_hall(False), "HallB": igloo_hall(True), "Gate": igloo_gate(), "Stool": stool()}, [
        ["Stool", 0.12, -5.7, -2.75, 0, "", 1.2], ["Stool", 0.30, 6.0, -2.75, 1, "", 1.2], ["Stool", 0.47, 5.8, -2.75, 0, "", 1.0], ["Stool", 0.66, -5.8, -2.75, 0, "", 1.3], ["Stool", 0.86, 6.0, -2.75, 0, "", 1.1]]


# --- dino: a cave full of lava ---

ROCK = ["#6a4238", "#7c4f40", "#5e3a34", "#8c5a46", "#74483c"]
LAVA = ["#ff7a1a", "#ff9a24", "#ff6410", "#ffb43a", "#ff8a1c"]


def lava_hall(b):
    s = 1 if b else -1
    lamps = [((s * 7.4, 4.5, -1.5), "#ff7a20", 7.0), ((0, 6, -3.4), "#ff6418", 6.5), ((-s * 6.5, 10.5, -3), "#ff6418", 5.0)]
    c = Room(lamps, 0.0)
    prof = bow(8.4, 8.8, -3.6, 12)
    shell(c, prof, lambda i, j: ROCK[int(lot(i, int(j * 2), 5 + b) * 5)], 7, 1.7, True, 4 + b)
    skin(c, prof, lambda i, j: ("#54423e", "#4a3936", "#5e4a44")[(i * 2 + j) % 3], 1.4)
    def hot(x, y):  # streams of light and dark lava, the same at both ends
        a = TAU * y / LONG
        t = 0.5 + 0.28 * math.sin(1.3 * x + math.sin(a) * 1.4) + 0.22 * math.sin(2 * a + 0.9 * x)
        return mix(mix("#d8380c", "#ff8a1c", min(1, t * 1.8)), "#ffd85a", max(0, t * 2.2 - 1.3))
    for i in range(18):
        for j in range(16):
            x0, y0 = -8.6 + i * 17.2 / 18, j * 0.75
            q = [(x0, y0), (x0 + 17.2 / 18, y0), (x0 + 17.2 / 18, y0 + 0.75), (x0, y0 + 0.75)]
            c.face([(x, y, -3.25) for x, y in q], [hot(x, y) for x, y in q], out=(0, 0, 1), kind="glow")
    for x, y, r, k in ((-5.6, 2.2, 1.7, 1), (5.9, 7.6, 1.9, 2), (-6.2, 9.0, 1.3, 3), (6.2, 1.8, 1.2, 4), (2.9, 11.0, 0.7, 5), (-2.8, 4.8, 0.6, 6)):
        rock(c, (x, y, -3.45), (r, r * 0.9, 0.75), "#3c2422", k + 10 * b)
    rock(c, (0, 6, -3.5), (1.25, 1.1, 2.9), "#4a2d2a", 8 + b, 8)  # carries the ice
    # lava runs down the wall
    fall = [(0.0, 5.6), (0.55, 5.5), (0.7, 4.2), (0.62, 2.4), (0.85, 0.4), (1.0, -1.8), (1.5, -3.2)]
    for i in range(len(fall) - 1):
        (w0, z0), (w1, z1) = fall[i], fall[i + 1]
        for k in range(4):
            u0, u1 = -1 + k * 0.5, -0.5 + k * 0.5
            x = lambda z, u: s * (7.5 - 0.5 * (1 - u * u) - (0.05 * (z + 3) if z > 2 else 0) - (1.1 if z < -3 else 0) - max(0, z - 4) * 0.45)
            c.face([(x(z0, u0), 4.5 + u0 * w0, z0), (x(z0, u1), 4.5 + u1 * w0, z0), (x(z1, u1), 4.5 + u1 * w1, z1), (x(z1, u0), 4.5 + u0 * w1, z1)], [mix("#ff8a1c", "#ffe07a", 0.5 + 0.5 * math.sin(4.1 * (k + d) + 0.6 * (i + e))) for d, e in ((0, 0), (1, 0), (1, 1), (0, 1))], out=(-s, 0, 0.2), kind="glow")
    rock(c, (s * 7.6, 4.5, 5.2), (1.4, 1.5, 0.9), "#5a3730", 21, 8)
    for x, y, z, l in ((-3.6, 2.5, 7.3, 2.0), (1.6, 5.0, 8.3, 1.5), (4.8, 9.0, 6.8, 2.3), (-1.8, 8.4, 8.2, 1.8), (-5.6, 7.0, 6.0, 1.8), (3.4, 1.2, 7.4, 1.2)):  # they hang
        if b:
            x = -x
        c.lathe([(0.0, z - l), (0.10, z - l + 0.2), (0.26, z - l * 0.45), (0.62, z + 0.6)], ["#ffb03a", "#e2681e", "#5a3730"], 7, kind="soft", sharp=20)
        c.m = Matrix.Translation((x, y, 0))
        c.faces[-7 * 3:] = [([p + c.m.translation for p in f[0]],) + f[1:] for f in c.faces[-7 * 3:]]
        c.at()
    return c


def bone(c, a, b, r=0.16, color="#f2e4c8"):
    import mathutils
    a, b = mathutils.Vector(a), mathutils.Vector(b)
    c.stick(a, b, r, color, 7)
    side = (b - a).cross(mathutils.Vector((0, 0, 1)))
    side = side.normalized() * r * 1.1 if side.length > 0.01 else mathutils.Vector((r, 0, 0))
    for p in (a, b):
        c.ball(p + side, r * 1.35, color, 7, 5)
        c.ball(p - side, r * 1.35, color, 7, 5)


def bones():
    c = Room()
    rock(c, (0, 0, 0), (1.7, 1.4, 0.8), "#5a3730", 3, 8)
    bone(c, (-1.0, 0.2, 0.95), (0.9, -0.3, 1.0), 0.20)
    bone(c, (0.3, -1.0, 0.75), (-0.3, 0.9, 0.95), 0.15)
    return c


def ribcage():
    c = Room()
    rock(c, (0, 0, 0), (2.3, 1.6, 0.6), "#53322d", 9, 9)
    c.tube([(-2.0, 0, 1.5), (-1.0, 0, 2.05), (0.4, 0, 2.15), (1.7, 0, 1.6)], 0.18, "#f2e4c8", 7, steps=3)
    for k in range(5):
        x, r = -1.4 + k * 0.65, 1.0 - 0.1 * abs(k - 2)
        for s in (-1, 1):
            c.tube([(x, 0, 2.05 - 0.06 * abs(k - 1.5)), (x, s * 0.75 * r, 1.75), (x + 0.1, s * 0.95 * r, 1.1), (x + 0.15, s * 0.5 * r, 0.45)], [0.12, 0.12, 0.10, 0.05], "#ead9b8", 6, steps=3)
    return c


def lava_gate():
    """The head of a dinosaur made of rock with an open mouth."""
    c = Room()
    c.inside = False
    hole = door(6.3, -1.9, 6.8)
    prof = [(-11, -8), (11, -8), (11.3, -1), (10.2, 4.0), (8.2, 7.6), (5.2, 9.4), (0, 9.8), (-5.2, 9.4), (-8.2, 7.6), (-10.2, 4.0), (-11.3, -1)]
    c.block(prof, 0.0, 1.4, "#54403a", holes=[hole])
    pts = hole[2:]
    for ring, (r0, r1, out) in enumerate(((1.0, 1.32, 2.0), (1.3, 1.62, 0.9))):  # lips and cheeks of rock
        for k in range(0, len(pts) - 1 + ring):
            p = pts[min(k, len(pts) - 1)]
            r = (r0 + r1) / 2 + 0.02
            c.m = Matrix.Translation((p[0] * r, -0.1, 1 + (p[1] - 1) * r)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(k * 1.3, 4, "Z")
            rock(c, (0, 0, -0.3), (1.25 + 0.35 * lot(k, ring), 1.25 + 0.35 * lot(k, ring, 4), out + 0.5 + 0.5 * lot(k, ring, 1)), ("#7c6256", "#705848", "#665048")[int(lot(k, ring, 2) * 3)], k + 30 * ring, 7)
        c.at()
    for k in range(1, len(pts) - 2):  # teeth
        a, b = pts[k], pts[k + 1]
        x, z = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        if z > 3.0:
            l = 1.35 if k % 2 else 0.9
            c.m = Matrix.Translation((x * 1.03, -1.6, z + 0.35)) @ Matrix.Rotation(-0.25 * x / 6, 4, "Y")
            c.lathe([(0.0, -l), (0.16, -l * 0.6), (0.34, 0.0), (0.3, 0.35)], ["#fff6de", "#f4e4c0", "#dcc79c"], 8)
            c.at()
    for s in (-1, 1):
        for x, l in ((6.7, 1.7), (8.1, 1.2)):  # lower teeth
            c.m = Matrix.Translation((s * x, -2.2, -1.2))
            c.lathe([(0.45, -0.4), (0.42, 0.2), (0.0, l)], ["#dcc79c", "#fff6de"], 8)
            c.at()
        c.ball((s * 5.3, -0.7, 9.2), (1.9, 1.7, 1.5), "#6a544a", 9, 6)  # brow
        c.ball((s * 5.1, -2.0, 8.9), 0.82, "#ffb42e", 12, 8, kind="glow")
        c.ball((s * 4.95, -2.66, 8.85), (0.22, 0.2, 0.55), "#5a1c08", 8, 6, kind="glow")
        c.box((s * 5.2, -1.9, 9.95), (2.3, 1.5, 0.7), "#4e3a34", 0.25, turn=(0.2, -s * 0.38, 0))
        c.ball((s * 1.0, -2.55, 8.3), (0.42, 0.3, 0.32), "#33211e", 8, 5)
        rock(c, (s * 9.6, -2.4, -4.4), (2.6, 2.2, 4.6), "#54403a", 5 + s, 8)
        rock(c, (s * 7.9, -3.8, -4.0), (1.7, 1.5, 2.5), "#4a3632", 15 + s, 7)
        for k in range(3):  # lava in the cracks
            c.box((s * (9.0 + 0.5 * k), -4.45 + 0.35 * k, -2.6 + k * 1.1), (0.16, 0.5, 1.2), "#ff8a1c", 0, turn=(0.25, s * (0.5 - 0.4 * k), 0), kind="glow")
    c.ball((0, -0.9, 8.9), (3.2, 2.0, 1.5), "#66503f", 12, 7)
    return c


def dino():
    return {"Hall": lava_hall(False), "HallB": lava_hall(True), "Gate": lava_gate(), "Bones": bones(), "Ribs": ribcage()}, [
        ["Bones", 0.08, -6.2, -3.2, 0.4, "", 1.0], ["Ribs", 0.27, 6.3, -3.2, 1.2, "", 1.1], ["Bones", 0.44, 6.2, -3.2, 2.0, "", 1.1], ["Ribs", 0.58, -6.3, -3.2, 1.9, "", 1.0], ["Bones", 0.72, -6.0, -3.2, 1.0, "", 0.9], ["Bones", 0.92, 6.0, -3.2, 0.1, "", 1.0]]


# --- space: a station ---

def console(c, s, y):
    c.on_wall(s, 6.9, y, -2.8)
    c.box((0, 0.2, 0.9), (3.4, 1.5, 1.8), "#c9d4e2", 0.10, "#eef3fa")
    c.block([(-0.9, 0), (0.9, 0), (0.9, 0.9), (-0.9, 0.9)], 0, 0.1, "#ffffff", front=False, back=False)
    c.m = c.m @ Matrix.Translation((0, -0.15, 1.95)) @ Matrix.Rotation(-0.55, 4, "X")
    c.box((0, 0, 0), (3.3, 0.25, 1.2), "#8fa0b8", 0.06)
    c.plate([(-1.4, -0.42), (0.1, -0.42), (0.1, 0.42), (-1.4, 0.42)], y=-0.15, color="#46e0e8", kind="glow")
    c.plate([(-1.2, -0.1), (-0.5, -0.1), (-0.5, 0.28), (-1.2, 0.28)], y=-0.17, color="#1c7f9c", kind="glow")
    for i in range(3):
        for j in range(3):
            c.plate(disc(0.45 + i * 0.4, -0.32 + j * 0.32, 0.12, 8), y=-0.17, color=("#ff6a5a", "#ffd24a", "#6ae07a", "#ff9ad8", "#7ab8ff")[(i * 2 + j * 3) % 5], kind="glow")
    c.at()


def sky_window(c, s, y, z, w, h, seed, lean=0.0, x=7.95):
    c.on_wall(s, x, y, z, lean)
    out = [(-w, -h + 0.4), (-w + 0.4, -h), (w - 0.4, -h), (w, -h + 0.4), (w, h - 0.4), (w - 0.4, h), (-w + 0.4, h), (-w, h - 0.4)]
    big = [(px * (1 + 0.28 / w), pz * (1 + 0.28 / h)) for px, pz in out]
    c.block(big, -0.42, 0.2, "#eef3fa", "#aab8cc", back=False, bevel=0.1, holes=[] if False else [])
    c.plate(out, y=-0.43, color="#1b1f58", kind="glow")
    for k in range(16):
        c.plate(disc((lot(k, seed) - 0.5) * 1.8 * w, (lot(k, seed, 3) - 0.5) * 1.7 * h, 0.03 + 0.04 * lot(k, 8), 4), y=-0.445, color="#ffffff" if k % 3 else "#ffe9a0", kind="glow")
    if seed % 2:
        c.plate(disc(-w * 0.35, -h * 0.25, min(w, h) * 0.55, 16), y=-0.45, color="#4a8fe0", kind="glow")
        c.plate(disc(-w * 0.42, -h * 0.12, min(w, h) * 0.36, 12), y=-0.455, color="#7fc0f4", kind="glow")
        c.plate(disc(-w * 0.2, -h * 0.5, min(w, h) * 0.15, 10), y=-0.46, color="#7ee08a", kind="glow")
    else:
        c.plate(disc(w * 0.3, h * 0.2, min(w, h) * 0.36, 16), y=-0.45, color="#f0a45a", kind="glow")
        ring = [(w * 0.3 + math.cos(t) * min(w, h) * 0.68, h * 0.2 + math.sin(t) * min(w, h) * 0.15 + math.cos(t) * 0.12) for t in [TAU * k / 18 for k in range(18)]]
        c.plate(ring, holes=[[(w * 0.3 + (p - w * 0.3) * 0.75, h * 0.2 + (q - h * 0.2) * 0.6) for p, q in ring]], y=-0.46, color="#ffd9a0", kind="glow")
    c.at()


def station_hall(b):
    lamps = [((0, 0.6, 7.8), "#8ff0ff", 6.0), ((0, 6.6, 7.8), "#8ff0ff", 6.0)]
    c = Room(lamps, 0.10)
    prof = bow(8.4, 8.4, -3.0, 16, 0.72, 0.86)
    shell(c, prof, lambda i, j: ("#cdd7e4", "#dfe6f0", "#c2cddc")[(i * 2 + j) % 3], 4)
    skin(c, prof, lambda i, j: ("#dfe6f0", "#c6d0de")[(i + j) % 2], 0.8, -5.5)
    ribs(c, prof, (0.0, 6.0), 0.55, 1.1, "#f2f6fb", "#a4b2c6")
    inner = [(x * (1 - 0.57 / 8), z - (0.57 if z > 1 else 0)) for x, z in prof]
    for y in (0.4, 6.4):  # a strip of light in every hoop
        for i in range(3, len(prof) - 4):
            if i % 4 == 3:
                continue
            a, d = inner[i], inner[i + 1]
            c.face([(a[0], y, a[1]), (d[0], y, d[1]), (d[0], y + 0.34, d[1]), (a[0], y + 0.34, a[1])], "#8ff4ff", out=(-a[0], 0, 2 - a[1]), kind="glow")
    ground(c, 8.5, -2.9, lambda i, j: ("#a9b6c8", "#b8c4d4")[(i + j) % 2], 6, 6)
    for s in (-1, 1):  # blue lines on the floor
        path = [(4.6, 0), (4.6, 3.4), (5.7, 4.5), (5.7, 8.0), (4.6, 9.1), (4.6, 12)]
        for (x0, y0), (x1, y1) in zip(path, path[1:]):
            c.face([(s * x0 - 0.09, y0, -2.86), (s * x0 + 0.09, y0, -2.86), (s * x1 + 0.09, y1, -2.86), (s * x1 - 0.09, y1, -2.86)], "#5ce8ff", out=(0, 0, 1), kind="glow")
        for x, z, r in ((6.7, 5.4, 0.28), (5.9, 6.1, 0.18)):  # pipes
            c.tube([(s * x, 0, z), (s * x, 12, z)], r, "#5d6c84", 7, caps=False)
            for y in (2.5, 8.5):
                c.tube([(s * x, y, z), (s * x, y + 0.4, z)], r * 1.35, "#8fa0b8", 8)
    for s, y, k in ((-1, 3.55, 1), (1, 3.55, 2), (-1, 9.55, 4), (1, 9.55, 3)):
        sky_window(c, s, y, 1.7, 1.75, 1.5, k + 4 * b)
    if b:
        console(c, -1, 3.55)
        console(c, 1, 9.55)
    c.box((0, 3.6, 8.15), (2.2, 1.6, 0.3), "#eef3fa", 0.08)
    c.box((0, 3.6, 7.98), (1.8, 1.2, 0.06), "#c8fbff", 0, kind="glow")
    c.box((0, 6.55, -1.9), (1.6, 0.8, 2.4), "#8fa0b8", 0.1)
    return c


def station_gate():
    c = Room()
    c.inside = False
    hole = disc(0, 2.4, 6.6, 28, TAU / 56)
    hole = [(x, max(z, -1.9)) for x, z in hole]
    big = disc(0, 2.0, 10.2, 28)
    c.block(big, 0.0, 1.8, "#9fb0c6", "#7e90aa", holes=[hole])
    cols = ["#6af0ff", "#8cff9a", "#ff9ae8", "#ffd45a", "#7ab4ff", "#ff8a6a"]
    n = 16
    for k in range(n):
        a, b = TAU * (k + 0.06) / n, TAU * (k + 0.94) / n
        if math.sin((a + b) / 2) < -0.72:
            continue

        def seg(r0, r1, a, b):
            return [(r0 * math.cos(a), 2.3 + r0 * math.sin(a)), (r0 * math.cos((a + b) / 2) * 1.01, 2.3 + r0 * math.sin((a + b) / 2) * 1.01), (r0 * math.cos(b), 2.3 + r0 * math.sin(b)), (r1 * math.cos(b), 2.3 + r1 * math.sin(b)), (r1 * math.cos((a + b) / 2) * 1.01, 2.3 + r1 * math.sin((a + b) / 2) * 1.01), (r1 * math.cos(a), 2.3 + r1 * math.sin(a))]
        c.block(seg(6.75, 9.4, a, b), -1.5, 0.1, "#e8eef6", "#a4b2c6", back=False, bevel=0.14)
        q = 0.06
        c.block(seg(7.5, 8.5, a + q, b - q), -1.66, -1.4, cols[k % 6], back=False, kind="glow")
    for s in (-1, 1):
        c.box((s * 8.6, -0.8, -4.6), (4.4, 3.4, 4.0), "#b6c3d4", 0.3, "#e8eef6")
        c.box((s * 9.6, -1.2, 2.4), (1.8, 1.4, 3.4), "#c9d4e2", 0.2, "#f2f6fb")
        c.box((s * 9.6, -1.95, 2.9), (0.9, 0.1, 1.2), "#46e08a", 0, kind="glow")
        c.ball((s * 8.6, -2.5, -3.4), 0.35, "#ffb43a", 8, 6, kind="glow")
    c.box((0, -0.6, 12.0), (5.0, 2.2, 0.9), "#dfe6f0", 0.2)
    c.stick((0, -0.6, 12.4), (0, -0.6, 14.2), 0.09, "#8fa0b8", 6)
    c.ball((0, -0.6, 14.3), 0.3, "#ff5a5a", 8, 6, kind="glow")
    return c


def space():
    return {"Hall": station_hall(False), "HallB": station_hall(True), "Gate": station_gate(), "Droid": droid()}, [
        ["Droid", 0.16, 5.6, 1.6, -0.4, "bob", 1.0], ["Droid", 0.5, -5.6, 2.2, 0.5, "bob", 1.0], ["Droid", 0.84, 5.6, 1.4, -0.4, "bob", 1.0]]


def droid():
    """A round helper that floats and waves."""
    c = Room()
    c.ball((0, 0, 0), 0.62, "#f2f6fb", 14, 10)
    c.lathe([(0.63, -0.10), (0.66, 0), (0.63, 0.10)], "#ff9a3c", 16, caps=False)
    c.ball((0, -0.28, 0.12), (0.42, 0.42, 0.30), "#1b2a4a", 12, 8)
    for s in (-1, 1):
        c.ball((s * 0.16, -0.66, 0.16), (0.07, 0.05, 0.11), "#7ff4ff", 8, 6, kind="glow")
        c.tube([(s * 0.6, 0, 0), (s * 0.9, -0.1, 0.25 + 0.2 * s), (s * 1.0, -0.15, 0.55 + 0.3 * s)], 0.07, "#8fa0b8", 6, steps=2)
        c.ball((s * 1.0, -0.15, 0.6 + 0.3 * s), 0.14, "#ff9a3c", 8, 6)
    c.stick((0, 0, 0.6), (0, 0, 0.95), 0.03, "#8fa0b8", 5)
    c.ball((0, 0, 1.0), 0.09, "#ff5a5a", 8, 6, kind="glow")
    c.lathe([(0.0, -1.1), (0.22, -0.62)], "#7fe9ff", 8, kind="glow")
    return c


# --- pirate: the hold of a ship ---

WOOD = ["#a06c42", "#926038", "#ac784a", "#865632", "#9a673e"]


def coins(c, at, r, h, seed=1):
    """A heap of gold."""
    c.ball((at[0], at[1], at[2] - h * 0.15), (r, r * 0.85, h), "#eeb02c", 12, 6, low=0.45)
    for k in range(int(16 * r)):
        a, d = TAU * lot(k, seed), math.sqrt(lot(k, seed, 2)) * 1.05
        z = at[2] + h * 0.85 * math.sqrt(max(0, 1 - min(d, 1) ** 2)) + 0.05
        c.m = Matrix.Translation((at[0] + r * d * math.cos(a), at[1] + r * 0.85 * d * math.sin(a), z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(0.8 * d + 0.4 * lot(k, 5), 4, "Y")
        c.lathe([(0.20, -0.03), (0.20, 0.03)], ("#ffd84a", "#ffe98a", "#ffc42e")[k % 3], 8)
    c.at()


def barrel(c, at, size=1.0, lying=False, turn=0.0):
    old = c.m
    c.m = c.m @ Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z") @ (Matrix.Translation((0, 0, 0.6 * size)) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((0, 0, -0.8 * size)) if lying else Matrix.Identity(4)) @ Matrix.Diagonal((size, size, size, 1))
    c.lathe([(0.46, 0), (0.55, 0.3), (0.60, 0.8), (0.55, 1.3), (0.46, 1.6)], lambda i, k: ("#a8713f", "#96622f")[k % 2], 14)
    for z, r in ((0.25, 0.555), (1.22, 0.578)):
        c.lathe([(r, z), (r + 0.025, z + 0.02), (r + 0.025, z + 0.15), (r, z + 0.17)], "#4e4a48", 14, caps=False)
    c.m = old


def crate(c, at, s, turn=0.0):
    old = c.m
    c.m = c.m @ Matrix.Translation((at[0], at[1], at[2] + s / 2)) @ Matrix.Rotation(turn, 4, "Z")
    c.box((0, 0, 0), (s * 0.94,) * 3, "#a87848", 0)
    b = s * 0.13
    for x in (-1, 1):
        for y in (-1, 1):
            c.box((x * (s - b) / 2, y * (s - b) / 2, 0), (b, b, s), "#8a5c34", 0)
            c.box((0, x * (s - b) / 2, y * (s - b) / 2), (s, b, b), "#8a5c34", 0)
            c.box((x * (s - b) / 2, 0, y * (s - b) / 2), (b, s, b), "#8a5c34", 0)
    c.m = old


def ship_hall(b):
    s = 1 if b else -1
    lamps = [((-s * 4.2, 1.0, 5.0), "#ffb040", 6.0), ((s * 4.2, 7.0, 5.0), "#ffb040", 6.0)]
    c = Room(lamps, 0.25)
    prof = [(-6.4, -3.2), (-7.8, -1.6), (-8.4, 0.4), (-8.4, 2.4), (-7.9, 4.4), (-6.9, 6.2), (-5.2, 7.4), (-2.6, 8.0), (0, 8.2), (2.6, 8.0), (5.2, 7.4), (6.9, 6.2), (7.9, 4.4), (8.4, 2.4), (8.4, 0.4), (7.8, -1.6), (6.4, -3.2)]
    full = [prof[0]] + [p for q, r in zip(prof, prof[1:]) for p in (((q[0] + r[0]) / 2, (q[1] + r[1]) / 2), r)]
    shell(c, full, lambda i, j: WOOD[int(lot(i, j // 3, 3) * 5)], 6)
    skin(c, prof, lambda i, j: WOOD[(i * 2 + j // 2) % 5], 0.6, -5.0)
    ribs(c, prof, (0.55, 6.55), 0.7, 0.75, "#6a4224", "#573419")
    for y in (0.6, 6.6):
        c.box((0, y + 0.3, 6.95), (13.0, 0.62, 0.55), "#7a4e2a", 0.08, "#96643c")
    ground(c, 6.6, -3.2, lambda i, j: "#6a4224", 2, 5)
    for i in range(9):
        x = -6.4 + i * 1.6
        c.box((x, 6, -3.1), (1.52, 12, 0.3), WOOD[(i * 2) % 5], 0.0)
    for y, side in ((1.0, -s), (7.0, s)):
        c.tube([(side * 4.2, y, 6.7), (side * 4.2, y, 5.5)], 0.04, "#6a5a44", 5)
        lantern(c, (side * 4.2, y, 5.0), 1.3)
        rope = [(side * 7.0, y, 5.6), (side * 6.2, y + 1.6, 3.6), (side * 6.6, y + 3.2, 3.4), (side * 7.4, y + 5.0, 5.0)]
        c.tube(rope, 0.09, "#cda66a", 6, steps=4)
    c.box((0, 6.9, -2.0), (1.0, 0.7, 2.4), "#6a4224", 0.08)
    if b:
        coins(c, (6.2, 3.6, -3.0), 1.9, 3.1, 3)
        coins(c, (-6.4, 9.8, -3.0), 1.8, 2.9, 4)
        crate(c, (-5.8, 4.2, -2.95), 1.5, 0.2)
        crate(c, (-6.3, 6.1, -2.95), 1.3, -0.3)
        # a hammock
        n = 7
        for i in range(n):
            for k in range(4):
                def p(i, k):
                    t = i / n
                    w = 0.75 * math.sin(math.pi * (0.12 + 0.76 * t))
                    u = -1 + k / 2
                    return (-6.4 + u * w, 1.2 + t * 4.6, 3.6 - 1.2 * math.sin(math.pi * t) + 0.4 * abs(u) ** 2)
                q = [p(i, k), p(i, k + 1), p(i + 1, k + 1), p(i + 1, k)]
                for out in ((0, 0, 1), (0, 0, -1)):
                    c.face(q, ("#efe2c4", "#dccba4")[i % 2], out=out)
    else:
        for x, y, r, h, k in ((-6.3, 8.6, 2.0, 3.2, 5), (6.4, 10.0, 1.8, 2.7, 6)):
            coins(c, (x, y, -3.0), r, h, k)
        barrel(c, (-6.1, 2.2, -2.95), 1.15)
        barrel(c, (-6.5, 3.8, -2.95), 1.15)
        barrel(c, (-5.0, 3.3, -2.95), 1.0, True, 0.7)
        barrel(c, (6.3, 3.0, -2.95), 1.2)
        crate(c, (6.2, 5.0, -2.95), 1.4, 0.3)
    return c


def chest():
    c = Room()
    c.box((0, 0, 0.55), (2.2, 1.3, 1.1), "#8a5a34", 0.05, "#a8713f")
    c.m = Matrix.Translation((0, 0.62, 1.15)) @ Matrix.Rotation(-1.0, 4, "X") @ Matrix.Translation((0, -0.62, 0))
    c.block([(-1.1, 0)] + [(-1.1, 0.0)][:0] + [(1.1, 0), (1.1, 0.32), (-1.1, 0.32)], -0.65, 0.65, "#8a5a34", "#a8713f")
    for x in (-0.85, 0, 0.85):
        c.box((x, 0, 0.18), (0.2, 1.36, 0.42), "#e8b23a", 0.03)
    c.at()
    for x in (-0.85, 0.85):
        c.box((x, 0, 0.55), (0.2, 1.36, 1.14), "#e8b23a", 0.03)
    c.box((0, -0.66, 0.85), (0.4, 0.1, 0.45), "#ffd84a", 0.04)
    coins(c, (0, -0.02, 1.0), 0.95, 0.62, 9)
    for k, col in enumerate(("#ff5a7a", "#5ab4ff", "#6ae08a", "#c07aff")):
        gem(c, (-0.6 + k * 0.4, -0.25 + 0.2 * (k % 2), 1.35), 0.34, col, lean=(0.4, 0.3 * k - 0.5))
    return c


def ship_gate():
    """The stern of a galleon with a door in it."""
    c = Room()
    c.inside = False
    hole = door(6.3, -1.8, 7.2)
    edge = [(-7.6, -8), (7.6, -8), (9.6, -4), (10.8, 0), (11.0, 5.0), (10.2, 8.6), (6.5, 9.6), (3.2, 10.8), (0, 11.4), (-3.2, 10.8), (-6.5, 9.6), (-10.2, 8.6), (-11.0, 5.0), (-10.8, 0), (-9.6, -4)]
    c.block(edge, 0.0, 1.4, "#8a5a34", "#6a4224", holes=[hole])
    for z in [-5.6, -4.0, -2.4, -0.8, 0.8, 2.4, 4.0, 5.6, 7.2, 8.6]:  # planks beside the door
        w = 7.0 if z < -1.8 else 6.6 if z < 3 else 6.3 * math.sqrt(max(0, 1 - ((z - 2.7) / 4.9) ** 2)) + 0.6 if z < 7.4 else 0
        far = 10.4 - (0.9 if z < -3 else 0) - (0.6 if z > 7 else 0) - (0.9 if z < -5 else 0)
        for s in (-1, 1):
            c.box((s * (w + far) / 2, -0.12, z + 0.72), (far - w, 0.34, 1.48), WOOD[int(lot(z + 20, s + 2) * 5)], 0.07, "#a8713f")
    pts = hole[2:]
    for k in range(len(pts) - 1):
        q = [(p[0] * r, 1 + (p[1] - 1) * r) for p, r in ((pts[k], 1.0), (pts[k + 1], 1.0), (pts[k + 1], 1.15), (pts[k], 1.15))]
        c.block(q, -0.75, 0.1, "#c08a4e", "#8a5a34", back=False, bevel=0.10)
    for s in (-1, 1):
        c.box((s * 6.8, -0.45, 0), (1.0, 0.7, 5.4), "#c08a4e", 0.10)
        for z in (3.4,):
            c.m = Matrix.Translation((s * 8.9, -0.35, z))
            c.block(arch(-0.85, -1.3, 0.85, 1.4, 6), -0.25, 0.1, "#e8b23a", holes=[arch(-0.62, -1.08, 0.62, 1.16, 6)])
            c.plate(arch(-0.64, -1.1, 0.64, 1.18, 6), y=-0.02, color="#ffd46a", kind="glow")
            c.box((0, -0.12, 0), (1.3, 0.12, 0.1), "#c08a4e", 0)
            c.box((0, -0.12, 0), (0.1, 0.12, 2.3), "#c08a4e", 0)
            c.at()
        c.ball((s * 9.6, -0.5, 9.7), 0.62, "#e8b23a", 12, 8)
        c.box((s * 9.6, -0.4, 8.7), (0.9, 0.9, 1.6), "#7a4e2a", 0.1)
        c.stick((s * 10.6, -0.4, 6.6), (s * 11.9, -0.8, 7.2), 0.12, "#4a4038", 6)
        lantern(c, (s * 11.9, -0.8, 6.6), 1.5)
        c.tube([(s * 9.4, -0.6, 10.9), (s * 6.4, -0.6, 11.4), (s * 3.2, -0.6, 12.6), (0, -0.6, 13.3)], 0.28, "#c08a4e", 7, steps=3)
        for k in range(5):
            t = (k + 0.6) / 5.4
            x = 9.2 * (1 - t)
            top = 10.95 + 2.2 * smooth(0, 1, t)
            c.lathe([(0.14, 0), (0.24, 0.5), (0.12, 1.0), (0.2, 1.5)], "#a8713f", 7)
            fix = Matrix.Translation((s * x, -0.6, top - 1.55))
            c.faces[-23:] = [([fix @ p for p in f[0]],) + f[1:] for f in c.faces[-23:]]
    c.m = Matrix.Translation((0, -0.7, 9.0))
    c.block(disc(0, 0, 1.05, 16), -0.35, 0.1, "#e8b23a", back=False, bevel=0.15)
    c.block(star(0, 0, 0.75), -0.55, -0.3, "#fff0b0", back=False)
    c.at()
    return c


def pirate():
    return {"Hall": ship_hall(False), "HallB": ship_hall(True), "Gate": ship_gate(), "Chest": chest()}, [
        ["Chest", 0.10, 5.4, -2.95, -0.7, "", 1.15], ["Chest", 0.33, -5.6, -2.95, 0.7, "", 1.0], ["Chest", 0.55, 5.6, -2.95, -0.9, "", 1.2], ["Chest", 0.78, -5.6, -2.95, 0.6, "", 1.1]]


# --- reef: a submarine ---

def sea_window(c, s, y, z, r, seed):
    c.on_wall(s, 8.05, y, z, 0.05)
    c.lathe([(r, -0.0), (r, 0.0)], "#000000", 3, caps=False)
    ring = disc(0, 0, r * 1.22, 20)
    c.block(ring, -0.45, 0.2, "#d99a2c", "#a86f1c", back=False, bevel=0.12)
    c.plate(disc(0, 0, r, 20), y=-0.46, color="#1f86c4", kind="glow")
    c.plate([(px, max(pz, 0.15 * r)) for px, pz in disc(0, 0, r * 0.99, 20)], y=-0.47, color="#46b4e4", kind="glow")
    for k in range(10):
        a = TAU * k / 10
        c.ball((r * 1.11 * math.cos(a), -0.46, r * 1.11 * math.sin(a)), (0.09, 0.06, 0.09), "#ffe08a", 6, 4)
    for k in range(3):
        x, zz = (lot(k, seed) - 0.5) * r * 1.0, (k - 1) * r * 0.5
        col = ("#ff9a3c", "#ffd84a", "#ff7ab0")[(k + seed) % 3]
        c.plate([(x + 0.30 * math.cos(t), zz + 0.17 * math.sin(t)) for t in [TAU * i / 10 for i in range(10)]], y=-0.49, color=col, kind="glow")
        c.plate([(x + 0.24, zz), (x + 0.5, zz - 0.18), (x + 0.5, zz + 0.18)], y=-0.49, color=col, kind="glow")
        c.plate(disc(x - 0.15, zz + 0.04, 0.04, 6), y=-0.50, color="#1a2440", kind="glow")
        c.plate(disc((lot(k, seed, 4) - 0.5) * r * 1.3, (lot(k, seed, 6) - 0.5) * r * 1.3, 0.07, 8), y=-0.48, color="#c8f4ff", kind="glow")
    c.at()


def valve(c, r=0.6, color="#d8402c"):
    """A wheel that looks at -Y."""
    c.tube([(r * math.cos(TAU * k / 14), 0, r * math.sin(TAU * k / 14)) for k in range(14)], r * 0.14, color, 6, closed=True, up=(0, 1, 0))
    for k in range(4):
        a = math.pi * k / 4
        c.stick((-r * math.cos(a), 0, -r * math.sin(a)), (r * math.cos(a), 0, r * math.sin(a)), r * 0.09, color, 5, caps=False)
    c.ball((0, -0.04, 0), r * 0.24, "#ffcf5a", 8, 6)


def sub_hall(b):
    lamps = [((0, 3, 7.2), "#fff0b0", 7.0), ((0, 9, 7.2), "#fff0b0", 7.0)]
    c = Room(lamps, 0.18)
    prof = bow(8.4, 8.4, -3.0, 16, 0.74, 0.88)
    shell(c, prof, lambda i, j: ("#eeb63a", "#e6aa30", "#f4c04a")[(i // 3 + j) % 3], 4)
    skin(c, prof, lambda i, j: ("#f4bc3a", "#e8ac2c")[(i // 3 + j) % 2], 0.7, -5.5)
    ribs(c, prof, (0.0, 6.0), 0.35, 0.7, "#d2922a", "#a86f1c")
    inner = [(x * (1 - 0.38 / 8), z - (0.38 if z > 1 else 0)) for x, z in prof]
    for y in (0.35, 6.35):
        for x, z in inner[1:-1]:
            c.ball((x, y, z), 0.13, "#ffe08a", 6, 4)
    ground(c, 8.5, -2.9, lambda i, j: ("#d8982c", "#e2a436")[(i + j) % 2], 6, 6)
    for x, z, r in ((-5.0, 6.4, 0.30), (-4.0, 7.0, 0.20), (5.0, 6.4, 0.30), (6.2, 5.5, 0.24), (-6.2, 5.5, 0.16)):
        c.tube([(x, 0, z), (x, 12, z)], r, "#b8772c", 8, caps=False)
        for y in (3.0, 9.0):
            c.tube([(x, y - 0.18, z), (x, y + 0.18, z)], r * 1.4, "#e0a048", 8)
    for y in (3.0, 9.0):  # lamps
        c.stick((0, y, 8.3), (0, y, 7.5), 0.08, "#5a6470", 6)
        c.lathe([(1.0, 6.95), (0.95, 7.05), (0.3, 7.5), (0.0, 7.55)], "#7c8a98", 14, caps=False)
        c.ball((0, y, 7.0), (0.55, 0.55, 0.36), "#fff6c8", 12, 6, kind="glow")
        c.faces[:] = c.faces
    fix = [f for f in c.faces if f[3] == "soft"]
    del fix
    for s, y, k in ((-1, 3.4, 1), (1, 3.4, 2), (-1, 9.4, 3), (1, 9.4, 4)):
        if not (b and k in (1, 4)):
            sea_window(c, s, y, 1.9, 1.35, k)
    for s in (-1, 1):  # pipes along the floor
        c.tube([(s * 7.0, 0, -1.9), (s * 7.0, 12, -1.9)], 0.36, "#b8772c", 8, caps=False)
        for y in (2.0, 8.0):
            c.tube([(s * 7.0, y, -1.9), (s * 7.0, y + 0.4, -1.9)], 0.5, "#e0a048", 8)
            c.on_wall(s, 6.55, y + 0.2, -0.9)
            c.stick((0, 0.2, -0.8), (0, 0.2, 0), 0.10, "#b8772c", 6)
            valve(c, 0.6)
            c.at()
    if b:
        for s, y in ((-1, 3.4), (1, 9.4)):  # gauges and levers
            c.on_wall(s, 7.7, y, 1.7)
            c.box((0, 0.1, 0), (3.0, 0.5, 2.6), "#6f8a96", 0.12, "#a4bcc6")
            for i in range(2):
                c.plate(disc(-0.75 + i * 1.5, 0.5, 0.52, 14), y=-0.18, color="#e0a048")
                c.plate(disc(-0.75 + i * 1.5, 0.5, 0.42, 14), y=-0.20, color="#fff8e4", kind="glow")
                c.box((-0.75 + i * 1.5, -0.22, 0.6), (0.06, 0.03, 0.36), "#d8402c", 0, turn=(0, 0.6 - i, 0))
            for i in range(5):
                c.ball((-1.1 + i * 0.55, -0.2, -0.5), 0.14, ("#ff5a4a", "#ffd24a", "#6ae07a", "#5ab4ff", "#ff9ad8")[i], 8, 5, kind="glow")
            c.at()
    c.box((0, 6.35, -1.9), (1.6, 0.8, 2.2), "#b8772c", 0.1)
    return c


def sub_gate():
    c = Room()
    c.inside = False
    hole = [(x, max(z, -1.9)) for x, z in disc(0, 2.4, 6.6, 28, TAU / 56)]
    c.block(disc(0, 2.0, 10.4, 30), 0.0, 1.8, "#e8ac2c", "#c88a1e", holes=[hole])
    for r0, r1, out, col in ((6.7, 7.7, 1.3, "#ffd25a"), (7.9, 10.0, 0.6, "#f4bc3a")):
        ring = [(x, z) for x, z in disc(0, 2.3, r1, 30)]
        c.wall(ring, -out, 0.0, "#c88a1e")
        inn = disc(0, 2.3, r0, 30)
        for k in range(30):
            m = (k + 1) % 30
            if ring[k][1] < -4.2:
                continue
            c.face([(inn[k][0], -out, inn[k][1]), (inn[m][0], -out, inn[m][1]), (ring[m][0], -out, ring[m][1]), (ring[k][0], -out, ring[k][1])], col, out=(0, -1, 0))
        c.wall(inn, -out, 0.0, "#c88a1e", True)
    for k in range(18):
        a = TAU * (k + 0.5) / 18
        c.ball((7.2 * math.cos(a), -1.3, 2.3 + 7.2 * math.sin(a)), (0.24, 0.16, 0.24), "#fff0b0", 8, 5)
        c.ball((9.4 * math.cos(a), -0.6, 2.3 + 9.4 * math.sin(a)), (0.2, 0.14, 0.2), "#ffe08a", 7, 4)
    c.box((0, 0, 12.4), (5.4, 2.4, 2.4), "#f4bc3a", 0.35, "#ffd87a")
    c.ball((0, 0, 13.4), (2.2, 1.1, 0.9), "#ffd25a", 12, 6, low=0.5)
    c.tube([(-0.9, 0, 13.8), (-0.9, 0, 16.2), (-0.9, -0.5, 16.7), (-0.9, -1.2, 16.7)], 0.34, "#8a97a4", 9, steps=3)
    c.ball((-0.9, -1.25, 16.7), (0.3, 0.12, 0.3), "#7fe9ff", 10, 6, kind="glow")
    c.m = Matrix.Translation((0.9, -1.25, 12.4))
    c.block(disc(0, 0, 0.75, 14), -0.15, 0.05, "#c88a1e", back=False)
    c.plate(disc(0, 0, 0.55, 14), y=-0.17, color="#7fe9ff", kind="glow")
    c.at()
    for s in (-1, 1):
        c.box((s * 6.2, 0.2, -7.0), (2.6, 2.6, 2.6), "#c88a1e", 0.3, "#f4bc3a")
        c.tube([(s * 9.0, -0.3, 7.6), (s * 10.6, -0.3, 8.6), (s * 11.4, -0.3, 6.4), (s * 10.6, -0.3, 4.2)], 0.42, "#d2922a", 9, steps=4)
    return c


def sub_lid():
    """The lid stands open on the right, only at the way in."""
    c = Room()
    c.inside = False
    c.m = Matrix.Translation((10.6, -0.7, 2.3)) @ Matrix.Rotation(-1.0, 4, "Z") @ Matrix.Translation((3.2, 0, 0))
    c.block(disc(0, 0, 3.3, 22), -0.35, 0.35, "#e8ac2c", "#c88a1e", bevel=0.14)
    c.block(disc(0, 0, 1.3, 16), -0.55, 0.55, "#ffd25a", "#c88a1e")
    c.plate(disc(0, 0, 0.95, 16), y=-0.57, color="#46b4e4", kind="glow")
    c.plate(disc(0, 0, 0.95, 16), y=0.57, color="#46b4e4", out=(0, 1, 0), kind="glow")
    c.at()
    return c


def big_valve():
    c = Room()
    c.at((0, 0, 0))
    valve(c, 1.0)
    return c


def reef():
    return {"Hall": sub_hall(False), "HallB": sub_hall(True), "Gate": sub_gate(), "Valve": big_valve(), "Lid": sub_lid()}, [
        ["Lid", 0, 0, 0, 0, "", 1.0],
        ["Valve", 0.01, -7.0, 5.2, 0, "spin", 1.0], ["Valve", 0.335, 7.0, 4.4, 0, "back", 1.0], ["Valve", 0.5, -7.0, 4.4, 0, "spin", 1.0], ["Valve", 0.67, 7.0, 4.4, 0, "back", 1.0]]


run({"mountain": mountain, "dino": dino, "space": space, "pirate": pirate, "reef": reef})
