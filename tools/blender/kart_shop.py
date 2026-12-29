"""The workshop in the round igloo (docs/references/kart_workshop.jpg), built by kart_looks.py: assets/models/kart/shop.glb, for one fixed camera:
in the game at (0, 3.2, 9.5), looking at (0, 1, 0), 40 degrees high, from 16:9 to 20:9. The top of the platform is z = 0 (radius 2.6), the floor lies at -0.25.
Blender axes: the camera stands at -Y, the back wall is at +Y. Nodes: Room, Things (static, their soft shadows are painted), Turntable (turns), Glow (its ring),
GlowView (the evening behind the window), GlowBulbs, GlowLamp (all without light) and Beam (the light of the lamp: black = nothing, to be added to the picture).
The things on the shelves and tables are in kart_shop_things.py."""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import shapes
from kart_cars import TAU, one_surface, smooth
from kart_wheels import many
from furniture_kit import _paint, ball, box, dye, look, made, mesh_of, mix, place, rope, turned

FLOOR = -0.25
WIDE, DEEP, BACK, HIGH = 6.8, 5.7, -1.5, 7.2  # the igloo: half its width, how far its back wall is from BACK, its top above the floor
CAMERA, AIM, FOV = np.array((0, -9.5, 3.2)), np.array((0, 0, 1.0)), 40.0
WINDOW, LEAN = np.array((0, 3.72, 2.05)), 0.14  # the middle of the window and how much it leans into the room
LAMP = np.array((0, 0.2, 4.02))


# --- where things are, seen by the camera ---

def ray(u, v):
    """The way from the camera through a point of the reference picture (2576 x 1449); its floor lies a little lower than ours, so heights are fitted."""
    v /= 1449.0
    v = v * 0.857 if v < 0.63 else 0.54 + (v - 0.63) * 1.243
    ahead = (AIM - CAMERA) / np.linalg.norm(AIM - CAMERA)
    right = np.array((1.0, 0, 0))
    up = np.cross(right, ahead)
    t = math.tan(math.radians(FOV / 2))
    d = ahead + right * (u / 1288.0 - 1) * t * 16 / 9 + up * (1 - 2 * v) * t
    return d / np.linalg.norm(d)


def narrow(h):
    """How much narrower the igloo is at a height above its floor."""
    return max(0.0, 1 - (max(h, 0.0) / HIGH) ** 2.6) ** (1 / 2.2)


def wall(s, h, out=0.0):
    """A point of the wall: s = the angle from the middle of the back (beyond a quarter: straight on towards the camera), h = above the floor, out = into the room."""
    k = narrow(h)
    a = max(-math.pi / 2, min(math.pi / 2, s))
    p = np.array((WIDE * k * math.sin(a), BACK + DEEP * k * math.cos(a) - max(0.0, abs(s) - math.pi / 2) * 6.0, FLOOR + h))
    if out:
        e = 1e-3
        n = np.cross(wall(s + e, h) - wall(s - e, h), wall(s, h + e) - wall(s, max(h - e, 0.0)))
        n /= np.linalg.norm(n)
        if np.dot(n, np.array((0, BACK, FLOOR + 1.0)) - p) < 0:
            n = -n
        p = p + n * out
    return p


def on_wall(u, v, out=0.0):
    """(place, turn round z so that -y looks into the room) of the wall behind a point of the picture."""
    d = ray(u, v)
    for t in np.arange(5.0, 20.0, 0.02):
        p = CAMERA + d * t
        k = narrow(p[2] - FLOOR)
        x, y = p[0] / WIDE, max(0.0, p[1] - BACK) / DEEP
        if x * x + y * y >= k * k:
            n = np.array((x / WIDE, y / DEEP)) / math.hypot(x / WIDE, y / DEEP)
            return np.array((p[0] - n[0] * out, p[1] - n[1] * out, p[2])), math.atan2(-n[0], n[1])
    raise ValueError("no wall there")


def on_floor(u, v, h=0.0):
    d = ray(u, v)
    return CAMERA + d * ((FLOOR + h - CAMERA[2]) / d[2])


# --- the room ---

MORTAR, ICE_EDGE = "#69a6cf", "#def3fc"
ICES = ("#8cc6e5", "#99cfea", "#83bde0", "#a5d8ee", "#91cae7")


