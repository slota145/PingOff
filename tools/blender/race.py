"""Things of the belly race (assets/models/slide/race.glb, docs/references/race_things.jpg and race_powers.jpg): every object is one mesh.
tools/blender/build.sh race.py. They look to -Y, the penguins slide towards +Y; metres. The ice of the race is 9.2 m wide, the gates are open for 10.6 m.
In the middle of the thing is the origin of Gift, GreatBall and Snowball; the root of the wing that of WingLeft and WingRight; all others stand on the ground."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import furniture_kit  # noqa: E402
import shapes  # noqa: E402
from arena import ROPE, SNOW, TAU, WOOD, WOOD_DARK, WOOD_LIGHT, smooth  # noqa: E402
from battle_props import unit  # noqa: E402
from furniture_kit import ball, blob, board, box, dye, look, made, mesh_of, mix, place, ring, rope, sheet, slab, stick, turned, wooden  # noqa: E402

BLUE, ORANGE, RED, YELLOW = "#3f8fdc", "#ff8a35", "#ea4b48", "#ffc93c"
ICE, DEEP, ICE_DARK, ICE_LIGHT = "#86cdee", "#62b7e2", "#3f97cc", "#d3f1fc"
SHADE = "#8fbbe3"            # snow away from the light
BLACK, WHITE, COAL = "#2f323c", "#fbfcff", "#2b2c38"
HALF, HIGH = 5.3, 4.6        # the opening of both gates


# --- pieces ---

def snow_shade(low, high, more=0.0):
    """Snow: white above, blue below."""
    return lambda p, n, c: mix(c, SHADE, more + 0.72 * (1 - smooth(low, high, p.z)) + 0.30 * max(0.0, 0.45 - n.z) + 0.16 * max(0.0, n.x))


def block(at, size, color=ICE, turn=(0, 0, 0), bevel=0.10, light=0.0):
    """A block of glossy ice with light edges; light = 1: it is full of snow."""
    o = box((0, 0, 0), size, color, "shine", bevel, segments=1)
    shift = random.uniform(-0.15, 0.15)

    def shade(p, n, c):
        k = p.z / size[2] + 0.5
        c = mix(mix(c, ICE_DARK, 0.60 * (1 - k) ** 2 + shift + 0.25 * max(0.0, n.x)), ICE_LIGHT, 0.50 * k * k + shift)
        return mix(c, "#d9ebf9", light)
    # big faces stay flat, the edges between them shine
    me = o.data
    big = {}
    for f in me.polygons:
        for k in f.vertices:
            if k not in big or f.area > big[k][0]:
                big[k] = (f.area, tuple(f.normal))
    me.normals_split_custom_set_from_vertices([big[k][1] for k in range(len(me.vertices))])
    dye(o, shade)
    layer = me.color_attributes["Color"]
    for f in me.polygons:
        if max(abs(q) for q in f.normal) < 0.95:
            for k in f.loop_indices:
                layer.data[k].color = (*mix(np.array(layer.data[k].color[:3]), "#f4fcff", 0.75), 1.0)
    return place(o, at, turn)


def snow(at, wide, deep, thick=0.22, drop=0.25, around=28, waves=5, seed=0.0, flat=False, turn=0.0, corner=0.32):
    """A blanket of snow on something square: at = the middle of the top that it covers; its edge hangs down in soft tongues. flat = one can stand on it."""
    profile = [(0.0, 1.0), (0.80, 1.0), (0.97, 0.80), (1.05, 0.28), (1.03, -0.6), (0.94, -0.7)] if flat else [(0.0, 1.0), (0.55, 0.96), (0.90, 0.68), (1.05, 0.15), (1.03, -0.6), (0.94, -0.7)]

    def point(u, v):
        r, h = profile[round(v * 5)]
        a = TAU * u + 0.001
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** (2 / corner / 2) + abs(s) ** (2 / corner / 2)) ** -corner if corner < 1 else 1.0
        x, y = q * c * r * wide / 2, q * s * r * deep / 2
        if h < 0:
            z = -drop * (0.45 + 0.55 * math.sin(waves * a + seed) + 0.25 * math.sin((waves * 2 - 1) * a + seed * 2)) * (-h / 0.7) - 0.03
        else:
            z = h * thick
        return x, y, z
    o = sheet("snow", point, around, 5, look(SNOW), closed=True)
    if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    dye(o, lambda p, n, c: mix(mix(c, SHADE, 0.75 * smooth(thick * 0.6, -drop, p.z)), SHADE, 0.45 * max(0.0, 0.5 - n.z)))
    return place(o, at, (0, 0, turn))


def heap(x, y, rx, ry, high, around=10):
    """Snow lying on the ground."""
    return dye(blob("heap", (rx, ry, high), (x, y, 0), look(SNOW), around=around, rings=5), snow_shade(-0.05, high * 0.9))


def drift(x, y, wide, deep, high, seed=0.0, around=26, corner=0.5, lobes=5, wave=0.08):
    """A flat field of snow with a soft wavy edge."""
    profile = [(0.0, 1.0), (0.72, 1.0), (0.90, 0.75), (1.0, 0.12), (1.0, -0.4)]

    def point(u, v):
        r, h = profile[round(v * 4)]
        a = TAU * u
        c, s = math.cos(a), math.sin(a)
        q = (abs(c) ** (1 / corner) + abs(s) ** (1 / corner)) ** -corner * (1 + wave * math.sin(lobes * a + seed))
        return x + q * c * r * wide / 2, y + q * s * r * deep / 2, h * high
    o = sheet("drift", point, around, 4, look(SNOW), closed=True)
    if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    return dye(o, lambda p, n, c: mix(c, SHADE, 0.65 * smooth(high, 0.0, p.z)))


def icicle(at, long, r=0.07):
    x, y, z = at
    o = stick((x, y, z + 0.05), (x, y, z - long), r, "#d5f2fc", "shine", 5, r * 0.12)
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return dye(o, lambda p, n, c: mix(c, ICE_DARK, 0.45 * max(0.0, n.x)))


def pennants(line, colors, count, size=0.42, y=-0.04, first=0, turned_=0.0):
    """A rope through the points with little flags below it, seen from both sides."""
    parts = [rope(line, 0.032, "#a9764a", around=4, steps=2)]
    pts = np.array(line, float)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    for i in range(count):
        s = way[-1] * (i + 0.65) / (count + 0.3)
        a, b = (np.array([np.interp(q, way, pts[:, k]) for k in range(3)]) for q in (s - size * 0.40, s + size * 0.40))
        tip = (a + b) / 2 + (0, 0, -size)
        for v in ((a, tip, b), (b, tip, a)):
            o = mesh_of("flag", [tuple(p + (0, y, 0)) for p in v], [(0, 1, 2)], look(colors[(i + first) % len(colors)]))
            parts.append(dye(o, lambda p, n, c, top=max(a[2], b[2]): mix(c, "#ffffff", 0.22 * smooth(top - size, top, p.z))))
    return parts


def peg(x, y, tall=0.35):
    return [wooden(stick((x, y, -0.1), (x, y, tall), 0.09, WOOD, around=7), "z"), ball((x, y, tall), 0.12, WOOD_LIGHT, around=7, rings=4)]


def chequered(point, nu, nv, two=False, odd=0):
    """A chequered field: point(u, v); every square has four points of its own."""
    v, f = [], []
    for i in range(nu):
        for j in range(nv):
            f.append([len(v) + k for k in range(4)])
            v += [tuple(point((i + a) / nu, (j + b) / nv)) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    objects = []
    for turn in ((False, True) if two else (False,)):
        o = mesh_of("chequer", v, [q[::-1] if turn else q for q in f], look(WHITE))
        me = o.data
        layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
        for n, p in enumerate(me.polygons):
            dark = (n // nv + n % nv + odd) % 2
            for k in p.loop_indices:
                layer.data[k].color = (*mix(BLACK if dark else WHITE, "#7d8796" if dark else "#c6d6ea", 0.35 * (0.5 - 0.5 * me.loops[k].vertex_index % 4 / 3)), 1.0)
        me.materials.clear()
        me.materials.append(furniture_kit._paint("soft"))
        objects.append(o)
    return objects


def banner(at, wide, high, color=None, lean=0.0, nx=5, back=1):
    """A waving flag beside its pole; without a colour it is chequered. back = -1: it flies to -X."""
    def point(u, v):
        x = u * wide
        return at[0] + back * x + lean * v * high, at[1] + 0.16 * high * math.sin(5 * u) * u ** 0.5, at[2] + v * high * (1 - 0.06 * u) + 0.10 * high * math.sin(4.5 * u + 0.6)
    if color is None:
        return chequered(point, 6, 4, True)
    parts = []
    for turn in (False, True):
        o = sheet("cloth", point, nx, 1, look(color))
        if turn:
            o.data.flip_normals()
        parts.append(dye(o, lambda p, n, c: mix(mix(c, "#ffffff", 0.25 * max(0.0, n.x)), "#23406a", 0.25 * max(0.0, -n.x))))
    return parts


# --- the present ---

def gift():
    r = 0.47
    parts = []
    # the gold fish in it looks to the right
    body = blob("body", (0.29, 0.115, 0.185), (0, 0, 0), look("#ffc02a", "shine"), around=12, rings=8)
    fish = [dye(body, lambda p, n, c: mix(mix(c, "#fff0a0", 0.65 * max(0.0, n.z)), "#e08a12", 0.55 * max(0.0, -n.z) + 0.35 * (0.5 + 0.5 * math.sin(26 * p.x)) * smooth(0.12, 0.0, p.x)))]
    for line in ([(-0.24, 0.0), (-0.34, -0.10), (-0.45, -0.15), (-0.41, 0.0), (-0.45, 0.16), (-0.34, 0.11)], [(0.10, 0.13), (0.02, 0.255), (-0.13, 0.225), (-0.12, 0.13)], [(-0.10, -0.12), (-0.12, -0.24), (0.00, -0.22), (0.05, -0.14)]):
        fish.append(dye(slab(line, -0.022, 0.022, "#ffb020", "shine"), lambda p, n, c: mix(c, "#d97f10", 0.45 * max(0.0, -n.z))))
    for y in (-1, 1):
        fish.append(ball((0.165, 0.082 * y, 0.045), (0.050, 0.030, 0.050), "#fff6d8", "shine", 8, 5))
        fish.append(ball((0.172, 0.102 * y, 0.045), (0.029, 0.020, 0.031), COAL, "shine", 7, 5))
    parts += [place(o, (0.02, 0, -0.02), (0, 0, 0.55)) for o in fish]
    ribbon = "#6cc3ef"

    def dyed(o):
        return dye(o, lambda p, n, c: mix(mix(c, "#e9fbff", 0.55 * max(0.0, n.z) + 0.25 * max(0.0, -n.x)), "#4a9fd4", 0.45 * max(0.0, -n.z) + 0.25 * max(0.0, n.x)))
    q = r + 0.022
    for flat in (0, 1):  # two bands round the box
        line = [(-q, -q * 0.93), (-q * 0.93, -q), (q * 0.93, -q), (q, -q * 0.93), (q, q * 0.93), (q * 0.93, q), (-q * 0.93, q), (-q, q * 0.93)]
        v = [(a * k, s * 0.082, b * k) for k in (1.0, 0.955) for s in (-1, 1) for a, b in line]
        f = []
        for i in range(8):
            j = (i + 1) % 8
            f += [(i, j, 8 + j, 8 + i), (24 + i, 24 + j, 16 + j, 16 + i), (8 + i, 8 + j, 24 + j, 24 + i), (16 + i, 16 + j, j, i)]
        o = mesh_of("band", v, shapes._outwards(v, [list(x) for x in f]), look(ribbon, "shine"))
        for p in o.data.polygons:
            p.use_smooth = False
        parts.append(place(dyed(o), turn=(0, 0, flat * math.pi / 2)))
    top = q + 0.01
    for s in (-1, 1):  # the bow
        pts = [(0.03, 0.03), (0.16, 0.17), (0.30, 0.245), (0.385, 0.20), (0.36, 0.09), (0.22, 0.035), (0.04, 0.01)]

        def loop(u, v, pts=pts, s=s):
            x, z = pts[round(u * 6)]
            w = (0.06, 0.09, 0.125, 0.135, 0.125, 0.09, 0.05)[round(u * 6)]
            return s * x, (v - 0.5) * 2 * w, top + z
        for turn in (0, 1):
            o = sheet("loop", loop, 6, 1, look(ribbon, "shine"))
            if turn:
                o.data.flip_normals()
            parts.append(dyed(o))

        def tail(u, v, s=s):
            return s * (0.03 + 0.30 * u), -0.05 - 0.26 * u + (v - 0.5) * (0.10 + 0.05 * u), top + 0.045 * math.sin(math.pi * u) + 0.012 + (-0.0 if u < 1 else 0.02)
        for turn in (0, 1):
            o = sheet("tail", tail, 3, 1, look(ribbon, "shine"))
            if (o.data.polygons[0].normal.z < 0) != bool(turn):
                o.data.flip_normals()
            parts.append(dyed(o))
    parts.append(dyed(ball((0, 0, top + 0.05), (0.075, 0.085, 0.065), ribbon, "shine", 8, 5)))
    parts.append(glass_box(r))
    made("Gift", parts)
    me = bpy.data.objects["Gift"].data
    slot = me.materials.find("gift_ice")
    layer = me.color_attributes["Color"]
    for p in me.polygons:   # how clear the ice is: clear in the middle, white at the edges
        if p.material_index == slot:
            for k in p.loop_indices:
                c = me.vertices[me.loops[k].vertex_index].co
                far = sorted(abs(x) for x in c)[1]
                layer.data[k].color = (*layer.data[k].color[:3], 0.21 if far < r * 0.85 else 0.40 if far < r * 0.95 else 0.85)


def glass_box(r):
    """Clear ice: every side has a clear middle, a milky border and white edges."""
    v, f = [], []
    for axis in range(3):
        for s in (-1, 1):
            base = len(v)
            for k in (0.80, 0.92):
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = [0.0] * 3
                    p[axis], p[(axis + 1) % 3], p[(axis + 2) % 3] = s * r, a * k * r, b * k * r
                    v.append(tuple(p))
            f.append([base + i for i in range(4)][::s])
            f += [[base + i, base + 4 + i, base + 4 + (i + 1) % 4, base + (i + 1) % 4][::s] for i in range(4)]
    pts = np.array(v)
    outer = [i for i in range(len(v)) if i % 8 >= 4]
    signs = {}
    for i in outer:
        signs.setdefault(tuple(np.sign(pts[i]).astype(int)), []).append(i)
    for key, tri in signs.items():
        f.append(tri)
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for sb in (-1, 1):
            for sc in (-1, 1):
                q = []
                for face, s in ((b, sb), (c, sc)):
                    ends = [i for i in outer if abs(abs(pts[i][face]) - r) < 1e-6 and np.sign(pts[i][b]) == sb and np.sign(pts[i][c]) == sc]
                    ends.sort(key=lambda i: pts[i][a])
                    q.append(ends)
                f.append([q[0][0], q[0][1], q[1][1], q[1][0]])
    for i, face in enumerate(f):  # outwards
        p = [pts[k] for k in face]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        if np.dot(n, sum(p)) < 0:
            f[i] = face[::-1]
    o = mesh_of("ice", v, f, look("#4fbdf2", "glass"))
    me = o.data
    normals = []
    for i in range(len(v)):
        n = [0.0] * 3
        k = i // 8
        n[k // 2] = -1.0 if k % 2 == 0 else 1.0
        normals.append(n)
    me.use_auto_smooth = True
    me.normals_split_custom_set_from_vertices(normals)
    dye(o, lambda p, n, c: mix(mix(c, "#2f97dc", 0.6 * smooth(0.3, -r, p.z)), "#ffffff", 0.85 * smooth(0.80, 0.95, sorted(abs(x) / r for x in p)[1])))
    mat = me.materials[0].copy()
    mat.name = "gift_ice"
    mat.blend_method = "BLEND"
    node = mat.node_tree.nodes["Principled BSDF"]
    source = next(n for n in mat.node_tree.nodes if n.type == "VERTEX_COLOR")
    mat.node_tree.links.new(source.outputs["Alpha"], node.inputs["Alpha"])
    me.materials[0] = mat
    return o


# --- gates ---

LAMPS = {"LampRed": (-1.75, "#ff3b3b", "#7c2a30"), "LampYellow": (0.0, "#ffc21f", "#7d6426"), "LampGreen": (1.75, "#35d04a", "#1f5f35")}
LAMP_Z, LAMP_Y, LAMP_R = 5.78, -0.78, 0.56


def start_gate():
    random.seed(3)
    parts = []
    for s in (-1, 1):
        x = s * (HALF + 0.72)
        parts += [heap(x + s * 0.35, -0.55, 1.05, 0.85, 0.42), heap(x + s * 0.55, 0.65, 1.0, 0.8, 0.36, 10), heap(x - s * 0.15, -0.95, 0.60, 0.4, 0.22, 10)]
        parts.append(block((x, 0, 0.62), (1.42, 1.42, 1.30), ICE, light=0.62))
        for i in range(2):
            parts.append(block((x + random.uniform(-0.03, 0.03), 0, 1.80 + 1.12 * i), (1.24, 1.24, 1.10), [DEEP, ICE][i], (0, 0, random.uniform(-0.04, 0.04))))
        parts.append(block((x, 0, 4.12), (1.44, 1.44, 1.24), ICE, light=0.70))
        parts.append(snow((x, 0, 4.72), 1.54, 1.54, 0.38, 0.40, 18, 4, s * 1.3))
        parts.append(block((s * 4.28, 0.05, 5.42), (2.20, 1.05, 1.10), ICE))
        parts.append(snow((s * 4.35, 0.05, 5.95), 2.55, 1.18, 0.30, 0.28, 18, 5, s * 0.7))
        for k, (dx, long) in enumerate(((3.35, 0.24), (3.62, 0.34), (4.9, 0.28))):
            parts.append(icicle((s * dx, -0.38, 4.93), long, 0.085 if k == 1 else 0.06))
        line = [(x + s * 0.72, -0.35, 4.1), (x + s * 1.05, -0.5, 2.75), (x + s * 1.75, -0.65, 1.35), (x + s * 2.9, -0.8, 0.42)]
        parts += pennants(line, (BLUE, ORANGE), 5, 0.52, first=s > 0) + peg(x + s * 2.95, -0.8, 0.42)
    parts.append(block((0, 0, 5.72), (6.30, 1.36, 1.72), ICE, bevel=0.16))
    parts.append(block((0, -0.66, LAMP_Z), (5.75, 0.16, 1.42), ICE_LIGHT, bevel=0.07, light=0.25))
    parts.append(snow((0, 0, 6.55), 6.50, 1.55, 0.46, 0.34, 34, 8, 0.4, corner=0.22))
    for x, long in ((-2.6, 0.24), (-0.9, 0.16), (1.3, 0.22), (2.75, 0.18)):
        parts.append(icicle((x, -0.55, 4.88), long, 0.06))
    for x, _, dark in LAMPS.values():
        parts.append(place(turned([(LAMP_R + 0.17, 0.0), (LAMP_R + 0.17, 0.10), (LAMP_R + 0.10, 0.17), (LAMP_R - 0.02, 0.13), (LAMP_R - 0.06, 0.02)], (0, 0, 0), "#8d9db4", "shine", 14), (x, LAMP_Y + 0.02, LAMP_Z), (math.pi / 2, 0, 0)))
        o = place(ball((0, 0, 0), (LAMP_R, LAMP_R, 0.26), dark, "shine", 12, 5), (x, LAMP_Y - 0.03, LAMP_Z), (math.pi / 2, 0, 0))
        parts.append(dye(o, lambda p, n, c: mix(c, "#ffffff", 0.22 * max(0.0, n.z))))
    made("StartGate", parts)


def lamps():
    """Only the glass (materials lamp_red, lamp_yellow, lamp_green, they shine), a little bigger than the dark one of the gate: put it where the gate is."""
    for name, (x, color, _) in LAMPS.items():
        o = place(ball((0, 0, 0), (LAMP_R + 0.012, LAMP_R + 0.012, 0.29), color, "shine", 16, 8), (x, LAMP_Y - 0.03, LAMP_Z), (math.pi / 2, 0, 0))
        made(name, [o])
        me = bpy.data.objects[name].data
        mat = me.materials[0].copy()
        mat.name = "lamp_" + name[4:].lower()
        node = mat.node_tree.nodes["Principled BSDF"]
        for link in list(node.inputs["Base Color"].links):   # the import of Godot forgets painted points when something shines
            mat.node_tree.links.remove(link)
        node.inputs["Base Color"].default_value = (*shapes.linear(color), 1.0)
        node.inputs["Emission Color"].default_value = (*shapes.linear(color), 1.0)
        node.inputs["Emission Strength"].default_value = 0.45
        me.materials[0] = mat


def arch_line(s, inner=0.0):
    """The way round the gate, s = 0 (left foot) .. 1 (right foot): point and the direction outwards, measured from the inner edge."""
    legs = 1.7
    a, b = HALF + 0.05, HIGH + 1.15 - legs
    ts = np.linspace(math.pi, 0, 61)
    pts = [(-a, 0.0)] + [(a * math.cos(t), legs + b * math.sin(t)) for t in ts] + [(a, 0.0)]
    pts = np.array(pts)
    way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])

    def at(q):
        q = min(max(q, 0), 1) * way[-1]
        return np.array([np.interp(q, way, pts[:, 0]), np.interp(q, way, pts[:, 1])])
    p, d = at(s), at(s + 0.015) - at(s - 0.015)
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    p = p + n * inner
    return (p[0], p[1]), (n[0], n[1])


def finish():
    random.seed(9)
    parts = []
    thick, deep = 1.35, 1.20
    marks = [0.0, 0.08, 0.205, 0.30, 0.44, 0.56, 0.70, 0.795, 0.92, 1.0]
    for i, (s0, s1) in enumerate(zip(marks, marks[1:])):
        def face(kind, s0=s0, s1=s1, swell=0.0):
            def point(u, v):
                s = s0 + (s1 - s0) * u
                out, y = {"front": (v * thick, -deep / 2), "back": ((1 - v) * thick, deep / 2), "in": (0.0, deep / 2 - v * deep), "out": (thick, -deep / 2 + v * deep)}[kind]
                k = swell
                (x, z), _ = arch_line(s, out + (k if out > thick / 2 else -k))
                return x, y * (1 + 2 * k), z
            return point
        if i % 2 == 1:
            for kind, across in (("front", 3), ("back", 3), ("in", 3), ("out", 3)):
                parts += chequered(face(kind), 4, across, odd=kind in ("in", "out"))
        elif i in (0, 8):
            (x, z), _ = arch_line((s0 + s1) / 2, thick / 2)
            parts.append(block((x + math.copysign(0.13, x), 0, 0.60), (thick + 0.34, deep + 0.36, 1.36), ICE, light=0.55))
        else:   # ice that goes round the bend
            n = 4 if i != 4 else 3
            v, f = [], []
            rim = [(0.10, 0.0), (0.90, 0.0), (1.0, 0.08), (1.0, 0.92), (0.90, 1.0), (0.10, 1.0), (0.0, 0.92), (0.0, 0.08)]
            for j in range(n + 1):
                for a, b in rim:
                    (x, z), _ = arch_line(s0 + (s1 - s0) * j / n, -0.04 + a * (thick + 0.08))
                    v.append((x, (b - 0.5) * (deep + 0.10), z))
            for j in range(n):
                f += [[j * 8 + k, j * 8 + (k + 1) % 8, j * 8 + 8 + (k + 1) % 8, j * 8 + 8 + k] for k in range(8)]
            f += [list(range(8)), [n * 8 + k for k in reversed(range(8))]]
            o = mesh_of("ice", v, shapes._outwards(v, f), look([ICE, DEEP][i == 2 or i == 6], "shine"))
            o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(35)
            # stripes of light along it
            parts.append(dye(o, lambda p, n, c: mix(mix(c, ICE_LIGHT, 0.75 * max(0.0, math.sin(p.x * 2.1 + p.z * 1.3))), "#ffffff", 0.35 if 0.1 < abs(n.y) < 0.95 else 0.0)))
    # snow over the top of the arch: a thick blanket, tongues on both sides
    across = [(-0.62, -0.62), (-0.70, -0.30), (-0.66, 0.06), (-0.36, 0.30), (0.0, 0.40), (0.36, 0.30), (0.66, 0.06), (0.70, -0.30), (0.62, -0.62)]
    n = 26

    def blanket(u, v):
        s = 0.235 + 0.53 * u
        i, k = round(u * n), round(v * 8)
        y, h = across[k]
        end = min(i, n - i)
        if h < -0.2:
            h = -0.06 + (h + 0.10) * (0.62 + 0.45 * math.sin(i * 1.05) + 0.25 * math.sin(i * 2.3 + k)) * (0.55 if h > -0.5 else 1.0)
        h = h * min(1.0, 0.25 + end * 0.3) - (0.0 if end else 0.06)
        (x, z), _ = arch_line(s, thick + h)
        return x, y * deep / 1.12 * (1.0 if end else 0.92), z
    o = sheet("snow", blanket, n, 8, look(SNOW))
    if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, n, c: mix(mix(c, "#a9cdec", 0.9 * smooth(0.6, -0.5, n.z)), SHADE, 0.45 * max(0.0, abs(n.y) - 0.3))))
    for s in (-1, 1):
        x = s * (HALF + 0.62)
        parts += [heap(x + s * 0.35, -0.6, 1.1, 0.8, 0.40), heap(x + s * 0.5, 0.6, 1.0, 0.8, 0.36, 10), heap(x - s * 0.2, -0.9, 0.55, 0.4, 0.2, 10)]
        # the flags stand on the shoulders of the arch
        a, b = (s * 4.45, 0.0, 5.95), (s * 5.10, 0.0, 8.60)
        parts += [stick(a, b, 0.075, WOOD, around=6, end=0.06), ball(b, 0.12, WOOD_LIGHT, around=7, rings=5)]
        parts += banner((s * 4.74, 0, 7.05), 1.75, 1.25, lean=s * 0.245, back=s)
        line = [(x + s * 0.55, -0.45, 3.4), (x + s * 0.95, -0.55, 2.3), (x + s * 1.65, -0.7, 1.15), (x + s * 2.7, -0.85, 0.40)]
        parts += pennants(line, (YELLOW, RED, BLUE), 5, 0.48, first=s > 0) + peg(x + s * 2.75, -0.85, 0.40)
    # its flags hang above the way: nobody touches them
    line = [(q * 4.55, -deep / 2 - 0.18, 5.95 - 0.82 * (1 - q * q)) for q in np.linspace(-1, 1, 9)]
    parts += pennants(line, (YELLOW, RED, BLUE), 12, 0.52)
    made("Finish", parts)


# --- the winners ---

def podium():
    parts = [drift(0, 0.05, 5.4, 2.7, 0.13, 0.6, 30, 0.36, 7, 0.022)]
    for x, high, seed in ((0, 1.0, 0.4), (-1.5, 0.70, 1.7), (1.5, 0.45, 2.9)):
        o = box((0, 0, 0), (1.46 if x else 1.52, 1.50, high), "#e3effa", "soft", 0.06, segments=1)
        dye(o, lambda p, n, c: mix(mix(c, SHADE, 0.45 * smooth(high * 0.5, -high * 0.5, p.z)), "#7fb0dd", 0.35 * max(0.0, n.x - 0.2)))
        parts.append(place(o, (x, 0, high / 2 - 0.10)))
        parts.append(snow((x, 0, high - 0.13), 1.55 if x else 1.60, 1.60, 0.13, 0.20, 28, 5, seed, True, corner=0.22))
    for x, high in ((-1.5, 0.70), (1.5, 0.45)):
        z = high - 0.10
        parts += pennants([(x - 0.70, -0.86, z), (x - 0.25, -0.86, z - 0.05), (x + 0.25, -0.86, z - 0.05), (x + 0.70, -0.86, z)], (ORANGE, BLUE), 4, 0.27, -0.02)
    for x, y, r in ((-2.42, -0.55, 0.20), (2.42, -0.5, 0.20), (-0.72, -0.95, 0.15), (0.75, -0.98, 0.17)):
        parts.append(heap(x, y, r * 1.4, r, r * 0.8, 8))
    made("Podium", parts)


# --- powers ---

def slime():
    """Nearly flat: 2.4 m of green jelly on a little snow, bubbles in it."""
    n = 40

    def edge(a):
        return 1.0 + 0.15 * math.sin(5 * a + 0.5) + 0.06 * math.sin(3 * a + 2.0) + 0.03 * math.sin(8 * a)
    parts = []

    def pool(rows, mat, grow=0.0):
        def point(u, v):
            a = TAU * u
            r, z = rows[round(v * (len(rows) - 1))]
            q = (edge(a) + grow) * r
            return q * math.cos(a), q * math.sin(a), z
        o = sheet("pool", point, n, len(rows) - 1, mat, closed=True)
        if sum(p.normal.z * p.area for p in o.data.polygons) < 0:
            o.data.flip_normals()
        return o
    white = pool([(1.0, -0.01), (0.97, 0.018), (0.80, 0.024)], look(SNOW), 0.22)
    parts.append(dye(white, lambda p, n_, c: mix(c, "#c3dcf2", 0.8 if p.z < 0.0 else 0.0)))
    green = pool([(1.0, 0.0), (1.015, 0.035), (0.95, 0.070), (0.82, 0.062), (0.45, 0.058), (0.0, 0.062)], look("#6fdc3c", "shine"))

    def shade(p, n_, c):
        a, r = math.atan2(p.y, p.x), math.hypot(p.x, p.y)
        k = r / edge(a)
        c = mix("#a6f25a", c, smooth(0.0, 0.8, k))
        c = mix(c, "#b9fb7c", 0.8 * smooth(0.10, 0.02, abs(k - 0.95)))
        return mix(c, "#2f9e2b", 0.95 * smooth(0.99, 1.012, k))
    parts.append(dye(green, shade))
    for x, y, r in ((0.45, 0.30, 0.13), (-0.35, -0.42, 0.09), (0.62, -0.12, 0.07), (-0.55, 0.20, 0.06), (0.10, -0.62, 0.06)):
        o = blob("bubble", (r, r, r * 0.62), (x, y, 0.055), look("#8cea52", "shine"), around=9, rings=6)
        parts.append(dye(o, lambda p, n_, c: mix(mix(c, "#e4ffc4", 0.9 * smooth(0.55, 0.95, n_.z * 0.8 - n_.x * 0.35 + 0.1)), "#3aa52e", 0.6 * smooth(0.45, 0.0, n_.z))))
    for x, y, r in ((1.20, -0.72, 0.13), (-1.22, -0.50, 0.09), (0.86, 1.02, 0.09)):
        o = blob("drop", (r * 1.4, r, 0.045), (x, y, 0.02), look("#6fdc3c", "shine"), around=10, rings=5)
        parts.append(dye(o, lambda p, n_, c: mix(mix(c, "#b9fb7c", 0.7 * max(0.0, n_.z)), "#2f9e2b", 0.7 * smooth(0.35, 0.0, n_.z))))
    # streaks of light
    for a0, a1, r, w in ((1.9, 2.9, 0.62, 0.055), (3.1, 3.35, 0.60, 0.045), (-1.2, -0.5, 0.60, 0.035)):
        def streak(u, v):
            a = a0 + (a1 - a0) * u
            q = r * edge(a) + (v - 0.5) * 2 * w * math.sin(math.pi * min(max(u, 0.04), 0.96)) ** 0.6
            return q * math.cos(a), q * math.sin(a), 0.072
        o = sheet("streak", streak, 7, 1, look("#ecffd2", "shine"))
        if o.data.polygons[3].normal.z < 0:
            o.data.flip_normals()
        parts.append(dye(o))
    made("Slime", parts)


def packed(name, r, around, rings, clods, seed, rough=0.075, waves_=(4.0, 9.0)):
    """A ball of pressed snow: soft bumps, blue hollows and clods that show how it rolls."""
    rnd = random.Random(seed)
    waves = [(unit([rnd.gauss(0, 1) for _ in range(3)]), rnd.uniform(*waves_), rnd.uniform(0, TAU)) for _ in range(6)]

    def bump(d):
        return sum(math.sin(k * float(np.dot(d, w)) + a) for w, k, a in waves) / 6
    o = blob("ball", (1, 1, 1), (0, 0, 0), look(SNOW), around=around, rings=rings)
    for p in o.data.vertices:
        d = unit(p.co)
        p.co = tuple(d * r * (0.975 + rough * bump(d)))
    o.data.update()
    parts = [dye(o, lambda p, n, c: mix(mix(c, SHADE, 0.05 + 0.60 * smooth(0.10, -0.40, bump(unit(p)))), SHADE, 0.30 * max(0.0, -p.z / r)))]
    for k in range(clods):
        d = unit([rnd.gauss(0, 1) for _ in range(3)])
        q = r * rnd.uniform(0.12, 0.20)
        turn = (rnd.uniform(0, 3), rnd.uniform(0, 3), 0)
        clod = place(ball((0, 0, 0), (q * 1.3, q, q * 0.7), SNOW, around=8, rings=5), tuple(d * r * 0.90), turn)
        parts.append(dye(clod, lambda p, n, c: mix(c, SHADE, 0.45 * smooth(0.08, 0.0, np.linalg.norm(p) / r - 0.955))))
    made(name, parts)


def great_ball():
    packed("GreatBall", 1.0, 22, 14, 9, 7)


def snowball():
    packed("Snowball", 0.28, 14, 10, 5, 4, 0.10, (3.0, 5.5))


# --- beside the track ---

def sign_snowman():
    parts = []
    for size, z, low, high in (((0.60, 0.57, 0.55), 0.50, 0.0, 0.8), ((0.42, 0.40, 0.385), 1.30, 0.9, 1.5)):
        parts.append(dye(blob("body", size, (0, 0, z), look(SNOW), around=16, rings=10), snow_shade(low, high)))
    for x, y, r in ((-0.40, -0.36, 0.17), (0.38, -0.38, 0.18), (0.5, 0.3, 0.17), (-0.5, 0.3, 0.17)):
        parts.append(heap(x, y, r * 1.2, r * 1.05, r * 0.95, 9))
    for x in (-1, 1):
        parts.append(ball((0.145 * x, -0.362, 1.375), (0.050, 0.030, 0.060), COAL, "shine", 9, 6))
        parts.append(ball((0.145 * x - 0.016, -0.389, 1.398), (0.016, 0.010, 0.018), "#ffffff", around=6, rings=4))
        parts.append(ball((0.255 * x, -0.312, 1.255), (0.058, 0.018, 0.036), "#ffc3c4", around=8, rings=4, rot=(0, 0, 0.6 * x)))
    nose = stick((0, -0.34, 1.285), (-0.05, -0.72, 1.255), 0.070, "#ff8a2a", around=8, end=0.012)
    parts.append(dye(nose, lambda p, n, c: mix(c, "#d9601a", 0.6 * max(0.0, -n.z))))
    for i in range(5):
        a = (i - 2) * 0.30
        parts.append(ball((0.52 * math.sin(a) * 0.72, -0.362 + 0.014 * (i - 2) ** 2, 1.130 + 0.020 * (i - 2) ** 2), (0.022, 0.018, 0.022), COAL, around=6, rings=4))
    for z, y in ((0.80, -0.475), (0.56, -0.575)):
        parts.append(ball((0, y, z), (0.050, 0.034, 0.050), COAL, "shine", 8, 5))
    # a knitted hat
    hat = turned([(0.425, 0.0), (0.42, 0.10), (0.37, 0.24), (0.25, 0.37), (0.09, 0.43)], (0, 0.02, 1.475), "#4a93d6", around=12, sharp=80)
    parts.append(dye(hat, lambda p, n, c: mix(mix(c, "#2f6fb4", 0.6 * (0.5 + 0.5 * math.cos(6 * math.atan2(p.y, p.x)))), "#8cc4f0", 0.4 * max(0.0, n.z))))
    band = turned([(0.415, 0.0), (0.460, 0.025), (0.460, 0.125), (0.405, 0.15)], (0, 0.02, 1.445), "#5aa3e2", around=16, sharp=80)
    parts.append(dye(band, lambda p, n, c: mix(c, "#3a7cc0", 0.6 * (0.5 + 0.5 * math.cos(8 * math.atan2(p.y, p.x))))))
    parts.append(dye(ball((0, 0.02, 1.98), 0.145, "#ffffff", around=9, rings=6), snow_shade(1.84, 2.0)))
    # arms of twigs, the right one holds the sign
    parts += [stick((-0.50, -0.05, 0.78), (-0.86, -0.12, 1.02), 0.042, WOOD_DARK, around=6, end=0.030)]
    parts += [stick((-0.84, -0.115, 1.005), (-0.84 + dx, -0.14, 1.005 + dz), 0.024, WOOD_DARK, around=5, end=0.014) for dx, dz in ((-0.18, 0.02), (-0.13, 0.17), (0.02, 0.19))]
    parts += [stick((0.50, -0.05, 0.78), (0.86, -0.22, 0.98), 0.042, WOOD_DARK, around=6, end=0.036)]
    parts += [ball((0.89, -0.245, 1.0), (0.085, 0.085, 0.075), WOOD_DARK, around=8, rings=5)]
    pole = wooden(stick((0.84, -0.24, 0.62), (1.02, -0.24, 2.36), 0.045, WOOD, around=7), "z")
    parts.append(pole)
    for r, y, color, kind in ((0.44, -0.30, "#c42f35", "shine"), (0.405, -0.326, "#ffffff", "shine"), (0.355, -0.338, "#ee4444", "shine")):
        pts = [(r * math.cos(TAU * (k + 0.5) / 8), r * math.sin(TAU * (k + 0.5) / 8)) for k in range(8)]
        deep = 0.055 if r > 0.42 else 0.02
        o = slab(pts, y, y + deep, color, kind)
        if color == "#ee4444":
            dye(o, lambda p, n, c: mix(mix(c, "#ff7a70", 0.6 * smooth(0.0, 0.5, p.z - p.x)), "#c9303a", 0.5 * smooth(0.1, -0.4, p.z - p.x)))
        parts.append(place(o, (0.985, 0, 2.02), (0, 0.10, 0)))
    parts.append(ball((1.035, -0.25, 2.44), (0.10, 0.09, 0.055), SNOW, around=8, rings=5))
    made("SignSnowman", parts)


def fan(x, y, z, k, turn, wave):
    """A tiny cheering penguin."""
    dark, parts = "#363a4c", []

    def coat(p, n, c):
        return mix(c, "#6a7190", 0.45 * max(0.0, n.z) + 0.25 * max(0.0, -n.x))
    parts.append(dye(blob("body", (0.25, 0.225, 0.34), (0, 0, 0.36), look(dark), around=9, rings=6), coat))
    parts.append(dye(blob("belly", (0.200, 0.10, 0.26), (0, -0.150, 0.33), look("#fdfaf4"), around=9, rings=5), lambda p, n, c: mix(c, "#c3d0e6", 0.6 * max(0.0, -n.z))))
    parts.append(dye(blob("head", (0.215, 0.200, 0.195), (0, -0.01, 0.75), look(dark), around=10, rings=6), coat))
    for s in (-1, 1):
        parts.append(ball((0.080 * s, -0.135, 0.74), (0.094, 0.082, 0.108), "#ffffff", around=7, rings=5))
        # happy closed eyes
        v = [(0.045, 0.748), (0.085, 0.782), (0.125, 0.748), (0.125, 0.768), (0.085, 0.806), (0.045, 0.768)]
        eye = mesh_of("eye", [(x * s, -0.224 + (x - 0.05) * 0.12, z) for x, z in v], [q[::s] for q in ((0, 1, 4, 5), (1, 2, 3, 4))], look(COAL))
        parts.append(eye)
        wing = blob("wing", (0.055, 0.080, 0.21), (0, 0, 0.17), look(dark), around=5, rings=4)
        parts.append(place(wing, (0.19 * s, 0, 0.50), (0, s * (0.95 + wave * s), 0)))
        parts.append(ball((0.105 * s, -0.17, 0.035), (0.085, 0.125, 0.040), "#ff9a2e", around=6, rings=3))
    parts.append(blob("beak", (0.058, 0.095, 0.044), (0, -0.235, 0.705), look("#ff9a2e"), taper=0.75, around=6, rings=4))
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Scale(k, 4)
    for o in parts:
        furniture_kit.soft(o)
        o.data.transform(m)
    return parts


def stand():
    """4 m wide, 2.6 m deep: three steps, a fence with snow, flags at the back."""
    random.seed(5)
    parts = [drift(0, 0, 4.9, 3.6, 0.16, 0.3, 28, 0.36, 7, 0.022)]
    half = 1.90
    steps = [(-0.62, 0.42), (0.10, 0.92), (0.82, 1.42)]   # middle, height
    for i, (y, z) in enumerate(steps):
        for k in range(2):
            parts.append(board((0, y - 0.18 + 0.36 * k, z), (2 * half - 0.12, 0.345, 0.09), ["#c08a55", "#b57e4a"][(i + k) % 2], bevel=0.0, seed=i * 2 + k))
        parts.append(board((0, y - 0.335, z - 0.27), (2 * half - 0.14, 0.05, 0.46), "#8f5c36", bevel=0.0, seed=i))
    parts.append(board((0, 1.22, 1.22), (2 * half, 0.09, 2.10), "#a8703f", bevel=0.0))
    # sides: boards standing side by side, higher at the back
    for s in (-1, 1):
        for k in range(6):
            y = -0.93 + 0.40 * k
            tall = 0.62 + 0.275 * k
            parts.append(board((s * half, y, tall / 2), (0.09, 0.385, tall), ["#a8703f", "#98633a"][k % 2], bevel=0.0, seed=k))
        rail = [(s * half, -1.18, 1.02), (s * half, 0.0, 1.78), (s * half, 1.22, 2.58)]
        for y, low, z in ((-1.18, 0.0, 1.02), (0.02, 0.95, 1.79), (1.22, 0.0, 2.58)):
            parts.append(wooden(stick((s * half, y, low), (s * half, y, z), 0.075, WOOD, around=6), "z"))
        parts.append(dye(rope([(a, b, c + 0.05) for a, b, c in rail], [0.10, 0.14, 0.11], SNOW, around=6, steps=2), lambda p, n, c: mix(c, SHADE, 0.75 * max(0.0, 0.35 - n.z))))
    # the fence in front
    for k in range(9):
        parts.append(board((-half + 0.21 + 0.4225 * k, -1.22, 0.33), (0.41, 0.09, 0.66), ["#a8703f", "#98633a", "#b57e4a"][k % 3], bevel=0.0, seed=k))
    parts.append(dye(rope([(x, -1.22 + 0.02 * math.sin(3 * x), 0.69 + 0.025 * math.sin(2.3 * x)) for x in np.linspace(-half - 0.1, half + 0.1, 8)], [0.09, 0.15, 0.115, 0.155, 0.12, 0.15, 0.12, 0.09], SNOW, around=6, steps=2), snow_shade(0.55, 0.80)))
    parts.append(dye(rope([(-half, 1.22, 2.30), (0, 1.22, 2.31), (half, 1.22, 2.30)], [0.10, 0.13, 0.10], SNOW, around=6, steps=3), snow_shade(2.15, 2.4)))
    for i in range(4):
        x = -1.80 + 1.20 * i
        parts += [stick((x, 1.24, 2.2), (x, 1.24, 3.50), 0.040, WOOD, around=4), ball((x, 1.24, 3.53), 0.070, WOOD_LIGHT, around=5, rings=4)]
        parts += banner((x + 0.03, 1.24, 3.06), 0.66, 0.38, (BLUE, ORANGE)[i % 2], nx=3)
    for x, i, turn, wave in ((-1.05, 0, 0.10, 0.1), (0.55, 0, -0.12, -0.15), (-0.45, 2, 0.05, -0.1), (1.05, 1, -0.15, 0.15)):
        parts += fan(x, steps[i][0] + 0.02, steps[i][1] + 0.045, 1.12, turn, wave)
    made("Stand", parts)


def cloud():
    """A grey cloud full of snow, 1.6 m wide, in a good mood."""
    puffs = [(0, 0.02, 0.56, 0.40, 16), (-0.37, 0.0, 0.44, 0.31, 13), (0.37, 0.0, 0.42, 0.30, 13), (-0.60, 0.02, 0.29, 0.21, 11), (0.60, 0.02, 0.29, 0.21, 11), (-0.19, -0.02, 0.26, 0.24, 11), (0.21, -0.02, 0.26, 0.24, 11)]

    def shade(p, n, c):
        c = mix("#7088ad", "#dbe5f3", smooth(0.02, 0.88, p.z + 0.20 * n.z))
        return mix(c, "#627a9f", 0.45 * max(0.0, -n.z))
    parts = []
    for x, y, z, r, n in puffs:
        parts.append(dye(blob("puff", (r, r * 0.80, r * 0.96), (x, y, z), look("#b4c4da"), around=n, rings=n * 5 // 8), shade))
    for s in (-1, 1):
        parts.append(ball((0.135 * s, -0.312, 0.575), (0.040, 0.028, 0.055), COAL, "shine", 8, 6, rot=(0, 0, 0.25 * s)))
        parts.append(ball((0.135 * s - 0.012, -0.339, 0.597), (0.013, 0.008, 0.016), "#ffffff", around=6, rings=4))
        parts.append(ball((0.235 * s, -0.276, 0.49), (0.055, 0.020, 0.032), "#f3b9c6", around=8, rings=4, rot=(0, 0, 0.35 * s)))
    parts.append(rope([(-0.07, -0.318, 0.505), (-0.035, -0.322, 0.478), (0.035, -0.322, 0.478), (0.07, -0.318, 0.505)], 0.013, COAL, around=5, steps=2))
    made("Cloud", parts)


def rocket():
    """0.8 m long, nose to +Y; it lies on the back of a penguin (z = 0), two straps go round the belly."""
    r, z = 0.15, 0.17
    hull = turned([(0.085, 0.0), (0.125, 0.05), (r, 0.18), (r * 0.98, 0.30), (0.118, 0.42)], (0, 0, 0), "#f8fafd", "shine", 16, 80)
    dye(hull, lambda p, n, c: mix(c, "#b7c4d8", 0.7 * max(0.0, -n.y)))
    nose = turned([(0.120, 0.415), (0.092, 0.50), (0.050, 0.575), (0.012, 0.625)], (0, 0, 0), "#ee4440", "shine", 16, 80)
    dye(nose, lambda p, n, c: mix(mix(c, "#ff8d80", 0.55 * max(0.0, n.y)), "#b8262e", 0.6 * max(0.0, -n.y)))
    ring_ = turned([(0.128, 0.40), (0.128, 0.425)], (0, 0, 0), "#b8262e", "shine", 16)
    tail = turned([(0.055, -0.07), (0.095, -0.055), (0.090, 0.01)], (0, 0, 0), "#66738a", "shine", 12)
    inside = turned([(0.050, -0.0705), (0.02, -0.071)], (0, 0, 0), "#ffb52e", "shine", 10)
    parts = [hull, nose, ring_, tail, inside]
    # the lathe stands on Z: lay it down so that +Z becomes +Y and +Y (up in the picture above) becomes +Z
    lay = Matrix.Translation((0, -0.29, z)) @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for i, a in enumerate((math.pi / 2, math.pi / 2 + 2.1, math.pi / 2 - 2.1)):
        fin = slab([(0.09, -0.06), (0.235, -0.14), (0.275, -0.06), (0.225, 0.06), (0.12, 0.20)], -0.020, 0.020, "#ee4440", "shine", bevel=0.012)
        dye(fin, lambda p, n, c: mix(c, "#b8262e", 0.45 * smooth(0.16, 0.06, p.x)))
        parts.append(place(fin, turn=(0, 0, a)))
    for o in parts:
        dye(o)
        o.data.transform(lay)
        o.data.flip_normals()   # the swap of two axes turns everything inside out
        o.data.update()
    window = [place(turned([(0.072, 0.0), (0.072, 0.02), (0.050, 0.028)], (0, 0, 0), "#ffc63a", "shine", 14), (0, -0.02, z + r - 0.012)), ball((0, -0.02, z + r + 0.008), (0.053, 0.053, 0.020), "#4fb2ee", "shine", 12, 5), ball((-0.017, 0.0, z + r + 0.023), (0.018, 0.011, 0.005), "#ffffff", "shine", 6, 4)]
    made("Rocket", parts + window)


def wings():
    """White feathers, 1.1 m each; the wing lies flat beside the penguin, the tips a bit up; the code beats it round Y."""
    def feather(root, way, long, wide, h, tone):
        d = unit(way)
        side = np.array((-d[1], d[0]))
        rows = [(0.0, 0.45), (0.60, 1.0), (0.88, 0.72), (1.0, 0.12)]
        v = []
        for t, w in rows:
            for q, up in ((-1, 0.0), (0, 0.030), (1, 0.0)):
                p = np.array(root) + d * long * t + side * q * w * wide / 2
                v.append((p[0], p[1], h(p[0], t) + up * w))
        low = [(x, y, z - (0.030 if i % 3 != 1 else 0.075)) for i, (x, y, z) in enumerate(v)]
        m = len(v)
        f = []
        for j in range(len(rows) - 1):
            for q in range(2):
                a = j * 3 + q
                f += [[a, a + 3, a + 4, a + 1], [m + a + 1, m + a + 4, m + a + 3, m + a]]
            f += [[j * 3, m + j * 3, m + j * 3 + 3, j * 3 + 3], [j * 3 + 2, j * 3 + 5, m + j * 3 + 5, m + j * 3 + 2]]
        e = m - 3
        f += [[e, m + e, m + e + 1, e + 1], [e + 1, m + e + 1, m + e + 2, e + 2]]   # its root is open: it hides under the next row
        v = v + low
        o = mesh_of("feather", v, shapes._outwards(v, f), look("#ffffff"))
        reach = np.array(root)

        def shade(p, n, c):
            t = float(np.dot(np.array((p.x, p.y)) - reach, d)) / long
            edge = abs(float(np.dot(np.array((p.x, p.y)) - reach, side))) / (wide / 2)
            c = mix(c, "#7fa8d6", tone + 0.65 * smooth(0.65, 0.15, t) + 0.32 * smooth(0.4, 1.0, edge))
            return mix(c, "#9dbbe0", 0.6 * max(0.0, -n.z))
        return dye(o, shade)

    def bone(t):
        """The front edge of the wing: from the back of the penguin outwards."""
        x = 0.62 * t
        return np.array((x, 0.05 + 0.26 * math.sin(math.pi * min(t, 1) * 0.55)))
    for s, name in ((1, "WingRight"), (-1, "WingLeft")):
        parts = []
        for count, first, last, l0, l1, w0, w1, a0, a1, z0, tone in ((7, 0.16, 1.0, 0.44, 0.66, 0.175, 0.16, -1.50, 0.12, 0.0, 0.22), (6, 0.14, 0.90, 0.30, 0.42, 0.155, 0.14, -1.48, -0.12, 0.05, 0.11), (4, 0.13, 0.72, 0.17, 0.24, 0.15, 0.13, -1.45, -0.45, 0.095, 0.0)):
            for i in range(count):
                t = i / (count - 1)
                a = a0 + (a1 - a0) * t ** 1.15
                root = bone(first + (last - first) * t) * np.array((0.80, 1.0))

                def h(x, u, z=z0, i=i):
                    return z + 0.16 * (x / 1.1) ** 2 - 0.05 * u - 0.008 * i
                parts.append(feather(root, (math.cos(a), math.sin(a)), l0 + (l1 - l0) * t, w0 + (w1 - w0) * t, h, tone))
        pts = [(bone(t)[0] * 0.80, bone(t)[1], 0.055 + 0.16 * (bone(t)[0] * 0.8 / 1.1) ** 2) for t in np.linspace(0, 1.12, 7)]
        pts[0] = (0.0, 0.0, 0.02)
        parts.append(dye(rope(pts, [0.050, 0.072, 0.074, 0.070, 0.062, 0.052, 0.025], "#ffffff", around=6, steps=2), lambda p, n, c: mix(c, "#9dbbe0", 0.55 * max(0.0, 0.1 - n.z))))
        for o in parts:
            o.data.transform(Matrix.Rotation(0.42, 4, "X"))   # the front edge is higher: seen from behind they are wide
            if s < 0:
                o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
                o.data.flip_normals()
                o.data.update()
        made(name, parts)


def bridge():
    """Over the whole track: 11 m long, everything below 5 m is free between |x| = 5.5."""
    random.seed(2)
    parts = []
    half, deep = 6.0, 1.35

    def z(x):
        return 5.32 + 0.85 * (1 - (x / half) ** 2)
    n = 24
    for i in range(n):   # planks
        x = -half + (i + 0.5) * 2 * half / n
        slope = math.atan(-2 * 0.85 * x / half ** 2)
        o = box((0, 0, 0), (2 * half / n - 0.035, 2 * deep, 0.11), ["#b27a48", "#a56d3e", "#bd8752"][(i * 7) % 3], bevel=0.0)
        parts.append(place(wooden(o, "y", seed=i), (x, 0, z(x)), (0, -slope, 0)))
    for y in (-1, 1):
        # the bow under the planks, with snow lying on it
        def beam(x0, x1, low, high, y0, y1, color, count):
            v, f = [], []
            for j in range(count + 1):
                x = x0 + (x1 - x0) * j / count
                v += [(x, y0, z(x) + low), (x, y1, z(x) + low), (x, y1, z(x) + high), (x, y0, z(x) + high)]
            for j in range(count):
                f += [[j * 4 + k, j * 4 + (k + 1) % 4, j * 4 + 4 + (k + 1) % 4, j * 4 + 4 + k] for k in range(4)]
            f += [[0, 1, 2, 3], [count * 4 + k for k in (3, 2, 1, 0)]]
            o = mesh_of("beam", v, shapes._outwards(v, f), look(color))
            o.data.use_auto_smooth, o.data.auto_smooth_angle = True, math.radians(40)
            return o
        parts.append(wooden(beam(-half, half, -0.26, 0.02, y * deep - 0.07, y * deep + 0.07, "#8f5c36", 10), "x"))
        parts.append(dye(rope([(x, y * deep, z(x) + 0.07) for x in np.linspace(-half + 0.2, half - 0.2, 9)], [0.09, 0.12, 0.10, 0.13, 0.11, 0.13, 0.10, 0.12, 0.09], SNOW, around=5, steps=2), lambda p, n, c: mix(c, SHADE, 0.7 * max(0.0, 0.4 - n.z))))
        parts.append(wooden(beam(-half, half, 0.98, 1.12, y * deep - 0.075, y * deep + 0.075, WOOD, 10), "x"))
        parts.append(dye(rope([(x, y * deep, z(x) + 1.15) for x in np.linspace(-half + 0.15, half - 0.15, 9)], [0.10, 0.14, 0.12, 0.15, 0.12, 0.15, 0.12, 0.14, 0.10], SNOW, around=6, steps=2), lambda p, n, c: mix(c, SHADE, 0.7 * max(0.0, 0.4 - n.z))))
        for x in (-4.5, -3.0, -1.5, 0, 1.5, 3.0, 4.5):
            parts.append(wooden(stick((x, y * deep, z(x)), (x, y * deep, z(x) + 1.0), 0.075, "#9c683b", around=4), "z"))
        for s in (-1, 1):   # the posts it stands on
            x = s * (half + 0.10)
            parts.append(wooden(turned([(0.24, -0.2), (0.225, 3.0), (0.21, 6.95)], (x, y * deep, 0), WOOD, around=9), "z"))
            parts.append(dye(blob("cap", (0.33, 0.33, 0.22), (x, y * deep, 7.02), look(SNOW), around=9, rings=5), snow_shade(6.8, 7.15)))
            for h in (4.80,):
                parts.append(ring((x, y * deep, h), 0.235, 0.085, ROPE, count=8, around=4))
            parts.append(heap(x + s * 0.12, y * deep, 0.70, 0.62, 0.42, 9))
            parts.append(wooden(stick((x - s * 0.1, y * deep, 4.35), (s * 5.05, y * deep, 5.38), 0.085, "#8f5c36", around=5), "x"))
        for x, long in ((-4.2, 0.20), (-2.3, 0.34), (-2.0, 0.20), (0.9, 0.24), (2.7, 0.36), (3.0, 0.22), (4.4, 0.18)):
            parts.append(icicle((x, y * (deep + 0.02), z(x) - 0.22), long, 0.06))
    for s in (-1, 1):   # crossed beams between the posts
        x = s * (half + 0.10)
        parts += [wooden(stick((x, -deep, 1.1), (x, deep, 3.7), 0.09, "#8f5c36", around=5), "y"), wooden(stick((x, deep, 1.1), (x, -deep, 3.7), 0.09, "#8f5c36", around=5), "y")]
    made("Bridge", parts)


ALL = (gift, start_gate, lamps, finish, podium, slime, great_ball, snowball, sign_snowman, stand, cloud, rocket, wings, bridge)

if __name__ == "__main__":
    shapes.reset()
    for thing in ALL:
        thing()
    os.makedirs(os.path.join(shapes.OUT, "slide"), exist_ok=True)
    shapes.export("slide/race")
    for thing in bpy.data.objects:
        box_ = np.array([v.co for v in thing.data.vertices])
        print("model   %s: %d triangles, %s m, from %s" % (thing.name, sum(len(p.vertices) - 2 for p in thing.data.polygons), " x ".join("%.2f" % q for q in np.ptp(box_, axis=0)), np.round(box_.min(axis=0), 2)))
