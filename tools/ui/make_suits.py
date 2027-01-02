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


def bolt():
    """Red and yellow, with lightning all round."""
    im, d = start("#e8403a", "#b92a28")
    for c in (0, W / 2, W):  # the yellow chest and back
        d.polygon(pt((c - 150, 0), (c + 150, 0), (c + 118, 190), (c + 40, 262), (c - 40, 262), (c - 118, 190)), "#b5801a")
        d.polygon(pt((c - 140, 0), (c + 140, 0), (c + 108, 184), (c + 34, 250), (c - 34, 250), (c - 108, 184)), "#ffd23c")
    for c in (256, 768):
        for k in range(3):
            y = 70 + 86 * k
            d.polygon(pt((c - 84, y + 26), (c + 10, y - 18), (c + 2, y + 10), (c + 84, y - 22), (c - 6, y + 34), (c, y + 8)), "#ffd23c")
    d.rectangle([0, 286 * K, W * K, 322 * K], "#8f1f1f")
    d.rectangle([0, 290 * K, W * K, 318 * K], "#ffcf30")
    for k, color in ((1.0, "#8f1f1f"), (0.72, "#ffffff"), (0.48, "#33b7f0")):  # one great zigzag right across
        w = 27 * k
        way = [(372, 186), (456, 84), (504, 158), (560, 66), (652, 128)]
        line(d, way, color, w * 1.7)
    d.rectangle([0, 0, W * K, 22 * K], "#8f1f1f")
    save(im, "bolt")


def puff():
    """White fur with a broad belt."""
    import random
    dice = random.Random(8)
    im, d = start("#fffaf0", "#eadfce")
    for y in range(20, H + 30, 17):
        for k in range(46):
            x = k * W / 45 + dice.uniform(-9, 9)
            h = dice.uniform(20, 34)
            w = dice.uniform(8, 12)
            lean = dice.uniform(-7, 7)
            d.polygon(pt((x - w, y - h * 0.4), (x + w, y - h * 0.4), (x + lean, y + h)), dice.choice(("#fffdf8", "#f4ead9", "#eadcc6", "#fbf3e6")))
            line(d, [(x + w * 0.5, y - h * 0.2), (x + lean, y + h)], "#dccbb1", 1.6)
    d.rectangle([0, 246 * K, W * K, 304 * K], "#5f3a1d")
    d.rectangle([0, 251 * K, W * K, 299 * K], "#8f5b30")
    d.rectangle([0, 256 * K, W * K, 262 * K], "#b07845")
    for x in range(40, W, 64):
        ellipse(d, x, 275, 6, 6, "#f0c34e", "#5f3a1d", 2)
    d.rounded_rectangle([(512 - 60) * K, 232 * K, (512 + 60) * K, 318 * K], 16 * K, "#a8701a")
    d.rounded_rectangle([(512 - 53) * K, 239 * K, (512 + 53) * K, 311 * K], 12 * K, "#ffcf45")
    ellipse(d, 512, 284, 19, 15, "#a8701a")  # a paw
    for x, y in ((488, 266), (504, 256), (521, 256), (537, 266)):
        ellipse(d, x, y, 7.5, 9, "#a8701a")
    save(im, "puff")


def robo():
    """Plates of silver, a shining lamp on the chest."""
    im, d = start("#c6d3de", "#93a5b5")
    for c in (0, W / 2, W):
        d.polygon(pt((c - 170, 0), (c + 170, 0), (c + 150, 150), (c + 96, 218), (c - 96, 218), (c - 150, 150)), "#6e8092")
        d.polygon(pt((c - 160, 0), (c + 160, 0), (c + 141, 146), (c + 91, 209), (c - 91, 209), (c - 141, 146)), "#e9f0f5")
    for c in (256, 768):
        d.rounded_rectangle([(c - 60) * K, 50 * K, (c + 60) * K, 190 * K], 18 * K, "#2b9aa6")
        d.rounded_rectangle([(c - 51) * K, 59 * K, (c + 51) * K, 181 * K], 13 * K, "#37c4cf")
        for k in range(3):
            d.rounded_rectangle([(c - 32) * K, (82 + 32 * k) * K, (c + 32) * K, (94 + 32 * k) * K], 6 * K, "#1f7682")
    for y in (236, 300):
        line(d, [(0, y), (W, y)], "#6e8092", 5)
    for k in range(8):
        x = 64 + 128 * k
        line(d, [(x, 236), (x, 300)], "#6e8092", 5)
        ellipse(d, x - 52, 250, 5, 5, "#5b6c7c")
        ellipse(d, x + 52, 250, 5, 5, "#5b6c7c")
        ellipse(d, x - 52, 288, 5, 5, "#5b6c7c")
        ellipse(d, x + 52, 288, 5, 5, "#5b6c7c")
    for r, c in ((70, "#5b6c7c"), (60, "#dfe8ee"), (50, "#1b8fb0"), (42, "#43dcf2"), (30, "#9ff6ff"), (17, "#ffffff")):
        ellipse(d, 512, 112, r, r, c)
    d.rectangle([0, 0, W * K, 18 * K], "#37c4cf")
    d.rectangle([0, 18 * K, W * K, 23 * K], "#5b6c7c")
    save(im, "robo")