def brick(point, seed, colors=ICES, edge=0.055, high=0.075, cells=(3, 2), light=ICE_EDGE):
    """A block of ice with soft edges: point(u, v, out) -> place, u to the right, v up."""
    rng = np.random.default_rng(seed)
    m, n = cells
    color = colors[seed % len(colors)]
    p0, p1, p2 = point(0, 0, 0), point(1, 0, 0), point(0, 1, 0)
    eu, ev = edge / max(np.linalg.norm(p1 - p0), 0.2), edge / max(np.linalg.norm(p2 - p0), 0.2)
    v = [point(eu + (1 - 2 * eu) * i / m, ev + (1 - 2 * ev) * j / n, high) for j in range(n + 1) for i in range(m + 1)]
    f = [[j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i] for j in range(n) for i in range(m)]
    rim = [(i, 0) for i in range(m)] + [(m, j) for j in range(n)] + [(i, n) for i in range(m, 0, -1)] + [(0, j) for j in range(n, 0, -1)]
    base = len(v)
    v += [point(eu * 0.14 + (1 - 0.28 * eu) * i / m, ev * 0.14 + (1 - 0.28 * ev) * j / n, 0.0) for i, j in rim]
    for k, (i, j) in enumerate(rim):
        a, b = rim[k], rim[(k + 1) % len(rim)]
        f.append([base + k, base + (k + 1) % len(rim), b[1] * (m + 1) + b[0], a[1] * (m + 1) + a[0]])
    o = many("brick", [tuple(q) for q in v], f, [color] * len(f), 25)
    me = o.data
    layer = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER")
    tone, slope, phase = rng.uniform(-0.10, 0.20), rng.uniform(-1, 1), rng.uniform(0, 6)
    base_color = mix(color, "#b4def2" if tone > 0 else "#5f9fcb", abs(tone) * 1.6)
    for p in me.polygons:
        side = 0
        if p.index >= m * n:
            k = p.index - m * n
            side = 1 if k < m else 2 if k < m + n else 3 if k < 2 * m + n else 4
        for q in p.loop_indices:
            i = me.loops[q].vertex_index
            c = base_color
            if not side and i < base:
                x, y = (i % (m + 1)) / m, (i // (m + 1)) / n
                c = mix(c, light, 0.50 * max(0.0, math.sin(4.5 * (x + slope * y) + phase)) ** 3 + 0.14 * y)
            elif side:
                c = mix(c, light, (0, 0.28, 0.10, 0.90, 0.72)[side]) if side in (3, 4) else mix(c, "#5b9ccb", (0, 0.45, 0.35)[side])
                c = mix(c, MORTAR, 0.15 if i >= base else 0.0)
            layer.data[q].color = (*np.clip(c, 0, 1), 1.0)
    me.materials.clear()
    me.materials.append(_paint("soft"))
    me.polygons.foreach_set("material_index", [0] * len(me.polygons))
    return o


def bricks():
    parts, seed = [], 0
    end = 2.45  # as an angle: far beside the camera
    v, f, n, rows = [], [], 44, 14
    for j in range(rows + 1):  # the dark joints behind the blocks
        for i in range(n + 1):
            v.append(tuple(wall(-end + 2 * end * i / n, 6.6 * j / rows)))
    for j in range(rows):
        f += [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for i in range(n)]
    o = mesh_of("joints", v, f, look(MORTAR))
    if o.data.polygons[n // 2].normal.y > 0:
        o.data.flip_normals()
    parts.append(dye(o))
    rng = np.random.default_rng(8)
    line = [0.0, 0.62, 1.34, 2.02, 2.76, 3.46, 4.18, 4.86, 5.50, 6.05]
    for j in range(len(line) - 1):
        h0, h1 = line[j], line[j + 1]
        long = 1.32 / max(narrow((h0 + h1) / 2), 0.6) / 6.0
        s = -end - rng.uniform(0, 0.8) * long
        while s < end:
            wide = long * rng.uniform(0.80, 1.25)
            t = s + wide
            middle = wall((s + t) / 2, (h0 + h1) / 2)
            hidden = math.hypot(middle[0], (middle[2] - WINDOW[2]) * 0.98) < 1.15 and middle[1] > 2
            if not hidden:
                tilt = rng.uniform(-0.05, 0.05, 2)

                def point(u, w, out, s=s, t=t, h0=h0, h1=h1, tilt=tilt):
                    return wall(s + (t - s) * u, max(0.0, h0 + (h1 - h0) * w + tilt[0] * (u - 0.5) * (j > 0)), out)
                parts.append(brick(point, seed, cells=(3, 2) if abs((s + t) / 2) < 1.6 else (2, 1)))
            seed += 1
            s = t
    return parts


def rib(y):
    """An arch of bigger, lighter blocks across the room, on the wall in the plane y."""
    q = (y - BACK) / DEEP
    path = []
    for h in np.arange(0.0, HIGH, 0.02):
        k = narrow(h)
        if k <= q:
            break
        path.append((WIDE * math.sqrt(k * k - q * q), FLOOR + h))
    path.append((0.0, path[-1][1] + 0.02))
    path = np.array(path)
    along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    count = round(along[-1] / 0.80)
    parts = []
    for side_ in (-1, 1):
        for k in range(count):
            a, b = along[-1] * k / count, along[-1] * (k + 1) / count

            def point(u, w, out, face, a=a, b=b, side_=side_):
                s = a + (b - a) * (0.02 + 0.96 * w)
                p = np.array([np.interp(s, along, path[:, 0]), np.interp(s, along, path[:, 1])])
                q_ = np.array([np.interp(min(s + 0.05, along[-1]), along, path[:, i]) - np.interp(max(s - 0.05, 0), along, path[:, i]) for i in (0, 1)])
                q_ /= np.linalg.norm(q_)
                inward = np.array((-q_[1], q_[0]))
                if face == 0:  # the side that looks at the camera
                    r = p + inward * (0.42 * u - 0.02 if side_ < 0 else 0.40 - 0.42 * u)
                    return np.array((r[0] * side_, y - 0.36 - out, r[1]))
                r = p + inward * (0.32 + out)  # the side that looks into the room
                return np.array((r[0] * side_, y - 0.40 + 0.85 * (u if side_ < 0 else 1 - u), r[1]))
            for face in (0, 1):
                parts.append(brick(lambda u, w, out, face=face, point=point: point(u, w, out, face), 40 + k * 3 + (side_ > 0) + face * 7,
                                   ("#a4d8ee", "#93cbe7", "#b0def1"), 0.05, 0.06, (1, 2), "#ecfaff"))
    return parts


def floor():
    rng = np.random.default_rng(2)
    parts = [dye(mesh_of("under", [(-8, -7, FLOOR - 0.012), (8, -7, FLOOR - 0.012), (8, 5, FLOOR - 0.012), (-8, 5, FLOOR - 0.012)], [(0, 1, 2, 3)], look("#6e3f22")))]
    tones = ("#c98b55", "#d2965e", "#c08049", "#cf9058", "#c68750")
    wide = 0.62
    v, f, colors = [], [], []
    for i in range(-12, 12):
        y = -7.0 - rng.uniform(0, 2.5)
        while y < 4.8:
            long = rng.uniform(2.2, 3.6)
            x0, x1, y0, y1 = i * wide + 0.010, (i + 1) * wide - 0.010, y + 0.010, min(y + long, 4.8) - 0.010
            y += long
            if y1 < -6 or y1 - y0 < 0.3:
                continue
            tone, cells = tones[rng.integers(5)], max(2, round((y1 - y0) / 0.42))
            base = len(v)
            v += [(x0 + (x1 - x0) * a / 2, y0 + (y1 - y0) * b / cells, FLOOR) for b in range(cells + 1) for a in range(3)]
            f += [[base + b * 3 + a, base + b * 3 + a + 1, base + b * 3 + a + 4, base + b * 3 + a + 3] for b in range(cells) for a in range(2)]
            colors += [tone] * (cells * 2)
            for _ in range(3):  # the grain
                x, a, b, w = rng.uniform(x0 + 0.06, x1 - 0.06), *sorted(rng.uniform(y0 + 0.05, y1 - 0.05, 2)), rng.uniform(0.004, 0.009)
                base = len(v)
                v += [(x, a, FLOOR + 0.002), (x + w, (a + b) / 2, FLOOR + 0.002), (x, b, FLOOR + 0.002), (x - w, (a + b) / 2, FLOOR + 0.002)]
                f.append([base, base + 1, base + 2, base + 3])
                colors.append("#a96c3b")
    parts.append(dye(many("planks", v, f, colors), lambda p, n, c: mix(c, "#e2ab72", 0.25 * math.sin(p.x * 5 + 1.3 * p.y))))
    return parts


# --- the window ---

def pane(outline, color, layer, shade=None):
    """A flat piece of the picture in the window: (right, up) from its middle; bigger layers lie in front."""
    q = list(outline)
    if sum(q[k - 1][0] * q[k][1] - q[k][0] * q[k - 1][1] for k in range(len(q))) < 0:
        q = q[::-1]
    c, s = math.cos(LEAN), math.sin(LEAN)
    v = [tuple(WINDOW + (x, -0.006 * layer * c - z * s, z * c)) for x, z in q]
    return dye(mesh_of("pane", v, [tuple(range(len(q)))], look(color, "glow")), shade)


def in_window(p):
    d = np.array(p) - WINDOW
    return d[0], d[2] / math.cos(LEAN)


def window():
    """The frame and the ring of ice belong to the room."""
    c, s = math.cos(LEAN), math.sin(LEAN)

    def at(r, a, out):
        x, z = r * math.sin(a), r * math.cos(a)
        return WINDOW + (x, -out * c - z * s, z * c - out * s)
    parts = []
    count = 13
    for k in range(count):
        a0, a1 = TAU * (k - 0.5) / count + 0.012, TAU * (k + 0.5) / count - 0.012
        parts.append(brick(lambda u, w, out: at(1.42 + 0.50 * w, a0 + (a1 - a0) * u, 0.14 + out + 0.05 * (1 - w)), 90 + k, ("#a4d8ee", "#93cbe7", "#b3e0f2"), 0.055, 0.075, (3, 2), "#eefbff"))
        parts.append(brick(lambda u, w, out: at(1.92 + out, a0 + (a1 - a0) * u, 0.18 - 0.75 * w), 120 + k, ("#8dc6e4", "#82bcdf"), 0.04, 0.0, (3, 1), "#b9e2f4"))
    wood, light, dark = "#a96a3c", "#d79a60", "#744022"
    rows = ((1.285, 0.02), (1.285, 0.155), (1.305, 0.175), (1.405, 0.175), (1.430, 0.155), (1.430, 0.0))
    n = 40
    v = [tuple(at(r, TAU * k / n, o)) for r, o in rows for k in range(n)]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(rows) - 1) for k in range(n)]
    o = many("frame", v, f, [dark] * n + [light] * n + [wood] * n + [light] * n + [dark] * n, 40)
    if o.data.polygons[2 * n].normal.y > 0:
        o.data.flip_normals()
    parts.append(dye(o, lambda p, m, c_: mix(c_, dark, 0.20 * max(0.0, math.sin(23 * math.atan2(p.x, p.z - WINDOW[2]))))))
    for size in ((0.095, 0.10, 2.62), (2.62, 0.10, 0.095)):
        o = dye(box((0, 0, 0), size, wood, bevel=0.016, segments=1), lambda p, m, c_: mix(mix(c_, light, 0.6 * max(0.0, m.z)), dark, 0.4 * max(0.0, abs(m.x) + max(0.0, -m.z))))
        parts.append(place(o, tuple(at(0, 0, 0.08)), (LEAN, 0, 0)))
    return parts


