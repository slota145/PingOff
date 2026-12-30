"""What the new houses of the building site are like inside. Their models are only skins, so site_break.py asks here where a house is solid and gets
flat faces that close every cut: a block that has broken off is full, and a part on the hook of the crane has thick walls and a floor.
All in Godot's axes (x, up, z)."""
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

STEP = 1.6 / 12      # between two points that are looked at
WALL, DEEP, BOARD = 0.26, 0.40, 3 * STEP
WOOD = ("#d9a566", "#cc9557")
WOOD_WALL, UNDER = "#f3e4cb", "#b98a5a"


class Solid:
    def __init__(self, corners, ground=0.0):
        """corners = triangles x 3 x 3. On the other side of the ground lies a mirror picture, so that a house without a floor is closed, too."""
        c = corners.astype(np.float32)
        size = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1)
        c = c[size > 1e-6]
        twin = (c * np.array([1, -1, 1], np.float32) + np.array([0, 2 * ground, 0], np.float32))[:, ::-1]
        self.t = np.concatenate([c, twin])

    def inside(self, points):
        """How often the skin goes round every point: more than half = inside."""
        out = []
        points = np.asarray(points, np.float32).reshape(-1, 3)
        for i in range(0, len(points), 48):
            p = points[i:i + 48, None]
            a, b, c = (self.t[None, :, k] - p for k in range(3))
            la, lb, lc = (np.sqrt(np.einsum("ijk,ijk->ij", q, q)) for q in (a, b, c))
            det = a[..., 0] * (b[..., 1] * c[..., 2] - b[..., 2] * c[..., 1]) + a[..., 1] * (b[..., 2] * c[..., 0] - b[..., 0] * c[..., 2]) + a[..., 2] * (b[..., 0] * c[..., 1] - b[..., 1] * c[..., 0])
            flat = la * lb * lc + np.einsum("ijk,ijk->ij", a, b) * lc + np.einsum("ijk,ijk->ij", b, c) * la + np.einsum("ijk,ijk->ij", c, a) * lb
            out.append(np.arctan2(det, flat).sum(axis=1) / (2 * np.pi) > 0.5)
        return np.concatenate(out) if out else np.zeros(0, bool)

    def section(self, axis, where, start, low, high):
        """The cut across an axis: {(i, j): polygon in the other two axes} for every small square with something in it; the squares are counted from start."""
        u, v = [k for k in range(3) if k != axis]
        n0 = [int(np.floor((low[k] - start[k]) / STEP)) - 1 for k in (u, v)]
        n1 = [int(np.ceil((high[k] - start[k]) / STEP)) + 1 for k in (u, v)]
        us, vs = (np.arange(n0[k], n1[k] + 1) for k in range(2))

        def place(q):
            q = np.asarray(q, float).reshape(-1, 2)
            out = np.empty((len(q), 3))
            out[:, axis], out[:, u], out[:, v] = where, start[u] + q[:, 0] * STEP, start[v] + q[:, 1] * STEP
            return out
        grid = np.array([(a, b) for a in us for b in vs], float)
        full = self.inside(place(grid)).reshape(len(us), len(vs))
        ends = []
        for i in range(len(us)):
            for j in range(len(vs)):
                for di, dj in ((1, 0), (0, 1)):
                    if i + di < len(us) and j + dj < len(vs) and full[i, j] != full[i + di, j + dj]:
                        ends.append(((i, j), (i + di, j + dj)))
        edge = {}
        if ends:
            a = np.array([(us[p[0]], vs[p[1]]) if full[p] else (us[q[0]], vs[q[1]]) for p, q in ends], float)
            b = np.array([(us[q[0]], vs[q[1]]) if full[p] else (us[p[0]], vs[p[1]]) for p, q in ends], float)
            for _ in range(6):  # a stays inside, b outside
                m = (a + b) / 2
                yes = self.inside(place(m))
                a[yes], b[~yes] = m[yes], m[~yes]
            edge = dict(zip(ends, (a + b) / 2))
        return squares(full, us, vs, edge)


def squares(full, us, vs, edge):
    out = {}
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            ring = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            yes = [full[c] for c in ring]
            if not any(yes):
                continue
            poly = []
            for k in range(4):
                p, q = ring[k], ring[(k + 1) % 4]
                if yes[k]:
                    poly.append((float(us[p[0]]), float(vs[p[1]])))
                if yes[k] != yes[(k + 1) % 4]:
                    poly.append(tuple(edge[(p, q) if (p, q) in edge else (q, p)]))
            out[(int(us[i]), int(vs[j]))] = [(round(a, 5), round(b, 5)) for a, b in poly]
    return out


