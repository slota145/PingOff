"""blue, chubby, rainbow, ice (docs/references/penguins_2.jpg, penguins_4.jpg)."""
import math

import numpy as np

from penguin_base import lay, oval, plain, shaped, shaped_normal, smooth
from shapes import crystal, material, sheet, tube

RAINBOW = ("#ec7f88", "#f2ab6c", "#f6dc78", "#93cf87", "#86c3e0", "#a78bd0")  # pink, orange, yellow, green, blue, purple


# --- painting ---

def zigzag(x):
    return np.abs((x % 1.0) - 0.5) * 2


def face_shape(a, z, grow=0.0):
    """Two ovals round the eyes and a wide muzzle, wrapped round the head (a = angle, z = height / radius)."""
    aa = np.abs(a)
    ovals = oval(aa, z, 0.69, 0.13, 0.55 + grow, 0.46 + grow, 0.022)
    return np.maximum(ovals, oval(aa, z, 0.0, -0.42, 1.36 + grow, 0.45 + grow, 0.022))


def head_paint(p, a, v, s, c=None):
    c = plain(p, s["back"]) if c is None else c
    z = p[..., 2]
    if s.get("rim"):
        c = lay(c, s["rim"], face_shape(a, z, 0.022) * 0.75)
    c = lay(c, s.get("face", s["belly"]), face_shape(a, z))
    c = c * (1 - 0.13 * np.clip((-0.50 - z) / 0.4, 0, 1) * (np.abs(a) < 1.45))[..., None]  # a soft shadow under the chin
    return lay(c, s.get("blush", "#f4a08f"), oval(np.abs(a), z, 0.80, -0.27, 0.23, 0.13, 0.16) * 0.70)


def body_paint(p, a, v, s, c=None):
    c = plain(p, s["back"]) if c is None else c
    aa = np.abs(a)
    edge = s.get("belly_wide", 1.20) - 0.34 * np.clip((0.24 - v) / 0.24, 0, 1) ** 2 - 0.62 * np.clip((v - 0.52) / 0.40, 0, 1) ** 1.4
    if s.get("fur"):
        edge = edge + s["fur"] * (zigzag(v * 17 + 0.3) + 0.6 * zigzag(v * 29) - 0.8)
    if s.get("rim"):
        c = lay(c, s["rim"], smooth(edge + 0.03 - aa, 0.03) * 0.75)
    white = plain(p, s["belly"])
    x, z = p[..., 0], p[..., 2]
    # rounder: light in the middle, a warm shade at the rim and under the chin
    shade = np.clip((aa - edge + 0.40) / 0.40, 0, 1) ** 2 * 0.10 + np.clip((0.26 - v) / 0.26, 0, 1) * 0.16
    white = lay(white, s.get("shade", "#b9a08c"), shade + 0.35 * smooth(v - 0.80, 0.10))
    if s.get("fur"):  # the fringe of the bib and a few hairs
        fringe = 0.650 + 0.16 * x * x + 0.016 * zigzag(x * 7.0) + 0.010 * zigzag(x * 11.0 + 0.2)
        white = lay(white, s.get("shade", "#b9a08c"), smooth(fringe - v, 0.008) * smooth(v - fringe + 0.045, 0.05) * 0.26 * np.clip(1.6 - np.abs(x) * 3.2, 0, 1))
    c = lay(c, white, smooth(edge - aa, 0.025))
    return c * (1 - 0.10 * np.clip((0.16 - v) / 0.16, 0, 1))[..., None]


def gradient(p, v, s, dark, light):
    """A slightly painted back: lighter in the middle, darker at the bottom."""
    c = plain(p, s["back"])
    c = lay(c, light, np.exp(-((v - 0.62) / 0.22) ** 2) * 0.35)
    return lay(c, dark, np.clip((0.40 - v) / 0.40, 0, 1) * 0.40)