def fir(x, z, high, layer, flip_=1, far=0.0):
    """A snowy tree in the window; far = how much of the evening lies over it."""
    haze = "#b58fc4"
    pale = lambda c: "#%02x%02x%02x" % tuple(round(255 * (a * (1 - far) + b * far)) for a, b in zip(shapes.rgb(c), shapes.rgb(haze)))  # noqa: E731
    parts = [pane([(x - 0.045 * high, z), (x + 0.045 * high, z), (x + 0.035 * high, z + 0.2 * high), (x - 0.035 * high, z + 0.2 * high)], pale("#6d432c"), layer)]
    for k, (base, top, w) in enumerate(((0.12, 0.52, 0.31), (0.33, 0.72, 0.25), (0.54, 1.0, 0.18))):
        def zig(low, w, teeth, deep):
            line = []
            for i in range(teeth * 2 + 1):
                t = i / (teeth * 2) * 2 - 1
                line.append((x + t * w * high, z + (low + (deep if i % 2 else 0.0) + 0.045 * (1 - t * t) * -1) * high))
            return line
        green = zig(base, w, 4, 0.04) + [(x + 0.05 * high, z + top * high), (x - 0.05 * high, z + top * high)]
        parts.append(pane(green, pale("#3f7d50"), layer + 1 + k * 2, lambda p, n, c, x=x, w=w: mix(c, "#1f4b40", 0.55 * smooth(-0.1, 0.25, (p.x - x) * flip_))))
        snow = [(a, b + 0.055 * high) for a, b in zig(base + 0.105, w * 0.80, 3, 0.055)] + [(x + 0.055 * high, z + (top - 0.02) * high), (x, z + (top + (0.03 if k == 2 else 0)) * high), (x - 0.055 * high, z + (top - 0.02) * high)]
        parts.append(pane(snow, pale("#ffffff"), layer + 2 + k * 2, lambda p, n, c, x=x: mix(c, "#a9b8e2", 0.75 * smooth(-0.12, 0.22, (p.x - x) * flip_))))
    return parts


