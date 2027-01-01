"""Paints the suits of the heroes that are wrapped round the body of any penguin (scripts/world/hero/hero_suit.gd): assets/ui/suit_<id>.png.
The middle of the picture is the front, the left and right edges meet on the back; the top is the neck. Usage: python3 tools/ui/make_suits.py"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui")
W, H, K = 1024, 384, 2


def start(color, low=None):
    im = Image.new("RGB", (W * K, H * K), color)
    if low:
        d = ImageDraw.Draw(im)
        a, b = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (color, low)]
        for y in range(H * K):
            t = y / (H * K)
            d.line([(0, y), (W * K, y)], tuple(int(p + (q - p) * t) for p, q in zip(a, b)))
    return im, ImageDraw.Draw(im)


def pt(*xy):
    return [(x * K, y * K) for x, y in xy]


def line(d, points, color, wide):
    d.line(pt(*points), color, int(wide * K), joint="curve")
    for x, y in (points[0], points[-1]):
        r = wide / 2
        d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], color)


def ellipse(d, x, y, a, b, color, edge=None, wide=0):
    d.ellipse([(x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K], color, edge, int(wide * K))


def save(im, name):
    im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "suit_%s.png" % name), optimize=True)


def fish(d, x, y, k, body, dark, light):
    edge = dark
    d.polygon(pt((x + 40 * k, y), (x + 82 * k, y - 34 * k), (x + 74 * k, y), (x + 82 * k, y + 34 * k)), edge)
    d.polygon(pt((x + 48 * k, y), (x + 76 * k, y - 23 * k), (x + 67 * k, y), (x + 76 * k, y + 23 * k)), body)
    d.polygon(pt((x - 18 * k, y - 28 * k), (x + 6 * k, y - 58 * k), (x + 30 * k, y - 24 * k)), edge)
    d.polygon(pt((x - 10 * k, y - 30 * k), (x + 6 * k, y - 48 * k), (x + 22 * k, y - 26 * k)), body)
    ellipse(d, x, y, 58 * k, 38 * k, edge)
    ellipse(d, x, y, 52 * k, 32 * k, body)
    ellipse(d, x - 2 * k, y + 13 * k, 36 * k, 15 * k, light)
    line(d, [(x - 12 * k, y - 20 * k), (x - 5 * k, y), (x - 12 * k, y + 20 * k)], edge, 4 * k)
    ellipse(d, x - 30 * k, y - 8 * k, 8 * k, 8 * k, "#ffffff")
    ellipse(d, x - 31 * k, y - 8 * k, 5 * k, 5 * k, "#22304f")
    line(d, [(x + 6 * k, y + 2 * k), (x + 18 * k, y + 8 * k), (x + 10 * k, y + 14 * k)], edge, 4 * k)


def captain():
    im, d = start("#3f8fe6", "#2a6cc4")
    d.rectangle([0, 0, W * K, 20 * K], "#f5872a")
    # orange trunks: deep in front and behind, high at the sides
    for c in (0, W / 2, W):
        edge = [(c - 190, 262)] + [(c - 190 + 380 * t / 24, 262 + 96 * math.sin(math.pi * t / 24) ** 0.7) for t in range(25)] + [(c + 190, 262)]
        d.polygon(pt(*edge), "#f5872a")
    d.rectangle([0, 226 * K, W * K, 268 * K], "#c98a1e")
    d.rectangle([0, 230 * K, W * K, 264 * K], "#ffcc3e")
    d.rectangle([0, 234 * K, W * K, 243 * K], "#ffe488")
    for c in range(0, 9):
        x = 64 + 128 * c
        d.rounded_rectangle([(x - 8) * K, 222 * K, (x + 8) * K, 272 * K], 5 * K, "#f5872a")
    d.rounded_rectangle([(512 - 42) * K, 218 * K, (512 + 42) * K, 276 * K], 10 * K, "#c98a1e")
    d.rounded_rectangle([(512 - 36) * K, 224 * K, (512 + 36) * K, 270 * K], 8 * K, "#ffdc62")
    fish(d, 505, 126, 1.12, "#ff9d33", "#c45a12", "#ffc678")
    save(im, "captain")


def rope():
    im, d = start("#9a5fdc", "#6f3fae")
    d.rectangle([0, 0, W * K, 26 * K], "#7cc930")
    d.rectangle([0, 20 * K, W * K, 26 * K], "#4f9320")
    for s in (-1, 1):
        for c in (512 + s * 205,):
            shape = [(c - s * 24, 60), (c + s * 46, 60), (c + s * 58, 330), (c - s * 20, 330), (c - s * 46, 290), (c - s * 46, 130)]
            d.polygon(pt(*shape), "#4f9320")
            inner = [(c - s * 18, 68), (c + s * 40, 68), (c + s * 50, 322), (c - s * 16, 322), (c - s * 38, 286), (c - s * 38, 134)]
            d.polygon(pt(*inner), "#86d637")
    line(d, [(512, 26), (512, 300)], "#4f9320", 13)
    line(d, [(512, 26), (512, 300)], "#a5ec4c", 7)
    # the rope: round the waist and over one shoulder
    def cord(points, wide=25):
        line(d, points, "#7a4d22", wide + 6)
        line(d, points, "#c9935a", wide)
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            long = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / long, (y1 - y0) / long
            for k in range(int(long / 13) + 1):
                x, y = x0 + ux * 13 * k, y0 + uy * 13 * k
                a = wide * 0.44
                line(d, [(x - uy * a - ux * 5, y + ux * a - uy * 5), (x + uy * a + ux * 5, y - ux * a + uy * 5)], "#8f5f2e", 3.2)
                line(d, [(x - uy * a * .8 - ux * 1, y + ux * a * .8 - uy * 1), (x + uy * a * .6 + ux * 7, y - ux * a * .6 + uy * 7)], "#e3b67e", 2.4)
    cord([(0, 262), (200, 262), (330, 268), (430, 244), (560, 180), (640, 110), (690, 20), (700, 0)])
    cord([(0, 288), (200, 288), (340, 296), (452, 266), (560, 214), (640, 250), (740, 284), (W, 288)])
    cord([(730, 264), (880, 262), (W, 262)])
    ellipse(d, 556, 196, 34, 30, "#7a4d22")
    ellipse(d, 556, 196, 29, 25, "#d9a468")
    line(d, [(536, 206), (556, 186), (578, 192)], "#8f5f2e", 5)
    line(d, [(540, 190), (560, 206), (574, 204)], "#8f5f2e", 4)
    save(im, "rope")


def flake(d, x, y, r, color, wide):
    for k in range(6):
        a = math.pi * k / 3 + math.pi / 6
        ux, uy = math.cos(a), math.sin(a)
        line(d, [(x, y), (x + ux * r, y + uy * r)], color, wide)
        for t in (0.5, 0.78):
            for s in (-1, 1):
                b = a + s * 0.95
                q = r * (0.34 if t < 0.6 else 0.24)
                line(d, [(x + ux * r * t, y + uy * r * t), (x + ux * r * t + math.cos(b) * q, y + uy * r * t + math.sin(b) * q)], color, wide * 0.8)


def ice():
    im, d = start("#f7fcff", "#cfeaf8")
    for s in (-1, 1):
        c = 512 + s * 214
        d.polygon(pt((c - s * 52, 40), (c + s * 60, 20), (c + s * 70, 350), (c - s * 20, 350), (c - s * 62, 250)), "#a9dcf3")
        d.polygon(pt((c - s * 30, 60), (c + s * 20, 46), (c - s * 8, 190)), "#d4f0fb")
        d.polygon(pt((c - s * 100, 214), (c - s * 20, 236), (c - s * 44, 300), (c - s * 84, 262)), "#6fc0e8")
        d.polygon(pt((c - s * 92, 220), (c - s * 34, 237), (c - s * 50, 286), (c - s * 80, 256)), "#c5ecfb")
    for x, y, r in ((400, 110, 15), (640, 170, 13), (420, 240, 12), (600, 288, 12), (100, 100, 20), (900, 180, 22), (210, 250, 16), (820, 300, 15), (960, 60, 14), (60, 300, 16)):
        flake(d, x, y, r, "#8fd0ee", 2.6)
    line(d, [(512, 150), (512, 300)], "#9fd4ec", 5)
    d.rectangle([0, 0, W * K, 30 * K], "#8ed3f2")
    d.rectangle([0, 24 * K, W * K, 30 * K], "#5fb2de")
    flake(d, 512, 98, 54, "#4fa9da", 13)
    flake(d, 512, 98, 52, "#bfeafd", 7)
    d.rectangle([0, 318 * K, W * K, 326 * K], "#8ed3f2")
    save(im, "ice")


def bugs():
    """A striped vest with a zip over the white belly and the dark back."""
    im, d = start("#2f3648", "#272d3d")
    d.polygon(pt(*[(512 + 170 * math.cos(math.tau * k / 40), 330 + 150 * math.sin(math.tau * k / 40)) for k in range(40)]), "#fbf8f0")
    low = [(x, 268 + 30 * abs((x - 512) / 512) ** 0.5 - (22 if abs(x - 512) < 14 else 0) + (10 if 14 <= abs(x - 512) < 40 else 0)) for x in range(0, W + 1, 4)]
    d.polygon(pt((0, 0), *[(x, y + 7) for x, y in low], (W, 0)), "#2a2426")
    d.polygon(pt((0, 0), *low, (W, 0)), "#ffc62e")
    for k in range(3):
        y = 62 + 74 * k
        bow = [(x, y + 7 * math.sin(x / W * math.tau * 2)) for x in range(0, W + 1, 8)]
        d.polygon(pt(*bow, *[(x, v + 37) for x, v in bow[::-1]]), "#3a2b28")
    d.polygon(pt(*[(x, y - 9) for x, y in low], *[(x, y) for x, y in low[::-1]]), "#a96a1c")
    line(d, [(512, 20), (512, 262)], "#2a2426", 17)
    line(d, [(512, 20), (512, 262)], "#c6ccd4", 8)
    for y in range(26, 258, 9):
        line(d, [(508, y), (516, y)], "#7d8794", 2.6)
    d.rounded_rectangle([503 * K, 66 * K, 521 * K, 108 * K], 6 * K, "#eef2f6", "#5b6672", 3 * K)
    d.rectangle([0, 0, W * K, 30 * K], "#3a2b28")
    d.rectangle([0, 25 * K, W * K, 30 * K], "#1f191c")
    save(im, "bugs")


def shell(d, x, y, k, color, dark):
    fan = [(x + 34 * k * math.cos(a), y + 6 * k - 36 * k * math.sin(a) * (1 + 0.07 * abs(math.sin(a * 5)))) for a in [math.pi * (-0.08 + 1.16 * i / 30) for i in range(31)]]
    d.polygon(pt(*[(x + (p - x) * 1.13, y + (q - y) * 1.13) for p, q in fan], (x + 14 * k, y + 32 * k), (x - 14 * k, y + 32 * k)), dark)
    d.polygon(pt(*fan, (x + 9 * k, y + 27 * k), (x - 9 * k, y + 27 * k)), color)
    for a in (0.18, 0.34, 0.5, 0.66, 0.82):
        line(d, [(x, y + 24 * k), (x + 30 * k * math.cos(math.pi * a), y + 4 * k - 31 * k * math.sin(math.pi * a))], dark, 3.2 * k)


def waves():
    """A suit of water: bubbles, drops and a belt of shells."""
    im, d = start("#6fd9da", "#1fa3b0")
    for k in range(5):
        y = 92 + 66 * k
        bow = [(x, y + 11 * math.sin(x / W * math.tau * 5 + k * 1.3)) for x in range(0, W + 1, 6)]
        d.polygon(pt(*bow, *[(x, v + 15) for x, v in bow[::-1]]), ("#8be6e4", "#52c9cd", "#42bcc3", "#36afb9", "#2b9fac")[k])
    import random
    dice = random.Random(4)
    for k in range(70):
        x, y, r = dice.uniform(20, W - 20), dice.uniform(50, H - 10), dice.choice((4, 5, 7, 10))
        ellipse(d, x, y, r, r, "#b9f3f1", "#e9fffd", 1.6)
        ellipse(d, x - r * 0.35, y - r * 0.35, r * 0.3, r * 0.3, "#ffffff")
    belt = [(x, 238 + 9 * math.cos(x / W * math.tau)) for x in range(0, W + 1, 8)]
    line(d, belt, "#16808f", 13)
    for k in range(-5, 7):
        x = 512 + k * 82
        if k == 0:
            continue
        shell(d, x, 240 + 9 * math.cos(x / W * math.tau), 0.92, "#f6b9c4", "#c17a8d")
    shell(d, 512, 226, 1.5, "#ffd873", "#c98f2a")
    d.rectangle([0, 0, W * K, 26 * K], "#f4ffff")
    save(im, "wave")


captain()
rope()
ice()
bugs()
waves()
