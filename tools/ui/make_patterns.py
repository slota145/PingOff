"""Draws the wall and floor patterns of the ice house after docs/references/house_patterns.jpg: assets/house/wall_<id>.jpg and
floor_<id>.jpg, 512x512, without seams (everything drawn over an edge comes back at the other side). Needs Pillow and numpy.
Usage: python3 tools/ui/make_patterns.py [wall_ice floor_sand ...]"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/house")
SIZE, K = 512, 3  # drawn three times bigger, on a grid of 512
S = SIZE * K


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(int(v) for v in c)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(rgb(a), rgb(b)))


def noise(seed, cells, power=1.0):
    """Soft spots 0..1 without a seam."""
    r = np.random.default_rng(seed).random((cells, cells)).astype(np.float32)
    big = np.tile(r, (3, 3))
    im = Image.fromarray(big).resize((S * 3 // 2, S * 3 // 2), Image.BICUBIC)
    a = np.asarray(im)[S // 2:S, S // 2:S]
    a = np.asarray(Image.fromarray(a).resize((S, S), Image.BILINEAR))
    a = (a - a.min()) / (a.max() - a.min())
    return a ** power


class Tile:
    def __init__(self, color):
        self.im = Image.new("RGB", (S, S), rgb(color))

    def stamp(self, draw, box, blur=0.0, alpha=1.0):
        """draw(canvas, ox, oy) paints on an empty layer as big as the box (x0, y0, x1, y1 in tile units); it is put on with wrapping."""
        x0, y0, x1, y1 = box
        w, h = int((x1 - x0) * K), int((y1 - y0) * K)
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw(ImageDraw.Draw(layer), x0, y0)
        a = np.asarray(layer, np.float32)
        if blur:
            pre = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]])
            pre = np.dstack([np.asarray(Image.fromarray(np.clip(pre[..., i], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur * K))) for i in range(4)])
            a = np.dstack([pre[..., :3] / np.maximum(pre[..., 3:] / 255, 1e-3), pre[..., 3]])
        layer = Image.fromarray(np.dstack([np.clip(a[..., :3], 0, 255), a[..., 3] * alpha]).astype(np.uint8), "RGBA")
        px, py = int(x0 * K), int(y0 * K)
        for dx in (-S, 0, S):
            for dy in (-S, 0, S):
                x, y = px + dx, py + dy
                if x < S and y < S and x + w > 0 and y + h > 0:
                    self.im.paste(layer, (x, y), layer)

    def poly(self, pts, color, blur=0.0, alpha=1.0, edge=None, width=0.0):
        p = 3 * blur + width + 2
        xs, ys = [x for x, _ in pts], [y for _, y in pts]

        def draw(d, ox, oy):
            q = [((x - ox) * K, (y - oy) * K) for x, y in pts]
            if color is not None:
                d.polygon(q, fill=rgb(color) + (255,))
            if edge:
                d.line(q + [q[0], q[1]], fill=rgb(edge) + (255,), width=max(1, int(width * K)), joint="curve")
        self.stamp(draw, (min(xs) - p, min(ys) - p, max(xs) + p, max(ys) + p), blur, alpha)

    def line(self, pts, color, width, blur=0.0, alpha=1.0):
        p = 3 * blur + width + 2
        xs, ys = [x for x, _ in pts], [y for _, y in pts]

        def draw(d, ox, oy):
            q = [((x - ox) * K, (y - oy) * K) for x, y in pts]
            d.line(q, fill=rgb(color) + (255,), width=max(1, int(width * K)), joint="curve")
            r = width * K / 2
            for x, y in (q[0], q[-1]):
                d.ellipse((x - r, y - r, x + r, y + r), fill=rgb(color) + (255,))
        self.stamp(draw, (min(xs) - p, min(ys) - p, max(xs) + p, max(ys) + p), blur, alpha)

    def spot(self, x, y, rx, ry, color, blur=0.0, alpha=1.0, edge=None, width=0.0, turn=0.0):
        c, s = math.cos(turn), math.sin(turn)
        self.poly([(x + rx * math.cos(a) * c - ry * math.sin(a) * s, y + rx * math.cos(a) * s + ry * math.sin(a) * c)
                   for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], color, blur, alpha, edge, width)

    def wash(self, seed, cells, dark, light, strength=1.0):
        """Uneven paint: soft darker and lighter spots over everything."""
        n = noise(seed, cells)[..., None] * 2 - 1
        a = np.asarray(self.im, np.float32)
        a = a * (1 + np.where(n > 0, n * light, n * dark) * strength)
        self.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        self.im.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, name + ".jpg"), quality=92)
        print("pattern", name)


def rounded(x0, y0, x1, y1, r, wobble=0.0, seed=0):
    rnd = np.random.default_rng(seed)
    out = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        dx, dy = rnd.uniform(-wobble, wobble, 2)
        out += [(cx + dx + r * math.cos(math.radians(a0 + t)), cy + dy + r * math.sin(math.radians(a0 + t))) for t in range(0, 91, 15)]
    return out


# --- walls ---

def wall_ice():
    t = Tile("#7fabcd")
    rnd = np.random.default_rng(4)
    rows, high = 4, 128
    for row in range(rows):
        cuts = [0, 176, 340] if row % 2 == 0 else [84, 262, 430]
        for i in range(3):
            x0 = cuts[i]
            x1 = cuts[i + 1] if i < 2 else cuts[0] + 512
            y0, y1 = row * high, (row + 1) * high
            seed = row * 10 + i
            base = mix("#a4cfe6", "#b9dff0", rnd.random())
            t.poly(rounded(x0 + 3, y0 + 3, x1 - 3, y1 - 3, 15, 2, seed), mix(base, "#e9f9fe", 0.62), edge="#6f9fc6", width=2.6)
            t.poly(rounded(x0 + 9, y0 + 10, x1 - 8, y1 - 8, 13, 2, seed), base, 3.0)
            t.poly(rounded(x0 + 16, y0 + 58, x1 - 14, y1 - 13, 14, 2, seed), "#8fc1de", 10, 0.5)
            for k in range(2):  # a slanted shine
                a = x0 + (x1 - x0) * rnd.uniform(0.15, 0.65)
                w = rnd.uniform(14, 34)
                t.poly([(a + 34, y0 + 20), (a + 34 + w, y0 + 20), (a + w - 12, y1 - 20), (a - 12, y1 - 20)], "#d8f0f9", 7, 0.38)
            t.line([(x0 + 22, y0 + 12), (x0 + (x1 - x0) * 0.42, y0 + 11)], "#ffffff", 3.4, 1.2, 0.75)
            t.line([(x1 - 12, y1 - 40), (x1 - 13, y1 - 18), (x1 - 34, y1 - 11)], "#fbeed2", 4, 1.6, 0.7)  # the glow of the lantern
            for k in range(3):
                r = rnd.uniform(1.4, 3.2)
                t.spot(rnd.uniform(x0 + 24, x1 - 24), rnd.uniform(y0 + 24, y1 - 24), r, r, "#ffffff", 0.5, 0.85)
    t.wash(5, 5, 0.05, 0.03)
    t.save("wall_ice")


def blocks():
    """The ice blocks of the house itself: above two bright sides (for the top), below two darker ones (for the front); house.py cuts them out."""
    t = Tile("#ffffff")
    rnd = np.random.default_rng(11)
    for i in range(4):
        x, y = i % 2 * 256, i // 2 * 256
        top = i < 2
        base, deep, shine = ("#c4e9f4", "#a3d6ea", "#f1fcff") if top else ("#98cfe4", "#6faed0", "#c2e7f3")
        t.poly([(x, y), (x + 256, y), (x + 256, y + 256), (x, y + 256)], "#ddf4fb" if top else "#c6e9f4")
        t.poly(rounded(x + 17, y + 17, x + 239, y + 239, 26), base, 6)
        t.poly(rounded(x + 40, y + 120, x + 222, y + 226, 30), deep, 20, 0.75)
        for k in range(3):
            a = x + rnd.uniform(30, 150)
            w = rnd.uniform(18, 50)
            t.poly([(a + 60, y + 26), (a + 60 + w, y + 26), (a + w - 10, y + 226), (a - 10, y + 226)], shine, 9, 0.42 if top else 0.30)
        t.line([(x + 30, y + 90), (x + 30, y + 32), (x + 120, y + 28)], "#ffffff", 8, 3, 0.85 if top else 0.55)
        for k in range(5):
            r = rnd.uniform(2, 5)
            t.spot(x + rnd.uniform(40, 215), y + rnd.uniform(40, 215), r, r, "#ffffff", 0.6, 0.9)
    t.save("blocks")


def grain(t, x0, y0, x1, y1, color, seed, count=5, knot=False):
    rnd = np.random.default_rng(seed)
    for k in range(count):
        y = y0 + (y1 - y0) * (k + 0.5 + rnd.uniform(-0.2, 0.2)) / count
        a = rnd.uniform(x0 + 6, x0 + (x1 - x0) * 0.45)
        b = rnd.uniform(a + (x1 - x0) * 0.25, x1 - 6)
        f, h = rnd.uniform(0.01, 0.025), rnd.uniform(1.0, 2.6)
        t.line([(x, y + h * math.sin(x * f * 2 + seed + k)) for x in np.linspace(a, b, 14)], color, rnd.uniform(1.2, 2.2), 0.5, 0.45)
    if knot:
        x, y = x0 + (x1 - x0) * rnd.uniform(0.3, 0.7), (y0 + y1) / 2
        for r in (9, 5, 2):
            t.spot(x, y, r * 2.1, r, None if r > 2 else color, 0.4, 0.55, color, 1.6)


def wall_wood():
    t = Tile("#8a5428")
    rnd = np.random.default_rng(2)
    rows = [[0], [128], [368], [0], [128], [0]]
    high = 512 / 6
    for row, cuts in enumerate(rows):
        for i, x0 in enumerate(cuts):
            x1 = cuts[i + 1] if i + 1 < len(cuts) else cuts[0] + 512
            y0, y1 = row * high, (row + 1) * high
            c = mix("#d3995a", "#c58747", rnd.random())
            t.poly(rounded(x0 + 1.5, y0 + 2.5, x1 - 1.5, y1 - 2.5, 7), mix(c, "#f3c98a", 0.45), edge="#8a5428", width=2)
            t.poly(rounded(x0 + 5, y0 + 9, x1 - 5, y1 - 7, 5), c, 2)
            grain(t, x0 + 14, y0 + 12, x1 - 14, y1 - 10, "#8f5a2a", row * 7 + i, 5, row in (0, 3))
            for x in (x0 + 17, x1 - 17):
                for y in (y0 + 21, y1 - 20):
                    t.spot(x, y, 4.2, 4.2, "#8a5428")
                    t.spot(x - 0.8, y - 1.0, 2.4, 2.4, "#b67b45")
    t.wash(8, 4, 0.06, 0.05)
    t.save("wall_wood")


def fish_at(t, x, y, size, body, dark, light, flip=1, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)

    def at(px, py):
        px, py = px * size * flip, py * size
        return x + px * c - py * s, y + px * s + py * c
    line = mix(dark, "#5a3a4a", 0.25)
    w = 0.045 * size
    t.poly([at(*p) for p in ((-0.40, 0.0), (-0.62, -0.20), (-0.84, -0.32), (-0.76, 0.0), (-0.86, 0.32), (-0.62, 0.18))], dark, edge=line, width=w)
    t.poly([at(*p) for p in ((-0.22, -0.26), (-0.10, -0.47), (0.12, -0.52), (0.26, -0.40), (0.24, -0.24))], dark, edge=line, width=w)
    t.poly([at(*p) for p in ((-0.10, 0.27), (-0.10, 0.45), (0.10, 0.43), (0.16, 0.28))], dark, edge=line, width=w)
    form = [(0.56 * math.cos(a), 0.33 * math.sin(a) * (1 - 0.22 * max(0.0, -math.cos(a)))) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
    t.poly([at(*p) for p in form], body, edge=line, width=w)
    t.poly([at(p[0] * 0.8 + 0.03, p[1] * 0.5 + 0.12) for p in form], light, 0.05 * size, 0.7)
    t.line([at(0.22 + 0.05 * math.cos(3 * y_), y_) for y_ in np.linspace(-0.22, 0.24, 8)], dark, 0.035 * size, 0, 0.8)
    for a, b in ((-0.02, -0.08), (-0.18, 0.02), (-0.02, 0.10), (-0.26, -0.10)):
        t.line([at(a + 0.05 * math.cos(q), b + 0.06 * math.sin(q)) for q in np.linspace(-1.4, 1.4, 6)], dark, 0.028 * size, 0, 0.6)
    t.poly([at(*p) for p in ((0.10, 0.02), (-0.10, -0.06), (-0.12, 0.10), (-0.02, 0.15))], dark, edge=line, width=w * 0.6)
    t.spot(*at(0.37, -0.06), 0.065 * size, 0.065 * size, "#33303c")
    t.spot(*at(0.39, -0.085), 0.022 * size, 0.022 * size, "#ffffff")
    t.line([at(0.46, 0.10), at(0.51, 0.075)], line, 0.03 * size)


def wall_fish():
    t = Tile("#8fdcc9")
    t.wash(3, 4, 0.05, 0.04)
    red, gold, blue = ("#ef8468", "#d9604c", "#f9ab8e"), ("#f7cf69", "#e0a83e", "#ffe7a0"), ("#79aede", "#4f86c2", "#a9d2f3")
    kinds = (red, gold, blue)
    for row in range(4):
        for i in range(3):
            x = (i + 0.5 * (row % 2) + 0.25) * 512 / 3
            y = (row + 0.5) * 128 + (10 if i % 2 else -8)
            fish_at(t, x, y, 86, *kinds[(i + row * 2) % 3], flip=1 if row % 2 else -1, turn=0.06 * (1 if i % 2 else -1))
    rnd = np.random.default_rng(1)
    for x, y in ((60, 122), (232, 118), (400, 130), (150, 250), (330, 262), (490, 246), (60, 385), (246, 380), (420, 392), (145, 505), (316, 6), (500, 500)):
        r = rnd.uniform(4, 8)
        t.spot(x, y, r, r, "#c9f3ea", 0, 0.8, "#eafffa", 1.6)
        t.spot(x - r * 0.3, y - r * 0.35, r * 0.3, r * 0.3, "#ffffff")
    t.save("wall_fish")


def flake(t, x, y, size, color, edge):
    for w, c in ((0.22, edge), (0.13, color)):
        for k in range(6):
            a = k * math.pi / 3 + math.pi / 6
            d = (math.cos(a), math.sin(a))
            t.line([(x, y), (x + d[0] * size, y + d[1] * size)], c, w * size)
            for f, long in ((0.52, 0.32), (0.80, 0.24)):
                for s in (-1, 1):
                    b = a + s * math.pi / 4
                    p = (x + d[0] * size * f, y + d[1] * size * f)
                    t.line([p, (p[0] + math.cos(b) * size * long, p[1] + math.sin(b) * size * long)], c, w * size * 0.85)


def wall_snow():
    t = Tile("#95c7ee")
    t.wash(6, 4, 0.05, 0.05)
    for x, y, s in ((128, 128, 66), (384, 128, 66), (0, 256, 62), (256, 256, 66), (128, 384, 66), (384, 384, 66), (256, 0, 62)):
        flake(t, x, y, s, "#eaf6fe", "#6fa9da")
    rnd = np.random.default_rng(3)
    for k in range(26):
        x, y = rnd.uniform(0, 512, 2)
        if all(math.hypot((x - a + 256) % 512 - 256, (y - b + 256) % 512 - 256) > 82 for a, b in ((128, 128), (384, 128), (0, 256), (256, 256), (128, 384), (384, 384), (256, 0))):
            r = rnd.uniform(3, 8)
            t.spot(x, y, r, r, "#eaf6fe")
    t.save("wall_snow")


def wall_stripes():
    t = Tile("#ffffff")
    colors = ("#f07878", "#f8a968", "#fbd973", "#74b1e0", "#fdf1dc", "#f5a0b0", "#86d6cc", "#8fd096")
    for i, c in enumerate(colors):
        x = i * 64
        t.poly([(x, -5), (x + 64, -5), (x + 64, 517), (x, 517)], c)
        t.line([(x, -5), (x, 517)], mix(c, "#6a4a60", 0.45), 2.2, 0.4, 0.7)
    u = (np.arange(S) + 0.5) / S * 8 % 1  # light on the left of every stripe, a little shade on the right
    a = np.asarray(t.im, np.float32)
    lit = (np.exp(-((u - 0.2) / 0.1) ** 2) * 0.42)[None, :, None]
    dim = (np.exp(-((u - 0.93) / 0.09) ** 2) * 0.10)[None, :, None]
    t.im = Image.fromarray(np.clip((a + (255 - a) * lit) * (1 - dim), 0, 255).astype(np.uint8))
    t.wash(9, 5, 0.03, 0.02)
    t.save("wall_stripes")


def star(x, y, r, turn=0.0, inner=0.55):
    pts = [(x + (r if k % 2 == 0 else r * inner) * math.sin(k * math.pi / 5 + turn), y - (r if k % 2 == 0 else r * inner) * math.cos(k * math.pi / 5 + turn)) for k in range(10)]
    out = []
    for i in range(10):  # rounded points
        a, b, c = np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[(i + 1) % 10])
        k = 0.30 if i % 2 == 0 else 0.12
        p, q = b + (a - b) * k, b + (c - b) * k
        out += [tuple((1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q) for s in np.linspace(0, 1, 6)]
    return out


def wall_stars():
    t = Tile("#2f3f7c")
    t.wash(12, 3, 0.16, 0.10)
    for x, y, r, a in ((100, 100, 44, 0.1), (384, 104, 44, 0.25), (256, 232, 32, -0.1), (64, 236, 27, -0.2), (424, 268, 27, 0.15), (190, 336, 21, 0.2), (104, 420, 42, -0.15), (384, 418, 44, 0.05)):
        t.spot(x, y, r * 1.5, r * 1.5, "#f5c95e", r * 0.5, 0.35)
        t.poly(star(x, y, r, a), "#f8c85a", edge="#c98a35", width=2.4)
        t.poly(star(x - r * 0.05, y - r * 0.07, r * 0.70, a), "#ffe08a", 3, 0.9)
        t.line([(x - r * 0.28, y - r * 0.28), (x - r * 0.12, y - r * 0.42)], "#fff6d5", r * 0.12, 0.8)
    for x, y, r in ((215, 130, 19), (296, 60, 15), (300, 340, 14), (255, 440, 18), (20, 330, 14), (470, 180, 12), (20, 40, 10), (180, 30, 10), (470, 30, 10), (480, 470, 11)):
        t.poly([(x + (r if k % 2 == 0 else r * 0.2) * math.sin(k * math.pi / 4), y - (r if k % 2 == 0 else r * 0.2) * math.cos(k * math.pi / 4)) for k in range(8)], "#ffeaa5")
    rnd = np.random.default_rng(6)
    for k in range(22):
        t.spot(*rnd.uniform(0, 512, 2), 2.4, 2.4, "#dfe6ff", 0, 0.8)
    t.save("wall_stars")


def wall_waves():
    t = Tile("#5cb6d6")
    light, deep = np.array(rgb("#7fd0de")), np.array(rgb("#3f8fbf"))
    v = (np.arange(S) + 0.5) / S
    k = (0.5 - 0.5 * np.cos(2 * np.pi * v))[:, None, None]  # light at both ends, so that it goes on above
    t.im = Image.fromarray(np.broadcast_to(light * (1 - k) + deep * k, (S, S, 3)).astype(np.uint8))
    for i, (y, c, a) in enumerate(((50, "#a9e4ea", 0.75), (120, "#7cc9de", 0.6), (196, "#9fdfe8", 0.75), (262, "#6bbbd9", 0.6), (330, "#8fd6e6", 0.7), (404, "#62b3d6", 0.65), (474, "#8fd9e4", 0.7))):
        shift = i * 1.3
        top = [(x, y + 15 * math.sin(x / 512 * 4 * math.pi + shift)) for x in np.linspace(-20, 532, 60)]
        low = [(x, yy + 13 + 10 * math.sin(x / 512 * 4 * math.pi + shift + 0.9)) for x, yy in top]
        t.im.paste(Image.new("RGB", (S, S), rgb(c)), (0, 0), _mask(top + low[::-1], a))
        t.im.paste(Image.new("RGB", (S, S), rgb("#d5f6f8")), (0, 0), _line_mask(top, 3, a))
    for x, y, r in ((330, 40, 17), (110, 60, 9), (66, 160, 9), (92, 214, 20), (400, 218, 9), (384, 262, 16), (130, 268, 9), (70, 400, 14), (236, 372, 9), (410, 366, 9), (398, 432, 21), (110, 446, 8), (250, 490, 11)):
        t.spot(x, y, r, r, "#a8e5f0", 0, 0.45, "#dff9ff", 2.4)
        t.line([(x + r * 0.62 * math.cos(q), y + r * 0.62 * math.sin(q)) for q in np.linspace(3.5, 4.5, 6)], "#ffffff", 2.6)
    t.save("wall_waves")


def _mask(pts, alpha):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in pts], fill=int(255 * alpha))
    return m


def _line_mask(pts, width, alpha):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).line([(x * K, y * K) for x, y in pts], fill=int(255 * alpha), width=int(width * K), joint="curve")
    return m


def cloud(t, x, y, w, color, shade, edge):
    puffs = ((-0.36, 0.02, 0.17), (-0.13, -0.12, 0.23), (0.16, -0.08, 0.20), (0.37, 0.03, 0.15), (0.0, 0.06, 0.22))
    for grow, c in ((0.03, edge), (0.0, color)):
        for a, b, r in puffs:
            t.spot(x + a * w, y + b * w, (r + grow) * w, (r + grow) * w * 0.88, c)
        t.poly(rounded(x - (0.45 + grow) * w, y - 0.02 * w, x + (0.46 + grow) * w, y + (0.17 + grow) * w, 0.08 * w), c)
    t.poly(rounded(x - 0.38 * w, y + 0.07 * w, x + 0.40 * w, y + 0.15 * w, 0.03 * w), shade, 0.03 * w, 0.8)


def wall_rainbow():
    t = Tile("#dcd8f6")
    t.wash(10, 4, 0.03, 0.03)
    white, pink = ("#ffffff", "#cfe4f6", "#8fb6dc"), ("#fbd3de", "#f2b1c4", "#d58ea8")
    for x, y in ((128, 122), (384, 122), (128, 378), (384, 378)):
        for i, c in enumerate(("#ef7f7a", "#f6b271", "#f9e07e", "#9ad3a0", "#8cbfe8", "#b7a2e0")):
            r = 82 - i * 9
            t.line([(x + r * math.cos(a), y + 24 + r * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 30)], c, 10)
        cloud(t, x - 62, y + 34, 86, *white)
        cloud(t, x + 62, y + 34, 86, *pink)
    cloud(t, 256, 256, 142, *white)
    cloud(t, 0, 256, 132, *pink)
    cloud(t, 256, 0, 132, *pink)
    cloud(t, 0, 0, 120, *white)
    for x, y in ((128, 232), (384, 232), (128, 488), (384, 488), (256, 118), (256, 392)):
        cloud(t, x, y, 42, "#f6f5ff", "#e6e4fa", "#e0ddf7")
    t.save("wall_rainbow")


# --- floors ---

def floor_wood():
    """Long boards like in igloo_house.jpg (the first floor of the house)."""
    t = Tile("#9a6233")
    rnd = np.random.default_rng(12)
    rows = 6
    high = 512 / rows
    for row in range(rows):
        x = [40, 300, 150, 420, 230, 90][row]
        for i, (x0, x1) in enumerate(((x, x + 290), (x + 290, x + 512))):
            y0, y1 = row * high, (row + 1) * high
            c = mix("#d9a468", "#c48c50", rnd.random())
            t.poly(rounded(x0 + 1, y0 + 1.5, x1 - 1, y1 - 1.5, 3), mix(c, "#f0c98f", 0.5), edge="#94592b", width=2.2)
            t.poly(rounded(x0 + 5, y0 + 6, x1 - 5, y1 - 5, 3), c, 2.5)
            grain(t, x0 + 10, y0 + 8, x1 - 10, y1 - 8, "#9a6535", row * 5 + i + 3, 5)
    t.wash(13, 4, 0.06, 0.05)
    t.save("floor_wood")


def floor_parquet():
    t = Tile("#8a5629")
    rnd = np.random.default_rng(5)
    # herringbone: boards one square wide and three long, on a grid turned by 45 degrees; 12 squares = the diagonal of the tile twice
    q = 512 / 6 / math.sqrt(2)

    def turn(x, y):
        return (x - y) * q / math.sqrt(2), (x + y) * q / math.sqrt(2)
    done = set()
    for n in range(-12, 24):
        for m in range(-8, 8):
            for flat in (0, 1):
                x, y = n + 3 * m, n - 3 * m
                box = (x, y, x + 3, y + 1) if flat else (x, y + 1, x + 1, y + 4)
                p = [turn(box[0] + 0.03, box[1] + 0.03), turn(box[2] - 0.03, box[1] + 0.03), turn(box[2] - 0.03, box[3] - 0.03), turn(box[0] + 0.03, box[3] - 0.03)]
                cx, cy = sum(v[0] for v in p) / 4, sum(v[1] for v in p) / 4
                if not (0 <= cx < 512 and 0 <= cy < 512):
                    continue
                key = (round(cx) % 512, round(cy) % 512)
                if key in done:
                    continue
                done.add(key)
                c = mix("#c98f4f", "#b4773a", rnd.random())
                t.poly(p, mix(c, "#e9bb7c", 0.4), edge="#8a5629", width=2)
                mid = np.array((cx, cy))
                t.poly([tuple(mid + (np.array(v) - mid) * np.array((0.94, 0.94))) for v in p], c, 2)
                long = np.array(turn(1, 0)) - np.array(turn(0, 0)) if flat else np.array(turn(0, 1)) - np.array(turn(0, 0))
                wide = np.array(turn(0, 1)) - np.array(turn(0, 0)) if flat else np.array(turn(1, 0)) - np.array(turn(0, 0))
                for j in range(4):
                    o = mid + wide * (j - 1.5) * 0.22
                    s0, s1 = sorted(rnd.uniform(-1.35, 1.35, 2))
                    t.line([tuple(o + long * s + wide * 0.03 * math.sin(s * 3 + j)) for s in np.linspace(s0, s1 + 0.2, 8)], "#85501f", 1.6, 0.5, 0.4)
    t.wash(14, 4, 0.05, 0.05)
    t.save("floor_parquet")


def tiles(name, pick, joint, extra=None):
    t = Tile(joint)
    for i in range(4):
        for j in range(4):
            c = pick(i, j)
            x, y = i * 128, j * 128
            t.poly(rounded(x + 3, y + 3, x + 125, y + 125, 9), mix(c, "#ffffff", 0.42))
            t.poly(rounded(x + 9, y + 9, x + 123, y + 123, 8), mix(c, "#5a3a5a", 0.10), 2)
            t.poly(rounded(x + 9, y + 9, x + 118, y + 118, 8), c, 3)
            if extra:
                extra(t, i, j, x, y)
            t.line([(x + 16, y + 32), (x + 16, y + 18), (x + 32, y + 15)], "#ffffff", 5, 1.2, 0.65)
            t.poly([(x + 76, y + 10), (x + 100, y + 10), (x + 40, y + 118), (x + 16, y + 118)], "#ffffff", 6, 0.12)
    t.wash(15, 5, 0.03, 0.02)
    t.save(name)


def floor_checker():
    tiles("floor_checker", lambda i, j: "#ef8683" if (i + j) % 2 else "#fdeed6", "#d9736f")


def floor_bath():
    def bits(t, i, j, x, y):
        if (i, j) in ((0, 0), (3, 1), (0, 2), (3, 3)):
            for a, b, c in ((0, 0, "#9cc6e8"), (1, 0, "#c4e0f3"), (0, 1, "#c4e0f3"), (1, 1, "#8bb9e2"), (3, 1, "#c4e0f3"), (2, 2, "#9cc6e8"), (3, 2, "#b5d7f0"), (2, 3, "#c4e0f3"), (3, 3, "#8bb9e2")):
                t.poly(rounded(x + 14 + a * 26, y + 14 + b * 26, x + 36 + a * 26, y + 36 + b * 26, 4), c)
    tiles("floor_bath", lambda i, j: "#8fb9e4" if (i + j) % 2 else "#f2f8fd", "#7fa9d6", bits)


def floor_puzzle():
    t = Tile("#8a6a8a")
    n = 4
    q = 512 / n
    colors = [["#ef7f78", "#7db9e4", "#8fd09a", "#f9dc78"], ["#f9dc78", "#b49adb", "#f39ab0", "#7db9e4"], ["#7db9e4", "#f39ab0", "#f9dc78", "#8fd09a"], ["#8fd09a", "#f9dc78", "#7db9e4", "#b49adb"]]

    def side(a, b, out):
        """The edge from a to b with a round knob to one side."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        nrm = np.array((d[1], -d[0])) * out
        pts = [a]
        r, neck = 0.115, 0.075
        start = math.asin(neck / r)
        centre = r * math.cos(start) + 0.015
        for ang in np.linspace(math.pi + math.pi / 2 - start, -math.pi / 2 + start, 16):
            pts.append(a + d * (0.5 + r * math.cos(ang)) + nrm * (centre + r * math.sin(ang)))
        return [tuple(p) for p in pts]
    way = np.random.default_rng(8).choice((-1, 1), (2, n, n))
    pieces = []
    for j in range(n):
        for i in range(n):
            x, y = i * q, j * q
            top, left = way[0][j][i], way[1][j][i]
            low, right = way[0][(j + 1) % n][i], way[1][j][(i + 1) % n]
            pts = side((x, y), (x + q, y), top) + side((x + q, y), (x + q, y + q), right) + side((x + q, y + q), (x, y + q), -low) + side((x, y + q), (x, y), -left)
            pieces.append((pts, colors[j][i], x + q / 2, y + q / 2))
    for pts, c, cx, cy in pieces:
        t.poly(pts, mix(c, "#5a3a5a", 0.12), edge=mix(c, "#5a3a5a", 0.5), width=2.6)
        t.poly([(cx + (x - cx) * 0.955, cy + (y - cy) * 0.955) for x, y in pts], mix(c, "#ffffff", 0.30), 1.5)
        t.poly([(cx + 1.5 + (x - cx) * 0.915, cy + 2 + (y - cy) * 0.915) for x, y in pts], c, 2.5)
    t.wash(16, 5, 0.03, 0.03)
    t.save("floor_puzzle")


