"""Twenty more decorations of the bay from eggs (docs/references/things_decor_2.jpg and things_decor_3.jpg): assets/models/decor/<id>.glb,
and what belongs to them (jack, herring, bird, mug). Built like the first ten, with the shapes of decor.py.
Run through tools/blender/build.sh, only some: "decor_2.py bench sled"."""
import math
import os
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decor import BARK, COAL, CUT, ICE, ROPE, SHADE, SNOW, WOOD, box, build_all, dye, heap, ice, look, made, mix, post, slab, smooth, snow, stick, turned  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402

PI = math.pi
GOLD, DARKGOLD, LIGHTGOLD = "#f0b43c", "#b97a22", "#ffe08a"
STEEL = "#8b95a3"


def spin(o, turn=(0, 0, 0), at=(0, 0, 0), about=(0, 0, 0)):
    """Turns a shape (x, then y, then z) round a point and moves it."""
    m = Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
    o.data.transform(Matrix.Translation(Vector(at) + Vector(about)) @ m @ Matrix.Translation(-Vector(about)))
    o.data.update()
    return o


def wood(o, dark=BARK, much=0.55):
    """Darker below and on the right side, the ends of the grain a little different."""
    return dye(o, lambda p, n, c: mix(c, dark, much * (0.8 * max(0.0, n.x) + 0.9 * max(0.0, -n.z) + 0.18 * (1 + math.sin(p.x * 23 + p.z * 31 + p.y * 17)))))


def plank(at, size, color="#b9753f", bevel=0.014, turn=(0, 0, 0), dark=BARK):
    return wood(box(at, size, color, bevel=bevel, turn=turn, edge="#cf9159"), dark)


def ring(at, r, thick, color, axis="z", around=16, thin=5, kind="soft", tall=1.0):
    """A hoop round an axis."""
    turn = np.linspace(0, 2 * PI, around, endpoint=False)
    points = {"z": [(r * math.cos(a), r * tall * math.sin(a), 0) for a in turn], "y": [(r * math.cos(a), 0, r * tall * math.sin(a)) for a in turn],
              "x": [(0, r * math.cos(a), r * tall * math.sin(a)) for a in turn]}[axis]
    return tube("ring", [tuple(np.array(p) + at) for p in points], thick, look(color, kind), around=thin, steps=1, closed=True, up={"z": (0, 0, 1), "y": (0, 1, 0), "x": (1, 0, 0)}[axis])