def sparkle(c, p, seed, count):
    """Frost: small dots in loose clouds and a few four-pointed stars."""
    r = np.random.default_rng(seed)
    clouds = r.normal(size=(9, 3))
    clouds /= np.linalg.norm(clouds, axis=1, keepdims=True)
    tall = np.abs(p[..., 2]).max()
    for i in range(count):
        d = clouds[i % 9] + r.normal(size=3) * 0.22
        d /= np.linalg.norm(d)
        flat = np.hypot(p[..., 0], p[..., 1])
        gap = np.stack((p[..., 0] / np.maximum(flat, 1e-6) - d[0] / math.hypot(d[0], d[1]), p[..., 1] / np.maximum(flat, 1e-6) - d[1] / math.hypot(d[0], d[1])), -1)
        side, up = np.linalg.norm(gap, axis=-1), p[..., 2] - d[2] * tall
        if i % 14 == 0:
            m = np.maximum(smooth(0.055 - side * 4.0 - np.abs(up), 0.02), smooth(0.055 - side - np.abs(up) * 4.0, 0.02))
        else:
            size = r.uniform(0.008, 0.020)
            m = smooth(size - np.hypot(side, up), 0.014)
        c = lay(c, "#f4feff", m * r.uniform(0.55, 0.95))
    return c


def ice_body(p, a, v, s):
    return body_paint(p, a, v, s, sparkle(gradient(p, v, s, "#5d9fb8", "#a4dbe2"), p, 5, 150))


def ice_head(p, a, v, s):
    return head_paint(p, a, v, s, sparkle(plain(p, s["back"]), p, 8, 90))


def stripes(p, t, edges):
    """RAINBOW colours: the first one below edges[0], and so on."""
    c = plain(p, RAINBOW[-1] if len(edges) < 6 else RAINBOW[0])
    for color, edge in reversed(list(zip(RAINBOW, edges))):
        c = lay(c, color, smooth(edge - t, 0.016))
    return c


def rainbow_body(p, a, v, s):
    drop = np.where(np.cos(a) < 0, 0.36 * np.sin(a) ** 2, 0.36 + 0.22 * np.cos(a))  # the arches are highest in the middle of the back
    down = 0.66 - p[..., 2] - drop
    return body_paint(p, a, v, s, stripes(p, down, (0.10, 0.31, 0.55, 0.82, 1.07, 1.32)))


def rainbow_head(p, a, v, s):
    t = np.sqrt((a / 1.32) ** 2 + ((p[..., 2] + 0.12) / 0.60) ** 2)  # rings round the face, purple inside
    c = plain(p, RAINBOW[0])
    for color, edge in zip(RAINBOW[1:], (1.70, 1.56, 1.40, 1.24, 0.95)):
        c = lay(c, color, smooth(edge - t, 0.018))
    return head_paint(p, a, v, s, c)


# --- feathers and crystals ---

def feather(name, at, up, back, size, bend, mat, across=(1, 0, 0), detail=(10, 9)):
    """A soft pointed feather that grows along up and bends towards back. size = length, half width, half thickness."""
    at, up, back, across = (np.array(k, float) for k in (at, up, back, across))
    long, wide, thick = size

    def point(u, v):
        a = 2 * math.pi * u
        k = (0.45 + 0.55 * math.sin(min(v / 0.45, 1) * math.pi / 2)) * (1 - max(0.0, (v - 0.35) / 0.65) ** 1.9) + 0.012
        turn = bend * v
        mid = at + long * (up * (math.sin(turn) / bend) + back * ((1 - math.cos(turn)) / bend))
        flat = back * math.cos(turn) - up * math.sin(turn)
        return mid + flat * math.cos(a) * wide * k + across * math.sin(a) * thick * k
    return sheet(name, point, *detail, mat, closed=True, caps=True)


def blue_dress(p):
    mat = material("tuft", p.s["back"])
    top = p.hr * 0.92
    for x, lean, long in ((0.045, 0.50, 0.090), (0.0, -0.28, 0.135), (-0.035, -0.95, 0.110)):
        up = np.array((math.sin(lean), 0.25 * math.cos(lean * 3), math.cos(lean)))
        side = np.array((-math.cos(lean), 0, math.sin(lean)))
        p.add("Head", feather("tuft", (x, 0.0, top - 0.012), up, side, (long, 0.034, 0.028), 0.45, mat, across=(0, 1, 0)))


def bib(p, rows, color):
    """Rows of soft feathers on the chest, pointing down, under the chin."""
    mat = material("bib", color)
    for v, count, spread, long in rows:
        for i in range(count):
            a = (i / (count - 1) - 0.5) * 2 * spread
            at = shaped(p, a, v)
            low = shaped(p, a * 1.04, v - 0.07)
            down = (low - at) / np.linalg.norm(low - at)
            n = shaped_normal(p, a, v)
            n = n - down * np.dot(n, down)
            n /= np.linalg.norm(n)
            down, n = down * 0.985 + n * 0.17, n * 0.985 - down * 0.17  # the tips stand out a little
            p.add("Body", feather("bib", at - n * 0.004, down, np.cross(n, down), (long * (1.15 - 0.3 * abs(a) / spread), 0.050, 0.020), 0.01 + 0.25 * a, mat, across=n, detail=(8, 6)))