def fur(name, base, dark, light, seed, long=11, count=900):
    t = Tile(base)
    rnd = np.random.default_rng(seed)
    t.wash(seed, 4, 0.06, 0.04)
    im, d = t.im, ImageDraw.Draw(t.im, "RGBA")
    for k in range(count * 3):
        x, y = rnd.uniform(0, 512, 2)
        a = math.pi / 2 + rnd.uniform(-0.5, 0.5)
        r = rnd.uniform(0.6, 1.2) * long
        c = rgb(dark if rnd.random() < 0.5 else light) + (int(rnd.uniform(60, 130)),)
        for dx in (-512, 0, 512):
            for dy in (-512, 0, 512):
                if -20 < x + dx < 532 and -20 < y + dy < 532:
                    p = [((x + dx + r * s * math.cos(a) + 1.5 * math.sin(3 * s)) * K, (y + dy + r * s * math.sin(a)) * K) for s in (0, 0.5, 1)]
                    d.line(p, fill=c, width=int(2.6 * K), joint="curve")
    for k in range(20):  # little curls
        x, y = rnd.uniform(0, 512, 2)
        w = rnd.integers(3, 5)
        for i in range(w):
            t.line([(x + i * 11 + 5.5 * math.cos(a), y - 3 * math.sin(i * math.pi / w) + 6 * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 8)], dark, 2.2, 0.3, 0.8)
    t.save(name)


