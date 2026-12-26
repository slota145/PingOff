"""The waterfall (docs/references/island_1.jpg): an icy cliff under thick snow, turquoise water that falls into a pool, foam and a
rainbow. The ledges on the right are stairs, the fall is a slide."""
import math

import numpy as np

from place_base import Land, beam, blob, ease, material
from shapes import _object, _outwards

PX, PZ, PA, PB = -0.45, 1.0, 1.95, 1.3  # the pool
LEVEL = -0.13  # its water
TOP = 2.95  # the water at the top
LIP = -1.45  # where it begins to fall


def bank(a):
    """How far the pool reaches in this direction (1 = the ellipse)."""
    return 1 + 0.06 * math.sin(3 * a + 0.6) + 0.05 * math.sin(5 * a)


# the bed of the water from the back of the top to the pool: (z, height); the penguins slide along it
BED = [(-3.0, TOP), (-2.4, TOP - 0.01), (-1.85, TOP - 0.05), (LIP, TOP - 0.18), (-1.12, TOP - 0.62), (-0.86, TOP - 1.25), (-0.62, TOP - 2.0),
       (-0.40, TOP - 2.65), (-0.22, LEVEL - 0.05)]


def build():
    def ground(x, z, h):
        a = np.arctan2(-(z - PZ), x - PX)
        q = np.hypot((x - PX) / PA, (z - PZ) / PB) / np.vectorize(bank)(a)
        bowl = ease((1.10 - q) / 0.16)
        return h * (1 - bowl) - 0.62 * bowl
    land = Land("waterfall", shape=ground, fence_open=[(0, -4.6, 3.4)])
    ices = [material("cliff%d" % i, c, 0.5) for i, c in enumerate(("#7fd0ea", "#9fdff0", "#62bfe0", "#b6e9f5"))]
    snow = material("cap", "#fbfdff", 0.85)

    def rock(x, z, rx, rz, tall, seed, sides=9, cap=0.26, lean=0.86, low=-0.3):
        """A block of ice with flat sides and a thick, wavy pillow of snow on it."""
        rng = np.random.default_rng(seed)
        angles = [2 * math.pi * (k + rng.uniform(-0.28, 0.28)) / sides for k in range(sides)]
        wide = [rng.uniform(0.88, 1.10) for _ in range(sides)]
        rings = []
        for h, s in ((low, 1.12), (tall * 0.42, 1.0), (tall, lean)):
            rings.append([(x + rx * s * w * math.cos(a), -z + rz * s * w * math.sin(a), h + (0 if h in (low, tall) else rng.uniform(-0.12, 0.12) * tall))
                          for a, w in zip(angles, wide)])
        verts = [p for r in rings for p in r]
        faces = []
        for i in range(2):
            for k in range(sides):
                m = (k + 1) % sides
                q = [i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k]
                faces += [q[:3], [q[0], q[2], q[3]]] if (k + i) % 2 else [[q[0], q[1], q[3]], q[1:]]
        o = _object("rock", verts, faces, ices[0])
        for m in ices[1:]:
            o.data.materials.append(m)
        for i, p in enumerate(o.data.polygons):
            p.use_smooth = False
            p.material_index = int(rng.integers(0, 4))
        if not cap:
            return
        around = max(14, int(18 * max(rx, rz)))
        phase = rng.uniform(0, 6, 3)

        def edge(a):
            i = min(range(sides), key=lambda k: abs((a - angles[k] + math.pi) % (2 * math.pi) - math.pi))
            return lean * (0.55 * wide[i] + 0.45) + 0.05 * math.sin(5 * a + phase[0])
        far = [edge(2 * math.pi * k / around) for k in range(around)]
        far = [(far[k - 1] + 2 * far[k] + far[(k + 1) % around]) / 4 for k in range(around)]
        verts, faces = [], []
        size = min(rx, rz)
        for out, up in ((0.0, -0.10), (0.13, -0.12), (0.19, 0.02), (0.13, 0.62), (-0.10, 0.92), (-0.55, 1.0)):
            for k in range(around):
                a = 2 * math.pi * k / around
                drip = 0.55 * cap * (0.5 + 0.5 * math.sin(4 * a + phase[1])) if up <= 0.02 else 0.0
                r = far[k] + out / size * min(1.0, size)
                h = tall + up * cap - drip
                verts.append((x + rx * r * math.cos(a), -z + rz * r * math.sin(a), h))
        rows = 6
        for i in range(rows - 1):
            for k in range(around):
                m = (k + 1) % around
                faces.append([i * around + k, i * around + m, (i + 1) * around + m, (i + 1) * around + k])
        faces.append([(rows - 1) * around + k for k in range(around)])
        _object("cap", verts, faces, snow)

    # the cliff: behind and on both sides of the water
    rock(0.0, -2.35, 1.25, 0.85, TOP - 0.22, 1, 10, cap=0)
    rock(-1.45, -2.25, 1.05, 0.95, TOP + 0.12, 2, cap=0.32)
    rock(0.0, -3.0, 1.5, 0.35, TOP + 0.08, 9, cap=0.30)
    rock(1.45, -2.20, 1.05, 1.0, TOP - 0.02, 3, cap=0.32)
    rock(2.75, -1.75, 0.85, 0.80, 1.85, 4, 8, cap=0.28)
    rock(2.60, -0.45, 0.72, 0.62, 0.92, 5, 7, cap=0.24)
    rock(-2.70, -1.65, 0.78, 0.75, 1.35, 6, 8, cap=0.28)
    rock(-2.05, -0.75, 0.45, 0.42, 0.62, 7, 6, cap=0.18)
    rock(1.42, -0.62, 0.48, 0.45, 1.05, 8, 6, cap=0.18)
    rock(-1.52, -1.0, 0.42, 0.40, 1.25, 10, 6, cap=0.18)
    for x, z, r, tall, seed in ((3.55, -0.85, 0.42, 0.55, 11), (1.95, 0.55, 0.36, 0.32, 12), (-3.45, -0.95, 0.36, 0.42, 13), (-2.95, 0.75, 0.30, 0.25, 14)):
        rock(x, z, r, r * 0.9, tall, seed, 6, cap=0.14)
        land.block(x, z, r * 0.85)
    for x, z in ((-0.95, -1.18), (0.98, -1.16)):  # icicles beside the water
        for k in range(3):
            y = TOP - 0.25
            beam((x + (k - 1) * 0.16, -z, y), (x + (k - 1) * 0.16, -z, y - 0.5 - 0.25 * (k == 1)), 0.075, ices[3], 5, end=0.01)

    # the falling water: u across, v along the way in metres
    look = material("fall_water", "#5fd8dc", 0.1)
    path = [np.array(p, float) for p in BED]
    fine = []
    for i in range(len(path) - 1):
        q = [path[min(max(i + k, 0), len(path) - 1)] for k in (-1, 0, 1, 2)]
        for t in (0, 0.5):
            fine.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
    fine.append(path[-1])
    verts, uvs, faces, across, far = [], [], [], 10, 0.0
    for i, (z, h) in enumerate(fine):
        if i:
            far += float(np.linalg.norm(fine[i] - fine[i - 1]))
        half = 0.70 + 0.10 * max(0.0, TOP - h) / TOP
        for k in range(across + 1):
            u = k / across * 2 - 1
            bulge = 0.10 * (1 - u * u) + 0.03 * math.cos(u * 9.0)
            steep = min(1.0, max(0.0, (TOP - h) / 0.5))
            verts.append((u * half, -(z + bulge * steep), h + bulge * (1 - steep) * 0.4))
            uvs.append((k / across, far))
    for i in range(len(fine) - 1):
        for k in range(across):
            a = i * (across + 1) + k
            faces.append((a, a + across + 1, a + across + 2, a + 1))
    land.part("Fall", [_object("water", verts, faces, look, uvs)], (0, 0, 0))
    # the pool; uv = metres from the foot of the fall
    verts, uvs, faces, n = [(PX, -PZ, LEVEL)], [(PX, PZ - BED[-1][0])], [], 40
    for r in (0.5, 1.10):
        for k in range(n):
            a = 2 * math.pi * k / n
            x, z = PX + PA * r * bank(a) * math.cos(a), PZ - PB * r * bank(a) * math.sin(a)
            verts.append((x, -z, LEVEL))
            uvs.append((x, z - BED[-1][0]))
    for k in range(n):
        m = (k + 1) % n
        faces += [(0, 1 + k, 1 + m), (1 + k, 1 + n + k, 1 + n + m, 1 + m)]
    land.part("Pool", [_object("pool", verts, faces, material("pool_water", "#3cc3cf", 0.1), uvs)], (0, 0, 0))
    # foam where it lands: soft balls that bob
    foam = material("foam", "#f4fdff", 0.9)
    rng = np.random.default_rng(4)
    for name, count in (("FoamA", 8), ("FoamB", 8)):
        balls = []
        for k in range(count):
            a = math.pi * (k + rng.uniform(0.2, 0.8)) / count
            r = rng.uniform(0.75, 1.0)
            s = rng.uniform(0.17, 0.30)
            balls.append(blob("foam", (s, s, s * 0.85), (1.0 * r * math.cos(a), -(-0.25 + 0.55 * r * math.sin(a)), LEVEL + 0.06), foam, around=9, rings=6))
        land.part(name, balls, (0, 0.25, LEVEL))
    # the rainbow from the fall to the snow on the left
    n, inner, outer = 24, 1.35, 2.05
    verts, faces = [], []
    for k in range(n + 1):
        a = math.pi * (0.06 + 0.94 * k / n)
        for r in (inner, outer):
            verts.append((r * math.cos(a), 0.0, r * math.sin(a)))
    for k in range(n):
        faces.append((2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2))
    bow = _object("bow", verts, faces, material("rainbow_light", "#ffd0e0", 0.1))
    bow.data.transform(__import__("mathutils").Matrix.Translation((-2.15, 0.55, 0.0)))
    land.part("Rainbow", [bow], (-2.15, 0.55, 0.0))

    for x, z, r in ((-1.45, -2.15, 0.85), (0, -2.35, 0.9), (1.4, -2.05, 0.80), (2.5, -1.45, 0.52), (2.6, -0.45, 0.66), (-2.52, -1.45, 0.56), (-2.05, -0.75, 0.42),
                    (1.42, -0.62, 0.46), (-0.4, -0.9, 0.9), (0.6, -0.9, 0.8)):
        land.block(x, z, r)
    for c in np.linspace(-1, 1, 9) * 0.95:  # the pool
        land.block(PX + c, PZ, 1.28 - 0.18 * abs(c))
    for name, x, z, h in (("step0", 2.60, -0.45, 0.92 + 0.22), ("step1", 2.75, -1.75, 1.85 + 0.26), ("step2", 1.45, -2.20, TOP - 0.02 + 0.30), ("start", 0.0, -2.35, TOP + 0.02)):
        land.points[name] = [x, round(h, 3), z]
    land.points["pool"] = [PX, LEVEL, PZ]
    land.points.update({"bed%d" % i: [0.0, round(h, 3), z] for i, (z, h) in enumerate(BED)})
    land.mark("foot", 2.75, 0.85)
    land.finish(care=(2.35, 2.1), tap=(0.0, -0.8, 1.4, 2.6))