def rainbow_dress(p):
    bib(p, ((0.605, 4, 0.24, 0.150), (0.65, 7, 0.52, 0.145), (0.70, 8, 0.70, 0.140)), "#f6ebda")
    for tag in "LR":  # striped wings
        mesh = p.parts["Wing" + tag].data
        first = len(mesh.materials)
        for i, color in enumerate(RAINBOW):
            mesh.materials.append(material("stripe%d" % i, color))
        for f in mesh.polygons:
            if f.material_index == 0:
                t = (0.05 - f.center.z) / p.s["wing"]
                f.material_index = first + int(sum(t > e for e in (0.24, 0.42, 0.58, 0.74, 0.88)))
    # the mohawk: overlapping feathers from the forehead over the top to the neck
    count = 20
    for i in range(count):
        t = i / (count - 1)
        way = 0.80 + t * 0.78  # v along the middle line: 1 is the top, more goes down the back
        a, v = (0.0, way) if way <= 1 else (math.pi, 2 - way)
        n = p.normal("Head", a, v)
        n = n / np.linalg.norm(n)
        back = np.array((0.0, n[2], -n[1]))
        lift = 0.10 + 0.55 * t  # the last ones lie on the neck
        up = n * math.cos(lift) + back * math.sin(lift)
        flat = back * math.cos(lift) - n * math.sin(lift)
        lean = (-1, 1, 0)[i % 3] * 0.26 + 0.42 * math.sin(math.pi * min(t / 0.8, 1)) - 0.22 * (1 - t) ** 3
        across = np.array((1.0, 0, 0))
        up = up * math.cos(lean) + across * math.sin(lean)
        across = np.cross(up, flat)
        long = (0.185 + 0.100 * math.sin(math.pi * t ** 0.6)) * (1.0, 0.86, 1.08)[i % 3] * (1 - 0.25 * t * t)
        color = RAINBOW[min(int(t * 6), 5)]
        p.add("Head", feather("hawk", p.at("Head", a, v, -0.025), up, flat, (long, 0.064, 0.050), 0.95, material("hawk%s" % color, color, 0.6), across=across))


def facets(obj):
    """Three tones of ice on the faces, so that the edges can be seen in every light."""
    for tone in ("#cdeaf2", "#a3d4e2"):
        obj.data.materials.append(material("ice" + tone, tone, 0.2))
    for i, f in enumerate(obj.data.polygons):
        f.use_smooth = False
        f.material_index = (0, 1, 2, 0, 2, 1, 1, 0, 1, 2, 0, 2)[i % 12]
    return obj


def gem(at, n, high, wide, out, mat):
    """A diamond with four sides lying on the skin, its point looking out along n."""
    n = np.array(n, float) / np.linalg.norm(n)
    up = np.array((0, 0, 1.0)) - n * n[2]
    up /= np.linalg.norm(up)
    side = np.cross(up, n)

    def point(u, v):
        a = 2 * math.pi * u
        k = (1 - 0.985 * v)
        return np.array(at) - n * 0.02 + (side * math.sin(a) * wide + up * math.cos(a) * high) * k + (n + up * 0.45) * out * v
    obj = facets(sheet("gem", point, 4, 1, mat, closed=True, flat=True))
    for f in obj.data.polygons:
        f.material_index = min(f.material_index, 1)
    return obj