def loops(polys):
    """The outlines round many small polygons that touch each other; straight stretches become one line."""
    edges = {}
    for poly in polys:
        poly = [p for k, p in enumerate(poly) if p != poly[k - 1]]
        for k, p in enumerate(poly):
            q = poly[(k + 1) % len(poly)]
            if (q, p) in edges:
                del edges[(q, p)]
            elif p != q:
                edges[(p, q)] = True
    after = {}
    for p, q in edges:
        after.setdefault(p, []).append(q)
    out = []
    while after:
        first = p = next(iter(after))
        ring = []
        while p in after:
            ring.append(p)
            q = after[p].pop()
            if not after[p]:
                del after[p]
            p = q
            if p == first:
                break
        ring = _plain(ring)
        if len(ring) > 2:
            out.append(ring)
    return out


def _plain(ring, off=0.09):
    """Leaves out the points on straight stretches (off: in steps)."""
    n = len(ring)
    if n < 4:
        return ring
    p = np.array(ring)
    far = int(np.argmax(((p - p[0]) ** 2).sum(axis=1)))
    keep = {0, far}

    def walk(a, b):
        if b - a < 2:
            return
        s, e = p[a], p[b % n]
        d = e - s
        long = np.hypot(*d)
        rest = p[a + 1:b] - s
        away = np.abs(rest[:, 0] * d[1] - rest[:, 1] * d[0]) / long if long > 1e-9 else np.hypot(rest[:, 0], rest[:, 1])
        k = int(np.argmax(away))
        if away[k] > off:
            keep.add(a + 1 + k)
            walk(a, a + 1 + k)
            walk(a + 1 + k, b)
    walk(0, far)
    walk(far, n)
    return [ring[k] for k in sorted(keep)]


def size(ring):
    p = np.array(ring)
    q = np.roll(p, -1, axis=0)
    return float((p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() / 2)


def triangles(rings, least=0.05):
    """Rings with holes in them (they run the other way round) as triangles; crumbs of less than so many squares are left out."""
    outer = [r for r in rings if size(r) > least]
    holes = [r for r in rings if size(r) < -0.05]
    out = []
    for ring in outer:
        mine = [h for h in holes if _in(h[0], ring) and not any(o is not ring and _in(h[0], o) and _in(o[0], ring) for o in outer)]
        shape = [[Vector((a, b, 0)) for a, b in r] for r in [ring, *mine]]
        flat = [p for r in shape for p in r]
        for t in tessellate_polygon(shape):
            out.append([(flat[k].x, flat[k].y) for k in t])
    return out


def _in(p, ring):
    out = False
    for k in range(len(ring)):
        (ax, ay), (bx, by) = ring[k], ring[(k + 1) % len(ring)]
        if (ay > p[1]) != (by > p[1]) and p[0] < (bx - ax) * (p[1] - ay) / (by - ay) + ax:
            out = not out
    return out


def shrunk(cut, by):
    """The same cut without a rim of so many steps: small polygons again."""
    rings = loops(cut.values())
    if not rings:
        return {}
    a = np.array([p for r in rings for p in r])
    b = np.array([p for r in rings for p in r[1:] + r[:1]])
    i0, j0 = (min(c[k] for c in cut) for k in (0, 1))
    i1, j1 = (max(c[k] for c in cut) + 1 for k in (0, 1))
    us, vs = np.arange(i0, i1 + 1), np.arange(j0, j1 + 1)
    deep = np.empty((len(us), len(vs)))
    for i, x in enumerate(us):
        for j, y in enumerate(vs):
            q = np.array((x, y), float)
            t = np.clip(((q - a) * (b - a)).sum(axis=1) / np.maximum(((b - a) ** 2).sum(axis=1), 1e-9), 0, 1)
            away = np.sqrt((((a + (b - a) * t[:, None]) - q) ** 2).sum(axis=1).min())
            ins = False
            for r in rings:
                ins ^= _in(q, r)
            deep[i, j] = (away if ins else -away) - by
    full = deep > 0
    edge = {}
    for i in range(len(us)):
        for j in range(len(vs)):
            for di, dj in ((1, 0), (0, 1)):
                if i + di < len(us) and j + dj < len(vs) and full[i, j] != full[i + di, j + dj]:
                    t = deep[i, j] / (deep[i, j] - deep[i + di, j + dj])
                    edge[((i, j), (i + di, j + dj))] = (us[i] + di * t, vs[j] + dj * t)
    return squares(full, us, vs, edge)