def night():
    """The night sky: feathers below, the moon and a little bird before it on the chest."""
    import random
    dice = random.Random(3)
    im, d = start("#33509c", "#203268")
    d.polygon(pt(*[(512 + 168 * math.cos(math.tau * k / 50), 262 + 218 * math.sin(math.tau * k / 50)) for k in range(50)]), "#9fb0d2")
    for j in range(7):
        for k in range(-5, 6):
            x, y = 512 + k * 34 + (17 if j % 2 else 0), 150 + 38 * j
            if ((x - 512) / 158) ** 2 + ((y - 262) / 208) ** 2 > 0.9:
                continue
            d.polygon(pt((x - 15, y - 12), (x + 15, y - 12), (x + 9, y + 12), (x, y + 21), (x - 9, y + 12)), "#8a9cc4")
            line(d, [(x - 12, y + 7), (x, y + 20), (x + 12, y + 7)], "#c5d1ea", 2.6)
    for k in range(46):
        x, y = dice.uniform(0, W), dice.uniform(34, H - 20)
        if abs(x - 512) < 185:
            continue
        r = dice.choice((2, 2.6, 3.4, 5.5))
        if r > 5:
            d.polygon(pt(*[(x + math.sin(math.tau * i / 8) * (11 if i % 2 == 0 else 3), y - math.cos(math.tau * i / 8) * (11 if i % 2 == 0 else 3)) for i in range(8)]), "#ffe27a")
        else:
            ellipse(d, x, y, r, r, "#f4f0cf")
    # a lying moon and a star over it
    bow = [(512 + 74 * math.cos(math.pi * k / 24), 88 + 74 * math.sin(math.pi * k / 24)) for k in range(25)] + [(512 - 74 * math.cos(math.pi * k / 24), 88 + 40 * math.sin(math.pi * k / 24)) for k in range(25)]
    d.polygon(pt(*[(512 + (x - 512) * 1.08, 112 + (y - 112) * 1.18) for x, y in bow]), "#c98a1e")
    d.polygon(pt(*bow), "#ffe07a")
    star_at(d, 512, 78, 38, "#c98a1e")
    star_at(d, 512, 78, 30, "#fff3b8")
    d.rectangle([0, 278 * K, W * K, 304 * K], "#15204a")
    d.rectangle([0, 282 * K, W * K, 300 * K], "#7f9be6")
    for x in range(0, W + 1, 128):
        star_at(d, x, 292, 24, "#15204a")
        star_at(d, x, 292, 18, "#ffe07a")
    d.rectangle([0, 0, W * K, 20 * K], "#1b2a58")
    save(im, "night")


def star_at(d, x, y, r, color, turn=0.0, thin=0.45):
    d.polygon(pt(*[(x + math.sin(math.tau * i / 10 + turn) * r * (1 if i % 2 == 0 else thin), y - math.cos(math.tau * i / 10 + turn) * r * (1 if i % 2 == 0 else thin)) for i in range(10)]), color)


def moon_at(im, d, x, y, r, color, back):
    ellipse(d, x, y, r, r, color)
    ellipse(d, x + r * 0.42, y - r * 0.16, r * 0.8, r * 0.8, back)


def magic():
    """A violet robe with stars and moons and a golden hem."""
    im, d = start("#7d42c4", "#7d42c4")
    d.polygon(pt((452, 0), (572, 0), (606, H), (418, H)), "#56288f")
    for s in (-1, 1):
        line(d, [(512 + s * 60, 0), (512 + s * 94, H)], "#a8701a", 17)
        line(d, [(512 + s * 60, 0), (512 + s * 94, H)], "#ffcb45", 11)
    for k, (x, y) in enumerate(((60, 90), (190, 60), (310, 130), (130, 200), (260, 250), (380, 70), (376, 240), (40, 280), (650, 90), (770, 60), (700, 210), (860, 140), (960, 70), (800, 270), (930, 240), (640, 280))):
        if k % 3 == 2:
            moon_at(im, d, x, y, 27, "#ffdc6a", "#7d42c4")
        else:
            star_at(d, x, y, 24 if k % 2 else 32, "#ffdc6a", 0.2 * (k % 5 - 2))
    import random
    dice = random.Random(2)
    for k in range(60):
        x, y = dice.uniform(0, W), dice.uniform(20, H - 60)
        ellipse(d, x, y, 2.4, 2.4, "#d9b8ff")
    star_at(d, 512, 170, 30, "#ffdc6a")
    star_at(d, 512, 262, 22, "#ffdc6a")
    d.rectangle([0, 330 * K, W * K, 366 * K], "#a8701a")
    d.rectangle([0, 334 * K, W * K, 362 * K], "#ffcb45")
    for x in range(0, W + 1, 32):
        ellipse(d, x, 348, 6, 6, "#fff0b0")
    d.rectangle([0, 0, W * K, 20 * K], "#ffcb45")
    save(im, "magic")


if __name__ == "__main__":
    for make in (captain, rope, ice, bugs, waves, bolt, puff, robo, night, magic):
        make()
