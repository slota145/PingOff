#!/usr/bin/env python3
"""Fame of the heroes: the five badges (hero_rank_<n>.png), the posters in the city (hero_poster_<hero>.png) and pictures of the surprises (glory_<id>.png).
Usage: python3 tools/ui/make_glory.py   (after new portraits: tools/hero/pictures.gd)"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "ui")
K = 4
HEROES = {"captain": ("#3f9dff", "#ffb02e"), "rope": ("#a06bf0", "#8be04a"), "ice": ("#7fd0f5", "#ffffff"), "bugs": ("#8cc63f", "#ffd93d"), "wave": ("#2fb8b0", "#bff3f5"),
          "bolt": ("#f0503f", "#ffe24a"), "puff": ("#c79a6d", "#fff3e0"), "robo": ("#35a9b8", "#cfefff"), "night": ("#3c559f", "#ffd84d"), "magic": ("#8a4fd0", "#ffb8f2")}


def star(x, y, r, inner=0.48, n=5, turn=0.0):
    return [(x + math.sin(turn + i * math.pi / n) * (r if i % 2 == 0 else r * inner), y - math.cos(turn + i * math.pi / n) * (r if i % 2 == 0 else r * inner)) for i in range(2 * n)]


def shield(x, y, r):
    out = [(x, y - r), (x + r * 0.42, y - r * 0.84), (x + r * 0.86, y - r * 0.78)]
    for k in range(1, 12):
        t = k / 11
        out.append((x + r * 0.86 * math.cos(t * math.pi / 2) ** 0.75, y - r * 0.05 + r * 1.02 * math.sin(t * math.pi / 2)))
    return out + [(2 * x - a, b) for a, b in reversed(out[1:])]


def save(im, name, size):
    im.resize(size, Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)
    print("ui", name)


def badges():
    edges = ["#9c5a2c", "#7f8ea3", "#c98a12", "#2a86c4", "#8a35c9"]
    fills = ["#dd935a", "#d6e0ec", "#ffd03c", "#8fe3ff", "#ff86d8"]
    for n in range(5):
        im = Image.new("RGBA", (256 * K, 256 * K))
        d = ImageDraw.Draw(im)
        c = 128 * K
        if n >= 2:  # wings of feathers
            for side in (-1, 1):
                for k in range(3):
                    a = math.radians(18 + 26 * k)
                    for grow, color in ((10, "#31547c"), (0, "#ffffff" if n != 3 else "#e6fbff")):
                        tip = (c + side * (104 - 10 * k) * K * math.cos(a - 0.25), c + 6 * K - (104 - 10 * k) * K * math.sin(a - 0.25) * 0.8)
                        base = (c + side * 50 * K, c + (22 - 16 * k) * K)
                        d.line([base, tip], fill=color, width=(30 + grow) * K // 1)
                        for p in (base, tip):
                            q = (15 + grow / 2) * K
                            d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=color)
        y = c + 4 * K
        for r, color in ((100, "#31547c"), (92, edges[n]), (80, fills[n])):
            d.polygon(shield(c, y, r * K), fill=color)
        # the light half
        half = Image.new("RGBA", im.size)
        ImageDraw.Draw(half).polygon(shield(c, y, 80 * K), fill=(255, 255, 255, 70))
        half.paste((0, 0, 0, 0), (c, 0, 256 * K, 256 * K))
        im.alpha_composite(half)
        d = ImageDraw.Draw(im)
        if n == 4:  # a rainbow under the star
            for k, color in enumerate(("#ff5b5b", "#ffb02e", "#ffe24a", "#6fe06a", "#58b8ff")):
                r = (66 - 9 * k) * K
                d.pieslice([c - r, y + 6 * K - r, c + r, y + 6 * K + r], 180, 360, fill=color)
            r = 21 * K
            d.pieslice([c - r, y + 6 * K - r, c + r, y + 6 * K + r], 180, 360, fill=fills[n])
        for r, color in ((60, "#31547c"), (50, "#fff6c9" if n != 2 else "#ffffff")):
            d.polygon(star(c, y + 2 * K, r * K), fill=color)
        d.polygon(star(c, y + 2 * K, 33 * K), fill="#ff5d3a" if n in (0, 1) else "#3a84e6" if n == 2 else "#ff5d8f")
        if n >= 3:  # a crown
            for grow, color in ((7, "#31547c"), (0, "#ffd03c")):
                g = grow * K
                d.polygon([(c - 40 * K - g, 50 * K + g), (c - 46 * K - g, 12 * K - g), (c - 20 * K, 28 * K - g), (c, 4 * K - g), (c + 20 * K, 28 * K - g), (c + 46 * K + g, 12 * K - g), (c + 40 * K + g, 50 * K + g)], fill=color)
            for x in (-20, 0, 20):
                d.ellipse([c + (x - 5) * K, 34 * K, c + (x + 5) * K, 44 * K], fill="#ff5d8f")
        save(im, "hero_rank_%d" % n, (256, 256))


def poster(hero):
    back, light = HEROES[hero]
    w, h = 256 * 2, 352 * 2
    im = Image.new("RGBA", (w, h), back)
    d = ImageDraw.Draw(im)
    middle = (w / 2, h * 0.52)
    rays = Image.new("RGBA", im.size)
    r = ImageDraw.Draw(rays)
    for k in range(12):
        a = k * math.tau / 12
        r.polygon([middle] + [(middle[0] + math.cos(a + s) * h, middle[1] + math.sin(a + s) * h) for s in (-0.13, 0.13)], fill="#ffffff44")
    im.alpha_composite(rays)
    for s, color in ((250, "#ffffff"), (226, light)):
        d.polygon(star(w / 2, h * 0.52, s, 0.62, 5), fill=color)
    who = Image.open(os.path.join(OUT, "hero_full_%s.png" % hero)).convert("RGBA")
    who = who.crop(who.getbbox())
    tall = int(h * 0.62)
    who = who.resize((int(who.width * tall / who.height), tall), Image.LANCZOS)
    if who.width > w - 50:
        who = who.resize((w - 50, int(who.height * (w - 50) / who.width)), Image.LANCZOS)
    shade = Image.new("RGBA", who.size, "#1d3355")
    shade.putalpha(who.getchannel("A").point(lambda v: v // 2))
    at = ((w - who.width) // 2, int(h * 0.83) - who.height)
    im.alpha_composite(shade, (at[0] + 10, at[1] + 10))
    im.alpha_composite(who, at)
    d.rectangle([0, h * 0.86, w, h], fill="#31547c")
    for k in range(5):
        d.polygon(star(w * (k + 0.5) / 5 * 0.86 + w * 0.07, h * 0.932, 36), fill="#ffd03c")
    d.rectangle([0, 0, w - 1, h - 1], outline="#ffffff", width=20)
    d.rectangle([0, 0, w - 1, h - 1], outline="#31547c", width=6)
    return im


def small(im, tall):
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * tall / im.height), tall), Image.LANCZOS)


def surprises():
    full = lambda who: Image.open(os.path.join(OUT, "hero_full_%s.png" % who)).convert("RGBA")  # noqa: E731
    size = (512, 512)
    im = Image.new("RGBA", size)  # two posters
    for turn, x, who in ((9, 40, "bolt"), (-7, 215, "captain")):
        im.alpha_composite(small(poster(who), 350).rotate(turn, expand=True, resample=Image.BICUBIC), (x, 60))
    save(im, "glory_posters", (256, 256))
    im = Image.new("RGBA", size)  # the statue
    d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, color in ((110, 420, 402, 492, "#8fa3bd"), (150, 330, 362, 424, "#c4d2e3"), (128, 316, 384, 342, "#e9f1fa")):
        d.rounded_rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], 16, fill="#31547c")
        d.rounded_rectangle([x0, y0, x1, y1], 10, fill=color)
    d.polygon(star(256, 378, 40), fill="#ffd03c")
    who = small(full("captain"), 300)
    grey = who.convert("L").point(lambda v: min(255, 110 + v * 6 // 10))
    who = Image.merge("RGBA", (grey.point(lambda v: v * 92 // 100), grey.point(lambda v: v * 97 // 100), grey, who.getchannel("A")))
    im.alpha_composite(who, (256 - who.width // 2, 18))
    save(im, "glory_statue", (256, 256))
    im = Image.new("RGBA", size)  # fans
    for x, y, who in ((125, 175, "hawaii"), (5, 225, "kaniek"), (250, 225, "domka")):
        im.alpha_composite(small(Image.open(os.path.join(OUT, "penguin_%s.png" % who)).convert("RGBA"), 270), (x, y))
    heart = Image.open(os.path.join(OUT, "hugs_heart.png")).convert("RGBA")
    for x, y, t in ((40, 40, 130), (190, 0, 190), (370, 60, 120)):
        im.alpha_composite(small(heart, t), (x, y))
    save(im, "glory_fans", (256, 256))
    im = Image.new("RGBA", size)  # fireworks
    d = ImageDraw.Draw(im)
    for x, y, r, color in ((170, 190, 165, "#ff5b8f"), (360, 130, 125, "#ffd03c"), (345, 360, 140, "#43c8f2")):
        for grow, one in ((9, "#31547c"), (0, color)):
            for k in range(12):
                a = k * math.tau / 12
                p, q = [(x + math.cos(a) * r * s, y + math.sin(a) * r * s) for s in (0.34, 0.92)]
                d.line([p, q], fill=one, width=14 + 2 * grow)
                d.ellipse([q[0] - 13 - grow, q[1] - 13 - grow, q[0] + 13 + grow, q[1] + 13 + grow], fill=one)
    save(im, "glory_fireworks", (256, 256))
    im = Image.new("RGBA", size)  # the balloon
    d = ImageDraw.Draw(im)
    for x in (170, 256, 342):
        d.line([(x, 320), (256, 490)], fill="#31547c", width=9)
    who = small(full("captain"), 370)
    im.alpha_composite(who, (256 - who.width // 2, 8))
    d.rounded_rectangle([206, 462, 306, 506], 12, fill="#e2483d", outline="#31547c", width=8)
    save(im, "glory_balloon", (256, 256))


badges()
for one in HEROES:
    save(poster(one), "hero_poster_" + one, (256, 352))
surprises()