def view():
    rim = [(1.36 * math.sin(TAU * k / 28), 1.36 * math.cos(TAU * k / 28)) for k in range(28)]
    # the sky in bands of colour
    stops = ((1.36, "#7467b8"), (0.8, "#8f7cc6"), (0.35, "#c096cc"), (0.05, "#eab0b0"), (-0.20, "#ffcf96"), (-1.36, "#ffd9a6"))

    def tone(z):
        for (a, c), (b, d) in zip(stops, stops[1:]):
            if z >= b:
                return mix(d, c, (z - b) / (a - b))
        return mix(stops[-1][1], stops[-1][1], 0)
    parts, levels = [], np.linspace(1.36, -1.0, 13)
    for a, b in zip(levels, levels[1:]):
        w0, w1 = (math.sqrt(max(0.0001, 1.36 ** 2 - q * q)) for q in (a, b))
        parts.append(pane([(-w0, a), (-w1, b), (w1, b), (w0, a)], "#ffffff", 0, lambda p, n, c: tone(in_window(p)[1])))
    rng = np.random.default_rng(4)
    for i in range(17):  # the woods far away
        x = -0.95 + 1.9 * i / 16 + rng.uniform(-0.03, 0.03)
        h = 0.20 + 0.34 * abs(x) ** 1.3 + rng.uniform(0, 0.12)
        w, z = 0.35 * h, -0.42
        parts.append(pane([(x - w, z), (x + w, z), (x + w * 0.45, z + h * 0.45), (x + w * 0.6, z + h * 0.42), (x, z + h), (x - w * 0.6, z + h * 0.42), (x - w * 0.45, z + h * 0.45)],
                          "#a583bd" if abs(x) > 0.55 else "#c794b4" if i % 2 else "#d9a3ac", 1 + (i % 2)))
    for x, h, f_ in ((-0.52, 0.62, 0.55), (0.56, 0.58, 0.55), (-0.36, 0.42, 0.72), (0.40, 0.40, 0.72)):
        parts += fir(x, -0.50, h, 3, far=f_)

    def hill(points, color, low, layer):
        line = [(x, z) for x, z in points]
        edge = [(1.36 * math.sin(a), 1.36 * math.cos(a)) for a in np.linspace(math.pi * 0.62, math.pi * 1.38, 12)]
        return pane(line + [e for e in edge if e[1] < points[-1][1]], color, layer, lambda p, n, c: mix(c, low, smooth(-0.35, -1.1, in_window(p)[1])))
    parts.append(hill([(-1.30, -0.36), (-0.9, -0.33), (-0.45, -0.42), (0.0, -0.40), (0.4, -0.44), (0.9, -0.34), (1.30, -0.38)], "#fbe3da", "#c9cdf0", 11))
    parts.append(hill([(-1.28, -0.50), (-0.7, -0.60), (-0.2, -0.52), (0.25, -0.60), (0.8, -0.55), (1.26, -0.50)], "#eef0ff", "#b9c4ee", 12))
    parts += fir(-0.93, -0.72, 1.50, 13) + fir(0.96, -0.66, 1.36, 13, -1)
    parts.append(hill([(-1.20, -0.66), (-0.8, -0.70), (-0.3, -0.82), (0.2, -0.76), (0.7, -0.74), (1.20, -0.64)], "#ffffff", "#c2cdf3", 21))
    for a0, a1 in ((3.45, 4.75), (1.55, 2.85)):  # snow blown into the corners of the panes
        arc = np.linspace(a0, a1, 9)
        parts.append(pane([(1.34 * math.sin(a), 1.34 * math.cos(a)) for a in arc] + [((1.29 - 0.17 * math.sin(math.pi * i / 8)) * math.sin(a), (1.29 - 0.17 * math.sin(math.pi * i / 8)) * math.cos(a)) for i, a in list(enumerate(arc))[::-1]], "#f4f9ff", 23))
    for s in (-1, 1):  # and on the bar
        parts.append(pane([(s * 0.03, 0.04), (s * 1.28, 0.04), (s * 1.28, 0.12), (s * 0.9, 0.085), (s * 0.5, 0.055), (s * 0.18, 0.09), (s * 0.03, 0.15)], "#ffffff", 23))
    for i in range(34):
        a, r, q = rng.uniform(0, TAU), 1.2 * math.sqrt(rng.uniform(0, 1)), rng.uniform(0.010, 0.024)
        x, z = r * math.cos(a), r * math.sin(a)
        if z > -0.5:
            parts.append(pane([(x + q * math.cos(TAU * k / 6), z + q * math.sin(TAU * k / 6)) for k in range(6)], "#ffffff", 22))
    for x, z, q in ((-0.62, 0.62, 0.085), (0.55, 0.72, 0.105), (0.86, 0.92, 0.075)):  # big flakes
        for k in range(3):
            a = math.pi * k / 3 + 0.2
            d, n = np.array((math.cos(a), math.sin(a))) * q, np.array((-math.sin(a), math.cos(a))) * 0.008
            m = np.array((x, z))
            parts.append(pane([tuple(m - d - n), tuple(m + d - n), tuple(m + d + n), tuple(m - d + n)], "#ffffff", 22))
            for e in (-1, 1):
                for t in (-1, 1):
                    b = a + t * 0.8
                    g, w = np.array((math.cos(b), math.sin(b))) * q * 0.36 * e, np.array((-math.sin(b), math.cos(b))) * 0.007
                    parts.append(pane([tuple(m + d * e * 0.55 - w), tuple(m + d * e * 0.55 + g - w), tuple(m + d * e * 0.55 + g + w), tuple(m + d * e * 0.55 + w)], "#ffffff", 22))
    return parts


