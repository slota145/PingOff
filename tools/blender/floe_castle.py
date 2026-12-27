"""The ice castle, one of the small arenas of "the last one on the floe" (docs/references/floe_castle.jpg, floe_team.jpg).
Usage: tools/blender/build.sh "floe_castle.py [name ...]". Sizes: FloeArena.KINDS in scripts/world/floe/floe_arena.gd; front = -Y."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import floe_kit  # noqa: E402
from floe_kit import M, SNOW, TINT, build, put  # noqa: E402
from floe_north import TAU, done, mark, soft, turned, turned_at  # noqa: E402
from shapes import _object, blob, sheet, tube  # noqa: E402
from slide_kit import log  # noqa: E402


BRICKS = (("ice0", "#d3f1f8"), ("ice1", "#c1e8f2"), ("ice2", "#e2f8fb"))
STONE = ("icestone", "#f3fbfc")  # rims, battlements
BLUE = ("iceblue", "#bfe6f1")
DEEP = ("icedeep", "#5f9cc4")
NIGHT = ("night", "#3c6690")
CHUTE = ("chute", "#86e0f0")
CHUTE_RIM = ("chuterim", "#cdf6fa")
WATER = ("frozen", "#8fe8ef")
SPRAY = ("spray", "#e2fbff")
CUBE = ("cube", "#eefcfd")
CORE = ("core", "#a6e6ef")
POLE = ("pole", "#a8713f")
GOLD = ("gold", "#f0be4c")
CLOTH = ("cloth", "#ffffff")
ROW = 0.7  # bricks of the walls
LONG = 1.5


# --- tools ---

def clip(poly, a, b, c):
    """What of a polygon has a * u + b * v >= c."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        s, t = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if s >= 0:
            out.append(p)
        if s * t < 0:
            k = s / (s - t)
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
    return out


