"""What the arenas of sweets, of the sea and of the castle share (docs/references/kart_arena_{candy,sea,castle}.jpg): their three pictures have the same plan, a landmark in the
middle, ramps behind it, a tunnel and a bridge over a pond in front, low walls and something small at the sides. Every arena dresses it: kart_arena_{candy,sea,castle}.py.
The kit and the rules: kart_arena.py."""
import bpy

from kart_arena import A, TAU, Heap, bow, lin, math, mix, np, polar, ring, rise, smooth, there, waves
from kart_soft import node, read

TUNNEL, BRIDGE = -38, 41        # where they stand, in degrees; 0 = the front of the picture
FAR = 29.0                      # the bridge from the middle
LONG, WIDE, DEEP = 11.5, 5.2, 0.62  # the pond under it
HALF = 5.9                      # half the bridge
LINES = (0.0, 0.35, 1.45, 2.45, 2.75)
WALLS, SMALL = (90, -90), 20.0


# --- the pond ---

def inwards(x, z):
    """Metres from the bank of the pond, below zero outside."""
    px, pz = polar(BRIDGE, FAR)
    a = math.radians(BRIDGE)
    dx, dz = np.asarray(x, float) - px, np.asarray(z, float) - pz
    u, v = dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a)
    e = np.arctan2(v / WIDE, u / LONG)
    q = np.hypot(u / LONG, v / WIDE) / (1 + 0.07 * np.sin(3 * e + 1) * np.abs(np.cos(e)) ** 3)
    return WIDE * (1 - q)


def pond(x, z):
    return -DEEP * smooth(0, 2.75, inwards(x, z))


def shores():
    """Its banks as lines, for the net of the ground."""
    px, pz = polar(BRIDGE, FAR)
    a, out = math.radians(BRIDGE), []
    for d in LINES:
        q, line = 1 - d / WIDE, []
        for k in range(54):
            e = TAU * k / 54
            w = q * (1 + 0.07 * math.sin(3 * e + 1) * abs(math.cos(e)) ** 3)
            line.append(there(px, pz, a, LONG * w * math.cos(e), WIDE * w * math.sin(e)))
        out.append(line)
    return out


def wet(c, x, z, tones):
    """The colours of the ground with the pond in it; tones: one for every line of the bank."""
    d = inwards(x, z)
    bank = np.stack([np.interp(d, LINES, [lin(t)[k] for t in tones]) for k in range(3)], -1)
    return np.where((d > 0)[:, None], bank, c)


def bridge(arena, plank, railing, high=1.1, wide=3.35, boards=20):
    """plank(k, t) -> colour of a board; railing(level) -> heap of the things on both sides (level(t) = height at t = -1..1, the bridge runs along its local z)."""
    a = math.radians(BRIDGE)
    x, z = polar(BRIDGE, FAR)
    level = lambda t: 0.05 + high * float(rise(t, 0.32))  # noqa: E731
    v, f, c = [], [], []
    for i in range(boards):
        tone, base = lin(plank(i, (i + 0.5) / boards * 2 - 1)), len(v)
        for t, dim in ((i / boards * 2 - 1, 0.82), ((i + 0.88) / boards * 2 - 1, 1.0), ((i + 1) / boards * 2 - 1, 0.62)):
            for u in (-1, 0, 1):
                px, pz = there(x, z, a, u * wide, t * HALF)
                v.append((px, level(t), pz))
                c.append(tone * dim)
        f += [(base + q * 3 + j, base + q * 3 + j + 1, base + q * 3 + j + 4, base + q * 3 + j + 3) for q in range(2) for j in range(2)]
    arena.deck(v, f, A(c))
    arena.set(railing(level, wide + 0.15), (x, 0, z), a)
    for s in (-1, 1):
        arena.box(*there(x, z, a, s * (wide + 0.15), 0), 0.28, 4.9, a, 2.4, 0.2, "bridge", shade=0)
    arena.bridges.append([x, z, a, wide - 0.2, HALF, high])
    for t in (-0.45, 0, 0.45):
        arena.dark(*there(x, z, a, 0, t * HALF), 3.2, 0.5)


