"""The room of the ice house (docs/references/igloo_house.jpg): assets/models/house/room.glb and its measures in room.json. A dome of ice blocks cut open
in front, with a low wall there and a gap for the door. Nodes: Wall and Floor (with UV, for the patterns of tools/ui/make_patterns.py), Shell, Snow,
Ground, Window, Pane (the shader window_snow draws on it), Lantern (hangs from its origin). Run through tools/blender/build.sh."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from furniture_kit import *  # noqa: E402,F403

R, WALL, HIGH, BULGE = 5.0, 0.80, 4.75, 2.45  # inside: radius on the floor, height; how square the dome is
CUT = 0.45  # z of the front of the arch
LOW = 0.66  # height of the low wall in front
DOOR = (math.radians(31), math.radians(50))  # from the front (+z) to the right (+x)
TILE = 4.6  # metres of one pattern
WINDOW = (-0.42, 2.50, 0.86)  # angle from the back (- = left), height, radius of the glass
LANTERN = (0.95, 4.35, -2.0)
JOINT = "#5f97c0"


def g(x, y, z):
    """From the axes of the game."""
    return (x, -z, y)


def radius(h, out=0.0):
    """Of the dome at a height."""
    top = HIGH + out
    return (R + out) * max(0.0, 1 - min(1.0, max(0.0, h) / top) ** BULGE) ** (1 / BULGE)


def arc(n=240):
    """(length from the floor, height) along the wall."""
    out, last = [(0.0, 0.0)], (R, 0.0)
    for k in range(1, n + 1):
        t = math.pi / 2 * k / n
        h = HIGH * math.sin(t) ** (2 / BULGE)
        p = (radius(h), h)
        out.append((out[-1][0] + math.dist(p, last), h))
        last = p
    return out


ARC = arc()


def block(section, places, bevel=0.085, number=0):
    """A block between two ends; section = the corners of an end as (point, bright side?) - the side goes from this corner to the next one,
    places = two functions that put a point of the section into the room."""
    n = len(section)
    v = [place_(q) for place_ in places for q, _bright in section]
    f = [list(range(n)), list(range(n, 2 * n))[::-1]] + [[k, n + k, n + (k + 1) % n, (k + 1) % n] for k in range(n)]
    kinds = [False, False] + [bright for _q, bright in section]
    o = mesh_of("block", v, shapes._outwards(v, f), material("blocks", "#ffffff", 0.35))
    layer = o.data.uv_layers["UVMap"]
    for p, bright in zip(o.data.polygons, kinds):  # every side shows one quarter of the picture
        u0, v0 = 0.5 * ((number + p.index) % 2), 0.5 if bright else 0.0
        m = p.loop_total
        corners = [(0, 0), (1, 0), (1, 1), (0, 1)] if m == 4 else [(0.5 + 0.5 * math.cos(2 * math.pi * k / m), 0.5 + 0.5 * math.sin(2 * math.pi * k / m)) for k in range(m)]
        for k, loop in enumerate(p.loop_indices):
            a, b = corners[k]
            if m == 4 and p.index > 1:  # along the block is always across the picture
                a, b = b, 1 - a
            layer.data[loop].uv = (u0 + 0.5 * (0.02 + 0.96 * a), v0 + 0.5 * (0.02 + 0.96 * b))
    return finish(o, bevel, 3, None, 60)


# --- the wall and the floor ---

def wall():
    n, m = 64, 18
    end = math.asin(CUT / R)
    a0, a1 = -math.pi / 2 - end, math.pi / 2 + end  # from the back
    long = ARC[-1][0]
    v, uv, f = [], [], []
    top = 0.97
    for j in range(m + 1):
        s = long * top * j / m
        h = float(np.interp(s, [p[0] for p in ARC], [p[1] for p in ARC]))
        r = radius(h)
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            z = -r * math.cos(a)
            x = r * math.sin(a)
            if z > CUT - 0.02:
                z = CUT - 0.02
            v.append(g(x, h, z))
            uv.append((a * R / TILE, s / TILE))
    for j in range(m):
        for i in range(n):
            k = j * (n + 1) + i
            f.append((k + n + 1, k + n + 2, k + 1, k))
    o = mesh_of("Wall", v, f, material("wall", "#ffffff", 0.75), uv)
    if o.data.polygons[n * 3 + n // 2].normal.y > 0:  # it looks into the room
        o.data.flip_normals()
    layer = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")  # shade under the roof, at the sides and in the corner by the floor
    for loop in o.data.loops:
        p = o.data.vertices[loop.vertex_index].co
        side = abs(math.atan2(p.x, p.y))
        k = 1 - 0.28 * min(1.0, max(0.0, p.z - 1.2) / 3.0) - 0.16 * max(0.0, side - 0.5) - 0.16 * max(0.0, 1 - p.z / 0.35) - (0.06 if p.x < 0 else 0)
        layer.data[loop.index].color = (*(np.array(linear("#ffffff")) * k * (np.array((0.88, 0.95, 1.0)) * (1 - k) + k)), 1.0)
    return o


def floor():
    v, uv, f = [g(0, 0, 0)], [(0, 0)], []
    n = 72
    for k in range(n):
        a = 2 * math.pi * k / n
        v.append(g((R + 0.12) * math.sin(a), 0, (R + 0.12) * math.cos(a)))
        f.append((0, k + 1, (k + 1) % n + 1))
    base = len(v)
    s = 8
    for k in range(s + 1):  # the doorstep
        a = DOOR[0] - 0.02 + (DOOR[1] - DOOR[0] + 0.04) * k / s
        for r in (R, R + WALL + 0.10):
            v.append(g(r * math.sin(a), 0, r * math.cos(a)))
    for k in range(s):
        f.append((base + 2 * k, base + 2 * k + 1, base + 2 * k + 3, base + 2 * k + 2))
    c, q = math.cos(math.radians(38)), math.sin(math.radians(38))  # the boards run across, like in the picture
    uv = [((x * c - y * q) / TILE, (x * q + y * c) / TILE) for x, y, _z in v]
    o = mesh_of("Floor", v, f, material("floor", "#ffffff", 0.7), uv)
    for p in o.data.polygons:
        if p.normal.z < 0:
            p.flip()
    return o


# --- blocks ---

def rim(t, out):
    """The arch: t = 0 (left, on the floor) .. pi (right), out = how far outside the wall; x and height."""
    h = (HIGH + out) * abs(math.sin(t)) ** (2 / BULGE)
    r = radius(h, out)
    x = math.sqrt(max(0.0, r * r - CUT * CUT)) if r > CUT else 0.0
    return (-x if t < math.pi / 2 else x), h


def whole(name, parts):
    """Blocks with their picture and painted joints in one node."""
    for o in parts:
        if "Color" not in o.data.color_attributes:
            layer = o.data.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
            for loop in o.data.loops:  # a little shade where the snow and the floor begin
                k = 0.80 + 0.20 * min(1.0, max(0.0, o.data.vertices[loop.vertex_index].co.z / 0.45)) if name == "Shell" else 1.0
                layer.data[loop.index].color = (k * k, k, k, 1.0)
        o.data.use_auto_smooth = True
        o.data.calc_normals_split()
        o.data.normals_split_custom_set([tuple(loop.normal) for loop in o.data.loops])
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].name = parts[0].data.name = name
    parts[0].data.auto_smooth_angle = math.pi
    return parts[0]


def shell():
    parts = []
    # points of the arch at even distances
    ts = np.linspace(0, math.pi, 2001)
    pts = np.array([rim(t, WALL / 2) for t in ts])
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    count = 17
    gap = 0.010
    section = (((0.0, CUT - 0.05), False), ((0.36, CUT + 0.06), True), ((0.74, CUT - 0.28), True), ((WALL, CUT - 1.05), False), ((0.0, CUT - 1.05), False))
    for k in range(count):
        ends = []
        for s in (way[-1] * k / count + gap, way[-1] * (k + 1) / count - gap):
            t = np.interp(s, way, ts)

            def put(q, t=t):
                x, h = rim(t, q[0])
                return g(x, h - 0.10 * (CUT - q[1]) * h / HIGH, q[1])
            ends.append(put)
        parts.append(block(section, ends, 0.075, k))
    # behind the joints
    steps = 40
    def under(u, v):
        t = math.pi * u
        k = v * 2
        out, z = ((0.05, CUT - 0.12), (0.62, CUT - 0.30), (WALL - 0.09, CUT - 1.0))[int(k + 0.01)]
        x, h = rim(t, out)
        return g(x, h - 0.10 * (CUT - z) * h / HIGH, z)
    o = sheet("joint", under, steps, 2, look(JOINT))
    if sum(p.normal.y for p in o.data.polygons[:steps]) > 0:
        o.data.flip_normals()
    parts.append(dye(o))
    # the low wall in front
    edge = math.pi / 2 - math.asin(CUT / (R + WALL / 2))  # the arch stands there
    for a0, a1, n in ((-edge + 0.015, DOOR[0], 9), (DOOR[1], edge - 0.015, 2)):
        for k in range(n):
            b0, b1 = a0 + (a1 - a0) * k / n + 0.004, a0 + (a1 - a0) * (k + 1) / n - 0.004
            high = LOW * (1.0 + (0.45 if (k == 0 and n > 2) or (k == 1 and n == 2) else 0.12 if k == 1 and n > 2 else 0.0))
            section = (((R, -0.15), False), ((R + WALL, -0.15), False), ((R + WALL, high - 0.10), True), ((R + WALL - 0.12, high), True), ((R, high), False))
            parts.append(block(section, [lambda q, b=b: g(q[0] * math.sin(b), q[1], q[0] * math.cos(b)) for b in (b0, b1)], 0.07, k))
        for r in (R + 0.09, R + WALL - 0.11):
            def strip(u, v, r=r, a0=a0, a1=a1):
                a = a0 + 0.02 + (a1 - a0 - 0.04) * u
                return g(r * math.sin(a), -0.1 + (LOW * 0.76 + 0.1) * v, r * math.cos(a))
            o = sheet("joint", strip, 24, 1, look(JOINT), both=True)
            parts.append(dye(o))
    return whole("Shell", parts)


def window():
    a, h, r = WINDOW
    parts = []
    n = 9
    for k in range(n):
        b0, b1 = 2 * math.pi * (k + 0.5) / n + 0.015, 2 * math.pi * (k + 1.5) / n - 0.015
        for i in range(1):
            m = [((r + 0.30) * math.sin((b0 + b1) / 2), (r + 0.30) * math.cos((b0 + b1) / 2)), (r * math.sin((b0 + b1) / 2), r * math.cos((b0 + b1) / 2))]
            v = []
            for y in (0.75, -0.20):  # a bent block: six corners in front and six behind
                v += [(q * math.sin(b), y, q * math.cos(b)) for b, q in ((b0, r), (b0, r + 0.30))] + [(m[0][0], y, m[0][1])]
                v += [(q * math.sin(b), y, q * math.cos(b)) for b, q in ((b1, r + 0.30), (b1, r))] + [(m[1][0], y, m[1][1])]
            f = [[0, 1, 2, 5], [5, 2, 3, 4], [6, 7, 8, 11], [11, 8, 9, 10], [0, 1, 7, 6], [1, 2, 8, 7], [2, 3, 9, 8], [3, 4, 10, 9], [4, 5, 11, 10], [5, 0, 6, 11]]
            o = mesh_of("block", v, f, material("blocks", "#ffffff", 0.35))
            bpy.ops.object.select_all(action="DESELECT")
            bpy.context.view_layer.objects.active = o
            o.select_set(True)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.normals_make_consistent(inside=False)
            bpy.ops.object.mode_set(mode="OBJECT")
            finish(o, 0.05, 2, None, 60)
            layer = o.data.uv_layers["UVMap"]
            for loop in o.data.loops:
                p = o.data.vertices[loop.vertex_index].co
                b = (math.atan2(p.x, p.z) - b0) % (2 * math.pi) / (b1 - b0)
                out = (math.hypot(p.x, p.z) - r) / 0.30 if p.y < 0 else 0.0
                layer.data[loop.index].uv = (0.5 * (k % 2) + 0.5 * min(max(b if b < 3 else 0.0, 0.02), 0.98), 0.5 + 0.5 * min(max(out, 0.02), 0.98))
            parts.append(o)
    parts.append(dye(ring((0, 0.0, 0), r + 0.15, 0.10, JOINT, count=32, flat="y")))
    frame = whole("Window", parts)
    pane = mesh_of("Pane", [((r + 0.05) * math.sin(b), -0.10, (r + 0.05) * math.cos(b)) for b in np.linspace(0, 2 * math.pi, 32, endpoint=False)], [tuple(range(32))],
                   material("pane", "#ffffff"), [(0.5 + 0.5 * math.sin(b), 0.5 + 0.5 * math.cos(b)) for b in np.linspace(0, 2 * math.pi, 32, endpoint=False)])
    if pane.data.polygons[0].normal.y > 0:
        pane.data.flip_normals()
    pane.parent = frame
    q = radius(h) - 0.26
    lean = 0.62 * math.atan2(radius(h - 0.3) - radius(h + 0.3), 0.6)  # not as much as the wall: a rounder window
    frame.location = g(q * math.sin(a), h, -q * math.cos(a))
    frame.rotation_euler = (lean, 0, -a)
    return frame


ROPE = 0.95


def lantern():
    x, y, z = LANTERN
    brown, dark, glow = "#b97a3c", "#94592a", "#ffd77a"
    long = ROPE
    parts = [wooden(stick((0, 0, 0.6), (0, 0, -long), 0.026, "#8b5a30", around=7), "x"),
             ring((0, 0, -long - 0.10), 0.115, 0.026, BRASS, "soft", 16, 6, "y")]
    b = -long - 0.95  # the bottom of the lantern
    parts.append(turned([(0.23, 0.0), (0.26, 0.03), (0.26, 0.08), (0.20, 0.12)], (0, 0, b), brown, around=16))
    parts.append(turned([(0.20, 0.0), (0.27, 0.03), (0.22, 0.10), (0.10, 0.22), (0.085, 0.27), (0.05, 0.30)], (0, 0, b + 0.50), brown, around=16))
    parts.append(ball((0, 0, b + 0.83), (0.09, 0.09, 0.05), dark))
    glass = turned([(0.17, 0.0), (0.205, 0.10), (0.21, 0.20), (0.17, 0.39)], (0, 0, b + 0.12), glow, "glow", 16)
    parts.append(dye(glass, lambda p, n, c: mix("#fff6d2", "#ffbf55", 1.35 * abs((p.z - b - 0.30) / 0.2) ** 1.5)))
    for k in range(4):
        for s in (-1, 1):  # crossed wires
            t = 2 * math.pi * k / 4
            parts.append(rope([(0.218 * math.sin(t + s * q), -0.218 * math.cos(t + s * q), b + 0.13 + 0.37 * (q + 0.62) / 1.24) for q in np.linspace(-0.62, 0.62, 5)], 0.012, dark, around=5, steps=1))
    o = made("Lantern", parts)
    o.location = g(x, y, z)
    return o


def drift(x, z, wide, deep, high, seed=0.0, around=26, rings=6):
    def point(u, v):
        a = 2 * math.pi * u
        r = 1 + 0.07 * math.sin(3 * a + seed) + 0.06 * math.sin(5 * a + 2 * seed)
        k = 1 - v
        return g(x + wide * r * k * math.cos(a), -0.04 + high * (1 - k ** 2.2) ** 1.2, z + deep * r * k * math.sin(a))
    o = sheet("drift", point, around, rings, look("#f7fbfe"), closed=True)
    if sum(p.normal.z for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix("#fbfdff", "#dbe8f3", min(1.0, max(0.0, 1.0 - 1.9 * (p.z + 0.04) / high) ** 1.3 + 0.35 * max(0.0, n.x))))


def snow():
    return made("Snow", [drift(-6.3, 0.9, 1.35, 1.1, 0.85, 0.4), drift(-5.5, 2.75, 1.3, 0.85, 0.62, 2.0), drift(-4.35, 4.35, 1.25, 0.7, 0.36, 3.1),
                         drift(6.35, 0.9, 1.35, 1.1, 0.95, 1.2), drift(5.9, 2.5, 1.2, 0.8, 0.40, 4.0), drift(3.0, 5.7, 1.0, 0.45, 0.16, 5.0)])


def ground():
    """The snow around, in the colour of the sky; darker by the wall. It has its own light, so its far edge is not to be seen."""
    n = 48
    rings_ = ((5.2, "#b4cbe2"), (6.05, "#b9cfe5"), (6.6, "#cbdcec"), (7.6, "#d8e5f1"), (9.5, "#dbe8f3"), (60, "#dbe8f3"))
    v, f = [], []
    for r, _c in rings_:
        v += [g(r * math.sin(2 * math.pi * k / n) * 1.03, -0.05, r * math.cos(2 * math.pi * k / n)) for k in range(n)]
    for j in range(len(rings_) - 1):
        f += [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for k in range(n)]
    o = mesh_of("Ground", v, f, look("#dbe8f3", "glow"))
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    at = [(r, c) for r, c in rings_]
    return dye(o, lambda p, n_, c: mix(min(at, key=lambda q: abs(q[0] - math.hypot(p.x / 1.03, p.y)))[1], "#ffffff", 0.0))


reset()
made_floor = floor()
wall()
shell()
window()
lantern()
snow()
ground()
os.makedirs(os.path.join(shapes.OUT, "house"), exist_ok=True)
export("house/room")
heights = [round(0.25 * k, 2) for k in range(16)]
with open(os.path.join(shapes.OUT, "house/room.json"), "w") as file:
    json.dump({"radius": R, "wall": WALL, "low": LOW, "door": [round(a, 4) for a in DOOR], "window": list(WINDOW), "lantern": [*LANTERN, ROPE + 0.65],
               "step": 0.25, "wide": [round(radius(h), 3) for h in heights]}, file)
print("model house/room.json: %d heights" % len(heights))