def floor_grass():
    fur("floor_grass", "#a0cb7c", "#83b562", "#bfe09a", 21, 12)


def floor_fluff():
    fur("floor_fluff", "#f4ece1", "#dccfc2", "#fffaf2", 22, 11)


def floor_ice():
    t = Tile("#aedcf3")
    t.wash(23, 3, 0.05, 0.05)
    rnd = np.random.default_rng(7)
    for x, w in ((60, 46), (130, 16), (300, 60), (396, 20)):  # slanted shine that goes on in the next tile
        for y in (0, 256):
            t.poly([(x + 256 - y, y), (x + 256 - y + w, y), (x - y + w, y + 256), (x - y, y + 256)], "#d9f3fd", 5, 0.5)
    for k in range(9):
        p = rnd.uniform(0, 512, 2)
        a = rnd.uniform(0, 6.28)
        pts = [tuple(p)]
        for s in range(4):
            a += rnd.uniform(-0.6, 0.6)
            p = p + np.array((math.cos(a), math.sin(a))) * rnd.uniform(14, 34)
            pts.append(tuple(p))
        t.line(pts, "#f2fcff", 2.6, 0.5, 0.8)
        t.line([(x + 2, y + 2.5) for x, y in pts], "#7fbde0", 1.8, 0.6, 0.6)
    for k in range(26):
        r = rnd.uniform(1.5, 4)
        t.spot(*rnd.uniform(0, 512, 2), r, r, "#ffffff", 0.6, 0.7)
    t.save("floor_ice")