def arch_side(level, out, thick, color, edge, low=0.9, up=0.12):
    """The two cheeks of a bridge of stone or biscuit: they follow its back; below they are cut out over the water."""
    h = Heap()
    ts = np.linspace(-1, 1, 15)
    for s in (-1, 1):
        for d in (-thick / 2, thick / 2):
            v, c, f = [], [], []
            for i, t in enumerate(ts):
                foot = min(level(t) - 0.35, max(-0.7, 0.35 + low * (1 - (t / 0.62) ** 2) - 0.6)) if abs(t) < 0.62 else -0.7
                for y, tone in ((foot, mix(color, "#000000", 0.25)), (level(t) + up, lin(edge))):
                    v.append((s * out + d, -t * HALF, y))
                    c.append(tone)
                if i:
                    f.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
            h.faces(v, f, A(c), "paint_both", flat=True, shade=0.15)
        v = [(s * out + d, -t * HALF, level(t) + up) for t in ts for d in (-thick / 2, thick / 2)]
        h.faces(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ts) - 1)], [edge] * len(v), "paint_both")
    return h


# --- the tunnel ---

INNER, FOOT, REACH = 4.35, 2.6, 6.0


def tunnel(arena, outer, colour, within, end, extra=None, around=22, rows=13, thick=1.3, solid=1.0, size=1.0):
    """A vault to drive through. outer(e, t, ex, up) -> how far its skin is from the middle line (e = angle round it, t = -1..1 along); colour(e, t, point) -> colour of the skin,
    within(e, t) inside, end = the colour of both rims. extra = heap round it (front -Y looks out of one end)."""
    x, z = polar(TUNNEL, 30.7)
    yaw = math.radians(TUNNEL + 90)
    way = [(-1.0, 0.0), (-1.0, 0.5)] + [None] * (around + 1) + [(1.0, 0.5), (1.0, 0.0)]
    es = [math.pi - math.pi * k / around for k in range(around + 1)]
    ts = np.linspace(-1, 1, rows)

    def skin_(t, inside):
        out = []
        for k in range(len(way)):
            if way[k]:
                s, up = way[k]
                e = math.pi if s < 0 else 0.0
                r = INNER if inside else outer(e, t)
                out.append((s * r, -t * REACH, FOOT * up - 0.05, e))
            else:
                e = es[k - 2]
                r = INNER * (1 - 0.06 * math.sin(e)) if inside else outer(e, t)
                out.append((r * math.cos(e), -t * REACH, FOOT + r * math.sin(e), e))
        return out
    h, n = Heap(), len(way)
    for inside in (False, True):
        v, c, f = [], [], []
        for i, t in enumerate(ts):
            for px, py, pz, e in skin_(t, inside):
                v.append((px, py, pz))
                c.append(within(e, t) if inside else colour(e, t, (px, py, pz)))
        for i in range(rows - 1):
            for k in range(n - 1):
                q = (i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k)
                f.append(q if inside else q[::-1])
        h.faces(v, f, A([lin(q) for q in c]), "paint_both", shade=0.10 if inside else 0.28)
    for t in (-1, 1):
        a, b = skin_(t, True), skin_(t, False)
        v = [q[:3] for q in a + b]
        f = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]
        c = [mix(end, "#000000", 0.12)] * n + [lin(end)] * n
        h.faces(v, f if t > 0 else [q[::-1] for q in f], A(c), "paint_both", flat=True, shade=0.12)
    if extra:
        h.set(extra)
    arena.set(h, (x, 0, z), yaw)
    for s in (-1, 1):
        arena.box(*there(x, z, yaw, s * (INNER + thick / 2), 0), thick / 2, REACH * solid, yaw, 9.0, 0.4, "tunnel", 0.5)
    for v_ in (-4, 0, 4):
        arena.dark(*there(x, z, yaw, 0, v_), 4.2, 0.36)
    arena.passages.append([x, z, yaw, INNER - 0.15, REACH])
    return x, z, yaw


# --- small helpers ---

def patch(arena, k, u0, u1, t0, t1, color, up=0.07, round_=0.0):
    """A square on a ramp that follows its bend. round_: how much of its corners is missing."""
    n = 4
    line = [(u0 + (u1 - u0) * q, t0) for q in (round_, 1 - round_)] + [(u1, t0 + (t1 - t0) * q) for q in np.linspace(round_, 1 - round_, n)] \
        + [(u0 + (u1 - u0) * q, t1) for q in (1 - round_, round_)] + [(u0, t0 + (t1 - t0) * q) for q in np.linspace(1 - round_, round_, n)]
    arena.on_ramp(k, line, color, up)