# --- the platform ---

def turntable():
    steel, light, dark, line = "#86a8c1", "#b7d3e4", "#4f7390", "#577c99"
    n = 56
    rows = ((2.60, FLOOR + 0.0), (2.60, -0.10), (2.55, -0.050), (2.47, -0.018), (2.36, 0.0), (2.16, 0.0), (2.14, -0.018), (2.02, -0.018), (2.00, 0.0), (1.55, 0.0), (1.10, 0.0), (0.55, 0.0), (0.0, 0.0))
    colors = (dark, "#6d92ae", light, light, "#93b4cb", dark, dark, dark, steel, steel, "#8fb1c8", "#9dbdd1")
    v = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z in rows for k in range(n)]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(rows) - 1) for k in range(n)]
    o = many("disc", v, shapes._outwards(v, f), [c for c in colors for _ in range(n)], 30)
    if o.data.polygons[-1].normal.z < 0:
        o.data.flip_normals()
    parts = [dye(o, lambda p, m, c: mix(mix(c, "#f2fbff", 0.60 * smooth(1.35, 0.0, math.hypot(p.x, p.y))), "#9fc4da", 0.35 * max(0.0, math.sin(3 * math.atan2(p.y, p.x) + 1) * (math.hypot(p.x, p.y) > 0.5))))]

    def flat(points, color, up=0.004):
        q = [(x, y, up) for x, y in points]
        o = mesh_of("flat", q, [tuple(range(len(q)))], look(color))
        if o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()
        return dye(o)

    def band(r, w, color):
        v = [(q * math.cos(TAU * k / 48), q * math.sin(TAU * k / 48), 0.004) for q in (r - w, r + w) for k in range(48)]
        o = mesh_of("band", v, [(k, 48 + k, 48 + (k + 1) % 48, (k + 1) % 48) for k in range(48)], look(color))
        if o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()
        return dye(o)
    parts += [band(1.10, 0.011, line), band(1.088, 0.008, "#c5dfec"), band(1.985, 0.012, "#c5dfec"), band(2.30, 0.007, "#6b8ea9")]

    def rivet(x, y, r, z=0.0):
        o = turned([(r * 1.35, -0.004), (r * 1.25, 0.003), (r, 0.004), (r * 0.3, r * 0.5)], (x, y, z), "#a9c6d8", around=7, sharp=60)
        return dye(o, lambda p, m, c: mix(mix(c, "#e9f6fd", 0.6 * smooth(0.7, 1.0, m.z)), line, 0.65 * (math.hypot(p.x - x, p.y - y) > r * 1.1)))
    for k in range(8):
        a = TAU * k / 8
        d, m = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        parts.append(flat([d * 1.11 - m * 0.009, d * 1.98 - m * 0.009, d * 1.98 + m * 0.009, d * 1.11 + m * 0.009], line))
        parts.append(flat([d * 1.11 + m * 0.009, d * 1.98 + m * 0.009, d * 1.98 + m * 0.022, d * 1.11 + m * 0.022], "#b9d6e6"))
        for r in (1.24, 1.84):
            parts += [rivet(*(d * r + m * e * 0.085), 0.020) for e in (-1, 1)]
        b = a + TAU / 16
        parts.append(rivet(2.255 * math.cos(b), 2.255 * math.sin(b), 0.040))
    return parts


