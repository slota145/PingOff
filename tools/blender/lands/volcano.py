"""A friendly volcano (docs/references/island_3.jpg): grey ridges, a snowy top that drips down, shining lava in the crater and
a stream to a pool in front on the right."""
import math

import numpy as np

from place_base import Land, blob, ease, glow, material
from shapes import _object, sheet

X, Z = -0.35, -1.45  # the middle
TALL = 3.5
POOL = (1.80, 1.05)


def base_radius(w):
    """How far the foot reaches; w = 0 to the right, -pi/2 to the camera."""
    c, s = math.cos(w), math.sin(w)
    return 2.45 * abs(c) ** 1.5 + (1.72 if s > 0 else 2.0) * abs(s) ** 1.5 + 0.10


def cone(w, v):
    """The rock; v = 0 at the foot, 1 at the edge of the crater. Blender coordinates from the middle of the foot."""
    foot = base_radius(w)
    ridge = 0.5 + 0.5 * math.sin(w * 9 + 0.8 * math.sin(w * 2)) + 0.25 * math.sin(w * 17 + 1)
    r = 0.98 + (foot - 0.98) * (1 - v) ** 1.55 + 0.30 * (ridge - 0.5) * (1 - v) ** 0.9 * (0.4 + 0.6 * math.sin(math.pi * min(v + 0.35, 1)))
    h = TALL * v + (0.10 * math.sin(w * 3 + 0.6) - 0.17 * max(0, -math.sin(w))) * v ** 6  # the edge is lower in front: the lava can be seen
    near = (w - stream(1) + math.pi) % math.tau - math.pi
    h -= 0.26 * math.exp(-(near / 0.24) ** 2) * v ** 9  # and it runs out here
    return np.array((r * math.cos(w), r * math.sin(w), h))


def stream(v):
    """The direction of the stream on its way down (v = 1 .. 0)."""
    return -0.98 + 0.13 * math.sin(v * 8.5 + 0.4) + 0.16 * (1 - v)