def tube(way, r, colour, around=10, up=0.0, turns=0.0, step=1.0):
    """A thick stick that lies along a way of bow(); colour(i, j) per face; its seams wind round it by turns steps on one round."""
    v, c, f = [], [], []
    n = len(way) - 1
    for i in range(n + 1):
        for j in range(around + 1):
            w = min(n, max(0.0, i + turns * j / around - turns / 2))
            k = min(n - 1, int(w))
            x, z, nx, nz = (np.asarray(way[k]) * (1 - w + k) + np.asarray(way[k + 1]) * (w - k))
            e = TAU * j / around
            v.append((x + nx * r * math.cos(e), -(z + nz * r * math.cos(e)), up + r + r * math.sin(e)))
    for i in range(n):
        for j in range(around):
            f.append((i * (around + 1) + j, i * (around + 1) + j + 1, (i + 1) * (around + 1) + j + 1, (i + 1) * (around + 1) + j))
            c.append(lin(colour(i, j)) * (0.80 + 0.22 * max(0, math.sin(TAU * (j + 0.5) / around))))
    h = Heap()
    v_, col, faces_ = [], [], []
    normal = []
    for q, tone in zip(f, c):       # hard edges between the colours, round ones over the stick
        b = len(v_)
        for m in q:
            i, j = divmod(m, around + 1)
            e = TAU * j / around
            w = way[min(n, i)]
            v_.append(v[m])
            normal.append((w[2] * math.cos(e), -w[3] * math.cos(e), math.sin(e)))
            col.append(tone)
        faces_.append((b, b + 1, b + 2, b + 3))
    h.faces(v_, faces_, A(col), "paint_both", normals=normal)
    for end in (0, n):
        x, z, nx, nz = way[end]
        ring_ = [(x + nx * r * math.cos(TAU * j / around), -(z + nz * r * math.cos(TAU * j / around)), up + r + r * math.sin(TAU * j / around)) for j in range(around)]
        h.faces([(x, -z, up + r)] + ring_, [(0, 1 + j, 1 + (j + 1) % around) for j in range(around)], [lin(colour(0, 0)) * 0.95] * (around + 1), "paint_both", flat=True)
    return h


class Around:
    """Stands in for a world of the races, so that their skies can be hung round an arena."""

    def __init__(self):
        self.far, self.shine = [], Heap()

    def distance(self, heap):
        self.shine.set(heap)

    def into(self, arena, size=1.0):
        for part in self.far:
            self.shine.set(read(part))
            bpy.data.objects.remove(part)
        arena.shine.set(Heap().set(self.shine, size=size))


def shape(a, radius, seed=0.6):
    return radius + 1.2 * math.sin(a * 5 + seed) + 0.8 * math.sin(a * 9 + 2) + 0.4 * math.sin(a * 17)


def land(arena, height, tone, first=55.0, radii=(56.5, 62, 70, 82, 98, 125, 170), n=48, hill=0.9):
    """Everything behind the barrier up to the hills: tone(x, z) -> colour. Returns level(x, z)."""
    def level(x, z):
        r = math.hypot(x, z)
        near = float(height(A([x]), A([z]))[0])
        return near if r < radii[0] else near + (0.6 + hill * 0.10 * (r - radii[0]) * (0.6 + 0.5 * float(waves(x, z, 2, 14)))) * float(smooth(radii[0], radii[0] + 8, r))
    v, c, f = [], [], []
    for j, r in enumerate((first,) + tuple(radii[1:])):
        for i in range(n):
            a = TAU * i / n
            x, z = r * math.sin(a), r * math.cos(a)
            v.append((x, -z, level(x, z) - (0.05 if j == 0 else 0)))
            c.append(lin(tone(x, z)))
    for j in range(len(radii) - 1):
        f += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
    arena.round(Heap().faces(v, f, A(c), "paint_both"))
    return level


def shade_round(arena, much=0.32):
    for t in range(0, 360, 5):
        arena.dark(*polar(t, 46.4), 1.9, much)


__all__ = ["Around", "arch_side", "bow", "bridge", "land", "node", "patch", "pond", "ring", "shade_round", "shape", "shores", "tube", "tunnel", "wet"]