def glow_ring():
    n, rows = 64, ((2.005, -0.006, "#2fc3ee"), (2.045, 0.004, "#a5f2ff"), (2.08, 0.006, "#dffcff"), (2.115, 0.004, "#a5f2ff"), (2.155, -0.006, "#2fc3ee"))
    v = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z, _ in rows for k in range(n)]
    f = [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(4) for k in range(n)]
    o = mesh_of("ring", v, f, look("#ffffff", "glow"))
    return [dye(o, lambda p, m, c: mix("#27bdec", "#d4fbff", smooth(0.075, 0.015, abs(math.hypot(p.x, p.y) - 2.08))))]


# --- lamps ---

STRINGS = (((-330, 150), (0, 65)), ((0, 65), (560, 200)), ((560, 200), (997, 264)), ((1578, 264), (2014, 200)), ((2014, 200), (2576, 65)), ((2576, 65), (2900, 150)))


def strings():
    """Two wires with bulbs along the wall: parts of the room, the bulbs, and where they shine."""
    wire, bulbs, lamps = [], [], []
    for a, b in STRINGS:
        pa, pb = (np.array(on_wall(*q, 0.16)[0]) for q in (a, b))
        line = []
        for i in range(13):
            t = i / 12
            p = pa + (pb - pa) * t - np.array((0, 0, 0.95 * 4 * t * (1 - t) * (0.24 + 0.055 * np.linalg.norm(pb - pa))))
            far = math.hypot(p[0] / WIDE, max(0.0, p[1] - BACK) / DEEP)
            k = narrow(p[2] - FLOOR) * 0.972
            if far > k:  # not into the wall
                p = np.array((p[0] * k / far, BACK + (p[1] - BACK) * (k / far if p[1] > BACK else 1), p[2]))
            line.append(p)
        wire.append(dye(rope([tuple(q) for q in line], 0.016, "#3a4350", around=4, steps=1)))
        wire += [dye(ball(tuple(q), 0.045, "#5b6675", around=6, rings=4)) for q in (line[0], line[-1])]
        for k in range(6):
            t = (k + 0.5) / 6 * 12
            q = np.array(line[int(t)]) * (1 - t % 1) + np.array(line[int(t) + 1]) * (t % 1)
            wire.append(dye(turned([(0.036, -0.12), (0.040, -0.10), (0.040, -0.03), (0.018, 0.01)], tuple(q), "#3d4552", around=6, sharp=50)))
            bulb = turned([(0.03, -0.295), (0.082, -0.250), (0.090, -0.200), (0.056, -0.135), (0.034, -0.11)], tuple(q), "#ffe9a8", "glow", around=8, sharp=180)
            bulbs.append(dye(bulb, lambda p, m, c: mix("#ffc84a", "#fffbe6", smooth(0.75, -0.6, m.y + 0.35 * m.z * 0))))
            lamps.append(q - (0, 0, 0.2))
    return wire, bulbs, lamps