def build():
    def paint(x, z):
        warm = np.exp(-(((x - POOL[0]) / 1.05) ** 2 + ((z - POOL[1]) / 0.8) ** 2) ** 2)
        soot = np.exp(-(((x - X) / 2.9) ** 2 + ((z - Z) / 2.5) ** 2) ** 4)
        return [(soot * 0.35, "#c4cbd6"), (warm * 0.75, "#f7b58c")]
    land = Land("volcano", paint=paint)
    at = np.array(land.at(X, Z, -0.12))
    rocks = [material("rock%d" % i, c, 0.85) for i, c in enumerate(("#8f949e", "#7f848f", "#727783", "#a0a4ab", "#9a8f92"))]
    rng = np.random.default_rng(3)
    # rock with hard edges
    n, rows = 54, 9
    grid = [[at + cone(math.tau * i / n, j / rows) + (rng.uniform(-1, 1, 3) * (0.05, 0.05, 0.05) if 0 < j < rows else 0) for i in range(n)] for j in range(rows + 1)]
    verts = [tuple(p) for row in grid for p in row]
    faces, colors = [], []
    for j in range(rows):
        for i in range(n):
            q = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]
            for tri in (q[:3], [q[0], q[2], q[3]]):
                faces.append(tri)
                colors.append(int(rng.choice([0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 4])))
    rock = _object("rock", verts, faces, rocks[0])
    for m in rocks[1:]:
        rock.data.materials.append(m)
    for p, c in zip(rock.data.polygons, colors):
        p.material_index = c
    rock.data.use_auto_smooth, rock.data.auto_smooth_angle = True, math.radians(24)
    # inside of the crater
    pink = material("crater", "#c0604a", 0.85)
    crater = sheet("crater", lambda u, v: at + cone(math.tau * u, 1) * (1 - 0.20 * v, 1 - 0.20 * v, 1) + np.array((0, 0, 0.02 - 0.62 * v)), 32, 2, pink, closed=True)
    crater.data.flip_normals()

    # thick snow: from the edge of the crater down, with drops; it keeps away from the stream
    def edge(w):
        d = 0.52 + 0.12 * math.sin(w * 7 + 1.2) + 0.075 * math.sin(w * 11 + 0.3) + 0.03 * math.sin(w * 23)
        near = abs((w - stream(0.5) + math.pi) % math.tau - math.pi)
        return min(d + 0.16 * math.exp(-(near / 0.22) ** 2), 0.80)

    def snow(u, v):
        w = math.tau * u
        low = edge(w)
        t = low + (1.0 - low) * min(v / 0.86, 1.0)
        near = abs((w - stream(t) + math.pi) % math.tau - math.pi)
        thick = 0.20 * math.sqrt(max(0.0, 1 - (1 - min(v / 0.22, 1)) ** 2)) * (0.15 + 0.85 * float(ease((near - 0.13) / 0.16)))
        p = cone(w, t)
        out = np.array((math.cos(w) * 0.80, math.sin(w) * 0.80, 0.60))
        if v > 0.86:  # over the edge, round, into the crater
            k = (v - 0.86) / 0.14 * math.pi * 0.85
            flat = np.array((math.cos(w), math.sin(w), 0))
            return at + p + flat * (0.16 * math.cos(k) - 0.09) * (0.2 + 0.8 * float(ease((near - 0.17) / 0.22))) + np.array((0, 0, 0.15 * math.sin(k) + 0.06)) * (0.05 + 0.95 * float(ease((near - 0.17) / 0.22)))
        return at + p + out * thick - (0.05 * out if v == 0 else 0)
    sheet("snow", snow, 96, 15, land.snow, closed=True)
    # drifts at the foot
    for w, r, tall in ((-2.55, 0.62, 0.42), (-1.95, 0.75, 0.40), (-1.45, 0.45, 0.30), (0.25, 0.6, 0.35), (2.9, 0.6, 0.4), (3.5, 0.5, 0.34)):
        p = at + cone(w, 0)
        blob("drift", (r, r * 0.8, tall), (p[0], p[1], p[2] - 0.05), land.snow, around=14, rings=8)

    top = at + np.array((0, 0, TALL - 0.38))
    ground = at[2] + 0.12
    lava = glow("lava", "#ff7a1c", 1.0)
    dark = material("crust", "#8c4238", 0.85)
    length = 3.6

    def band(wide, up):
        def point(u, v):
            lip, t = max(0.0, 1 - v / 0.10), min(1.0, 1.0 - (v - 0.10) / 0.90)
            w = stream(t)
            k = 2 * u - 1
            half = wide * (0.8 + 0.5 * v + 0.12 * math.sin(v * 14))
            p = cone(w, t)
            q = cone(w + 0.02, t) - cone(w - 0.02, t)
            q[2] = 0
            q /= np.linalg.norm(q)
            # smooth under the lava: the average over the ridges
            r = np.mean([np.linalg.norm(cone(w + d, t)[:2]) for d in (-0.15, -0.07, 0, 0.07, 0.15)]) + 0.02
            p[0], p[1] = r * math.cos(w), r * math.sin(w)
            out = np.array((math.cos(w) * 0.75, math.sin(w) * 0.75, 0.66))
            p = at + p + q * k * half + out * (up * (1 - k * k * 0.85) + 0.02)
            if lip:  # the beginning lies in the crater
                inside = top + np.array((math.cos(w), math.sin(w), 0)) * 0.55 + q * k * half * 1.6 + np.array((0, 0, 0.06 if up > 0.15 else -0.05))
                p = p * (1 - lip) + inside * lip
            else:
                p[2] = max(p[2], ground + 0.05)
            return p
        return point

    def uvs(across, along):
        return [(2 * i / across - 1, length * j / along) for j in range(along + 1) for i in range(across + 1)]
    crust = sheet("crust", band(0.34, 0.10), 6, 26, dark)
    flow = sheet("flow", band(0.21, 0.19), 6, 26, lava)
    along = uvs(6, 26)
    for loop in flow.data.loops:
        flow.data.uv_layers[0].data[loop.index].uv = along[loop.vertex_index]
    for o in (crust, flow):
        if sum(p.normal.y for p in o.data.polygons) > 0:
            o.data.flip_normals()

    def disc(name, middle, rx, ry, mat, dome, seed, wave=0.10):
        """A soft round pool; the pattern flows from the middle out."""
        rings, around = 5, 28
        v, f, uv = [], [], []
        for j in range(rings + 1):
            for i in range(around):
                w = math.tau * i / around
                k = j / rings
                r = 1 + wave * math.sin(3 * w + seed) + wave * 0.6 * math.sin(5 * w + seed * 2)
                v.append((middle[0] + rx * k * r * math.cos(w), middle[1] + ry * k * r * math.sin(w), middle[2] + dome * (1 - k ** 4)))
                uv.append((k ** 2 * 0.98 * (1 if i % around < around / 2 else 1), 0.8 * k + 0.5 * math.sin(w * 2)))
        for j in range(rings):
            for i in range(around):
                m = (i + 1) % around
                f.append((j * around + i, (j + 1) * around + i, (j + 1) * around + m, j * around + m))
        o = _object(name, v, f, mat, uv)
        return o
    surface = disc("surface", top, 0.90, 0.90, lava, 0.05, 0.0, 0.0)
    mountain = [o for o in __import__("bpy").data.objects if o.type == "MESH" and o not in (flow, surface) and o.name.split(".")[0] != "drift"]
    whole = land.part("Mountain", mountain, tuple(at))
    land.part("Lava", [flow, surface], tuple(at), whole)
    pool = land.at(*POOL)
    disc("pool_edge", (pool[0], pool[1], pool[2] - 0.02), 1.02, 0.70, dark, 0.09, 1.0, 0.055)
    land.part("Pool", [disc("pool", (pool[0], pool[1], pool[2] + 0.055), 0.84, 0.54, lava, 0.06, 1.0, 0.055)], tuple(pool))
    for w, r in ((0.3, 0.17), (1.1, 0.12), (-0.5, 0.15), (-1.3, 0.13), (-2.2, 0.17), (2.6, 0.13)):  # stones round the pool
        blob("stone", (r * 1.2, r, r * 0.85), land.at(POOL[0] + 1.13 * math.cos(w), POOL[1] - 0.80 * math.sin(w), 0.03), rocks[1 if r < 0.15 else 0], rot=(0, 0, w * 2), around=7, rings=5)
    for x, z, r in ((-2.9, 0.9, 0.24), (-3.25, 0.6, 0.15), (3.2, -1.5, 0.2), (-1.5, 1.6, 0.11)):
        blob("stone", (r * 1.2, r, r * 0.85), land.at(x, z, 0.03), rocks[2], rot=(0, 0, x), around=7, rings=5)
        blob("cap", (r * 1.12, r * 0.95, r * 0.42), land.at(x, z, 0.03 + r * 0.60), land.snow, around=10, rings=6)
    # the map: the mountain, the pool
    land.block_box(X, Z, 3.7, 2.9)
    land.block(X, Z + 0.35, 1.75)
    land.block(1.1, 0.3, 0.7)
    land.block(POOL[0], POOL[1], 0.75)
    # stairs for climbing on the left, the edge of the crater
    for i, v in enumerate((0.18, 0.42, 0.68)):
        p = at + cone(-2.35, v) + np.array((math.cos(-2.35), math.sin(-2.35), 0)) * 0.12
        land.points["climb%d" % i] = [round(float(p[0]), 3), round(float(p[2]) + 0.12, 3), round(float(-p[1]), 3)]
    p = at + cone(-2.0, 1.0)
    land.points["edge"] = [round(float(p[0]), 3), round(float(p[2]) + 0.17, 3), round(float(-p[1]), 3)]
    land.points["crater"] = [round(float(top[0]), 3), round(float(top[2]) + 0.05, 3), round(float(-top[1]), 3)]
    land.mark("roast0", POOL[0] - 1.62, POOL[1] + 0.42)
    land.mark("roast1", POOL[0] + 1.55, POOL[1] - 0.10)
    land.mark("pool", *POOL, 0.1)
    land.finish(care=(-0.9, 2.6), tap=(X + 0.2, Z + 0.4, 1.8, 2.5))