def shell(t, x, y, r, c, turn):
    dark, light = mix(c, "#8a4a50", 0.4), mix(c, "#ffffff", 0.45)

    def at(px, py):
        return x + (px * math.cos(turn) - py * math.sin(turn)) * r, y + (px * math.sin(turn) + py * math.cos(turn)) * r
    t.spot(x + 3, y + 5, r, r * 0.8, "#b98a4e", 4, 0.5)
    t.poly([at(*p) for p in ((-0.35, 0.55), (0.35, 0.55), (0.28, 0.85), (-0.28, 0.85))], c, edge=dark, width=2)
    rim = []
    for k in range(7):
        a0 = math.radians(205 + k * 130 / 7 * 1.0)
        a1 = math.radians(205 + (k + 1) * 130 / 7)
        for s in np.linspace(0, 1, 6):
            a = a0 + (a1 - a0) * s
            rr = 1.0 + 0.09 * math.sin(s * math.pi)
            rim.append(at(rr * math.cos(a) * 1.05, 0.25 + rr * math.sin(a) * 1.0))
    t.poly(rim + [at(0.32, 0.68), at(-0.32, 0.68)], c, edge=dark, width=2.2)
    for k in range(1, 7):
        a = math.radians(205 + k * 130 / 7)
        t.line([at(0.06 * (k - 3.5), 0.62), at(math.cos(a) * 1.0, 0.25 + math.sin(a) * 0.93)], dark, 1.8, 0, 0.8)
    t.poly([at(-0.55 + 0.2 * math.cos(a), -0.12 + 0.3 * math.sin(a)) for a in np.linspace(0, 6.28, 14)], light, 2, 0.7)