def cover(point, across, along, both=False, dark=0.8):
    """Snow lying on something: a sheet with blue-ish hanging edges."""
    o = sheet("cover", point, across, along, look(SNOW), both=both)
    if not both and o.data.polygons[len(o.data.polygons) // 2].normal.z < 0:
        o.data.flip_normals()
        o.data.update()
    return dye(o, lambda p, n, c: mix(c, SHADE, 0.05 + dark * max(0.0, 0.45 - n.z)))


def pile(x, y, wide, deep, high, z=0.0, seed=0.0, around=14):
    """A flat patch of snow lying on a board."""
    def point(u, v):
        a = 2 * PI * u
        r = min(1.0, (1 - v) * 1.35) * (1 + 0.10 * math.sin(3 * a + seed) + 0.07 * math.sin(5 * a + 2 * seed))
        lift = [0.0, 0.72, 1.0, 1.0][round(v * 3)]
        return (x + wide * r * math.cos(a), y + deep * r * math.sin(a), z + high * lift)
    o = sheet("pile", lambda u, v: point(u, v) if v < 1 else (x, y, z + high * 1.05), around, 3, look(SNOW), closed=True)
    if o.data.polygons[-1].normal.z < 0:
        o.data.flip_normals()
        o.data.update()
    return dye(o, lambda p, n, c: mix(c, SHADE, 0.9 - 1.0 * (p.z - z) / high))


def trout(place, k=1.0, back="#8fbcd8", belly="#f2f9fc"):
    """A herring looking to +X, 1 m long before k; place = a matrix."""
    body = blob("body", (0.40, 0.095, 0.155), (0.02, 0, 0), look(back), around=8, rings=6)
    for v in body.data.vertices:  # slimmer to the tail
        t = min(max((0.15 - v.co.x) / 0.55, 0.0), 1.0)
        v.co.y *= 1 - 0.55 * t
        v.co.z *= 1 - 0.60 * t
    dye(body, lambda p, n, c: mix(mix(c, belly, 0.45 - 6 * p.z), "#5a8db2", max(0.0, 9 * p.z - 0.45) + (0.35 if 0.16 < p.x < 0.22 else 0)))
    parts = [body]
    dark = "#5f8fb0"
    for s in (-1, 1):
        def flat(points, y=0.012, s=s):
            v = [(x, s * y, z) for x, z in points]
            f = [(0, i, i + 1) for i in range(1, len(v) - 1)]
            o = _object("fin", v, f, look(dark))
            if o.data.polygons[0].normal.y * s < 0:
                o.data.flip_normals()
                o.data.update()
            for p in o.data.polygons:
                p.use_smooth = False
            return o
        parts.append(flat([(-0.33, 0.0), (-0.52, 0.17), (-0.46, 0.0), (-0.52, -0.17)]))
        parts.append(flat([(0.10, 0.13), (0.02, 0.24), (-0.16, 0.17), (-0.17, 0.08)]))
        parts.append(flat([(0.02, -0.12), (-0.05, -0.21), (-0.14, -0.10)]))
        fin = blob("sidefin", (0.075, 0.012, 0.040), (0.10, s * 0.098, -0.035), look(dark), rot=(0, 0.5, s * 0.25), around=7, rings=4)
        parts += [fin, blob("eye", (0.042, 0.016, 0.042), (0.285, s * 0.066, 0.035), look("#ffffff"), rot=(0, 0, -s * 0.35), around=8, rings=4),
                  blob("pupil", (0.025, 0.013, 0.027), (0.290, s * 0.076, 0.035), look(COAL), rot=(0, 0, -s * 0.35), around=6, rings=3)]
    for o in parts:
        dye(o)
        o.data.transform(place @ Matrix.Scale(k, 4))
    return parts


# --- the first sheet ---

def bench():
    parts = [heap(0, 0.02, 1.08, 0.60, 0.10, 0.6, 26)]
    for s in (-1, 1):
        x = s * 0.70
        parts += [plank((x, -0.25, 0.20), (0.11, 0.11, 0.44), WOOD, turn=(0.06, 0, 0)), plank((x, 0.25, 0.60), (0.11, 0.12, 1.24), WOOD, turn=(-0.16, 0, 0)),
                  plank((x, 0.0, 0.375), (0.09, 0.56, 0.08), "#96592f"), plank((x, -0.24, 0.55), (0.09, 0.09, 0.30), WOOD), plank((x, -0.02, 0.715), (0.14, 0.60, 0.055), "#bd7f46")]
        parts.append(pile(x, -0.05, 0.085, 0.27, 0.05, 0.742, 1.0 + s))
        parts.append(snow((0.075, 0.075, 0.05), (x, 0.37, 1.225), around=8, rings=5))
        for z in (0.60, 0.83, 1.06):
            parts.append(blob("nail", (0.020, 0.012, 0.020), (s * 0.68, 0.150 + (z - 0.4) * 0.16, z), look(STEEL), around=7, rings=4))
    for k, y in enumerate((-0.235, -0.07, 0.095)):
        parts.append(plank((0, y, 0.435), (1.62, 0.150, 0.052), ("#c0834a", "#b67840", "#bd7f46")[k]))
    for k, z in enumerate((0.60, 0.83, 1.06)):
        parts.append(plank((0, 0.193 + (z - 0.4) * 0.16, z), (1.60, 0.05, 0.185), ("#b67840", "#c0834a", "#bd7f46")[k], turn=(-0.16, 0, 0)))
    parts += [pile(-0.28, 0.292, 0.44, 0.055, 0.06, 1.142, 2.0, 16), pile(0.50, 0.292, 0.14, 0.05, 0.045, 1.142, 0.4, 10)]
    top = made("Bench", parts)
    made("SeatSnow", [pile(0.05, -0.07, 0.42, 0.17, 0.055, 0.458, 0.8, 18)], (0.05, -0.07, 0.458), top)


def fountain():
    wall = turned([(0.78, -0.03), (0.78, 0.07), (0.725, 0.09), (0.725, 0.27), (0.79, 0.30), (0.79, 0.375), (0.64, 0.375), (0.62, 0.20)], (0, 0, 0), ICE[1], "ice", 25, 35)

    def shade(p, n, c):
        t = 0.6 * n.z - 0.35 * n.x - 0.3 * n.y
        a = math.degrees(math.atan2(p.y, p.x)) % 43.2  # the joints of the blocks
        out = mix(mix(c, ICE[0], 0.9 * max(0.0, t)), ICE[3], 0.85 * max(0.0, -t))
        return mix(out, "#4fa6d6", 0.5) if a < 6 or a > 30 else out
    parts = [heap(0, 0, 1.04, 0.92, 0.12, 0.9, 26), dye(wall, shade)]
    column = turned([(0.30, 0.20), (0.27, 0.34), (0.15, 0.42), (0.115, 0.52), (0.14, 0.60), (0.29, 0.69), (0.40, 0.78), (0.44, 0.80), (0.44, 0.865), (0.355, 0.865), (0.34, 0.78)],
                    (0, 0, 0), ICE[1], "ice", 16, 38)
    parts.append(ice(column))
    for k in range(8):  # icicles under the upper bowl
        a = 2 * PI * k / 8 + 0.35
        x, y = 0.425 * math.cos(a), 0.425 * math.sin(a)
        long = (0.30, 0.15, 0.22, 0.12, 0.26)[k % 5]
        parts.append(ice(tube("icicle", [(x, y, 0.82), (x, y, 0.80 - long * 0.5), (x, y, 0.80 - long)], (0.034, 0.024, 0.004), look(ICE[0], "ice"), around=6, steps=1, up=(0, 1, 0))))
    for a, w in ((-2.2, 0.17), (-0.75, 0.15), (0.6, 0.18), (2.4, 0.16), (-1.45, 0.09)):
        x, y = 0.715 * math.cos(a), 0.715 * math.sin(a)
        parts.append(snow((w, 0.095, 0.055), (x, y, 0.385), rot=(0, 0, a + PI / 2), around=8, rings=4))
        parts.append(snow((w * 0.42, 0.045, 0.085), (x * 1.10, y * 1.10, 0.335), rot=(0, 0, a + PI / 2), around=6, rings=4))
    for a in (-1.9, 0.2, 2.6):
        parts.append(snow((0.12, 0.05, 0.04), (0.40 * math.cos(a), 0.40 * math.sin(a), 0.875), rot=(0, 0, a + PI / 2), around=7, rings=4))
    top = made("Fountain", parts)

    def water(name, r, z, waves):
        o = sheet("water", lambda u, v: (r * (1 - v) * math.cos(2 * PI * u), r * (1 - v) * math.sin(2 * PI * u), z), 18, 5, look("#7fd6f2", "ice"), closed=True)
        if o.data.polygons[0].normal.z < 0:
            o.data.flip_normals()
            o.data.update()
        dye(o, lambda p, n, c: mix(c, "#d9f6ff", 0.75 if round(math.hypot(p.x, p.y) / r * 5) % 2 == waves else 0.0))
        made(name, [o], (0, 0, z), top)
    water("WaterLow", 0.64, 0.30, 1)
    water("WaterHigh", 0.36, 0.835, 0)
    jet = [turned([(0.055, 0.82), (0.034, 0.95), (0.030, 1.08), (0.05, 1.14)], (0, 0, 0), "#c9f1fd", "ice", 9, 80)]
    for k in range(6):
        a = 2 * PI * k / 6 + 0.25
        c, s = math.cos(a), math.sin(a)
        jet.append(tube("arc", [(r * c, r * s, z) for r, z in ((0.0, 1.02), (0.055, 1.17), (0.135, 1.22), (0.205, 1.14), (0.225, 1.03))], (0.040, 0.045, 0.042, 0.032, 0.010),
                        look("#dff7ff", "ice"), around=6, steps=2))
    for x, y, z in ((0.03, 0.0, 1.30), (-0.08, -0.03, 1.34), (0.11, -0.02, 1.36)):
        jet.append(blob("drop", (0.018, 0.018, 0.027), (x, y, z), look("#e9fbff", "ice"), around=6, rings=5))
    made("Jet", jet, (0, 0, 0.82), top)


def bow(at, k, color, dark):
    """A ribbon tied on a lid."""
    parts = [blob("knot", (0.050 * k, 0.045 * k, 0.042 * k), (at[0], at[1] - 0.01, at[2] + 0.035 * k), look(color), around=8, rings=6)]
    for s in (-1, 1):
        def loop(u, v, s=s):
            a = 2 * PI * u
            far = (1 - math.cos(a)) / 2
            return (at[0] + s * k * 0.235 * far, at[1] + (v - 0.5) * k * 0.13 * (0.35 + 0.65 * far), at[2] + k * (0.035 + 0.125 * far + 0.105 * math.sin(a) * math.sin(a / 2)))
        o = sheet("loop", loop, 12, 2, look(color), both=True)
        parts.append(dye(o, lambda p, n, c, s=s: mix(c, dark, 0.65 * max(0.0, -n.z - 0.1) + (0.5 if abs(p.x - at[0]) < 0.07 * k else 0))))

        def tail(u, v, s=s):
            out = v
            return (at[0] + s * k * (0.02 + 0.13 * out) + (u - 0.5) * 0.07 * k, at[1] - k * (0.03 + 0.10 * out), at[2] + k * (0.035 + 0.02 * math.sin(out * PI)) + (0.010 * k if u == 0.5 else 0) - 0.02 * k * out)
        parts.append(dye(sheet("tail", tail, 2, 3, look(color), both=True), lambda p, n, c: mix(c, dark, 0.3 * max(0, -n.z))))
    return parts


def presents():
    parts = [heap(0, 0, 0.98, 0.72, 0.13, 1.7, 26)]
    top = made("Presents", parts)
    red, blue, yellow = ("#e4444c", "#a82a3a"), ("#3f86d6", "#2a5ca3"), ("#ffc53a", "#d98f1c")
    boxes = ((0.0, 0.20, 0.56, 0.62, 0.05, red, yellow, 1.35), (-0.50, -0.05, 0.42, 0.40, 0.18, yellow, blue, 1.05), (0.50, -0.02, 0.42, 0.38, -0.16, blue, red, 1.05),
             (0.03, -0.42, 0.36, 0.30, 0.04, red, yellow, 0.90))
    for k, (x, y, w, h, turn, (c, dark), (tie, tiedark), size) in enumerate(boxes):
        base = 0.03

        def paint(o, light=c, deep=dark):
            return dye(o, lambda p, n, col: mix(col, deep, 0.75 * max(0.0, n.x) + 0.25 * max(0.0, n.y) + 0.5 * max(0.0, -n.z)))
        body = [paint(box((0, 0, base + h / 2), (w, w, h), c, bevel=0.012)), paint(box((0, 0, base + h / 2), (w * 0.17, w + 0.012, h), tie, bevel=0), tie, tiedark),
                paint(box((0, 0, base + h / 2), (w + 0.012, w * 0.17, h), tie, bevel=0), tie, tiedark)]
        for sx, sz in ((-0.29, 0.25), (0.29, 0.25), (-0.29, 0.62), (0.29, 0.62)):  # a pattern on the paper
            body.append(box((sx * w, -w / 2 - 0.001, base + sz * h), (w * 0.10, 0.006, w * 0.10), "#ffd76a" if c != yellow[0] else "#fff0b8", bevel=0, turn=(0, 0.785, 0)))
            body.append(box((w / 2 + 0.001, sx * w, base + sz * h), (0.006, w * 0.10, w * 0.10), "#ffd76a" if c != yellow[0] else "#fff0b8", bevel=0, turn=(0.785, 0, 0)))
        z = base + h
        lid = [paint(box((0, 0, z + 0.045), (w + 0.05, w + 0.05, 0.10), c, bevel=0.012)), paint(box((0, 0, z + 0.047), (w * 0.18, w + 0.062, 0.106), tie, bevel=0), tie, tiedark),
               paint(box((0, 0, z + 0.047), (w + 0.062, w * 0.18, 0.106), tie, bevel=0), tie, tiedark)] + bow((0, 0, z + 0.10), size, tie, tiedark)
        dark_ = box((0, 0, z - 0.01), (w * 0.9, w * 0.9, 0.012), "#5a2030", bevel=0)
        for o in body + lid + [dark_]:
            dye(o)
            spin(o, (0, 0, turn), (x, y, 0))
        holder = made("Box%d" % k, body + [dark_], (x, y, base), top)
        made("Lid%d" % k, lid, (x, y, z), holder)


def sled():
    top = made("Track", [heap(0, 0.02, 0.62, 0.88, 0.09, 2.2, 24)])
    parts = []
    for k in range(4):
        parts.append(plank((-0.27 + 0.18 * k, 0.08, 0.40), (0.158, 1.10, 0.050), ("#c0834a", "#b67840", "#c58a50", "#b9753f")[k]))
        for y in (-0.30, 0.42):
            parts.append(blob("nail", (0.017, 0.017, 0.010), (-0.27 + 0.18 * k, y, 0.428), look("#6f4526"), around=6, rings=4))
    for y in (-0.28, 0.40):
        parts.append(plank((0, y, 0.350), (0.72, 0.09, 0.055), "#96592f"))
        for s in (-1, 1):
            parts.append(plank((s * 0.31, y, 0.23), (0.07, 0.085, 0.24), WOOD, turn=(0, s * 0.10, 0)))
    for s in (-1, 1):
        x = s * 0.33
        rail = [(x, 0.66, 0.105), (x, 0.30, 0.085), (x, -0.30, 0.085), (x, -0.56, 0.115), (x, -0.70, 0.225), (x, -0.70, 0.350), (x, -0.60, 0.400), (x, -0.525, 0.345), (x, -0.555, 0.285)]
        o = tube("rail", rail, (0.040, 0.044, 0.044, 0.044, 0.044, 0.042, 0.038, 0.034, 0.026), look("#a8683a"), around=8, steps=3, up=(1, 0, 0))
        parts.append(wood(o))
    parts.append(stick((-0.42, -0.60, 0.315), (0.42, -0.60, 0.315), 0.032, WOOD, 8, cut=CUT))
    for x in (-0.10, 0.10):
        parts.append(ring((x, -0.60, 0.315), 0.040, 0.018, ROPE, "x", 8, 5))
    parts.append(tube("rope", [(-0.10, -0.63, 0.29), (-0.16, -0.76, 0.12), (-0.10, -0.90, 0.055), (0.02, -0.95, 0.055), (0.13, -0.88, 0.055), (0.14, -0.75, 0.13), (0.10, -0.63, 0.29)], 0.020,
                      look(ROPE), around=6, steps=4))
    made("Sled", parts, (0, 0, 0.03), top)


def mug_parts(k, z, red="#e8413f"):
    """A mug standing at z, k = 1: 0.42 m high."""
    cup = turned([(0.215 * k, z), (0.245 * k, z + 0.03 * k), (0.275 * k, z + 0.22 * k), (0.285 * k, z + 0.41 * k), (0.265 * k, z + 0.425 * k), (0.245 * k, z + 0.40 * k), (0.235 * k, z + 0.36 * k)],
                 (0, 0, 0), red, around=18, sharp=60)
    parts = [dye(cup, lambda p, n, c: mix(mix(c, "#a3232f", 0.6 * max(0.0, n.x) + 0.7 * max(0.0, -n.z)), "#ff9a90", 0.6 * max(0.0, -0.5 * n.x - 0.7 * n.y - 0.45)))]
    parts.append(tube("handle", [(0.265 * k, 0, z + 0.34 * k), (0.385 * k, 0, z + 0.35 * k), (0.435 * k, 0, z + 0.22 * k), (0.375 * k, 0, z + 0.10 * k), (0.250 * k, 0, z + 0.10 * k)], 0.036 * k, look(red),
                      around=8, steps=3, up=(0, 1, 0)))
    parts.append(turned([(0.240 * k, z + 0.36 * k), (0.0, z + 0.375 * k)], (0, 0, 0), "#7a4a2c", around=14))
    return parts


def cocoa():
    parts = [heap(0, 0, 1.02, 0.84, 0.12, 3.1, 26)]
    w, d = 0.60, 0.42
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(plank((sx * w, sy * d, 0.63), (0.10, 0.10, 1.26), "#96592f"))
        for k in range(3):  # side walls
            parts.append(wood(box((sx * (w - 0.01), -0.25 + 0.25 * k, 0.27), (0.05, 0.236, 0.52), ("#c0834a", "#b67840", "#c58a50")[k], bevel=0)))
        parts.append(plank((sx * (w + 0.02), 0, 0.55), (0.17, 0.80, 0.05), "#c98f55"))
    for k in range(5):
        parts.append(wood(box((-0.44 + 0.22 * k, -d + 0.01, 0.27), (0.206, 0.05, 0.52), ("#c0834a", "#b67840", "#c58a50", "#b9753f", "#c0834a")[k], bevel=0)))
    parts.append(plank((0, -d - 0.06, 0.555), (1.26, 0.24, 0.055), "#d29a5f"))
    parts.append(dye(box((0, d - 0.02, 0.66), (1.16, 0.04, 1.2), "#7a4b2c", bevel=0), lambda p, n, c: mix(c, "#4a2c1c", 0.6 if p.z > 1 else 0.2)))
    parts.append(box((0, 0, 0.10), (1.16, 0.8, 0.02), "#5a3822", bevel=0))
    ridge, eave, half, deep = 1.72, 1.23, 0.80, 0.56
    parts.append(wood(slab([(-0.62, 1.20), (0.62, 1.20), (0, 1.63)], -d - 0.02, -d + 0.03, "#c0834a")))
    for x in (-0.22, 0.0, 0.22):
        parts.append(box((x, -d - 0.022, 1.32 if x else 1.40), (0.010, 0.006, 0.20 if x else 0.36), BARK, bevel=0))
    slope = math.atan2(ridge - eave, half)
    for s in (-1, 1):
        parts.append(plank((s * half / 2, 0, (ridge + eave) / 2 - 0.045), (math.hypot(half, ridge - eave) + 0.03, 2 * deep, 0.05), "#96592f", turn=(0, s * slope, 0)))

    def roof(u, v):
        x, y = 2 * u - 1, 2 * v - 1
        edge = 1 if v in (0, 1) else 0
        hang = 1 if u in (0, 1) else 0
        z = ridge - (ridge - eave) * (abs(x) ** 1.15)
        thick = 0.12 - 0.02 * abs(x) + 0.018 * math.sin(x * 5 + 2)
        drop = (0.13 + 0.05 * math.sin(v * 17 + u * 3)) * hang + (0.10 + 0.045 * math.sin(u * 19 + 2 * v)) * edge
        return (x * (half + 0.05) * (1 - 0.02 * hang), y * (deep + 0.06), z + thick - drop)
    parts.append(cover(roof, 16, 5, True))
    # the awning: stripes with round ends
    n = 8
    for k in range(n):
        x0, x1 = -0.64 + 1.28 * k / n, -0.64 + 1.28 * (k + 1) / n

        def cloth(u, v, x0=x0, x1=x1):
            if v < 0.7:
                t = v / 0.7
                return (x0 + (x1 - x0) * u, -0.44 - 0.27 * t, 1.20 - 0.15 * t + 0.02 * math.sin(PI * t))
            t = (v - 0.7) / 0.3
            return (x0 + (x1 - x0) * u, -0.71 - 0.015 * t, 1.05 - t * (0.045 + 0.055 * math.sin(PI * u) ** 0.6))
        o = sheet("cloth", cloth, 4, 4, look("#f0474a" if k % 2 == 0 else "#fff8ee"), both=True)
        parts.append(dye(o, lambda p, n_, c: mix(c, "#9a2a3a", 0.30 * max(0.0, -n_.z) + (0.13 if p.z < 1.05 else 0))))
    top = made("Cocoa", parts)
    # small cups on the counter
    for k, (x, y) in enumerate(((0.36, -0.49), (-0.40, -0.48))):
        cup = turned([(0.050, 0.58), (0.060, 0.69), (0.050, 0.69), (0.048, 0.67)], (0, 0, 0), ("#7a4a2c", "#3f86d6")[k], around=10)
        cup.data.transform(Matrix.Translation((x, y, 0)))
        made("Cup%d" % k, [cup], (x, y, 0.58), top)
    big = mug_parts(1.0, 0.0)
    cream = []
    for k, (r, z, off) in enumerate(((0.185, 0.41, 0.0), (0.145, 0.485, 0.6), (0.095, 0.55, 1.2))):
        cream.append(tube("cream", [(r * 0.62 * math.cos(a + off), r * 0.62 * math.sin(a + off), z + 0.012 * a) for a in np.linspace(0, 2 * PI, 10)], r * 0.55, look("#fff6e3"), around=8, steps=1))
    cream.append(tube("tip", [(0, 0, 0.55), (0.005, 0, 0.63), (0.035, 0, 0.675)], (0.065, 0.04, 0.006), look("#fff6e3"), around=8, steps=2, up=(0, 1, 0)))
    for o in cream:
        dye(o, lambda p, n, c: mix(c, "#e3c39c", 0.65 * max(0.0, 0.15 - n.z) + 0.25 * max(0.0, n.x)))
    straw = []
    a, b = np.array((0.10, 0.05, 0.38)), np.array((0.235, 0.09, 0.74))
    for k in range(7):
        straw.append(stick(a + (b - a) * k / 7, a + (b - a) * (k + 1) / 7, 0.030, "#ee3f45" if k % 2 == 0 else "#ffffff", 8))
    all_ = big + cream + straw
    for o in all_:
        spin(dye(o), (0, 0.05, -0.12), (0.17, -0.02, 1.76))
    made("Mug", all_, (0.17, -0.02, 1.78), top)


def fort():
    parts = [heap(0, 0, 1.06, 0.86, 0.13, 0.2, 26)]
    rng = np.random.default_rng(4)
    w, d, t = 0.72, 0.50, 0.20  # the middle lines of the walls, their thickness
    snow_, side = "#f6fbff", "#9fc0e2"

    def brick(x, y, z, sx, sy, sz):
        o = box((x + rng.uniform(-0.006, 0.006), y + rng.uniform(-0.008, 0.008), z), (sx - 0.012, sy - 0.012, sz - 0.012), snow_, bevel=0.030, turn=(0, 0, rng.uniform(-0.02, 0.02)))
        parts.append(dye(o, lambda p, n, c, tone=rng.uniform(0, 0.10): mix(mix(c, side, 0.62 * max(0.0, n.x) + 0.18 * max(0.0, -n.y) + 0.8 * max(0.0, -n.z) + tone), "#ffffff", 0.7 * max(0.0, n.z))))
    h = 0.215
    for row in range(3):
        z = 0.02 + h * (row + 0.5)
        shift = row % 2
        # front, with a gate on the right
        edges = [-w - t / 2] + ([-0.42, -0.02] if shift else [-0.62, -0.22, 0.02]) + ([0.02] if shift else [])
        edges = sorted(set(edges))
        for a, b in zip(edges, edges[1:]):
            brick((a + b) / 2, -d, z, b - a, t, h)
        brick(0.70, -d, z, 0.24, t, h)
        for s in (-1, 1):  # the sides
            cut = (-0.40, 0.02, 0.60) if shift else (-0.40, -0.14, 0.24, 0.60)
            for a, b in zip(cut, cut[1:]):
                brick(s * w, (a + b) / 2, z, t, b - a, h)
        cut = (-0.62, -0.10, 0.40, 0.62) if shift else (-0.62, -0.32, 0.18, 0.62)
        for a, b in zip(cut, cut[1:]):
            brick((a + b) / 2, d, z, b - a, t, h)
    brick(0.31, -d, 0.02 + 2.62 * h, 0.60, t, 0.165)  # over the gate
    top = 0.02 + 3 * h
    for x, y, k in ((-w, -d, 1.15), (w, -d, 1.15), (-w, d, 1.15), (w, d, 1.15), (-0.24, -d, 0.9), (0.26, -d, 0.9), (-0.22, d, 0.9), (0.26, d, 0.9), (-w, 0.02, 0.9), (w, 0.02, 0.9)):
        brick(x, y, top + 0.085 * k + (0.03 if k > 1 else 0), 0.24 * k, 0.24 * k, 0.21 * k)
    for at, size in (((-0.35, -d, 0.33), (0.90, 0.13, 0.62)), ((0.70, -d, 0.33), (0.20, 0.13, 0.62)), ((0.3, -d, 0.60), (0.6, 0.13, 0.08)), ((0, d, 0.33), (1.5, 0.13, 0.62)),
                     ((-w, 0, 0.33), (0.13, 1.0, 0.62)), ((w, 0, 0.33), (0.13, 1.0, 0.62))):  # the joints
        parts.append(box(at, size, "#b9d2ec", bevel=0))
    # the gate is round above and dark inside, with two steps
    hole = [(0.23, 0.0)] + [(0.23 * math.cos(a), 0.25 + 0.23 * math.sin(a)) for a in np.linspace(0, PI, 9)] + [(-0.23, 0.0)]
    parts.append(slab(hole, -d - 0.108, -d, "#6f9bcb", middle=(0.31, 0.03)))
    parts.append(slab([(x * 0.80, z * 0.86) for x, z in hole], -d - 0.112, -d, "#5484b8", middle=(0.31, 0.03)))
    parts.append(dye(box((0.31, -d, 0.28), (0.58, 0.19, 0.54), "#e6f1fb", bevel=0), lambda p, n, c: mix(c, side, 0.2)))
    for k in range(2):
        brick(0.31, -d - 0.16 - 0.13 * k, 0.09 - 0.035 * k, 0.50, 0.17, 0.17 - 0.07 * k)
    made("Fort", parts)


def pinwheel():
    pole = tube("pole", [(0, 0.03, -0.03), (0.01, 0.03, 0.6), (0, 0.03, 1.24)], (0.044, 0.040, 0.036), look(WOOD), around=9, steps=3, up=(0, 1, 0))
    top = made("Pinwheel", [wood(pole), heap(0, 0, 0.50, 0.42, 0.14, 2.9, 20)])
    parts, mid = [], 1.20
    for k, (c, dark) in enumerate((("#ffcb36", "#d9901c"), ("#ee4a4d", "#a92a3a"), ("#3f8ae0", "#2459a8"), ("#46b655", "#237a3c"))):
        def blade(u, v):  # a wedge of paper, the far side rolled over to the front
            a = math.radians(74) * math.sin(PI / 2 * 1.34 * v)
            r = 0.68 * (0.05 + 0.95 * u) * (1 - 0.34 * v ** 1.6)
            return (r * math.cos(a), -0.02 - 0.21 * u * v ** 1.5 - 0.03 * u, r * math.sin(a))
        o = sheet("blade", blade, 5, 9, look(c), both=True)

        def tone(p, n, col, dark=dark):
            a = math.degrees(math.atan2(p.z, p.x))
            front = n.y < 0
            return mix(mix(col, dark, (0.55 if not front else 0.0) + 0.5 * max(0.0, (a - 50) / 24) * front), "#ffffff", 0.45 * max(0.0, 1 - abs(a - 30) / 13) if front else 0)
        dye(o, tone)
        parts.append(spin(o, (0, -k * PI / 2 - 0.35, 0), (0, 0, mid)))
    parts.append(blob("hub", (0.080, 0.065, 0.080), (0, -0.085, mid), look("#f0a35c"), around=12, rings=8))
    parts.append(stick((0, -0.05, mid), (0, 0.05, mid), 0.022, STEEL, 6))
    made("Wheel", parts, (0, 0, mid), top)


def birdhouse():
    parts = [heap(0, 0, 0.52, 0.44, 0.14, 1.1, 20), plank((0, 0.03, 0.42), (0.14, 0.14, 0.92), WOOD)]
    parts.append(plank((0.15, 0.02, 0.72), (0.06, 0.07, 0.34), "#96592f", turn=(0, 0.75, 0)))
    parts.append(plank((0, -0.02, 0.895), (0.72, 0.62, 0.055), "#b67840"))
    z = 0.92
    body = slab([(-0.23, z), (0.23, z), (0.23, z + 0.36), (0, z + 0.58), (-0.23, z + 0.36)], -0.21, 0.21, "#cd9457", bevel=0.010, edge="#e0b07a")
    parts.append(wood(body, "#8a5530"))
    for s in (-1, 1):
        for k in range(3):
            parts.append(box((s * 0.232, -0.105 + 0.105 * k, z + 0.18), (0.006, 0.008, 0.35), "#96602f", bevel=0))
    for x in (-0.12, 0.12):
        parts.append(box((x, -0.212, z + 0.17), (0.007, 0.006, 0.30), "#a56c3a", bevel=0))
    hole = z + 0.285
    parts += [turned([(0.090, 0), (0.0, 0.001)], (0, 0, 0), "#4a2a1c", around=16), ring((0, -0.212, hole), 0.094, 0.013, "#96602f", "y", 16, 5)]
    spin(dye(parts[-2]), (PI / 2, 0, 0), (0, -0.214, hole))
    parts.append(stick((0, -0.20, z + 0.115), (0, -0.36, z + 0.115), 0.021, WOOD, 7, cut=CUT))
    slope = math.atan2(0.27, 0.28)
    for s in (-1, 1):
        parts.append(plank((s * 0.175, -0.01, z + 0.435), (0.50, 0.60, 0.045), "#a8683a", turn=(0, s * slope, 0)))

    def roof(u, v):
        x, y = 2 * u - 1, 2 * v - 1
        rim = 1 if u in (0, 1) or v in (0, 1) else 0
        reach = 0.265 + 0.06 * math.sin(v * 9 + (0 if x < 0 else 2.2))
        thick = 0.085 - 0.02 * x * x + 0.012 * math.sin(6 * v + 2 * x)
        return (x * reach, -0.01 + y * 0.31, z + 0.655 - abs(x) * reach * 0.965 * (0.55 + 0.45 * abs(x)) + thick * (1 - rim) - 0.045 * rim)
    parts.append(cover(roof, 12, 8, True))
    parts += [pile(-0.20, -0.25, 0.14, 0.065, 0.045, 0.922, 0.5, 10), pile(0.25, -0.20, 0.09, 0.10, 0.045, 0.922, 1.5, 10), pile(0.02, -0.29, 0.07, 0.035, 0.03, 0.922, 2.5, 8)]
    made("Birdhouse", parts)


def bird():
    """The little one living there, looks to -Y, stands at 0."""
    body = blob("body", (0.085, 0.105, 0.085), (0, 0.01, 0.095), look("#4aa7ea"), rot=(-0.25, 0, 0), around=12, rings=9)
    dye(body, lambda p, n, c: mix(c, "#ffb35a", 2.2 * max(0.0, -n.y - 0.35 * n.z - 0.15)))
    head = blob("head", (0.070, 0.068, 0.066), (0, -0.055, 0.180), look("#4aa7ea"), around=12, rings=8)
    dye(head, lambda p, n, c: mix(c, "#ffffff", 1.6 * max(0.0, -n.y - 0.9 * n.z - 0.45)))
    parts = [body, head, blob("beak", (0.016, 0.038, 0.014), (0, -0.128, 0.176), look("#ffb02e"), taper=0.8, around=7, rings=5),
             tube("tail", [(0, 0.09, 0.09), (0, 0.20, 0.105)], (0.030, 0.036), look("#2f7fc4"), around=6, steps=2, wide=1.4)]
    for s in (-1, 1):
        parts.append(blob("eye", (0.012, 0.010, 0.014), (s * 0.036, -0.110, 0.196), look(COAL), around=7, rings=5))
        parts.append(stick((s * 0.03, 0.0, 0.03), (s * 0.03, -0.015, 0.0), 0.007, "#ffb02e", 5))
    top = made("Bird", parts)
    for s in (-1, 1):
        wing = blob("wing", (0.090, 0.055, 0.014), (s * 0.085, 0, 0), look("#2f7fc4"), around=8, rings=6)
        made("WingR" if s < 0 else "WingL", [spin(wing, (0, 0, 0), (s * 0.065, 0.01, 0.125))], (s * 0.065, 0.01, 0.125), top)


def fishchest():
    w, d, h = 0.94, 0.62, 0.42
    parts = [heap(0, 0, 0.78, 0.62, 0.13, 0.7, 24)]
    brown = "#9c5f38"

    def gold(o):
        return dye(o, lambda p, n, c: mix(mix(c, DARKGOLD, 0.65 * max(0.0, n.x) + 0.7 * max(0.0, -n.z)), LIGHTGOLD, 0.5 * max(0.0, n.z * 0.7 - n.x * 0.5)))
    for k in range(3):  # the boards of the walls, hollow
        z = 0.05 + (h - 0.05) * (k + 0.5) / 3
        c = (brown, "#a86a40", brown)[k]
        t = (h - 0.05) / 3 - 0.008
        parts += [wood(box((0, s * (d / 2 - 0.03), z), (w - 0.05, 0.05, t), c, bevel=0)) for s in (-1, 1)]
        parts += [wood(box((s * (w / 2 - 0.03), 0, z), (0.05, d - 0.05, t), c, bevel=0)) for s in (-1, 1)]
    parts.append(box((0, 0, 0.23), (w - 0.10, d - 0.10, 0.02), "#46708c", bevel=0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(gold(box((sx * (w / 2 - 0.035), sy * (d / 2 - 0.035), h / 2 + 0.02), (0.105, 0.105, h - 0.02), GOLD, bevel=0.012)))
    for z, t in ((0.055, 0.075), (h - 0.03, 0.065)):
        for s in (-1, 1):
            parts.append(gold(box((0, s * (d / 2 - 0.022), z), (w - 0.10, 0.062, t), GOLD, bevel=0.008)))
            parts.append(gold(box((s * (w / 2 - 0.022), 0, z), (0.062, d - 0.10, t), GOLD, bevel=0.008)))
    plate = [(0.075 * math.cos(a), 0.05 + 0.075 * math.sin(a)) for a in np.linspace(PI, 2 * PI, 9)] + [(0.075, 0.10), (-0.075, 0.10)]
    parts.append(gold(slab(plate, -d / 2 - 0.030, -d / 2 + 0.01, GOLD, bevel=0.008, middle=(0, 0.27), edge=LIGHTGOLD)))
    parts += [blob("key", (0.017, 0.008, 0.017), (0, -d / 2 - 0.031, 0.335), look("#5a3520"), around=9, rings=4), box((0, -d / 2 - 0.031, 0.305), (0.014, 0.010, 0.05), "#5a3520", bevel=0)]
    for s in (-1, 1):
        parts.append(gold(tube("handle", [(s * w / 2, -0.10, 0.27), (s * (w / 2 + 0.06), -0.09, 0.20), (s * (w / 2 + 0.06), 0.09, 0.20), (s * w / 2, 0.10, 0.27)], 0.017, look(GOLD), around=6, steps=3)))
        for x in (-0.27, 0.27):
            parts.append(blob("rivet", (0.018, 0.012, 0.018), (x, -d / 2 - 0.010, 0.055 if s < 0 else h - 0.03), look(LIGHTGOLD), around=7, rings=4))
    top = made("Fishchest", parts)
    places = ((-0.20, -0.09, 0.44, 0.22, 0.50, 0.55), (0.14, 0.10, 0.50, -0.20, 0.30, 0.60), (0.20, -0.12, 0.43, PI - 0.25, 0.45, 0.52), (-0.10, 0.13, 0.44, PI + 0.2, 0.25, 0.50))
    for k, (x, y, z, turn, up, size) in enumerate(places):
        made("Fish%d" % k, trout(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(-up, 4, "Y") @ Matrix.Rotation(0.5, 4, "X"), size), (x, y, z), top)
    # the lid, modelled closed and turned open round its hinge
    r, hinge = d / 2, Vector((0, d / 2 - 0.02, h))
    lid = []
    for k in range(5):
        a0, a1 = PI * k / 5, PI * (k + 1) / 5

        def board(u, v, a0=a0, a1=a1):
            a = a0 + (a1 - a0) * (0.03 + 0.94 * v)
            return ((2 * u - 1) * (w / 2 - 0.02), -math.cos(a) * r, h + 0.03 + math.sin(a) * r * 0.86)
        o = sheet("board", board, 1, 2, look((brown, "#a86a40")[k % 2]))
        if o.data.polygons[0].normal.dot(Vector((0, -math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)))) < 0:
            o.data.flip_normals()
            o.data.update()
        lid.append(wood(o))

    def inside(u, v):
        a = PI * v
        return ((2 * u - 1) * (w / 2 - 0.05), -math.cos(a) * (r - 0.03), h + 0.03 + math.sin(a) * (r - 0.03) * 0.86)
    o = sheet("inside", inside, 1, 8, look("#6f4026"))
    if o.data.polygons[4].normal.z > 0:
        o.data.flip_normals()
        o.data.update()
    lid.append(o)
    half = [(math.cos(a) * r, math.sin(a) * r * 0.86) for a in np.linspace(0, PI, 11)]
    for s in (-1, 1):
        for x, c in ((s * (w / 2 - 0.02), "#a86a40"), (s * (w / 2 - 0.035), "#6f4026")):
            o = _object("end", [(x, y, h + 0.03 + z) for y, z in half], [tuple(range(11))], look(c))
            if (o.data.polygons[0].normal.x * s > 0) != (c == "#a86a40"):
                o.data.flip_normals()
                o.data.update()
            o.data.polygons[0].use_smooth = False
            lid.append(o)
        arc = [(s * (w / 2 - 0.045), y * 1.03, h + 0.03 + z * 1.03) for y, z in half]
        lid.append(gold(tube("band", arc, 0.034, look(GOLD), around=6, steps=1, wide=1.5, up=(1, 0, 0))))
    for y in (-r + 0.01, r - 0.01):
        lid.append(gold(box((0, y, h + 0.035), (w - 0.02, 0.055, 0.065), GOLD, bevel=0.008)))
    lid.append(gold(box((0, -r - 0.015, h + 0.04), (0.13, 0.05, 0.17), GOLD, bevel=0.012)))
    for o in lid:
        dye(o)
        spin(o, (-1.05, 0, 0), (0, 0, 0), hinge)
    made("Lid", lid, tuple(hinge), top)


def herring():
    made("Herring", trout(Matrix.Rotation(-PI / 2, 4, "Z"), 0.62))


def balloon():
    low, skirt = 0.30, 1.30  # the bottom of the basket and of the balloon
    parts = [stick((-0.80, -0.12, -0.05), (-0.86, -0.13, 0.33), 0.062, WOOD, 9, cut=CUT), heap(-0.80, -0.12, 0.27, 0.23, 0.09, 1.2, 14)]
    for k in range(2):
        parts.append(ring((-0.845, -0.127, 0.215 + 0.035 * k), 0.070, 0.022, ROPE, "z", 9, 5))
    top = made("Balloon", parts)
    weave = turned([(0.30, 0.0), (0.355, 0.04), (0.375, 0.12), (0.385, 0.20), (0.395, 0.28), (0.41, 0.36), (0.37, 0.37), (0.35, 0.08)], (0, 0, low), "#c08a4c", around=20, sharp=60)
    dye(weave, lambda p, n, c: mix(c, "#7d5226", (0.42 if (round(math.atan2(p.y, p.x) / (2 * PI) * 20) + round((p.z - low) / 0.08)) % 2 else 0.0) + 0.3 * max(0.0, n.x) + (0.5 if n.x * p.x + n.y * p.y < 0 else 0)))
    basket = [weave, ring((0, 0, low + 0.37), 0.395, 0.034, "#d3a062", "z", 18, 6)]
    for k in range(4):
        a = PI / 4 + PI / 2 * k
        x, y = 0.425 * math.cos(a), 0.425 * math.sin(a)
        sack = turned([(0.02, -0.215), (0.062, -0.18), (0.070, -0.12), (0.040, -0.055), (0.020, -0.035), (0.038, -0.005)], (x * 1.06, y * 1.06, low + 0.35), "#cda06a", around=8, sharp=80)
        basket.append(dye(sack, lambda p, n, c: mix(c, "#8f6536", 0.6 * max(0.0, n.x - 0.2 * n.z) + 0.3 * max(0, -n.z))))
    hold = made("Basket", basket, (0, 0, low), top)
    lines = []
    for k in range(4):
        a = PI / 4 + PI / 2 * k
        lines.append(stick((0.40 * math.cos(a), 0.40 * math.sin(a), low + 0.37), (0.27 * math.cos(a), 0.27 * math.sin(a), skirt + 0.02), 0.016, "#d3a062", 5))
    made("Lines", lines, (0, 0, low + 0.37), hold)
    form = smooth([(0.27, 0.0), (0.30, 0.12), (0.47, 0.36), (0.655, 0.66), (0.715, 0.94), (0.645, 1.20), (0.44, 1.38), (0.12, 1.46)], 2)
    bag = []
    for k in range(10):
        a0 = 2 * PI * k / 10 - PI / 2 - PI / 10

        def gore(u, v):
            r, z = form[round(v * (len(form) - 1))]
            r *= 1 + 0.045 * math.sin(PI * u) * math.sin(PI * min(1.0, v * 1.1))
            a = a0 + 2 * PI / 10 * u
            return (r * math.cos(a), r * math.sin(a), skirt + z)
        c, dark = (("#ffce3a", "#d8901d"), ("#3f8ede", "#2459a8"), ("#ee4a4d", "#a52a3a"), ("#ffce3a", "#d8901d"), ("#3f8ede", "#2459a8"), ("#ee4a4d", "#a52a3a"), ("#ffce3a", "#d8901d"),
                   ("#3f8ede", "#2459a8"), ("#ffce3a", "#d8901d"), ("#ee4a4d", "#a52a3a"))[k]
        o = sheet("gore", gore, 3, len(form) - 1, look(c))
        if o.data.polygons[12].normal.dot(Vector((math.cos(a0 + 0.3), math.sin(a0 + 0.3), 0))) < 0:
            o.data.flip_normals()
            o.data.update()
        bag.append(dye(o, lambda p, n, col, dark=dark: mix(mix(col, dark, 0.55 * max(0.0, n.x * 0.7 - n.z * 0.6)), "#ffffff", 1.8 * max(0.0, -0.5 * n.x - 0.62 * n.y + 0.62 * n.z - 0.80))))
    bag.append(blob("cap", (0.17, 0.17, 0.045), (0, 0, skirt + 1.455), look("#ffd23c"), around=12, rings=5))
    neck = turned([(0.245, -0.10), (0.285, -0.09), (0.29, 0.03), (0.255, 0.04)], (0, 0, skirt), "#d93c44", around=18, sharp=50)
    bag.append(dye(neck, lambda p, n, c: mix(c, "#8f2433", 0.6 * max(0.0, n.x) + 0.4 * max(0.0, -n.z))))
    mid = 0.83
    swag = [(0.728 * math.cos(a), 0.728 * math.sin(a), skirt + mid - 0.045 * abs(math.sin(5 * (a + PI / 2)))) for a in np.linspace(0, 2 * PI, 40, endpoint=False)]
    bag.append(tube("swag", swag, 0.017, look("#d3a062"), around=5, steps=1, closed=True))
    for k in range(4):
        a = PI / 4 + PI / 2 * k
        c, s = math.cos(a), math.sin(a)
        bag.append(tube("line", [(0.735 * c, 0.735 * s, skirt + mid - 0.02), (0.69 * c, 0.69 * s, skirt + 0.55), (0.49 * c, 0.49 * s, skirt + 0.24), (0.30 * c, 0.30 * s, skirt - 0.02)], 0.012, look("#d3a062"), around=4, steps=2))
    made("Envelope", bag, (0, 0, skirt), hold)
    # the rope to the peg: one metre long, stretched by the game
    rope = made("Rope", [stick((0, 0, 0), (0, 0, 1), 0.020, ROPE, 6)], (0, 0, 0))
    a, b = Vector((-0.845, -0.127, 0.24)), Vector((-0.36, 0, low + 0.10))
    rope.rotation_mode = "QUATERNION"
    rope.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    rope.location, rope.scale = a, (1, 1, (b - a).length)
    rope.parent = top


# --- the second sheet ---

def patch(surface, middle, outline, color, high=0.012, around=16, rings=2, kind="soft"):
    """A raised piece on a round body: surface(a, z, out) -> point, a = the angle from the front, outline(t) -> (a, z) seen from the middle."""
    def point(u, v):
        a, z = outline(2 * PI * u)
        return surface(middle[0] + a * (1 - v), middle[1] + z * (1 - v), high * min(1.0, 0.3 + 2.0 * v))
    o = sheet("patch", point, around, rings, look(color, kind), closed=True)
    if o.data.polygons[around + 1].normal.y > 0:
        o.data.flip_normals()
        o.data.update()
    return o


def oval(w, h):
    return lambda t: (w * math.cos(t), h * math.sin(t))


def shine_of(p, n, c, dark, light="#ffffff", much=0.6):
    """Like lit from the left above, for round shiny things."""
    out = mix(c, dark, 0.55 * max(0.0, 0.5 * n.x - 0.5 * n.z + 0.1))
    return mix(out, light, much * max(0.0, (-0.45 * n.x - 0.62 * n.y + 0.64 * n.z - 0.80) * 5))


def gramophone():
    parts = [heap(0, 0.02, 0.74, 0.62, 0.12, 2.0, 24)]
    parts += [plank((0, 0, 0.075), (0.80, 0.70, 0.09), "#96592f"), plank((0, 0, 0.23), (0.66, 0.58, 0.28), "#a8683a", dark="#6f4022"), plank((0, 0, 0.385), (0.76, 0.66, 0.055), "#b9753f")]
    for s in (-1, 1):
        parts.append(wood(box((s * 0.31, -0.285, 0.23), (0.05, 0.03, 0.26), "#bd7f46", bevel=0)))
    parts.append(dye(box((0, -0.297, 0.235), (0.24, 0.02, 0.13), GOLD, bevel=0.012), lambda p, n, c: mix(c, DARKGOLD, 0.5 * max(0.0, p.x / 0.12))))
    for x in (-0.085, 0.085):
        parts.append(blob("screw", (0.013, 0.008, 0.013), (x, -0.310, 0.235), look(DARKGOLD), around=6, rings=3))
    parts.append(pile(0.20, -0.22, 0.12, 0.055, 0.035, 0.412, 0.3, 9))
    # the arm with the needle
    parts += [blob("needle", (0.048, 0.030, 0.048), (0.10, -0.02, 0.490), look(STEEL), around=10, rings=6), tube("arm", [(0.10, 0.0, 0.50), (0.22, 0.12, 0.56), (0.22, 0.24, 0.56)], 0.022, look(STEEL), around=7, steps=3),
              turned([(0.055, 0.41), (0.05, 0.50), (0.040, 0.60)], (0.20, 0.255, 0), STEEL, around=9)]
    top = made("Gramophone", parts)
    disc = turned([(0.265, 0.0), (0.270, 0.012), (0.262, 0.024), (0.10, 0.024)], (0, 0, 0), "#33343e", around=24)
    dye(disc, lambda p, n, c: mix(c, "#8d93a6", 0.75 * max(0.0, math.cos(2 * math.atan2(p.y, p.x)) - 0.72) * 3 * min(1.0, p.length * 6)))
    label = turned([(0.095, 0.024), (0.092, 0.030), (0.02, 0.030)], (0, 0, 0), "#ee5a48", around=14)
    dye(label, lambda p, n, c: mix(c, "#ffd76a", 0.9 if p.y > 0.05 else 0))
    pin = turned([(0.014, 0.02), (0.012, 0.065)], (0, 0, 0), STEEL, around=6)
    for o in (disc, label, pin):
        spin(o, (0, 0, 0), (-0.06, -0.03, 0.418))
    made("Record", [disc, label, pin], (-0.06, -0.03, 0.418), top)
    # the horn: a flower of brass
    foot = Vector((0.20, 0.255, 0.60))
    d = Vector((-0.42, -0.72, 0.42)).normalized()
    start = Vector((0.165, 0.20, 0.78))
    side = d.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(d)
    form = [(0.0, 0.048), (0.14, 0.070), (0.27, 0.115), (0.37, 0.185), (0.45, 0.275), (0.50, 0.365), (0.515, 0.425), (0.50, 0.445)]

    def bell(u, v, inner=0.0):
        k = round(v * (len(form) - 1))
        far, r = form[k]
        a = 2 * PI * u
        petal = abs(math.sin(4 * a))
        r = r * (1 + 0.10 * (petal - 0.6) * (k / 7) ** 2) - inner
        q = start + d * (far - 0.03 * (1 - petal) * (k / 7) ** 3 + inner * 0.3) + side * r * math.cos(a) + up * r * math.sin(a)
        return tuple(q)
    horn = []
    for inner in (0.0, 0.012):
        o = sheet("bell", lambda u, v, i=inner: bell(u, v, i), 24, 7, look(GOLD), closed=True)
        looks_out = (o.data.polygons[24 * 4].normal.dot(o.data.polygons[24 * 4].center - (start + d * 0.40)) > 0)
        if looks_out == (inner > 0):
            o.data.flip_normals()
            o.data.update()

        def brass(p, n, c, inner=inner):
            rel = p - start
            far = min(1.0, max(0.0, rel.dot(d) / 0.5))
            a = math.atan2(rel.dot(up), rel.dot(side))
            crease = 0.40 * (1 - abs(math.sin(4 * a))) ** 3
            if inner:
                return mix(mix(mix(c, "#7a4a14", 0.95 - 1.05 * far), DARKGOLD, crease), LIGHTGOLD, 0.55 * max(0.0, far - 0.55) + 0.3 * max(0.0, math.cos(a - 2.2)) * far)
            return mix(mix(c, DARKGOLD, 0.8 * max(0.0, 0.5 * n.x - 0.6 * n.z + 0.1) + crease), LIGHTGOLD, 0.7 * max(0.0, n.z * 0.7 - n.x * 0.4 - 0.2))
        horn.append(dye(o, brass))
    neck = tube("neck", [tuple(foot - Vector((0, 0, 0.02))), (0.205, 0.285, 0.70), tuple(start - d * 0.03), tuple(start + d * 0.03)], (0.036, 0.040, 0.046, 0.050), look(GOLD), around=9, steps=3)
    horn += [dye(neck, lambda p, n, c: mix(c, DARKGOLD, 0.7 * max(0.0, 0.6 * n.x - 0.4 * n.z))), ring(tuple(start), 0.046, 0.016, DARKGOLD, "y", 10, 5)]
    made("Horn", horn, tuple(foot), top)
    crank = [tube("crank", [(0.33, 0.02, 0.24), (0.42, 0.02, 0.24), (0.44, 0.02, 0.22), (0.44, 0.02, 0.15), (0.46, 0.02, 0.13), (0.50, 0.02, 0.13)], 0.018, look(STEEL), around=6, steps=2, up=(0, 1, 0)),
             wood(stick((0.49, 0.02, 0.13), (0.62, 0.02, 0.13), 0.034, WOOD, 8, cut=CUT)), blob("hub", (0.018, 0.04, 0.04), (0.335, 0.02, 0.24), look(STEEL), around=9, rings=5)]
    made("Crank", crank, (0.33, 0.02, 0.24), top)


def log(a, b, r, seed=0.0, around=10):
    o = stick(a, b, r, WOOD, around, cut=CUT)
    return dye(o, lambda p, n, c: c if c[0] > 0.6 else mix(c, BARK, 0.40 * max(0.0, 0.5 + n.x - 0.5 * n.z) + 0.35 * max(0.0, math.sin(9 * math.atan2(n.y, n.x) + 5 * p.z + 7 * p.x + seed))))


def disco():
    x = -0.40
    parts = [heap(x + 0.05, 0, 0.56, 0.46, 0.15, 0.9, 20), log((x - 0.02, 0.04, -0.05), (x, 0.04, 1.86), 0.082, 0.3), log((x - 0.20, 0.0, 1.62), (0.56, 0.0, 1.74), 0.056, 1.1),
             log((x + 0.05, 0.03, 1.22), (x + 0.38, 0.02, 1.66), 0.036, 2.0, 7), snow((0.12, 0.12, 0.075), (x, 0.04, 1.875)), snow((0.05, 0.05, 0.06), (x - 0.06, -0.04, 1.83), around=7, rings=5),
             snow((0.24, 0.062, 0.042), (0.10, 0.0, 1.735), rot=(0, -0.13, 0), around=10), snow((0.03, 0.02, 0.10), (x - 0.03, -0.045, 0.75), around=7, rings=5)]
    for k in range(3):  # the rope round the crossing
        parts.append(tube("coil", [(x + 0.105 * math.cos(a) * (1 if k < 2 else 0.9), 0.02 + 0.105 * math.sin(a), 1.645 + (0.055 if k == 0 else -0.055 if k == 1 else 0.0) * math.cos(a)) for a in np.linspace(0, 2 * PI, 9, endpoint=False)],
                          0.020, look(ROPE), around=5, steps=1, closed=True))
    parts.append(ring((0.34, 0.0, 1.705), 0.072, 0.014, STEEL, "x", 10, 5))
    top = made("Disco", parts)
    mid, r = Vector((0.34, 0.0, 1.13)), 0.36
    ball = blob("ball", (r, r, r), tuple(mid), look("#c9d6e6", "ice"), around=18, rings=11)
    tones = ("#eef4fb", "#b9c9de", "#93a8c6", "#d5e1f0", "#a9bbd4", "#c4b9e6", "#9fd4ec", "#f0c6dc")
    for c in tones[1:]:
        ball.data.materials.append(look(c, "ice"))
    ball.data.materials.append(look("#ffffff", "glow"))
    ball.data.materials.append(look("#dff4ff", "glow"))
    ball.data.materials[0] = look(tones[0], "ice")
    rng = np.random.default_rng(12)
    for p in ball.data.polygons:
        p.material_index = int(rng.choice([0, 1, 2, 3, 4, 0, 1, 3, 5, 6, 7, 4, 2, 5, 8, 9]))
        p.use_smooth = False
    holder = [dye(ball), turned([(0.075, 0.33), (0.060, 0.40), (0.02, 0.42)], tuple(mid), STEEL, around=9), stick(tuple(mid + Vector((0, 0, 0.40))), (0.34, 0, 1.65), 0.013, STEEL, 5),
              ring((0.34, 0.0, 1.59), 0.035, 0.012, STEEL, "y", 8, 5)]
    made("Ball", holder, tuple(mid), top)


def gnome():
    parts = [heap(0, 0.02, 0.56, 0.46, 0.10, 1.9, 20)]
    for s in (-1, 1):
        boot = blob("boot", (0.105, 0.165, 0.085), (s * 0.125, -0.055, 0.095), look("#7d4a2b"), around=8, rings=5)
        parts.append(dye(boot, lambda p, n, c: mix(c, "#4d2c1a", 0.7 * max(0.0, -n.z) + 0.3 * max(0.0, n.x))))
        parts.append(turned([(0.088, 0.09), (0.092, 0.20), (0.100, 0.215), (0.095, 0.24), (0.07, 0.24)], (s * 0.125, 0.0, 0), "#8d5633", around=11))
        parts.append(turned([(0.075, 0.22), (0.10, 0.28), (0.11, 0.36)], (s * 0.105, 0, 0), "#6c7f3c", around=10))
    top = made("Gnome", parts)
    blue, dark = "#3f7fc4", "#28548c"

    def cloth(p, n, c):
        return mix(c, dark, 0.65 * max(0.0, n.x * 0.8 - n.z * 0.4) + (0.35 if p.z < 0.345 else 0))
    coat = turned([(0.255, 0.30), (0.262, 0.335), (0.235, 0.44), (0.225, 0.52), (0.215, 0.62), (0.17, 0.74), (0.10, 0.80)], (0, 0, 0), blue, around=16, deep=0.86, sharp=80)
    body = [dye(coat, cloth), dye(turned([(0.243, 0.425), (0.243, 0.485)], (0, 0, 0), "#5b3520", around=14, deep=0.88)), box((0, -0.218, 0.455), (0.095, 0.03, 0.080), GOLD, bevel=0.010), box((0, -0.234, 0.455), (0.05, 0.012, 0.04), "#5b3520", bevel=0)]
    for s in (-1, 1):
        body.append(dye(tube("sleeve", [(s * 0.17, 0.0, 0.70), (s * 0.275, -0.05, 0.60), (s * 0.265, -0.18, 0.505), (s * 0.20, -0.275, 0.50)], (0.075, 0.082, 0.080, 0.074), look(blue), around=8, steps=2), cloth))
        body.append(dye(blob("hand", (0.062, 0.055, 0.060), (s * 0.165, -0.325, 0.515), look("#f7c09a"), around=7, rings=5), lambda p, n, c: mix(c, "#d98d68", 0.6 * max(0.0, -n.z))))
        for k in range(3):
            body.append(blob("finger", (0.020, 0.020, 0.034), (s * (0.135 + 0.032 * k), -0.372, 0.545 - 0.005 * k), look("#f7c09a"), rot=(0.4, 0, 0), around=4, rings=3))
    made("Body", body, (0, 0, 0.32), top)
    made("Fish", trout(Matrix.Translation((0.02, -0.355, 0.585)) @ Matrix.Rotation(-0.16, 4, "Y") @ Matrix.Rotation(0.1, 4, "Z"), 0.72), (0, -0.33, 0.55), top)
    skin = "#f9c7a2"
    z = 0.93
    head = [dye(blob("face", (0.215, 0.195, 0.190), (0, -0.01, z + 0.01), look(skin), around=12, rings=8), lambda p, n, c: mix(c, "#f08f80", 0.85 * max(0.0, 1 - math.hypot(abs(p.x) - 0.120, (p.z - z + 0.025) * 1.15) / 0.060) if p.y < 0 else 0.0))]
    for s in (-1, 1):
        head += [blob("ear", (0.040, 0.03, 0.058), (s * 0.212, 0.0, z + 0.005), look(skin), around=7, rings=4),
                 blob("brow", (0.050, 0.024, 0.018), (s * 0.090, -0.176, z + 0.098), look("#ffffff"), rot=(0, s * 0.30, s * 0.35), around=6, rings=3)]
    white, grey = "#fdfdff", "#c4d0e2"

    def hair(o):
        return dye(o, lambda p, n, c: mix(c, grey, 0.55 * max(0.0, n.x) + 0.7 * max(0.0, -n.z) + 0.12 * (1 + math.sin(p.x * 60))))
    beard = blob("beard", (0.205, 0.115, 0.215), (0, -0.095, z - 0.180), look(white), around=13, rings=7)
    for v in beard.data.vertices:  # pointed locks below
        low = max(0.0, (z - 0.19 - v.co.z) / 0.2)
        v.co.z -= 0.022 * low * (1 + math.sin(v.co.x * 52))
    head.append(hair(beard))
    for s in (-1, 1):
        head.append(hair(blob("side", (0.055, 0.08, 0.125), (s * 0.185, -0.030, z - 0.085), look(white), around=7, rings=5)))
        head.append(hair(tube("moustache", [(s * 0.005, -0.208, z - 0.062), (s * 0.075, -0.225, z - 0.070), (s * 0.145, -0.205, z - 0.080), (s * 0.185, -0.175, z - 0.055)], (0.030, 0.042, 0.032, 0.008), look(white), around=7, steps=2)))
    head.append(dye(blob("mouth", (0.034, 0.02, 0.022), (0, -0.206, z - 0.108), look("#b8453f"), around=7, rings=4)))
    head.append(dye(blob("nose", (0.056, 0.055, 0.046), (0, -0.215, z - 0.012), look("#f3a07c"), around=9, rings=6), lambda p, n, c: mix(c, "#ffd2b8", 0.8 * max(0.0, n.z - 0.5 * n.x - 0.5))))
    hat = smooth([(0.222, 0.095), (0.232, 0.145), (0.205, 0.25), (0.145, 0.39), (0.085, 0.51), (0.035, 0.61), (0.004, 0.64)], 1)

    def cap(u, v):
        r, h = hat[round(v * (len(hat) - 1))]
        a = 2 * PI * u
        bend = max(0.0, h - 0.18)
        return (r * math.cos(a) + 0.45 * bend ** 2 * 1.6, r * 0.94 * math.sin(a) + 0.01, z + h - 0.30 * bend ** 2)
    o = sheet("hat", cap, 16, len(hat) - 1, look("#ea4840"), closed=True, caps=True)
    head.append(dye(o, lambda p, n, c: mix(mix(c, "#9f2434", 0.75 * max(0.0, 0.7 * n.x - 0.5 * n.z) + (0.35 if p.z < z + 0.10 else 0) + 0.12 * (1 + math.sin(p.z * 38 + p.x * 14))), "#ff8a78", 0.6 * max(0.0, -0.6 * n.x - 0.5 * n.y - 0.4))))
    crown = made("Head", head, (0, 0, 0.80), top)
    eyes = []
    for s in (-1, 1):
        eyes += [blob("eye", (0.028, 0.016, 0.037), (s * 0.076, -0.190, z + 0.036), look(COAL), around=8, rings=5), blob("spark", (0.010, 0.007, 0.012), (s * 0.076 - 0.008, -0.205, z + 0.050), look("#ffffff"), around=6, rings=4)]
    made("Eyes", eyes, (0, -0.18, z + 0.038), crown)


def chimes():
    w = 0.72
    parts = [heap(0, 0, 1.02, 0.52, 0.10, 2.7, 26)]
    for s in (-1, 1):
        parts += [log((s * w, 0.02, -0.05), (s * w, 0.02, 1.44), 0.075, s), snow((0.115, 0.11, 0.070), (s * w, 0.02, 1.445), around=10), log((s * w, 0.02, 0.40), (s * (w + 0.20), -0.14, 0.0), 0.040, 1.0, 7),
                  log((s * w, 0.02, 0.40), (s * (w - 0.10), 0.28, 0.0), 0.040, 2.0, 7), snow((0.028, 0.022, 0.085), (s * w - 0.03, -0.055, 0.62 + 0.2 * s), around=7, rings=5)]
    parts.append(log((-w - 0.18, -0.03, 1.27), (w + 0.18, -0.03, 1.23), 0.060, 0.5))
    parts += [snow((0.24, 0.066, 0.042), (-0.33, -0.03, 1.315), rot=(0, 0.03, 0), around=10, rings=5), snow((0.20, 0.066, 0.040), (0.38, -0.03, 1.300), around=10, rings=5)]
    top = made("Chimes", parts)
    for k, (x, long, thick) in enumerate(((-0.45, 0.52, 0.068), (-0.15, 0.80, 0.076), (0.15, 0.64, 0.068), (0.45, 0.42, 0.062))):
        z = 1.25 - 0.02 * x
        hang = [ring((x, -0.03, z), 0.072, 0.013, ROPE, "x", 10, 4), stick((x, -0.03, z - 0.07), (x, -0.03, z - 0.20), 0.014, ROPE, 5)]
        zt = z - 0.18
        rng = np.random.default_rng(k)
        steps = 6
        shape = [(x + rng.uniform(-0.010, 0.010) * (0 < i < steps), -0.03 + rng.uniform(-0.008, 0.008) * (0 < i < steps), zt - long * i / steps) for i in range(steps + 1)]
        width = [thick * (0.72 if i == 0 else 1.08 - 0.98 * (i / steps) ** 1.15) * (1 + (0.10 if i % 2 else -0.05) * (0 < i < steps)) for i in range(steps + 1)]
        body = tube("icicle", shape, width, look(ICE[2], "ice"), around=8, steps=1, up=(0, 1, 0))
        dye(body, lambda p, n, c: mix(mix(c, ICE[0], 1.1 * max(0.0, -0.6 * n.x - 0.4 * n.y + 0.2 * n.z)), "#4fa6d6", 0.75 * max(0.0, 0.8 * n.x - 0.1)))
        hang += [body, dye(blob("streak", (0.010, 0.006, long * 0.16), (x - thick * 0.32, -0.03 - thick * 0.86, zt - long * 0.27), look("#ffffff", "ice"), rot=(-0.12, -0.05, 0), around=6, rings=4))]
        made("Icicle%d" % k, hang, (x, -0.03, z), top)


def lollipop():
    top = made("Lollipop", [heap(0, 0, 0.50, 0.42, 0.14, 0.8, 20)])
    mid, r, deep = 1.10, 0.44, 0.105
    colors = (("#f0565f", 1.0), ("#fff7ee", 0.28), ("#4fb4e4", 1.0), ("#fff7ee", 0.28), ("#ffc83c", 1.0), ("#fff7ee", 0.28)) * 3
    edges = [0.0]
    faces = []
    for c, wide in colors:
        cuts = 2 if wide > 0.5 else 1
        for _k in range(cuts):
            edges.append(edges[-1] + wide / cuts)
            faces.append(c)
    edges = [e / edges[-1] * 2 * PI for e in edges[:-1]]
    form = [(0.0, -deep), (0.10, -deep * 0.99), (0.22, -deep * 0.95), (0.36, -deep * 0.90), (0.52, -deep * 0.86), (0.68, -deep * 0.78), (0.84, -deep * 0.60), (0.95, -deep * 0.32), (1.0, 0.0), (0.93, deep * 0.45), (0.70, deep * 0.8),
            (0.35, deep * 0.95), (0.0, deep)]
    n = len(edges)
    v = []
    for q, y in form:
        for a in edges:
            turn = a + 3.9 * (q if y < 0 else 2 - q) ** 0.8
            v.append((q * r * math.cos(turn), y, mid + q * r * math.sin(turn)))
    f, tone = [], []
    for i in range(len(form) - 1):
        for k in range(n):
            f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
            tone.append(faces[k])
    o = _object("candy", v, f, look(colors[0][0]))
    kinds = list(dict.fromkeys(tone))
    o.data.materials.clear()
    for c in kinds:
        o.data.materials.append(look(c, "ice"))
    for p in o.data.polygons:
        p.material_index = kinds.index(tone[p.index])
    if o.data.polygons[n * 4].normal.y > 0:
        o.data.flip_normals()
        o.data.update()
    dye(o, lambda p, m, c: mix(mix(c, "#8c3550", 0.32 * max(0.0, 0.8 * m.x - 0.7 * m.z)), "#ffffff", 0.75 * max(0.0, 1 - math.hypot((p.x + 0.20) * 1.0, (p.z - mid - 0.22) * 1.6) / 0.13) * (p.y < 0)))
    rod = tube("stick", [(0.0, 0.0, 0.0), (0.0, 0.0, mid - 0.2)], 0.040, look("#ffffff"), around=9, steps=1, up=(0, 1, 0))
    dye(rod, lambda p, m, c: mix(c, "#b9c4d8", 0.8 * max(0.0, m.x) + 0.2))
    made("Candy", [spin(o, (0, 0.06, 0), (0, 0, 0), (0, 0, 0)), spin(rod, (0, 0.06, 0))], (0, 0, 0.04), top)


def balloonpal():
    parts = [heap(0, 0, 0.52, 0.42, 0.13, 0.4, 20), stick((-0.02, 0, -0.05), (0.03, 0, 0.40), 0.075, WOOD, 10, cut=CUT)]
    for k in range(3):
        parts.append(ring((0.012, 0, 0.225 + 0.035 * k), 0.082, 0.021, ROPE, "z", 9, 5))
    parts.append(tube("end", [(0.09, -0.03, 0.26), (0.16, -0.06, 0.25), (0.17, -0.07, 0.17)], 0.012, look(ROPE), around=5, steps=2))
    top = made("Balloonpal", parts)
    z, a, b, c = 1.42, 0.40, 0.35, 0.50

    def surface(turn, h, out):
        h = min(max(h, -0.97 * c), 0.97 * c)
        k = math.sqrt(1 - (h / c) ** 2) * (1 - 0.08 * h / c)
        return ((a * k + out) * math.sin(turn), -(b * k + out) * math.cos(turn), z + h)
    navy, deep = "#353b52", "#1d2133"
    body = sheet("body", lambda u, v: surface(2 * PI * u, -c * 0.97 * math.cos(PI * v), 0), 24, 14, look(navy, "ice"), closed=True, caps=True)

    def rubber(p, n, col):
        return shine_of(p, n, col, deep, "#c9d4ec", 0.55)
    pal = [dye(body, rubber)]

    def pale(p, n, col):
        return mix(col, "#aebcd8", 0.75 * max(0.0, 0.55 * n.x - 0.45 * n.z + 0.05))
    pal.append(dye(patch(surface, (0, -0.14), oval(0.88, 0.30), "#ffffff", 0.020, 24, 4, "ice"), pale))
    pal.append(dye(patch(surface, (0, 0.19), lambda t: (0.84 * math.cos(t), 0.175 * math.sin(t) - 0.085 * math.exp(-(math.cos(t) / 0.26) ** 2) * (math.sin(t) > 0)), "#ffffff", 0.022, 26, 4, "ice"), pale))
    for s in (-1, 1):
        x, y, h = surface(s * 0.40, 0.215, 0.022)
        pal += [blob("eye", (0.038, 0.018, 0.052), (x, y, h), look(COAL, "ice"), rot=(0, 0, s * 0.38), around=10, rings=6), blob("spark", (0.012, 0.009, 0.014), (x - 0.008, y - 0.015, h + 0.016), look("#ffffff"), around=6, rings=4)]
        x, y, h = surface(s * 0.62, 0.115, 0.022)
        pal.append(blob("cheek", (0.050, 0.010, 0.030), (x, y, h), look("#ffb0b8"), rot=(0, 0, s * 0.60), around=10, rings=4))
        foot = [blob("foot", (0.075, 0.095, 0.038), (s * 0.165, -0.115, z - 0.475), look("#ff9d2e", "ice"), rot=(0.5, 0, s * 0.2), around=10, rings=6)]
        foot += [blob("toe", (0.030, 0.045, 0.026), (s * 0.165 + (k - 1) * 0.052 + s * 0.02, -0.185, z - 0.510), look("#ff9d2e", "ice"), rot=(0.5, 0, 0), around=6, rings=4) for k in range(3)]
        pal += [dye(q, lambda p, n, col: mix(col, "#c9621a", 0.6 * max(0.0, -n.z))) for q in foot]
    pal.append(dye(blob("beak", (0.090, 0.100, 0.044), (0, -0.365, z + 0.150), look("#ffa52e", "ice"), taper=0.7, around=10, rings=7), lambda p, n, col: mix(col, "#c9621a", 0.6 * max(0.0, -n.z))))
    pal.append(dye(blob("jaw", (0.062, 0.070, 0.028), (0, -0.355, z + 0.115), look("#e07a1c", "ice"), taper=0.7, around=9, rings=5)))
    pal.append(dye(turned([(0.050, -0.565), (0.022, -0.525), (0.035, -0.47)], (0, 0, z), navy, "ice", 9, 60)))
    knot = z - 0.55
    body = made("Pal", pal, (0, 0, knot), top)
    for s in (-1, 1):
        wing = blob("wing", (0.055, 0.105, 0.205), (0, 0, -0.165), look(navy, "ice"), around=10, rings=7, taper=0.3, axis=2)
        joint = (s * 0.355, 0.0, z + 0.06)
        made("WingR" if s < 0 else "WingL", [spin(dye(wing, rubber), (0, -s * 0.80, 0), joint)], joint, body)
    string = made("String", [stick((0, 0, 0), (0, 0, 1), 0.011, ROPE, 5)])
    s0 = Vector((0.05, -0.05, 0.28))
    string.rotation_mode = "QUATERNION"
    string.rotation_quaternion = (Vector((0, 0, knot)) - s0).to_track_quat("Z", "Y")
    string.location, string.scale = s0, (1, 1, (Vector((0, 0, knot)) - s0).length)
    string.parent = top


def telescope():
    parts = [heap(0, 0, 0.66, 0.56, 0.10, 1.3, 22)]
    hub, foot = 1.02, 0.42

    def brass(o):
        return dye(o, lambda p, n, c: mix(mix(c, DARKGOLD, 0.7 * max(0.0, 0.7 * n.x - 0.5 * n.z)), LIGHTGOLD, 0.65 * max(0.0, 0.7 * n.z - 0.5 * n.x - 0.2 * n.y - 0.2)))
    ends = []
    for k in range(3):
        a = -PI / 2 + 2 * PI * k / 3 + 0.12
        c, s = math.cos(a), math.sin(a)
        p0, p1 = np.array((0.075 * c, 0.075 * s, hub)), np.array((foot * c, foot * s, 0.02))
        q = p0 + (p1 - p0) * 0.60
        ends.append(q)
        parts += [wood(stick(p0, p1, 0.036, WOOD, 8, 0.032)), stick(q + (p0 - p1) * 0.05, q + (p1 - p0) * 0.05, 0.046, "#56627c", 8), stick(p0 + (p1 - p0) * 0.92, p1, 0.044, "#56627c", 8, 0.038)]
    for k in range(3):
        parts.append(stick(ends[k], ends[(k + 1) % 3], 0.016, "#a8683a", 5))
    parts.append(brass(turned([(0.14, hub - 0.05), (0.15, hub - 0.02), (0.15, hub + 0.03), (0.10, hub + 0.05), (0.075, hub + 0.09), (0.05, hub + 0.12)], (0, 0, 0), GOLD, around=14, sharp=40)))
    top = made("Telescope", parts)
    pivot, tilt = Vector((0, 0, hub + 0.24)), 0.46

    def pipe(profile, color, off=0.0, kind="soft", around=16):
        """Turned round the axis of the telescope: (radius, how far along)."""
        o = turned(profile, (0, 0, 0), color, kind, around, 40)
        o.data.transform(Matrix.Translation(pivot) @ Matrix.Rotation(-0.22, 4, "Z") @ Matrix.Rotation(PI / 2 - tilt, 4, "Y") @ Matrix.Translation((-off, 0, 0)))
        o.data.update()
        return o

    def paint(p, n, c):
        return mix(mix(c, "#232a40", 0.7 * max(0.0, 0.5 * n.x - 0.6 * n.z)), "#93a4cc", 0.7 * max(0.0, 0.8 * n.z - 0.3 * n.y - 0.45))
    navy = "#46527a"
    tubes = [dye(pipe([(0.115, 0.10), (0.125, 0.45)], navy), paint), dye(pipe([(0.085, -0.38), (0.090, -0.10)], navy), paint)]
    for form in ([(0.10, -0.12), (0.13, -0.10), (0.130, 0.10), (0.140, 0.12), (0.130, 0.14), (0.11, 0.15)], [(0.12, 0.40), (0.155, 0.42), (0.165, 0.60), (0.182, 0.61), (0.182, 0.66), (0.140, 0.66), (0.135, 0.58)],
                 [(0.08, -0.40), (0.10, -0.39), (0.10, -0.33), (0.08, -0.32)], [(0.070, -0.56), (0.088, -0.55), (0.088, -0.50), (0.060, -0.49), (0.060, -0.36)]):
        tubes.append(brass(pipe(form, GOLD)))
    lens = pipe([(0.142, 0.600), (0.0, 0.625)], "#6fd0f0", kind="glow")
    tubes.append(dye(lens, lambda p, n, c: mix(c, "#e4fbff", 0.8 if (p - pivot).cross(Vector((0, 0, 1))).y * 1 > 0 and p.z > pivot.z + 0.30 else 0.0)))
    tubes.append(pipe([(0.0, -0.572), (0.055, -0.562)], "#2a3350", around=10))
    # the small finder on its back
    tubes += [dye(pipe([(0.040, -0.20), (0.044, 0.06)], navy, 0.225, around=10), paint), brass(pipe([(0.045, 0.04), (0.060, 0.05), (0.060, 0.12), (0.045, 0.12)], GOLD, 0.225, around=10)),
              brass(pipe([(0.045, -0.25), (0.055, -0.24), (0.055, -0.19), (0.040, -0.18)], GOLD, 0.225, around=10)), dye(pipe([(0.044, 0.105), (0.0, 0.110)], "#6fd0f0", 0.225, "glow", 9))]
    for off in (-0.13, 0.0):
        tubes.append(brass(pipe([(0.02, 0.0), (0.02, 0.10)], GOLD, 0.0, around=6)))
        spin(tubes[-1], (0, -PI / 2, 0), tuple(Vector((math.cos(tilt) * off, 0, math.sin(tilt) * off)) + Vector((-math.sin(tilt), 0.0, math.cos(tilt))) * 0.10), tuple(pivot))
    tubes.append(brass(box(tuple(pivot - Vector((0, 0, 0.13))), (0.11, 0.30, 0.05), GOLD, bevel=0.012)))
    for s in (-1, 1):
        tubes.append(brass(blob("joint", (0.062, 0.030, 0.085), tuple(pivot + Vector((0, s * 0.145, -0.045))), look(GOLD), around=10, rings=6)))
    made("Tube", tubes, tuple(pivot - Vector((0, 0, 0.12))), top)


def windmill():
    parts = [heap(0.06, 0, 1.02, 0.80, 0.12, 0.35, 26)]
    low, high, zt = 0.42, 0.29, 1.12
    # the stone foot
    for k in (0, 1, 3):
        spin_ = Matrix.Rotation(k * PI / 2, 4, "Z")
        for row in range(2):
            cut = ((-0.46, -0.16, 0.16, 0.46), (-0.46, -0.30, 0.02, 0.30, 0.46))[row]
            for a, b in zip(cut, cut[1:]):
                if k == 0 and abs((a + b) / 2) < 0.13:
                    continue
                o = box(((a + b) / 2, -0.43, 0.07 + 0.115 * row), (b - a - 0.012, 0.09, 0.105), ("#a3a9b4", "#b6bbc4", "#949ba7")[(k + row + int(a * 9)) % 3], bevel=0.018)
                o.data.transform(spin_)
                o.data.update()
                parts.append(dye(o, lambda p, n, c: mix(c, "#5f6b84", 0.55 * max(0.0, n.x) + 0.5 * max(0.0, -n.z))))
    # the walls: five boards on each side
    for k in range(4):
        spin_ = Matrix.Rotation(k * PI / 2, 4, "Z")
        for b in range(5):
            x0, x1 = -1 + 0.4 * b + 0.018, -1 + 0.4 * (b + 1) - 0.018
            v = [(x0 * low, -low, 0.20), (x1 * low, -low, 0.20), (x1 * high, -high, zt), (x0 * high, -high, zt)]
            o = _object("board", v, [(0, 1, 2, 3)], look(("#c0834a", "#b67840", "#c58a50", "#b9753f", "#bd7f46")[b]))
            o.data.polygons[0].use_smooth = False
            o.data.transform(spin_)
            o.data.update()
            parts.append(dye(o, lambda p, n, c: mix(c, "#7d4b29", 0.75 * max(0.0, n.x) + (0.35 if p.z > 1 else 0.0))))
        o = _object("core", [(-low, -low + 0.012, 0.20), (low, -low + 0.012, 0.20), (high, -high + 0.012, zt), (-high, -high + 0.012, zt)], [(0, 1, 2, 3)], look("#6f4526"))
        o.data.transform(spin_)
        parts.append(o)
    ridge, reach = 1.52, 0.42
    parts.append(wood(slab([(-0.32, zt), (0.32, zt), (0, ridge - 0.03)], -0.32, 0.32, "#b9753f", bevel=0)))
    slope = math.atan2(ridge - zt + 0.03, reach)
    for s in (-1, 1):
        parts.append(plank((s * reach / 2 * 1.02, 0, (ridge + zt) / 2 - 0.005), (math.hypot(reach, ridge - zt) + 0.03, 0.82, 0.04), "#96592f", turn=(0, s * slope, 0)))

    def roof(u, v):
        x, y = 2 * u - 1, 2 * v - 1
        rim = 1 if u in (0, 1) or v in (0, 1) else 0
        far = reach * (0.90 + 0.10 * math.sin(v * 15 + (0 if x < 0 else 2.0)))
        return (x * far, y * 0.42, ridge + 0.02 - (ridge - zt + 0.03) * abs(x) * far / reach + (0.085 - 0.02 * x * x) * (1 - rim) - 0.045 * rim)
    parts.append(cover(roof, 12, 8, True))
    # door with a snowy hood, windows
    door = [(-0.12, 0.0)] + [(0.12, 0.0)] + [(0.12 * math.cos(a), 0.26 + 0.07 * math.sin(a)) for a in np.linspace(0, PI, 7)]
    parts += [slab([(x * 1.25, z * 1.10) for x, z in door], -0.50, -0.38, "#8d5730", middle=(0, 0.03)), wood(slab(door, -0.515, -0.40, "#a8683a", middle=(0, 0.03))),
              blob("knob", (0.016, 0.014, 0.016), (0.075, -0.523, 0.19), look(GOLD), around=6, rings=4), snow((0.20, 0.09, 0.050), (0, -0.475, 0.405), around=10, rings=5)]
    for k, (h, x) in enumerate(((0.70, 0.0), (0.62, 0.10))):
        half = low + (high - low) * (h - 0.2) / (zt - 0.2)
        frame = [(0.075 * q, 0.0 + 0.08 * w) for q, w in ((-1, -1), (1, -1), (1, 0.35), (0.6, 0.95), (0, 1.2), (-0.6, 0.95), (-1, 0.35))]
        for grow, out, c, kind in ((1.35, 0.018, "#e0b07a", "soft"), (1.0, 0.026, "#ffd98c", "glow")):
            o = slab([(a_ * grow, b_ * grow) for a_, b_ in frame], -half - out, -half + 0.05, c, kind, middle=(x if k else 0, h))
            if k:
                o.data.transform(Matrix.Rotation(PI / 2, 4, "Z"))
                o.data.update()
            parts.append(o)
    # the fence and the path
    posts = [(-0.74, -0.30), (0.62, -0.52), (0.90, -0.22), (0.90, 0.20), (0.62, 0.46)]
    for k, (x, y) in enumerate(posts):
        parts += [stick((x, y, 0.0), (x, y, 0.27), 0.036, WOOD, 7, cut=CUT), snow((0.052, 0.052, 0.034), (x, y, 0.275), around=7, rings=4)]
        if k > 1:
            px, py = posts[k - 1]
            parts.append(tube("rope", [(px, py, 0.21), ((x + px) / 2, (y + py) / 2, 0.14), (x, y, 0.21)], 0.013, look(ROPE), around=4, steps=3))
    for x, y, r in ((0.02, -0.60, 0.085), (-0.10, -0.71, 0.075)):
        parts.append(blob("stone", (r, r * 0.75, 0.03), (x, y, 0.045), look("#d9b184"), around=9, rings=4))
    top = made("Windmill", parts)
    mid = (0, -0.50, 1.20)
    sails = [dye(blob("hub", (0.085, 0.060, 0.085), (0, -0.53, 1.20), look("#c98f55"), around=10, rings=5)), blob("cap", (0.042, 0.035, 0.042), (0, -0.575, 1.20), look("#96592f"), around=8, rings=4), stick((0, -0.50, 1.20), (0, -0.30, 1.20), 0.045, "#7d4b29", 7)]
    for k in range(4):
        arm = [wood(box((0, -0.515, 0.41), (0.050, 0.035, 0.74), WOOD, bevel=0)), wood(box((0.205, -0.515, 0.505), (0.030, 0.028, 0.55), WOOD, bevel=0))]
        for i in range(3):
            arm.append(dye(box((0.112, -0.508, 0.325 + 0.18 * i), (0.150, 0.012, 0.160), "#fff3da", bevel=0), lambda p, n, c: mix(c, "#d9c39c", 0.5 if n.y > 0 else 0.15 * (p.x > 0.15))))
        for i in range(4):
            arm.append(wood(box((0.11, -0.517, 0.235 + 0.18 * i), (0.20, 0.026, 0.024), "#96592f", bevel=0)))
        for o in arm:
            sails.append(spin(dye(o), (0, k * PI / 2 + 0.62, 0), (0, 0, 1.20)))
    made("Sails", sails, mid, top)


def totem():
    parts = [heap(0, 0, 0.60, 0.50, 0.13, 2.3, 22)]
    r = 0.285

    def bark(o):
        return dye(o, lambda p, n, c: mix(c, "#7d4b29", 0.60 * max(0.0, 0.75 * n.x - 0.5 * n.z) + 0.10 * (1 + math.sin(11 * math.atan2(p.y, p.x) + 9 * p.z)) + (0.45 if abs(n.z) < 0.9 and math.hypot(p.x, p.y) < r * 0.96 else 0.0)))
    parts.append(bark(turned([(r * 0.92, -0.03), (r * 1.02, 0.03), (r * 1.02, 0.17), (r * 0.94, 0.20)], (0, 0, 0), "#a8683a", around=16)))
    top = made("Totem", parts)
    high = 0.44

    def surface(a, z, out):
        return ((r + out) * math.sin(a), -(r + out) * math.cos(a), z)
    for k in range(3):
        z0 = 0.20 + high * k
        mid = z0 + high * 0.5
        body = bark(turned([(r * 0.92, z0), (r, z0 + 0.035), (r, z0 + high - 0.035), (r * 0.92, z0 + high)], (0, 0, 0), ("#b9753f", "#a8683a", "#bd7f46")[k], around=16))
        parts = [body]

        def face(t):
            return (0.84 * math.cos(t) * (1 - 0.08 * math.sin(t)), 0.176 * math.sin(t) - 0.060 * math.exp(-(math.cos(t) / 0.26) ** 2) * (math.sin(t) > 0))
        rim = [surface(face(t)[0], mid + face(t)[1], 0.010) for t in np.linspace(0, 2 * PI, 18, endpoint=False)]
        parts.append(dye(patch(surface, (0, mid), face, "#f3cf9e", 0.022, 18, 2), lambda p, n, c: mix(c, "#cf9a60", 0.6 * max(0.0, n.x) + 0.12 * (1 + math.sin(p.x * 40 + p.z * 9)))))
        parts.append(tube("rim", rim, 0.011, look("#7d4b29"), around=3, steps=1, closed=True, up=(0, 1, 0)))
        if k == 2:
            parts.append(turned([(r * 0.90, 0.001), (r * 0.66, 0.004), (r * 0.64, 0.004), (r * 0.36, 0.006), (0.0, 0.006)], (0, 0, z0 + high), CUT, around=18))
            dye(parts[-1], lambda p, n, c: mix(c, "#a8683a", 0.6 if abs(math.hypot(p.x, p.y) - r * 0.65) < 0.006 else 0.0))
            parts += [pile(0.08, 0.06, 0.235, 0.215, 0.085, z0 + high - 0.005, 0.7, 14), snow((0.085, 0.055, 0.080), (0.215, -0.125, z0 + high - 0.015), rot=(0, 0, 0.7), around=9, rings=6), snow((0.055, 0.05, 0.055), (0.275, 0.0, z0 + high - 0.01), around=8, rings=5)]
        node = made("Log%d" % k, parts, (0, 0, z0), top)
        opened, shut = [], []
        for s in (-1, 1):
            x, y, z = surface(s * 0.45, mid + 0.036, 0.020)
            opened += [blob("eye", (0.036, 0.015, 0.050), (x, y, z), look("#3a2418"), rot=(0, 0, s * 0.45), around=8, rings=4), blob("spark", (0.012, 0.008, 0.014), (x - 0.009, y - 0.014, z + 0.018), look("#ffffff"), around=5, rings=3)]
            arc = [surface(s * 0.45 + 0.15 * math.cos(a), mid + 0.014 + 0.036 * math.sin(a), 0.028) for a in np.linspace(0, PI, 6)]
            shut.append(tube("lid", arc, 0.011, look("#3a2418"), around=4, steps=1, up=(0, 1, 0)))
        made("Open%d" % k, opened, (0, 0, mid), node)
        made("Shut%d" % k, shut, (0, 0, mid), node).scale = (0.001,) * 3  # only in the game: it closes the eyes for a moment
        beak = [dye(blob("beak", (0.074, 0.092, 0.038), (0, -r - 0.036, mid - 0.030), look("#f79a35"), taper=0.7, around=8, rings=5), lambda p, n, c: mix(c, "#c4621a", 0.6 * max(0.0, -n.z)))]
        made("Beak%d" % k, beak, (0, -r, mid - 0.030), node)
        made("Jaw%d" % k, [dye(blob("jaw", (0.050, 0.060, 0.024), (0, -r - 0.022, mid - 0.066), look("#d9741f"), taper=0.7, around=7, rings=4))], (0, -r + 0.02, mid - 0.058), node)
        if k == 1:
            for s in (-1, 1):
                feathers = []
                for f in range(3):
                    out = [(0.0, 0.10 - 0.075 * f), (0.0, 0.015 - 0.075 * f), (0.26 - 0.055 * f, 0.055 - 0.075 * f), (0.31 - 0.055 * f, 0.125 - 0.075 * f)]
                    if s < 0:
                        out = [(-x, z) for x, z in reversed(out)]
                    feathers.append(wood(slab(out, -0.035 - 0.006 * f, 0.035 - 0.006 * f, ("#c0834a", "#a8683a", "#96592f")[f], bevel=0.0, middle=(s * (r - 0.02), mid + 0.04))))
                made("WingR" if s < 0 else "WingL", feathers, (s * (r - 0.01), 0, mid + 0.05), node)


def mushrooms():
    parts = [heap(0, 0.02, 0.84, 0.60, 0.13, 1.6, 24)]
    stems = ((0.08, 0.14, 0.60, 0.115), (-0.40, -0.10, 0.36, 0.090), (0.44, -0.18, 0.28, 0.095))

    def cream(p, n, c):
        return mix(c, "#cfae86", 0.65 * max(0.0, 0.7 * n.x - 0.4 * n.z + 0.05) + 0.10 * (1 + math.sin(12 * math.atan2(n.y, n.x))))
    for x, y, h, r in stems:
        parts.append(dye(turned([(r * 1.35, -0.02), (r * 1.42, 0.10), (r * 1.1, h * 0.45), (r * 0.88, h * 0.8), (r * 0.95, h + 0.06)], (x, y, 0), "#fff0d9", around=13, sharp=80), cream))
    x, y, h, r = stems[0]
    frill = sheet("frill", lambda u, v: (x + (r * 0.9 + 0.075 * v) * math.cos(2 * PI * u), y + (r * 0.9 + 0.075 * v) * math.sin(2 * PI * u), h * 0.86 - 0.12 * v + 0.022 * v * math.sin(12 * PI * u)), 24, 1, look("#fff0d9"), closed=True, both=True)
    parts.append(dye(frill, cream))
    top = made("Mushrooms", parts)
    for k, ((x, y, h, r), wide, tall, color, dark, light, kind) in enumerate(zip(stems, (0.44, 0.30, 0.29), (0.36, 0.30, 0.27), ("#e9463f", "#46b4ec", "#ffb42e"), ("#a3222f", "#1f7cc0", "#e07a14"), ("#ff8a78", "#c4f1ff", "#fff0a0"), ("soft", "glow", "glow"))):
        form = [(0.30, 0.03), (0.62, 0.0), (0.97, -0.05), (1.02, 0.02), (0.96, 0.18), (0.80, 0.46), (0.58, 0.74), (0.32, 0.94), (0.10, 1.0), (0.0, 1.0)]

        def cap(u, v, x=x, y=y, h=h, wide=wide, tall=tall):
            q, z = form[round(v * (len(form) - 1))]
            return (x + q * wide * math.cos(2 * PI * u), y + q * wide * math.sin(2 * PI * u), h + z * tall)
        o = sheet("cap", cap, 18, len(form) - 1, look(color, kind), closed=True)

        def tone(p, n, c, x=x, y=y, h=h, wide=wide, tall=tall, dark=dark, light=light, kind=kind):
            q = math.hypot(p.x - x, p.y - y) / wide
            if p.z < h + 0.012 * 1 and q < 0.98 and n.z < 0.3:
                lines = 0.5 + 0.5 * math.sin(20 * math.atan2(p.y - y, p.x - x))
                return mix(mix("#fff0d9", "#c99f78", 0.35 + 0.45 * lines), color, 0.35 if kind == "glow" else 0.0)
            return mix(mix(c, dark, 0.85 * max(0.0, 0.7 * n.x - 0.45 * n.z + 0.12)), light, 0.85 * max(0.0, -0.45 * n.x - 0.30 * n.y + 0.70 * n.z - 0.30))
        parts = [dye(o, tone)]
        spots = ((-1.75, 0.62, 0.115), (-0.95, 0.80, 0.085), (-2.6, 0.82, 0.10), (-1.45, 0.90, 0.06), (-0.4, 0.45, 0.095), (2.4, 0.45, 0.10), (1.0, 0.7, 0.11), (-2.25, 0.30, 0.085))
        for a, q, size in spots:
            if k and size < 0.07:
                continue
            z = float(np.interp(q, [0.0, 0.10, 0.32, 0.58, 0.80, 0.96], [1.0, 1.0, 0.94, 0.74, 0.46, 0.18]))
            slope = math.atan2(tall * (0.35 + 1.4 * q ** 2.2), wide)
            size *= wide / 0.44 * 1.15
            dot = blob("dot", (size * 0.62, size * 0.62, 0.016), (0, 0, 0), look("#fff6ea", kind), around=8, rings=3)
            parts.append(spin(dye(dot), (0, slope, a), (x + q * wide * math.cos(a), y + q * wide * math.sin(a), h + z * tall)))
        made("Cap%d" % k, parts, (x, y, h * 0.9), top)


def jack():
    """Something silly on a spring, from a box of presents: stands at 0, looks to -Y."""
    coil = [(0.095 * math.cos(a), 0.095 * math.sin(a), 0.50 * a / (8 * PI)) for a in np.linspace(0, 8 * PI, 41)]
    top = made("Jack", [tube("spring", coil, 0.016, look("#aeb8c8"), around=5, steps=1)])
    z = 0.68
    head = [dye(blob("head", (0.205, 0.195, 0.195), (0, 0, z), look("#fdfeff"), around=16, rings=10), lambda p, n, c: mix(mix(c, SHADE, 0.7 * max(0.0, 0.5 * n.x - 0.6 * n.z)), "#ff9fae", 0.9 * max(0.0, 1 - math.hypot(abs(p.x) - 0.12, p.z - z + 0.035) / 0.055) if p.y < 0 else 0))]
    for s in (-1, 1):
        head += [blob("eye", (0.052, 0.022, 0.060), (s * 0.075, -0.168, z + 0.060), look("#ffffff"), rot=(0, 0, s * 0.35), around=10, rings=6), blob("pupil", (0.022, 0.014, 0.026), (s * 0.062, -0.192, z + 0.052 + 0.012 * s), look(COAL), around=8, rings=5),
                 blob("hair", (0.080, 0.075, 0.075), (s * 0.205, 0.02, z + 0.05), look("#ff9a2e"), around=9, rings=6), blob("hair", (0.065, 0.06, 0.06), (s * 0.215, 0.02, z - 0.055), look("#ffb347"), around=8, rings=5)]
    head += [blob("nose", (0.050, 0.045, 0.047), (0, -0.215, z + 0.0), look("#ef3f45"), around=10, rings=7), blob("mouth", (0.085, 0.022, 0.050), (0, -0.168, z - 0.095), look("#8c2434"), rot=(0.45, 0, 0), around=12, rings=6),
             blob("tongue", (0.040, 0.030, 0.050), (0.018, -0.190, z - 0.125), look("#ff7d8a"), rot=(0.2, 0.2, 0), around=9, rings=6)]
    cone = turned([(0.125, 0.0), (0.075, 0.13), (0.03, 0.24), (0.004, 0.30)], (0, 0, z + 0.165), "#3f86d6", around=14, sharp=80)
    head += [dye(cone, lambda p, n, c: mix(c, "#ffd23c", 0.95 if 0.10 < p.z - z - 0.165 < 0.15 or p.z < z + 0.17 else 0.0)), blob("pompon", (0.045,) * 3, (0, 0, z + 0.475), look("#ffd23c"), around=8, rings=6)]
    collar = sheet("collar", lambda u, v: ((0.08 + 0.13 * v) * math.cos(2 * PI * u), (0.08 + 0.13 * v) * math.sin(2 * PI * u), z - 0.185 + 0.03 * v * math.sin(18 * PI * u)), 36, 1, look("#ffd23c"), closed=True, both=True)
    made("Head", [dye(o) for o in head + [collar]], (0, 0, 0.50), top)


def mug():
    parts = mug_parts(0.42, 0.0)
    for r, z in ((0.075, 0.168), (0.045, 0.200)):
        parts.append(blob("cream", (r, r, 0.036), (0, 0, z), look("#fff6e3"), around=10, rings=5))
    made("Mug", parts)


ALL = (bench, fountain, presents, sled, cocoa, fort, pinwheel, birdhouse, fishchest, balloon, gramophone, disco, gnome, chimes, lollipop, balloonpal, telescope, windmill, totem, mushrooms,
       jack, herring, bird, mug)

if __name__ == "__main__":
    build_all(ALL)