def ice_dress(p):
    ice = material("ice", "#eefaff", 0.2)
    band = material("band", "#b4dfeb", 0.3)

    def rim(a, out=0.0):
        dip = max(0.0, 1 - abs(a) / 0.42) ** 1.2 + max(0.0, 1 - (math.pi - abs(a)) / 0.42) ** 1.2
        return p.at("Head", a, 0.765 - 0.045 * dip, out)
    ring = [rim(a, 0.004) for a in np.linspace(-math.pi, math.pi, 32, endpoint=False)]
    p.add("Head", tube("band", ring, 0.030, band, around=8, steps=2, closed=True))
    p.add("Head", tube("edge", [q + np.array((q[0] * 0.03, q[1] * 0.03, -0.020)) for q in ring], 0.015, ice, around=6, steps=2, closed=True))
    # big ones stand upright behind the band, small ones lean out of it
    for a, long, wide in ((0.0, 0.335, 0.066), (0.62, 0.250, 0.046), (1.22, 0.200, 0.040), (1.80, 0.215, 0.043), (2.42, 0.160, 0.035)):
        for side in ((1, -1) if a else (1,)):
            n = p.at("Head", a * side, 0.80, 0)
            way = np.array((n[0] * 1.15, n[1] * 0.55, 0.62 + 0.1 * (a == 0)))
            p.add("Head", facets(crystal("tall", p.at("Head", a * side, 0.80, -0.03), way, long, wide, ice)))
    for a, long, wide in ((0.32, 0.125, 0.029), (0.92, 0.115, 0.028), (1.50, 0.120, 0.029), (2.10, 0.105, 0.027), (2.68, 0.105, 0.026)):
        for side in (1, -1):
            q = rim(a * side, 0.012)
            p.add("Head", facets(crystal("small", q - np.array((0, 0, 0.012)), (q[0] * 1.7, q[1] * 1.7, 0.40), long, wide, ice)))
    for a in (0.0, math.pi):
        q = rim(a, 0.022) + np.array((0, 0, 0.040))
        p.add("Head", gem(q, (0, -math.cos(a), 0.25), 0.105, 0.056, 0.045, ice))
    # down the back
    for v, k in ((0.735, 0.80), (0.665, 1.05), (0.575, 1.40), (0.490, 1.05), (0.420, 0.80)):
        p.add("Body", gem(shaped(p, math.pi, v), (0, 1, 0.12), 0.066 * k, 0.046 * k, 0.085 * k, ice))
    p.add("Body", gem(shaped(p, math.pi - 0.45, 0.67), shaped_normal(p, math.pi - 0.45, 0.67), 0.045, 0.027, 0.025, ice))


SPECIES = {
    "blue": dict(
        body=(0.365, 0.385, 0.18), full=0.72, head=0.345, head_z=0.885, top=1.31, tail_long=0.20,
        back="#41669f", belly="#f3e8d6", under="#cfc2c4", leg="#41669f", rim="#2f4c80",
        wing=0.46, wing_wide=0.115, wing_out=0.72, eye=0.061, eye_at=(0.49, 0.545), beak=(0.100, 0.145, 0.064), foot=0.90,
        paint_body=body_paint, paint_head=head_paint, dress=blue_dress),
    "chubby": dict(
        body=(0.585, 0.505, 0.25), full=0.74, head=0.390, head_z=1.130, neck=0.95, tail_long=0.20,
        back="#6e4c57", belly="#f0dfc2", under="#c9b4ae", leg="#f0dfc2", rim="#52363f", face="#f5e9d6",
        belly_wide=1.28, fur=0.022, shade="#b8926e",
        wing=0.58, wing_wide=0.145, wing_out=0.80, eye=0.066, eye_at=(0.47, 0.545), beak=(0.108, 0.160, 0.070), foot=1.12,
        paint_body=body_paint, paint_head=head_paint),
    "rainbow": dict(
        body=(0.450, 0.435, 0.20), full=0.72, head=0.360, head_z=0.935, top=1.50, neck=0.95, tail_long=0.20,
        back=RAINBOW[0], face="#f5eadb", belly="#f1e3d0", under="#dfd0ca", rim="#8d6a86", fur=0.022, blush="#f5a596",
        wing=0.54, wing_wide=0.130, wing_out=0.78, eye=0.063, eye_at=(0.48, 0.545), iris="#4a4460", beak=(0.104, 0.155, 0.066),
        paint_body=rainbow_body, paint_head=rainbow_head, dress=rainbow_dress),
    "ice": dict(
        body=(0.400, 0.530, 0.16), full=0.70, head=0.335, head_z=1.120, top=1.68, neck=0.97, tail_long=0.21,
        back="#7dbcc8", belly="#dcecf0", face="#e4f1f3", under="#aacfda", leg="#a5d2dc", rim="#5795aa", shade="#86b9cc", blush="#f0b3ac",
        wing=0.60, wing_wide=0.125, wing_out=0.74, eye=0.060, eye_at=(0.47, 0.545), iris="#2f6b80", beak=(0.100, 0.165, 0.064),
        beak_color="#ec9a4c", jaw_color="#c9743c", foot_color="#dc8a62",
        paint_body=ice_body, paint_head=ice_head, dress=ice_dress),
}