def floor_sand():
    t = Tile("#f1d191")
    t.wash(24, 3, 0.03, 0.04)
    rnd = np.random.default_rng(9)
    for k, y in enumerate((70, 200, 330, 460)):
        pts = [(x, y + 13 * math.sin(x / 512 * 2 * math.pi + k * 1.7) + 6 * math.sin(x / 512 * 4 * math.pi + k)) for x in np.linspace(-60, 572, 50)]
        t.im.paste(Image.new("RGB", (S, S), rgb("#dcb26a")), (0, 0), _line_mask(pts, 15, 0.45).filter(ImageFilter.GaussianBlur(9 * K / 2)))
        t.im.paste(Image.new("RGB", (S, S), rgb("#fdebc0")), (0, 0), _line_mask([(x, y - 14) for x, y in pts], 13, 0.6).filter(ImageFilter.GaussianBlur(9 * K / 2)))
    for k in range(150):
        t.spot(*rnd.uniform(0, 512, 2), 1.6, 1.6, "#c99a55" if k % 2 else "#fff3d3", 0, 0.7)
    for x, y, r, c, a in ((90, 105, 27, "#c9a2dc", 0.2), (388, 100, 31, "#f7b26b", -0.2), (120, 385, 31, "#f29a9c", 0.3), (400, 400, 26, "#fbeed6", -0.15)):
        shell(t, x, y, r, c, a)
    for x, y, r, c in ((60, 180, 8, "#c98e63"), (445, 180, 10, "#b9bcc4"), (50, 300, 8, "#b9bcc4"), (300, 440, 10, "#c98e63"), (250, 60, 7, "#aeb3bd"), (250, 260, 6, "#c98e63")):
        t.spot(x, y + 2, r, r * 0.72, "#b98a4e", 2, 0.6)
        t.spot(x, y, r, r * 0.7, c)
        t.spot(x - r * 0.25, y - r * 0.2, r * 0.4, r * 0.22, "#ffffff", 1, 0.5)
    t.save("floor_sand")


if __name__ == "__main__":
    ALL = [f for n, f in list(globals().items()) if n.startswith(("wall_", "floor_", "blocks")) and callable(f)]
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