def lamp():
    shade, disc = [], []
    lean = 0.17
    o = turned([(0.80, 0.0), (0.845, 0.0), (0.850, 0.035), (0.80, 0.09), (0.62, 0.20), (0.36, 0.33), (0.20, 0.42), (0.13, 0.62), (0.0, 0.64)], (0, 0, 0), "#50627a", around=30, sharp=50)
    shade.append(place(dye(o, lambda p, n, c: mix(mix(c, "#a9bccf", 0.55 * max(0.0, -n.y) ** 2 + 0.6 * (p.z < 0.04)), "#2f3c50", 0.45 * max(0.0, n.y))), tuple(LAMP), (-lean, 0, 0)))
    shade.append(dye(rope([tuple(LAMP + (0, 0.1, 0.6)), tuple(LAMP + (0, 0.1, 3.0))], 0.03, "#39434f", around=6, steps=1)))
    n, rows = 30, ((0.0, -0.012), (0.33, -0.012), (0.40, -0.012), (0.62, -0.012), (0.80, -0.012))
    v = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z in rows[1:] for k in range(n)] + [(0, 0, -0.012)]
    f = [[4 * n, (k + 1) % n, k] for k in range(n)] + [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)]
    o = mesh_of("disc", v, f, look("#ffffff", "glow"))
    for p in o.data.polygons:
        if p.normal.z > 0:
            p.flip()
    o.data.update()
    disc.append(place(dye(o, lambda p, m, c: mix("#ffd98a", "#fffdf0", smooth(0.72, 0.36, math.hypot(p.x, p.y)))), tuple(LAMP), (-lean, 0, 0)))
    return shade, disc