class Bricks:
    """Many blocks with soft edges and darker joints, 10 triangles each. where(u, v, k): k = 0 the joint, 1 the face of the block."""

    def __init__(self, tones=BRICKS, joint=0.34):
        self.tones, self.joint = tones, joint
        self.heaps = [([], [], []) for _ in tones]

    def add(self, poly, where, tone, edge=0.06, across=None, open_=()):
        """poly: corners (u, v) against the clock as seen from outside or not, both are fine; edge = width of the slope, across = the same along u;
        open_: values of u where the block goes on in the next piece of the wall."""
        across = across or edge
        # a side shorter than the slopes at its ends would turn inside out
        mid = [sum(p[k] for p in poly) / max(1, len(poly)) for k in (0, 1)]
        for i, p in enumerate(poly):
            q = poly[i - 1]
            if math.hypot((p[0] - q[0]) / across, (p[1] - q[1]) / edge) < 1.6:
                poly = [o for o in poly if o is not min(p, q, key=lambda o: math.dist(o, mid))]  # the outer corner stays: no gap to the next row
                break
        if len(poly) < 3:
            return
        cu, cv = (sum(p[k] for p in poly) / len(poly) for k in (0, 1))
        wide, high = (max(p[k] for p in poly) - min(p[k] for p in poly) for k in (0, 1))
        if wide < 2.5 * across or high < 2.5 * edge:
            return

        def ends(u):
            return any(abs(u - o) < 1e-4 for o in open_)

        n = len(poly)
        round_ = 1 if sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) > 0 else -1
        lines = []  # every side, moved to the middle: a * u + b * v = c (u measured in "across", v in "edge")
        for i, p in enumerate(poly):
            q = poly[(i + 1) % n]
            x, y = (q[0] - p[0]) / across, (q[1] - p[1]) / edge
            long_ = math.hypot(x, y) or 1.0
            nx, ny = -y / long_ * round_, x / long_ * round_
            lines.append((nx, ny, nx * p[0] / across + ny * p[1] / edge + (0.0 if ends(p[0]) and ends(q[0]) else 1.0)))

        def inner(i):
            (a, b, c), (d, e, f) = lines[i - 1], lines[i]
            det = a * e - b * d
            if abs(det) < 0.08:
                return poly[i][0] + d * across, poly[i][1] + e * edge
            return (c * e - b * f) / det * across, (a * f - c * d) / det * edge
        verts, faces, shade = self.heaps[tone % len(self.heaps)]
        at = len(verts)
        verts += [where(u, v, 0.0) for u, v in poly] + [where(*inner(i), 1.0) for i in range(n)]
        shade += [self.joint] * n + [0.0] * n
        own = [tuple(at + n + i for i in range(n))]
        if n == 5:  # cut blocks: with a point in the middle the light on them stays even
            verts.append(where(cu, cv, 1.0))
            shade.append(0.0)
            own = [(at + n + i, at + n + (i + 1) % n, at + 2 * n) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            if not (ends(poly[i][0]) and ends(poly[j][0])):
                own.append((at + i, at + j, at + n + j, at + n + i))
        out = [p - q for p, q in zip(where(cu, cv, 1.0), where(cu, cv, 0.0))]
        turn = 0.0  # does the face look away from the joint?
        a = verts[at + n]
        for i in range(1, n - 1):
            x, y = ([verts[at + n + j][k] - a[k] for k in range(3)] for j in (i, i + 1))
            turn += (x[1] * y[2] - x[2] * y[1]) * out[0] + (x[2] * y[0] - x[0] * y[2]) * out[1] + (x[0] * y[1] - x[1] * y[0]) * out[2]
        faces += own if turn > 0 else [f[::-1] for f in own]

    def parts(self):
        out = []
        for tone, (verts, faces, shade) in zip(self.tones, self.heaps):
            if faces:
                part = _object("bricks", verts, faces, M(tone))
                layer = part.data.attributes.new("shade", "FLOAT", "POINT")
                layer.data.foreach_set("value", shade)
                out.append(part)
        return out


def ring(sizes, what, cut=0.3, at=(0, 0, 0), cap=True):
    """A block with cut corners from (half x, half y, z) rings."""
    verts = []
    for x, y, z in sizes:
        c = min(x, y) * cut
        verts += [(sx * (x - (0 if k else c)), sy * (y - (c if k else 0)), z) for sx, sy, order in ((1, -1, (0, 1)), (1, 1, (1, 0)), (-1, 1, (0, 1)), (-1, -1, (1, 0))) for k in order]
    faces = [(j * 8 + i, j * 8 + (i + 1) % 8, j * 8 + 8 + (i + 1) % 8, j * 8 + 8 + i) for j in range(len(sizes) - 1) for i in range(8)]
    if cap:
        faces.append(tuple((len(sizes) - 1) * 8 + i for i in range(8)))
    return put(_object("ring", verts, faces, M(what)), at)


def run(line, x0, x1, what, parts=1, lift=None):
    """A strip along X with the cross-section line = (y, z) points; seen from the left when one walks along the line and looks to -X. lift(x, i) moves z."""
    verts = []
    for j in range(parts + 1):
        x = x0 + (x1 - x0) * j / parts
        verts += [(x, y, z + (lift(x, i) if lift else 0.0)) for i, (y, z) in enumerate(line)]
    n = len(line)
    return _object("run", verts, [(j * n + i, j * n + i + 1, j * n + n + i + 1, j * n + n + i) for j in range(parts) for i in range(n - 1)], M(what))


def outside(part, y, z):
    """Turns a strip of run() so that it looks away from the line (y, z)."""
    seen = sum(p.area * (p.normal.y * (p.center.y - y) + p.normal.z * (p.center.z - z)) for p in part.data.polygons)
    if seen < 0:
        part.data.flip_normals()
    return part


def merlon(at, wide=0.45, deep=0.21, high=0.46, turn=0.0):
    """One tooth of the battlement with its cap of snow."""
    body = ring([(wide, deep, -0.04), (wide, deep, high - 0.12)], STONE, 0.22, cap=False)
    cap = ring([(wide + 0.045, deep + 0.045, high - 0.15), (wide + 0.05, deep + 0.05, high - 0.05), (wide - 0.05, deep - 0.05, high + 0.04)], SNOW, 0.3)
    return [put(p, at, turn) for p in (body, cap)]


def icicles(places, y, z):
    out = []
    for i, x in enumerate(places):
        for dx, long_ in ((-0.13, 0.24), (0.0, 0.46), (0.12, 0.30)):
            out.append(turned_at([(0.0, -long_ * (1.0 + 0.15 * (i % 2))), (0.075, 0.04)], BLUE, 4, (x + dx, y, z)))
    return out


def courses(heap, half, y, cut=None, rows=4):
    """Both faces of a piece of wall, blocks in rows; the rows with half blocks at the ends go on in the next piece."""
    for s in (-1, 1):
        def where(u, v, k, s=s):
            return (u, s * (y - 0.07 + 0.07 * k), v)
        for r in range(rows):
            z0, z1 = r * ROW if r else -0.4, (r + 1) * ROW
            edges = [-half + LONG * i - (LONG / 2 if r % 2 else 0) for i in range(int(2 * half / LONG + 2.01))]
            for i, u in enumerate(edges):
                a, b = max(u, -half), min(u + LONG, half)
                if b - a < 0.05:
                    continue
                poly = [(a, z0), (b, z0), (b, z1), (a, z1)]
                if cut:
                    poly = cut(poly)
                tone = (i % (len(edges) - 1 if r % 2 else 4)) * 2 + r + (i // 2) + (1 if s > 0 else 0)
                heap.add(poly, where, tone, open_=(-half, half))


def wall_top(half=3.0):
    """The snowy walk at z = 3, its soft edge in front, the parapet with teeth behind."""
    edge = [(0.88, 3.05), (0.70, 3.01), (-0.95, 3.0), (-1.17, 2.98), (-1.28, 2.88), (-1.27, 2.72), (-1.13, 2.68)]

    def droop(x, i):
        return -(0.09 - 0.06 * math.cos(TAU * x / 1.5) - 0.05 * math.cos(TAU * x / 3.0)) if i > 4 else 0.0
    parts = [outside(run(edge, -half, half, SNOW, 12, droop), 0.0, 2.0)]
    parts.append(outside(run([(1.27, 3.34), (1.30, 3.30), (1.30, 2.86), (1.24, 2.76), (1.12, 2.74)], -half, half, STONE), 1.0, 3.1))
    parts.append(outside(run([(0.87, 3.0), (0.87, 3.34)], -half, half, STONE), 1.0, 3.1))
    parts.append(outside(run([(0.85, 3.30), (0.89, 3.38), (1.27, 3.38), (1.32, 3.28)], -half, half, SNOW), 1.0, 3.1))
    for k in range(int(half * 2 / LONG)):
        parts += merlon((-half + LONG * (k + 0.5), 1.08, 3.36))
    return parts


def ends(points, half):
    """The plain ends of a piece, seen only where the wall turns: points (y, z) round the section."""
    out = []
    for s in (-1, 1):
        part = _object("end", [(s * (half - 0.005), y, z) for y, z in points], [tuple(range(len(points)))], M(BLUE))
        if part.data.polygons[0].normal.x * s < 0:
            part.data.flip_normals()
        out.append(part)
    return out


END = [(-1.13, -0.4), (1.13, -0.4), (1.13, 2.8), (1.28, 2.86), (1.28, 3.34), (0.88, 3.34), (0.88, 3.0), (-1.13, 2.98)]


def wall():
    heap = Bricks()
    courses(heap, 3.0, 1.2)
    return done("wall", heap.parts() + wall_top() + ends(END, 3.0) + icicles((-1.6, 1.9), -1.22, 2.66), foot=0.10)


# --- the gate ---

def rim(heap, half, spring, top, wide, where, count=9, low=-0.4):
    """Stones round an arched opening: a jamb of two on each side, then the bow."""
    def bow(t, more):
        return -(half + more) * math.cos(math.pi * t), spring + (top - spring + more) * math.sin(math.pi * t)
    for s in (-1, 1):
        middle = (low + spring) / 2 + 0.15
        for a, b, tone in ((low, middle, 0), (middle, spring, 1)):
            heap.add([(s * half, a), (s * (half + wide), a), (s * (half + wide), b), (s * half, b)], where, tone, 0.05)
    for i in range(count):
        a, b = i / count, (i + 1) / count
        verts = [bow(a, 0), bow(b, 0), bow(b, wide), bow(a, wide)]
        # slope towards the middle of the stone, also when it stands slanted
        heap.add(verts, where, i, 0.05)


def gate():
    half, spring, top, wide = 1.68, 0.85, 2.42, 0.36
    middle = 0.20

    def cut(poly):
        cu, cv = (sum(p[k] for p in poly) / 4 for k in (0, 1))
        if cv < spring - 0.2:  # beside the jambs
            return clip(poly, 1 if cu > 0 else -1, 0, half + middle)
        x, z = half + middle, top - spring + middle
        a = math.atan2(max(0.0, cv - spring) / z, cu / x)
        nx, nz = math.cos(a) / x, math.sin(a) / z
        return clip(poly, nx, nz, 1.0 + nz * spring)
    heap, stones = Bricks(), Bricks((STONE, ("icestone2", "#dbf4f9")), 0.4)
    courses(heap, 3.0, 1.2, cut)
    for s in (-1, 1):
        rim(stones, half, spring, top, wide, lambda u, v, k, s=s: (u, s * (1.12 + 0.17 * k), v))
    line = [(-half, -0.4)] + [(-half * math.cos(math.pi * k / 12), spring + (top - spring) * math.sin(math.pi * k / 12)) for k in range(13)] + [(half, -0.4)]
    inside = _object("inside", [(x, y, z) for y in (-1.14, 0.0, 1.14) for x, z in line],
                     [(j * 15 + i, j * 15 + i + 1, j * 15 + 16 + i, j * 15 + 15 + i) for j in range(2) for i in range(14)], M(BLUE))
    if inside.data.polygons[0].normal.x < 0:
        inside.data.flip_normals()
    mark(inside, "shade", lambda p: 0.30 if abs(p.y) < 0.1 else 0.10)
    return done("gate", heap.parts() + stones.parts() + [inside] + wall_top() + ends(END, 3.0) + icicles((-2.35, 2.2), -1.22, 2.66), foot=0.10)


def wall_ramp():
    half, lean = 3.6, 0.4167

    def cut(poly):
        return clip(poly, lean, -1, -1.5 + 0.12)
    heap = Bricks()
    courses(heap, half, 1.2, cut, 5)

    def top(x):
        return 1.5 + lean * x
    section = [(1.13, -0.34), (1.27, -0.26), (1.28, -0.08), (1.18, 0.09), (0.98, 0.05), (0.80, 0.0), (-0.80, 0.0), (-0.98, 0.05), (-1.18, 0.09), (-1.28, -0.08), (-1.27, -0.26), (-1.13, -0.34)]

    def lift(x, i):
        wave = 0.05 * math.cos(TAU * (x - 3.6) / 1.5) + 0.03 * math.cos(TAU * (x - 3.6) / 2.9)
        return top(x) + (wave - 0.08 if i in (0, 1, 10, 11) else 0.4 * wave - 0.03 if i in (3, 8) else 0.0)
    parts = heap.parts() + [outside(run(section, -half - 0.12, half, SNOW, 14, lift), 0.0, 1.0)]
    end = _object("end", [(half - 0.005, y, z) for y, z in ((-1.13, -0.4), (1.13, -0.4), (1.13, 2.98), (-1.13, 2.98))], [(0, 1, 2, 3)], M(BLUE))
    parts.append(end)
    parts.append(_object("low", [(-half - 0.12, y, z) for y, z in ((-1.27, -0.4), (1.27, -0.4), (1.27, -0.05), (-1.27, -0.05))], [(3, 2, 1, 0)], M(SNOW)))
    return done("wall_ramp", parts, foot=0.10)


# --- the tower ---

def tower():
    parts = []
    r, count = 2.2, 8
    heap = Bricks()

    def where(a, z, k):
        out = r - 0.07 + 0.07 * k - 0.02 * max(0.0, z)
        return out * math.cos(a), out * math.sin(a), z
    rows, high = 7, 1.02
    for i in range(rows):
        z0, z1 = 0.25 + i * high, 0.25 + (i + 1) * high
        for j in range(count):
            a = TAU * (j + 0.5 * (i % 2)) / count
            b = a + TAU / count
            m = (a + b) / 2
            heap.add([(a, z0), (m, z0), (b, z0), (b, z1), (m, z1), (a, z1)], where, j * 2 + i + j // 3, 0.06, 0.03)
    parts += heap.parts()
    # the broad foot, down into the sea
    parts.append(turned([(2.36, -4.0), (2.40, -0.2), (2.42, 0.12)], BRICKS[1], 16))
    parts.append(turned([(2.42, 0.08), (2.40, 0.22), (2.26, 0.34), (2.05, 0.36)], STONE, 16))
    # the collar: a flare on corbels, a rim and teeth
    base = 0.25 + rows * high
    parts.append(turned([(2.02, base - 0.10), (2.12, base), (2.48, base + 0.42), (2.52, base + 0.95)], STONE, 16))
    parts.append(turned([(2.55, base + 0.90), (2.55, base + 0.99), (2.10, base + 1.0)], SNOW, 16))
    parts.append(turned([(2.18, base + 0.9), (2.10, base + 1.9)], NIGHT, 16))
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        parts += merlon((2.36 * math.cos(a), 2.36 * math.sin(a), base + 0.99), 0.50, 0.20, 0.62, a + math.pi / 2)
        a += TAU / 16
        parts.append(ring([(0.13, 0.10, -0.12), (0.17, 0.24, 0.22)], BRICKS[1], 0.2, cap=False))
        put(parts[-1], (2.16 * math.cos(a), 2.16 * math.sin(a), base + 0.05), a + math.pi / 2)
    # the snow roof hangs over like a hat
    top = base + 1.62
    parts.append(turned([(1.9, top + 0.02), (2.30, top - 0.04), (2.46, top + 0.22), (2.30, top + 0.62), (1.72, top + 1.42), (1.05, top + 2.35), (0.52, top + 3.10), (0.24, top + 3.42), (0.0, top + 3.50)],
                        SNOW, 18, 0.07, 6, phase=0.4))
    for k in range(4):
        parts += [put(p, turn=TAU * k / 4) for p in tower_window(4.75)]
    return done("tower", parts, foot=0.06)


def tower_window(z, half=0.48, spring=0.85, top=1.33):
    """A dark arched window with stones round it and a snowy sill, on the front of the tower."""
    def face(z_):
        return 2.2 - 0.02 * z_
    r = face(z + 0.5)
    stones = Bricks((STONE,), 0.40)
    rim(stones, half, spring, top, 0.20, lambda u, v, k: (u, -(math.sqrt(r * r - u * u) - 0.08 + 0.20 * k), z + v), 5, 0.0)
    bow = [(-half * 1.05 * math.cos(math.pi * k / 6), spring + (top - spring) * 1.05 * math.sin(math.pi * k / 6)) for k in range(7)]
    line = [(-half * 1.05, 0.0)] + bow + [(half * 1.05, 0.0)]
    pane = _object("pane", [(x, -r - 0.015, z + v) for x, v in line], [tuple(range(len(line)))], M(NIGHT))
    if pane.data.polygons[0].normal.y > 0:
        pane.data.flip_normals()
    mark(pane, "shade", lambda p: 0.30 if p.z > z + 0.6 else 0.0)
    return stones.parts() + [pane, soft((1.28, 0.36, 0.17), (0, -r - 0.03, z - 0.07), SNOW, 0.05)]


# --- things on the court ---

def slide():
    half, lean = 3.6, -0.40

    def floor(x):
        return 1.55 + lean * x
    #  (y, how much above the floor)
    inner = [(-0.90, 0.40), (-0.88, 0.22), (-0.76, 0.05), (-0.52, 0.0), (0.0, 0.0), (0.52, 0.0), (0.76, 0.05), (0.88, 0.22), (0.90, 0.40)]
    lip = [(0.90, 0.36), (0.93, 0.43), (1.02, 0.46), (1.12, 0.42), (1.14, 0.34), (1.12, 0.20)]
    under = [(1.09, 0.24), (1.06, 0.0), (0.86, -0.25), (0.5, -0.36), (0.0, -0.38), (-0.5, -0.36), (-0.86, -0.25), (-1.06, 0.0), (-1.09, 0.24)]
    low = 0.03

    def lift(x, i):
        return floor(x)

    def tidy(part):
        for v in part.data.vertices:
            v.co.z = max(v.co.z, low)
        return part
    parts = [tidy(mark(run(inner[::-1], -half, half, CHUTE, 8, lift), "shade", lambda p: 0.16 if 0.3 < abs(p.y) < 0.8 else 0.0)),
             tidy(run(lip[::-1], -half, half, CHUTE_RIM, 6, lift)), tidy(run([(-y, z) for y, z in lip], -half, half, CHUTE_RIM, 6, lift)),
             tidy(run(under[::-1], -half, half, BLUE, 6, lift))]
    # both ends: the thickness of the ice
    for s in (-1, 1):
        x = s * half
        n = len(inner)
        # a fan would cover the hollow: stitch the inside to the outside
        out = [(-1.12, 0.42), (-1.13, 0.2), (-1.06, 0.0), (-0.86, -0.25), (0.0, -0.38), (0.86, -0.25), (1.06, 0.0), (1.13, 0.2), (1.12, 0.42)]
        verts = [(x, y, max(low, floor(x) + z)) for y, z in inner + out]
        faces = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        part = _object("end", verts, faces, M(CHUTE_RIM))
        if part.data.polygons[3].normal.x * s < 0:
            part.data.flip_normals()
        parts.append(part)
    # bright streaks on the ice
    for y, a, b, w in ((-0.36, -3.3, -0.9, 0.055), (-0.20, -2.2, -1.2, 0.03), (0.34, -0.7, 1.7, 0.05), (-0.30, 1.0, 2.9, 0.055), (0.18, 0.4, 1.1, 0.03)):
        m = (a + b) / 2
        parts.append(_object("streak", [(a, y, floor(a) + 0.012), (m, y - w, floor(m) + 0.012), (b, y, floor(b) + 0.012), (m, y + w, floor(m) + 0.012)], [(0, 1, 2, 3)], M(SPRAY)))
    # legs
    for x in (-2.7, -0.4, 1.7):
        for y in (-0.72, 0.72):
            parts.append(turned_at([(0.19, -0.3), (0.16, 0.12), (0.13, floor(x) - 0.22)], BLUE, 7, (x, y, 0)))
            parts.append(turned_at([(0.27, -0.1), (0.24, 0.08), (0.12, 0.15)], SNOW, 7, (x, y, 0)))
        parts.append(soft((0.22, 1.7, 0.18), (x, 0, floor(x) - 0.42), BLUE, 0.06))
    return done("slide", parts, foot=0.05)


def squircle(a, x, y, n=5.0):
    c, s = math.cos(a), math.sin(a)
    k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
    return x * k * c, y * k * s


def snow_wall():
    n = 22

    def lumps(x, y, z):
        return 0.045 * math.sin(3.1 * x + 1.0) * math.cos(2.0 * z + y) + 0.03 * math.sin(5.3 * x + 2.2 * z)

    def loft(rings, what, wave=None):
        def point(u, v):
            k = round(v * (len(rings) - 1))
            grow, z = rings[k]
            a = TAU * (u + 0.5 / n)
            # points gather at the corners of a long block: spread them along it
            x, y = squircle(math.atan2(math.sin(a) * 0.62, math.cos(a)), 1.68, 0.58)
            x, y = x - (0.58 * (1 - grow)) * (1 if x > 0 else -1) * min(1.0, abs(x) / 0.9), y * grow
            d = lumps(x, y, z) if grow > 0.5 else 0.0
            if wave and k == 0:
                z += 0.09 * math.sin(x * 3.4 + (0.0 if y > 0 else 1.6)) + 0.04 * math.sin(x * 7.1)
            return x + d * 0.6 * (1 if x > 0 else -1), y + d * (1 if y > 0 else -1), z
        return sheet("loft", point, n, len(rings) - 1, M(what), closed=True, caps=wave is not None)
    body = loft([(1.10, -0.3), (1.05, 0.10), (0.98, 0.50), (0.95, 1.05)], BRICKS[0])
    cap = loft([(0.99, 0.92), (1.07, 0.98), (1.07, 1.16), (0.95, 1.30), (0.66, 1.355), (0.30, 1.37)], SNOW, True)
    parts = [body, cap]
    for x, y, s in ((-1.35, -0.5, 0.30), (0.9, -0.60, 0.24), (1.5, 0.35, 0.28), (-0.6, 0.58, 0.26)):
        parts.append(blob("drift", (s * 1.5, s, s * 0.6), (x, y, 0.0), M(SNOW), around=8, rings=5))
    return done("snow_wall", parts, foot=0.10)


def cube(half, at, turn, snow=True):
    """A block that looks clear: bright edges, a deep middle, slanting gleams; frost on top."""
    parts = [soft((2 * half,) * 3, (0, 0, 0), CUBE, 0.13)]
    s = half - 0.15
    for side in range(4):
        d = half + 0.006
        core = _object("core", [(-s, -d, -s), (s, -d, -s), (s, -d, s), (-s, -d, s), (-s * 0.72, -d, -s * 0.70), (s * 0.72, -d, -s * 0.70), (s * 0.72, -d, s * 0.55), (-s * 0.72, -d, s * 0.55)],
                       [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], M(CORE))
        mark(core, "shade", lambda p, s=s: -0.42 if max(abs(p.x), abs(p.z)) > s * 0.9 else -0.02 if p.z < 0 else 0.0)
        own = [core]
        for a, b in ((-0.62, 0.22), (0.02, 0.09)):
            x = a * s
            own.append(_object("gleam", [(x, -d - 0.006, -0.25 * s), (x + b, -d - 0.006, -0.25 * s), (x + b + 0.42 * s, -d - 0.006, 0.62 * s), (x + 0.42 * s, -d - 0.006, 0.62 * s)], [(0, 1, 2, 3)], M(SPRAY)))
        parts += [put(p, turn=side * math.pi / 2) for p in own]
    if snow:
        n = 12
        verts = [(0, 0, half + 0.03)]
        for k, z in ((0.80, half + 0.025), (0.93, half - 0.01)):
            for i in range(n):
                a = TAU * (i + 0.5) / n
                x, y = squircle(a, half * k, half * k, 6)
                g = 1.0 + 0.035 * math.sin(i * 2.4 + at[0] * 5)
                verts.append((min(half, x * g), y * g, z))
        faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
        parts.append(_object("frost", verts, faces, M(SNOW)))
    return [put(p, at, turn) for p in parts]


def ice_cubes():
    parts = cube(0.71, (-0.75, 0, 0.69), 0.05) + cube(0.71, (0.80, -0.1, 0.69), -0.06) + cube(0.66, (0, 0, 2.05), 0.16)
    for x, y, s in ((-1.3, -0.62, 0.26), (0.1, -0.70, 0.30), (1.35, 0.5, 0.26), (-0.4, 0.66, 0.28)):
        parts.append(blob("drift", (s * 1.4, s, s * 0.55), (x, y, 0.0), M(SNOW), around=8, rings=5))
    return done("ice_cubes", parts, foot=0.05)


def base_wall():
    half = 1.9
    heap = Bricks()
    for s in (-1, 1):
        def where(u, v, k, s=s):
            ends_ = max(0.0, abs(u) - 1.55) / 0.35
            return (u, s * (0.27 + 0.06 * k - 0.10 * ends_ * ends_), v)
        for r, (a, b) in enumerate(((-0.3, 0.28), (0.28, 0.60))):
            cuts = (-1.9, -0.64, 0.64, 1.9) if r == 0 else (-1.9, -1.27, 0.0, 1.27, 1.9)
            for i in range(len(cuts) - 1):
                heap.add([(cuts[i], a), (cuts[i + 1], a), (cuts[i + 1], b), (cuts[i], b)], where, i * 2 + r + (s > 0), 0.05)
    parts = heap.parts()
    parts += ends([(-0.23, -0.3), (0.23, -0.3), (0.23, 0.6), (-0.23, 0.6)], half)
    parts.append(ring([(half + 0.01, 0.34, 0.55), (half + 0.02, 0.37, 0.61), (half - 0.04, 0.31, 0.66)], SNOW, 0.35))
    for x in (-1.3, 0.0, 1.3):
        parts += merlon((x, 0, 0.64), 0.43, 0.27, 0.36)
    return done("base_wall", parts, foot=0.12)


# --- the bridge and the fountain ---

def deck(x):
    return 1.25 if abs(x) <= 1.8 else 1.25 - 0.1736 * (abs(x) - 1.8)


def ice_bridge():
    wide = 1.9
    tiles = Bricks((("tile0", "#cdeef5"), ("tile1", "#bfe7f0"), ("tile2", "#ddf5f9")), 0.20)
    for r in range(3):
        y0, y1 = -1.68 + 1.12 * r, -1.68 + 1.12 * (r + 1)
        for a, b in ((-9.0, -1.8), (-1.8, 1.8), (1.8, 9.0)):
            cuts = [a + 1.2 * i for i in range(round((b - a) / 1.2) + 1)]
            if r == 1:
                cuts = [a] + [c + 0.6 for c in cuts[:-1]] + [b]
            for i in range(len(cuts) - 1):
                tiles.add([(cuts[i], y0), (cuts[i + 1], y0), (cuts[i + 1], y1), (cuts[i], y1)], lambda u, v, k: (u, v, deck(u) - 0.035 + 0.035 * k), i * 2 + r, 0.05)
    parts = tiles.parts()
    # the bow: stones along it on both sides, blocks between it and the deck
    long_, low, top = 5.9, -2.9, 0.62

    def bow(x):
        return low + (top - low) * math.sqrt(max(0.0, 1 - (x / long_) ** 2))
    side, stones = Bricks(), Bricks((STONE, ("icestone2", "#dbf4f9")), 0.36)
    n = 15
    for s in (-1, 1):
        def where(u, v, k, s=s):
            return (u, s * (wide - 0.10 + 0.07 * k), v)
        for i in range(n):
            t = [math.pi * (i + e) / n for e in (0, 1)]
            inner = [(-long_ * math.cos(a), low + (top - low) * math.sin(a)) for a in t]
            outer = [(-(long_ + 0.42) * math.cos(a), low + (top - low + 0.30) * math.sin(a)) for a in t]
            stones.add([inner[0], inner[1], outer[1], outer[0]], lambda u, v, k, s=s: (u, s * (wide - 0.10 + 0.13 * k), v), i, 0.05)
        for e in (-1, 1):
            xs = [9.05, 7.6, 6.3, 5.3, 4.4, 3.5, 2.6, 1.7]
            for i in range(len(xs) - 1):
                a, b = xs[i], xs[i + 1]
                za, zb = (low if x > long_ else bow(x) + 0.12 for x in (a, b))
                ta, tb = deck(a) - 0.1, deck(b) - 0.1
                if i < 2:  # on the shore
                    za = zb = -0.75 if i == 0 else -1.6
                elif i == 2:
                    za = -2.9
                middle_a, middle_b = max(za, min(ta - 0.62, 0.1)), max(zb, min(tb - 0.62, 0.1))
                if i in (1, 2, 3):
                    side.add([(e * a, za), (e * b, zb), (e * b, middle_b), (e * a, middle_a)], where, i, 0.05)
                    side.add([(e * a, middle_a), (e * b, middle_b), (e * b, tb), (e * a, ta)], where, i + 1, 0.05)
                else:
                    side.add([(e * a, za), (e * b, zb), (e * b, tb), (e * a, ta)], where, i, 0.05)
    parts += side.parts() + stones.parts()
    line = [(-long_ * math.cos(math.pi * k / 16), low + (top - low) * math.sin(math.pi * k / 16)) for k in range(17)]
    vault = _object("vault", [(x, y, z) for y in (-wide + 0.08, wide - 0.08) for x, z in line], [(i, i + 1, 18 + i, 17 + i) for i in range(16)], M(BLUE))
    if vault.data.polygons[8].normal.z > 0:
        vault.data.flip_normals()
    parts.append(mark(vault, "shade", 0.22))
    # a kerb with snow along both sides, low on the slopes, under the railing in the middle
    marks = [-9.05, -7.2, -5.4, -3.6, -1.8, 1.8, 3.6, 5.4, 7.2, 9.05]
    for s in (-1, 1):
        section = [(1.66, -0.03), (1.70, 0.09), (1.80, 0.13), (1.94, 0.11), (2.0, 0.02), (1.99, -0.20), (1.86, -0.26)]
        verts = [(x, s * y, deck(x) + z) for x in marks for y, z in section]
        m = len(section)
        kerb = _object("kerb", verts, [(j * m + i, j * m + i + 1, j * m + m + i + 1, j * m + m + i) for j in range(len(marks) - 1) for i in range(m - 1)], M(SNOW))
        if kerb.data.polygons[2].normal.z < 0:
            kerb.data.flip_normals()
        parts.append(kerb)
        for e in (-1, 1):
            parts.append(blob("heap", (0.34, 0.24, 0.20), (e * 8.95, s * 1.86, 0.02), M(SNOW), around=8, rings=5))
            parts += [soft((0.40, 0.40, 0.86), (e * 1.9, s * 1.85, 1.63), STONE, 0.07), soft((0.52, 0.52, 0.13), (e * 1.9, s * 1.85, 2.08), SNOW, 0.05),
                      blob("ball", (0.25, 0.25, 0.25), (e * 1.9, s * 1.85, 2.34), M(SNOW), around=10, rings=7)]
        parts.append(soft((3.5, 0.24, 0.17), (0, s * 1.85, 1.87), SNOW, 0.06))
        for k in range(7):
            parts.append(turned_at([(0.10, 1.32), (0.055, 1.44), (0.095, 1.60), (0.055, 1.80)], STONE, 6, (-1.41 + 0.47 * k, s * 1.85, 0)))
    return done("ice_bridge", parts, foot=0.0)


def bowl(r, z, deep, around, wave=0.0):
    """A thick icy bowl with its rim at z; the frozen water in it is a part of its own."""
    return [turned([(r * 0.34, z - deep), (r * 0.60, z - deep * 0.86), (r * 0.86, z - deep * 0.55), (r * 0.98, z - 0.24), (r, z - 0.06), (r * 0.975, z + 0.03), (r * 0.90, z + 0.02), (r * 0.86, z - 0.07)], CUBE, around),
            turned([(r * 0.88, z - 0.05), (r * 0.60, z - 0.03), (r * 0.58, z - 0.015), (r * 0.30, z - 0.01), (0.0, z)], WATER, around)]


def big_fountain():
    parts = []
    # the foot in the pool
    parts.append(turned([(1.75, -3.0), (1.70, -0.10), (1.62, 0.10), (1.30, 0.20), (1.12, 0.22)], BRICKS[1], 16))
    parts.append(turned([(1.68, 0.06), (1.60, 0.19), (1.20, 0.27), (1.0, 0.28)], SNOW, 16))
    parts.append(turned([(1.12, 0.20), (0.98, 0.42), (0.80, 0.55), (0.78, 0.75)], STONE, 14))
    parts += bowl(1.97, 1.58, 1.0, 24)
    parts.append(turned([(0.58, 1.5), (0.56, 1.68), (0.38, 1.80), (0.30, 2.05), (0.44, 2.22), (0.44, 2.36), (0.28, 2.50), (0.36, 2.72)], STONE, 12))
    parts += bowl(1.12, 3.05, 0.52, 18)
    # rounded lobes of ice on the rims, then icicles under them
    for r, z, n, long_ in ((1.94, 1.58, 26, 0.62), (1.10, 3.05, 18, 0.46)):
        for i in range(n):
            a = TAU * i / n
            c, s = math.cos(a), math.sin(a)
            size = (0.55, 1.0, 0.72, 0.4, 0.88)[(i * 3) % 5]
            parts.append(turned_at([(0.0, -long_ * size - 0.12), (0.045 + 0.02 * size, -0.22 * long_), (0.10, 0.02)], BLUE if i % 2 else CUBE, 5, (r * c, r * s, z - 0.12)))
        parts.append(turned([(r * 0.975, z - 0.14), (r * 1.035, z - 0.07), (r * 1.02, z + 0.03), (r * 0.94, z + 0.05), (r * 0.89, z - 0.03)], SNOW, 24 if n > 20 else 18, 0.03, 6))
    # ripples of the frozen water and falling curtains
    for r, z, k in ((1.30, 1.575, 0.03), (0.86, 1.585, 0.025), (0.62, 3.05, 0.025)):
        parts.append(turned([(r - k, z - 0.01), (r, z + 0.015), (r + k, z - 0.01)], SPRAY, 18))
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        parts.append(tube("fall", [(q * c, q * s, h) for q, h in ((0.98, 3.05), (1.17, 3.02), (1.29, 2.70), (1.34, 2.15), (1.36, 1.55))], [0.05, 0.075, 0.07, 0.06, 0.09], M(WATER if i % 2 else SPRAY), around=5, steps=2, wide=1.5, up=(c, s, 0.01)))
        parts.append(blob("splash", (0.17, 0.17, 0.10), (1.36 * c, 1.36 * s, 1.57), M(SPRAY), around=7, rings=4))
    # the frozen jet
    parts.append(turned([(0.30, 3.02), (0.20, 3.12), (0.12, 3.35), (0.11, 3.65), (0.16, 3.85), (0.12, 4.02), (0.0, 4.10)], SPRAY, 9))
    for i in range(6):
        a = TAU * i / 6
        c, s = math.cos(a), math.sin(a)
        up = 0.10 if i % 2 else 0.0
        parts.append(tube("curl", [(q * c, q * s, h + up) for q, h in ((0.06, 3.60), (0.20, 3.88), (0.38, 3.90), (0.47, 3.68), (0.48, 3.50))], [0.05, 0.055, 0.05, 0.045, 0.02], M(SPRAY if i % 2 else WATER), around=5, steps=2, up=(-s, c, 0)))
        parts.append(blob("drop", (0.055, 0.055, 0.075), (0.49 * c, 0.49 * s, 3.36 + up), M(SPRAY), around=5, rings=4))
    parts.append(blob("top", (0.12, 0.12, 0.15), (0, 0, 4.16), M(SPRAY), around=8, rings=5))
    return done("big_fountain", parts, foot=0.0)


# --- the banner ---

def banner():
    parts = [turned([(0.27, -0.10), (0.27, 0.06), (0.20, 0.11), (0.10, 0.13), (0.08, 0.20)], POLE, 10), log((0, 0, 0.0), (0, 0, 3.12), 0.062, POLE, 8),
             turned([(0.075, 0.18), (0.10, 0.22), (0.075, 0.26)], GOLD, 8), turned([(0.07, 3.08), (0.115, 3.12), (0.07, 3.17), (0.06, 3.20), (0.10, 3.27), (0.0, 3.46)], GOLD, 8)]
    bar = 2.96
    parts.append(log((-0.62, -0.06, bar), (0.62, -0.06, bar), 0.042, POLE, 7))
    for s in (-1, 1):
        parts.append(blob("knob", (0.075, 0.075, 0.075), (s * 0.65, -0.06, bar), M(GOLD), around=8, rings=5))

    def bend(x, z):  # a soft fold, more of it at the bottom
        return -0.125 - 0.035 * math.sin(x * 6.0) * min(1.0, (bar - z) / 0.6) - 0.02 * (bar - z)
    # columns across; the lower edge comes to a point
    half, long_, point = 0.50, 1.25, 0.42
    xs = [-half, -half * 0.5, 0.0, half * 0.5, half]

    def cloth(what, inset, off, z_top):
        out = []
        for back in (0, 1):
            verts = []
            for x in xs:
                x *= (half - inset) / half
                foot = bar - long_ - point * (1 - abs(x) / half) + inset * 1.25
                for k in (0.0, 0.5, 1.0):
                    z = z_top + (foot - z_top) * k
                    verts.append((x, bend(x, z) + (0.012 + off if back else -0.012 - off), z))
            faces = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(4) for j in range(2)]
            out.append(_object("cloth", verts, faces if not back else [f[::-1] for f in faces], M(what)))
        return out
    parts += cloth(GOLD, 0.0, 0.0, bar + 0.02)
    parts += [mark(p, "alpha", TINT) for p in cloth(CLOTH, 0.065, 0.008, bar - 0.10)]
    parts.append(tube("hem", [(-half, -0.10, bar - 0.02), (half, -0.10, bar - 0.02)], 0.062, M(GOLD), around=7, steps=1))
    # loops over the bar
    return done("banner", parts, foot=0.05)


if __name__ == "__main__":
    build({"wall": wall, "gate": gate, "tower": tower, "wall_ramp": wall_ramp, "slide": slide, "snow_wall": snow_wall, "ice_cubes": ice_cubes, "ice_bridge": ice_bridge,
           "big_fountain": big_fountain, "base_wall": base_wall, "banner": banner})