def beam(lamps):
    """A cone of light, brighter near the lamp, and a soft shine round every bulb; it is added to the picture, so black is nothing."""
    n, rows = 28, 4
    v = []
    for j in range(rows + 1):
        t = j / rows
        r, z = 0.74 + 1.10 * t, LAMP[2] - 0.05 + (0.02 - LAMP[2] + 0.05) * t
        v += [(r * math.cos(TAU * k / n), LAMP[1] * (1 - t) + r * math.sin(TAU * k / n), z) for k in range(n)]
    f = [[j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n] for j in range(rows) for k in range(n)]
    o = mesh_of("beam", v, f, look("#ffffff", "glass"))

    def fade(p, m, c):
        a = math.atan2(p.x, -p.y)
        side_ = abs(math.sin(a)) ** 3  # softer towards its edges
        t = (LAMP[2] - p.z) / LAMP[2]
        return np.array(shapes.linear("#ffeec2")) * 0.28 * (1 - side_) * (1 - 0.88 * t) * (1.0 if p.y < 0.2 else 0.6)
    parts, glow = [dye(o, fade)], np.array(shapes.linear("#ffc860"))
    for q in lamps:
        d = CAMERA - q
        d /= np.linalg.norm(d)
        right = np.cross((0, 0, 1), d)
        right /= np.linalg.norm(right)
        up, q = np.cross(d, right), q + d * 0.10
        v = [tuple(q)] + [tuple(q + (right * math.cos(TAU * k / 14) + up * math.sin(TAU * k / 14)) * r) for r in (0.16, 0.36) for k in range(14)]
        f = [(0, 1 + k, 1 + (k + 1) % 14) for k in range(14)] + [(1 + k, 15 + k, 15 + (k + 1) % 14, 1 + (k + 1) % 14) for k in range(14)]
        parts.append(dye(mesh_of("shine", v, f, look("#ffffff", "glass")), lambda p, m, c, q=q: glow * 0.34 * max(0.0, 1 - np.linalg.norm(np.array(p) - q) / 0.36) ** 1.6))
    return parts


# --- painted shadows ---

def shadows(nodes, lamps, rays=36, reach=0.9):
    """Dark where things meet, warm near the bulbs, brighter in the middle of the room: painted over the colours of the static nodes."""
    v, t = [], []
    for o in nodes:
        base = len(v)
        v += [tuple(o.matrix_world @ q.co) for q in o.data.vertices]
        t += [[base + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(v, t)
    ways = []
    for i in range(rays):
        z = 1 - (2 * i + 1) / rays
        a = i * 2.399963
        ways.append(Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)))
    lamps = np.array(lamps)
    night, warm = np.array(shapes.linear("#24386e")), np.array(shapes.linear("#ffe2a0"))
    for o in nodes:
        me = o.data
        me.calc_normals_split()
        layer = me.color_attributes["Color"]
        seen = {}
        for loop in me.loops:
            p, n = me.vertices[loop.vertex_index].co, loop.normal
            key = (loop.vertex_index, round(n.x, 1), round(n.y, 1), round(n.z, 1))
            if key not in seen:
                dark = total = 0.0
                start = p + n * 0.015
                for d in ways:
                    q = n.dot(d)
                    if q > 0.08:
                        total += q
                        hit = tree.ray_cast(start, d, reach)[3]
                        if hit is not None:
                            dark += q * (1 - hit / reach) ** 0.6
                dark = min(0.85, dark / max(total, 1e-6))
                far = float(np.min(np.linalg.norm(lamps - np.array(p), axis=1))) if o.name == "Room" else 9.0
                corner = 0.42 * smooth(3.0, 7.2, math.hypot(p.x, p.y * 0.6)) * smooth(0.5, 5.0, p.z) if p.z > FLOOR + 0.05 else 0.20 * smooth(3.0, 7.5, math.hypot(p.x, p.y))
                corner += 0.30 * smooth(3.2, 5.2, p.z) * (o.name == "Room")
                seen[key] = (dark, min(corner, 0.5), 0.42 * math.exp(-(far / 0.42) ** 2))
            dark, corner, shine = seen[key]
            c = np.array(layer.data[loop.index].color[:3])
            c = c ** (1 + 0.35 * dark) * (1 - 0.62 * dark)
            c = c * (1 - corner) + (c * 0.35 + night * 0.35) * corner
            c = c * (1 - shine) + (c * 0.4 + warm * 0.75) * shine
            layer.data[loop.index].color = (*np.clip(c, 0, 1), 1.0)


def seen_only(o, margin=0.30):
    """The camera stays where it is: faces that look away from it are not needed."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    away = [f for f in bm.faces if f.normal.dot((Vector(CAMERA) - f.calc_center_median()).normalized()) < -margin]
    bmesh.ops.delete(bm, geom=away, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def build(_which):
    from kart_shop_things import things
    wire, bulbs, lamps = strings()
    shade, disc = lamp()
    room = made("Room", bricks() + rib(2.6) + floor() + window())
    stuff = made("Things", things() + wire + shade)
    table = made("Turntable", turntable())
    bpy.context.view_layer.update()
    shadows([room, stuff], lamps)
    seen_only(room)
    seen_only(stuff)
    for name, parts in (("Glow", glow_ring()), ("GlowView", view()), ("GlowBulbs", bulbs), ("GlowLamp", disc), ("Beam", beam(lamps))):
        made(name, parts)
    for o in list(bpy.data.objects):
        one_surface(o, "glass" if o.name == "Beam" else "glow" if o.name.startswith("Glow") else "soft")
    return table
