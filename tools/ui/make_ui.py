"""Cuts the buttons and tool icons out of the author's mockup (docs/references/ui_game.jpg) into assets/ui/,
and makes the app icon from docs/references/icon.jpg. Needs Pillow, numpy, opencv-python-headless.
Usage: python3 tools/ui/make_ui.py, or only a part: python3 tools/ui/make_ui.py house (the ice house)
or ice (windows, cards, wide buttons and the list of games from ui_windows.jpg, ui_buttons.jpg and ui_games.jpg)
or race (the belly race: medals of the powers, the card in the list of games, cards of the tracks)."""
import json
import os
import sys

import cv2
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
SRC = cv2.imread(os.path.join(ROOT, "docs/references/ui_game.jpg"))
CROP = (0, 0, 1, 1)  # the crop of the last cut
K = SRC.shape[1] / 2000.0  # boxes below are measured on a picture 2000 px wide
OUT = os.path.join(ROOT, "assets/ui")
os.makedirs(OUT, exist_ok=True)


def cut(box, width, inner=0.32, pad=14):
    """The object inside the box (x0, y0, x1, y1) with everything around it transparent."""
    x0, y0, x1, y1 = (int(v * K) for v in box)
    p = int(pad * K)
    part = SRC[y0 - p:y1 + p, x0 - p:x1 + p].copy()
    h, w = part.shape[:2]
    mask = np.full((h, w), cv2.GC_PR_FGD, np.uint8)
    mask[:p, :] = mask[-p:, :] = cv2.GC_BGD
    mask[:, :p] = mask[:, -p:] = cv2.GC_BGD
    cv2.ellipse(mask, (w // 2, h // 2), (int(w * inner), int(h * inner)), 0, 0, 360, cv2.GC_FGD, -1)
    cv2.grabCut(part, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    solid = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    return finish(part, solid, width)


def finish(part, solid, width):
    # one piece, no holes, smooth edge
    contours, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    big = max(contours, key=cv2.contourArea)
    alpha = np.zeros_like(solid)
    cv2.drawContours(alpha, [big], -1, 255, -1)
    alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15)))
    alpha = cv2.GaussianBlur(cv2.erode(alpha, np.ones((3, 3))), (0, 0), 1.6)
    global CROP
    CROP = x, y, w, h = cv2.boundingRect((alpha > 8).astype(np.uint8))
    rgba = np.dstack([part, alpha])[y:y + h, x:x + w]
    return cv2.resize(rgba, (width, round(h * width / w)), interpolation=cv2.INTER_AREA)


def save(name, image):
    cv2.imwrite(os.path.join(OUT, name + ".png"), image)
    print("ui %s %dx%d" % (name, image.shape[1], image.shape[0]))


def blank(box):
    """Paints over an icon or number in the mockup: every row runs from the colour left of it to the one right of it."""
    x0, y0, x1, y1 = (int(v * K) for v in box)
    t = np.linspace(0, 1, x1 - x0)[None, :, None]
    left, right = (cv2.GaussianBlur(SRC[y0:y1, x:x + 6].mean(axis=1), (1, 0), sigmaX=0.1, sigmaY=10)[:, None, :] for x in (x0 - 6, x1))
    fill = left * (1 - t) + right * t
    soft = np.zeros((y1 - y0, x1 - x0), np.float32)
    soft[8:-8, 8:-8] = 1
    soft = cv2.GaussianBlur(soft, (0, 0), 4)[..., None]
    SRC[y0:y1, x0:x1] = SRC[y0:y1, x0:x1] * (1 - soft) + fill * soft


def empty(box, hole, width, inner=0.32):
    """An element with its middle painted over; the outline still comes from the untouched picture."""
    whole = cut(box, width, inner)
    blank(hole)
    x0, y0, x1, y1 = (int(v * K) for v in box)
    p = int(14 * K)
    area = SRC[y0 - p:y1 + p, x0 - p:x1 + p]
    # the same crop as in finish(): found by the position of the untouched cut
    small = cv2.resize(area, None, fx=whole.shape[1] / CROP[2], fy=whole.shape[0] / CROP[3], interpolation=cv2.INTER_AREA)
    ox, oy = round(CROP[0] * whole.shape[1] / CROP[2]), round(CROP[1] * whole.shape[0] / CROP[3])
    whole[..., :3] = small[oy:oy + whole.shape[0], ox:ox + whole.shape[1]]
    return whole


def symbol(button, draw):
    """Puts a white symbol with a navy outline on an empty button; draw(canvas, thickness, colour) uses a 100x100 grid."""
    size = 4
    h, w = button.shape[:2]
    layer = np.zeros((h * size, w * size, 4), np.uint8)
    draw(layer, 26, (107, 72, 38, 255))
    draw(layer, 11, (255, 255, 255, 255))
    layer = cv2.resize(layer, (w, h), interpolation=cv2.INTER_AREA).astype(float)
    a = layer[..., 3:] / 255
    out = button.astype(float)
    out[..., :3] = out[..., :3] * (1 - a) + layer[..., :3] / np.maximum(a, 1e-3) * a
    return out.astype(np.uint8)


def lines(points, closed, fill=False):
    def draw(layer, thickness, colour):
        h, w = layer.shape[:2]
        for pts, close in zip(points, closed):
            p = np.array([(x / 100 * w, y / 100 * h) for x, y in pts], np.int32)
            if fill:
                cv2.fillPoly(layer, [p], colour)
            cv2.polylines(layer, [p], close, colour, int(thickness * w / 720 * 2.2), cv2.LINE_AA)
    return draw


def wish(icon):
    """A white thought bubble with a tool inside."""
    big = np.zeros((1024, 1024, 4), np.uint8)
    for grow, colour in ((26, (107, 72, 38, 255)), (0, (255, 255, 255, 255))):
        cv2.circle(big, (512, 440), 380 + grow, colour, -1, cv2.LINE_AA)
        cv2.fillPoly(big, [np.array([(400 - grow, 780), (624 + grow, 780), (512, 930 + grow * 2)], np.int32)], colour, cv2.LINE_AA)
    cv2.circle(big, (512, 440), 380, (255, 255, 255, 255), -1, cv2.LINE_AA)
    out = cv2.resize(big, (256, 256), interpolation=cv2.INTER_AREA).astype(float)
    k = 128 / max(icon.shape[:2])
    small = cv2.resize(icon, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(float)
    h, w = small.shape[:2]
    y, x = 110 - h // 2, 128 - w // 2
    a = small[..., 3:] / 255
    out[y:y + h, x:x + w, :3] = out[y:y + h, x:x + w, :3] * (1 - a) + small[..., :3] * a
    return out.astype(np.uint8)


def battle_pictures():
    """The snowball battle: buttons and signs from battle_icons.jpg, ways of throwing from battle_throws.jpg."""
    global SRC, K
    before = SRC, K
    SRC, K = cv2.imread(os.path.join(ROOT, "docs/references/battle_icons.jpg")), 1.0
    for name, (x, y) in {"throw": (0, 0), "star": (1, 0), "go": (1, 2)}.items():
        save("button_battle" if name == "go" else "battle_button_" + name, cut((140 + x * 451, 112 + y * 447, 508 + x * 451, 484 + y * 447), 300, 0.42))
    signs = {"star": (672, 208, 878, 408), "heart": (1120, 222, 1330, 404), "snowman": (1592, 192, 1764, 426), "fish": (200, 662, 446, 852),
        "flag_blue": (678, 650, 884, 870), "flag_orange": (1130, 650, 1336, 870), "cup": (1558, 644, 1794, 876), "cup_silver": (208, 1092, 442, 1322),
        "crown": (1102, 1100, 1348, 1300), "watch": (1576, 1084, 1776, 1322)}
    for name, box in signs.items():
        save("battle_" + name, cut(box, 160, 0.03 if "flag" in name else 0.20, 5))
    SRC = cv2.imread(os.path.join(ROOT, "docs/references/battle_throws.jpg"))
    throws = {"ball": (122, 112, 354, 350), "triple": (480, 92, 762, 358), "roller": (838, 86, 1142, 364), "cannon": (1238, 106, 1534, 360), "frost": (1580, 108, 1906, 342),
        "bouncer": (124, 464, 352, 692), "boomerang": (510, 452, 754, 710), "melon": (876, 456, 1140, 694), "glow": (1262, 460, 1504, 694), "potion": (1660, 436, 1878, 716),
        "gold": (120, 798, 354, 1030), "rocket": (454, 798, 766, 1034), "rainbow": (884, 798, 1116, 1030), "fish": (1230, 800, 1536, 1032), "shield": (1626, 784, 1896, 1046)}
    for name, box in throws.items():
        save("throw_" + name, cut(box, 200, 0.03 if name == "boomerang" else 0.24, 8))
    SRC, K = before


MEDALS = {  # 4 in a row, 3 rows (the last sheet of attacks: 3 in a row, bigger); "power:" from there on the golden ones
    "attacks_1": "kaniek emperor rockhopper chick blue gentoo chubby adelie chef sleepy goofy propeller",
    "attacks_2": "beanie hawaii firefighter diver dino bottle astronaut ninja wizard hero alchemist husky",
    "attacks_3": "gold lava robot king ice dragon angel devil knight daniel krzychu unicorn",
    "attacks_5": "fijap banana catfish domka gocha kacha waldek tofina pug",
    "powers_5": "power: fijap banana catfish domka gocha kacha waldek tofina pug",
    "attacks_4": "olek ola pirate rainbow watermelon rich",
    "powers_1": "vampire viking bee power: angel devil knight daniel krzychu unicorn vampire viking bee",
    "powers_2": "power: olek ola kaniek emperor rockhopper chick blue gentoo chubby adelie chef sleepy",
    "powers_3": "power: goofy propeller beanie hawaii firefighter diver dino watermelon bottle pirate astronaut ninja",
    "powers_4": "power: wizard hero alchemist husky rich ice rainbow gold lava robot king dragon",
}


def medals():
    """A round picture of the attack and of the super power of every penguin, from the sheets battle_attacks_*, battle_powers_*."""
    size = 192
    for sheet, words in MEDALS.items():
        row, r, left, top, right, down = (3, 251, 390, 376, 610, 581) if sheet == "attacks_4" else (4, 190, 331, 305, 446, 446)
        if sheet == "attacks_5":
            row, r, left, top, right, down = 3, 266, 401, 402, 623, 623
        if sheet == "powers_5":
            row, r, left, top, right, down = 3, 276, 380, 380, 644, 644
        art = cv2.imread(os.path.join(ROOT, "docs/references/battle_%s.jpg" % sheet))
        kind, i = "attack", 0
        for word in words.split():
            if word == "power:":
                kind = "power"
                continue
            x, y = left + i % row * right, top + i // row * down
            i += 1
            part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
            ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
            alpha = np.clip((187.5 / 190) * size / 2 - np.hypot(xs, ys) + 0.5, 0, 1)
            save("%s_%s" % (kind, word), np.dstack([part, (alpha * 255).astype(np.uint8)]))
        assert i in (6, 9, 12), sheet


GADGETS = {
    1: "kaniek emperor rockhopper chick blue gentoo chubby adelie chef sleepy goofy propeller",
    2: "beanie hawaii firefighter diver dino watermelon bottle astronaut ninja wizard hero alchemist",
    3: "husky rich pirate ice rainbow gold lava robot king dragon olek ola",
    4: "angel devil knight daniel krzychu unicorn vampire viking bee fijap banana catfish",
    5: "domka gocha kacha waldek tofina pug",
}


def gadgets():
    """A round green picture of the gadget of every penguin, from the sheets battle_gadgets_*."""
    size = 176
    for sheet, words in GADGETS.items():
        art = cv2.imread(os.path.join(ROOT, "docs/references/battle_gadgets_%d.jpg" % sheet))
        k = art.shape[1] / 2000
        row, r, left, top, right, down = (4, 183, 299.5, 298, 467, 452) if sheet < 5 else (3, 254, 388, 383, 612, 568)
        words = words.split()
        assert len(words) == (12 if sheet < 5 else 6), sheet
        for i, word in enumerate(words):
            x, y, q = (left + i % row * right) * k, (top + i // row * down) * k, (r + 1) * k
            part = cv2.warpAffine(art, np.float32([[size / 2 / q, 0, size / 2 - x * size / 2 / q], [0, size / 2 / q, size / 2 - y * size / 2 / q]]), (size, size), flags=cv2.INTER_AREA)
            ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
            alpha = np.clip((r - 0.5) / (r + 1) * size / 2 - np.hypot(xs, ys) + 0.5, 0, 1)
            save("gadget_%s" % word, np.dstack([part, (alpha * 255).astype(np.uint8)]))


def app_icon():
    art = cv2.imread(os.path.join(ROOT, "docs/references/icon.jpg"))
    assets = os.path.join(ROOT, "assets")
    cv2.imwrite(os.path.join(assets, "icon.png"), cv2.resize(art[60:1988, 60:1988], (512, 512), interpolation=cv2.INTER_AREA))
    # Android cuts the picture to a circle or a square with round corners: only the middle 2/3 is sure to stay
    size, inner = 432, 336
    small = cv2.resize(art, (inner, inner), interpolation=cv2.INTER_AREA)
    o = (size - inner) // 2
    full = cv2.copyMakeBorder(small, o, o, o, o, cv2.BORDER_REPLICATE)
    back = cv2.GaussianBlur(full, (0, 0), 30)
    alpha = np.zeros((size, size), np.uint8)
    alpha[o + 8:-o - 8, o + 8:-o - 8] = 255
    alpha = cv2.GaussianBlur(alpha, (0, 0), 4)
    cv2.imwrite(os.path.join(assets, "icon_front.png"), np.dstack([full, alpha]))
    cv2.imwrite(os.path.join(assets, "icon_back.png"), back)


def on_button(plain, art, tall, wide=None, down=0.56, scale=1.4):
    """A picture in the middle of an empty button."""
    x, y, w, h = cv2.boundingRect((art[..., 3] > 8).astype(np.uint8))
    k = min(tall / h, (wide or 1e9) / w)
    art = cv2.resize(art[y:y + h, x:x + w], (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
    out = cv2.resize(plain, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC).astype(float)
    y, x = int(out.shape[0] * down) - art.shape[0] // 2, (out.shape[1] - art.shape[1]) // 2
    a = art[..., 3:] / 255
    part = out[y:y + art.shape[0], x:x + art.shape[1]]
    part[..., :3] = part[..., :3] * (1 - a) + art[..., :3] * a
    return out.astype(np.uint8)


def coloured(button, points, closed, colour, thickness):
    """Thick lines in a colour, with a white and a navy edge."""
    out = button.astype(float)
    for grow, c in ((26, (107, 72, 38, 255)), (15, (255, 255, 255, 255)), (0, colour)):
        layer = np.zeros((button.shape[0] * 4, button.shape[1] * 4, 4), np.uint8)
        lines(points, closed)(layer, thickness + grow, c)
        layer = cv2.resize(layer, (button.shape[1], button.shape[0]), interpolation=cv2.INTER_AREA).astype(float)
        a = layer[..., 3:] / 255
        out[..., :3] = out[..., :3] * (1 - a) + np.array(c[:3]) * a
    return out.astype(np.uint8)


def arrow_round(cx, cy, r, a0, a1, head):
    """An arc with an arrow head at its end: lines for the button."""
    arc = [(cx + r * np.cos(a), cy + 0.92 * r * np.sin(a)) for a in np.linspace(a0, a1, 20)]
    x, y = arc[-1]
    way = a1 + np.pi / 2 * np.sign(a1 - a0)
    tips = [(x - head * np.cos(way + s * 0.75), y - 0.92 * head * np.sin(way + s * 0.75)) for s in (-1, 1)]
    return [arc, [tips[0], (x, y), tips[1]]]


def card_box():
    """An open cardboard box, 256 x 256."""
    n = 4
    big = np.zeros((256 * n, 256 * n, 4), np.uint8)

    def shape(points, colour):
        p = np.array([(x * n, y * n) for x, y in points], np.int32)
        cv2.fillPoly(big, [p], (*colour, 255), cv2.LINE_AA)
        cv2.polylines(big, [p], True, (40, 74, 122, 255), 5 * n, cv2.LINE_AA)
    shape([(48, 104), (128, 72), (208, 104), (128, 138)], (58, 98, 150))
    shape([(48, 104), (128, 138), (128, 232), (52, 196)], (104, 168, 222))
    shape([(208, 104), (128, 138), (128, 232), (204, 196)], (82, 142, 200))
    shape([(48, 104), (128, 72), (104, 40), (24, 74)], (132, 194, 240))
    shape([(208, 104), (128, 72), (152, 40), (232, 74)], (120, 182, 230))
    shape([(48, 104), (128, 138), (104, 170), (20, 134)], (140, 202, 246))
    shape([(208, 104), (128, 138), (152, 170), (236, 134)], (120, 184, 234))
    return cv2.resize(big, (256, 256), interpolation=cv2.INTER_AREA)


def house_buttons():
    """For the ice house; the pictures of furniture come from tools/shop_pictures.gd -- house."""
    plain = empty((1775, 53, 1941, 234), (1803, 96, 1909, 192), 180)
    box = card_box()
    save("house_box", box)
    save("wish_house", wish(cv2.imread(os.path.join(OUT, "house_bed.png"), cv2.IMREAD_UNCHANGED)))
    save("button_box", on_button(plain, box, 140))
    save("button_bay", on_button(plain, cv2.imread(os.path.join(OUT, "shop_map_bay.png"), cv2.IMREAD_UNCHANGED), 150, 196))
    sofa = on_button(plain, cv2.imread(os.path.join(OUT, "house_sofa.png"), cv2.IMREAD_UNCHANGED), 104, 160, 0.50)
    move = [[(27, 80), (73, 80)], [(36, 73), (26, 80), (36, 87)], [(64, 73), (74, 80), (64, 87)]]
    save("button_furnish", symbol(sofa, lines(move, [False] * 3)))
    save("button_turn", symbol(plain, lines(arrow_round(50, 57, 21, -0.35 * np.pi, 1.25 * np.pi, 15), [False, False])))
    save("button_yes", coloured(plain, [[(28, 57), (44, 73), (73, 40)]], [False], (74, 190, 62, 255), 17))
    save("button_no", coloured(plain, [[(34, 41), (66, 72)], [(66, 41), (34, 72)]], [False, False], (72, 66, 236, 255), 17))


# --- the icy interface: docs/references/ui_windows.jpg, ui_buttons.jpg, ui_games.jpg ---

def reference(name):
    return cv2.imread(os.path.join(ROOT, "docs/references/%s.jpg" % name))


def shape(part, keep_sides=None, dark=165, seeds=None):
    """The silhouette of something with a dark outline on a light background, 0..1, with a smooth edge.
    seeds: points inside something; then the outline is found from the inside (the snow on a frame)."""
    n = 4
    grey = cv2.resize(cv2.cvtColor(part, cv2.COLOR_BGR2GRAY), None, fx=n, fy=n, interpolation=cv2.INTER_CUBIC)
    light = (grey > dark).astype(np.uint8)
    h, w = light.shape
    if seeds:
        light[0, :] = light[-1, :] = light[:, 0] = light[:, -1] = 0
        _, marks = cv2.connectedComponents(light, connectivity=4)
        inside = np.isin(marks, [marks[y * n, x * n] for x, y in seeds]).astype(np.uint8)
        solid = cv2.dilate(inside, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4 * n - 1, 4 * n - 1)))
    else:
        field = cv2.copyMakeBorder(light, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
        if keep_sides:  # the background is dark there, but the sides are straight
            y0, y1, x0, x1 = (v * n + 1 for v in keep_sides)
            field[y0:y1, :x0] = field[y0:y1, x1:] = 1
            field[y0:y1, x0 + n] = field[y0:y1, x1 - n] = 0
        cv2.floodFill(field, None, (0, 0), 2, flags=4)
        solid = (field[1:-1, 1:-1] != 2).astype(np.uint8)
    contours, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    alpha = np.zeros((h, w), np.uint8)
    cv2.drawContours(alpha, [max(contours, key=cv2.contourArea)], -1, 255, -1)
    if not seeds:
        alpha = cv2.morphologyEx(alpha, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5 * n, 5 * n)))
        alpha = cv2.erode(alpha, np.ones((n, n)))
    alpha = cv2.GaussianBlur(alpha, (0, 0), n * 0.4)
    return cv2.resize(alpha, (w // n, h // n), interpolation=cv2.INTER_AREA).astype(float) / 255


def cut_out(part, alpha):
    """Colour and alpha; under a half transparent edge there is the colour of the thing, not of the background."""
    sure = (alpha > 0.96).astype(np.uint8)
    _, near = cv2.distanceTransformWithLabels(1 - sure, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(sure)
    where = np.zeros((near.max() + 1, 2), int)
    where[near[ys, xs]] = np.stack([ys, xs], 1)
    colour = part[where[near][..., 0], where[near][..., 1]]
    return np.dstack([colour, (alpha * 255).astype(np.uint8)])


def ring(part, inner, low, side):
    """A frame without its snow and its middle: the top is the bottom turned over. inner = the box inside the orange line,
    low = how much of the bottom is turned over, side = the rows of the sides that are clean."""
    alpha = shape(part)
    ys, xs = np.nonzero(alpha[side[0]:] > 0.5)
    x0, x1, y1 = xs.min(), xs.max() + 1, ys.max() + 1 + side[0]
    flip = np.dstack([part, (alpha * 255).astype(np.uint8)])[y1 - low:y1 + 1, x0 - 1:x1 + 1]
    middle = np.dstack([part, (alpha * 255).astype(np.uint8)])[side[0]:side[1], x0 - 1:x1 + 1]
    top = flip[::-1].astype(float)
    t = np.clip((np.arange(len(top)) - len(top) + 44) / 40, 0, 1)[:, None, None]
    top = top * (1 - t) + middle[:1] * t  # no step where they meet
    whole = np.vstack([top.astype(np.uint8), middle, flip]).copy()
    # the middle is empty: whoever uses the frame paints what is inside
    n = 4
    h, w = whole.shape[:2]
    left, right, under, radius = inner[0] - x0 + 1, inner[1] - x0 + 1, y1 + 1 - inner[2], inner[3]
    hole = np.zeros((h * n, w * n), np.uint8)
    a, b = (left * n, under * n), (right * n, (h - under) * n)
    r = radius * n
    cv2.rectangle(hole, (a[0] + r, a[1]), (b[0] - r, b[1]), 255, -1)
    cv2.rectangle(hole, (a[0], a[1] + r), (b[0], b[1] - r), 255, -1)
    for cx in (a[0] + r, b[0] - r):
        for cy in (a[1] + r, b[1] - r):
            cv2.circle(hole, (cx, cy), r, 255, -1)
    hole = cv2.resize(hole, (w, h), interpolation=cv2.INTER_AREA).astype(float) / 255
    solid = whole[..., 3] / 255 * (1 - hole)
    return cut_out(whole[..., :3], solid)


def snow_of(part, seeds):
    """The snow of a frame, with a soft shadow under it."""
    alpha = shape(part, seeds=seeds)
    snow = cut_out(part, alpha).astype(float)
    shade = np.zeros_like(alpha)
    shade[7:] = alpha[:-7]
    shade = cv2.GaussianBlur(shade, (0, 0), 4) * 0.30
    a = alpha + shade * (1 - alpha)
    out = np.zeros_like(snow)
    dark = np.array((120, 80, 40), float)
    out[..., :3] = (snow[..., :3] * alpha[..., None] + dark * (shade * (1 - alpha))[..., None]) / np.maximum(a, 1e-4)[..., None]
    out[..., 3] = a * 255
    return out.astype(np.uint8)


def frost_of(part, lock):
    """The ice flowers of the frozen card as a white veil: alpha only where it is lighter than the glass."""
    grey = cv2.cvtColor(part, cv2.COLOR_BGR2GRAY).astype(float)
    x0, y0, x1, y1 = lock
    glass = np.median(grey[y0:y1, :x0 - 4])
    alpha = np.clip((grey - glass) / (255 - glass), 0, 1) ** 0.8
    soft = np.zeros_like(alpha)
    soft[y0:y1, x0:x1] = 1
    alpha *= 1 - cv2.GaussianBlur(soft, (0, 0), 3)
    round_ = np.zeros_like(alpha)
    h, w = alpha.shape
    cv2.rectangle(round_, (26, 26), (w - 26, h - 26), 1, 44)
    alpha *= cv2.GaussianBlur(round_, (0, 0), 1)
    return np.dstack([np.full_like(part, 255), (alpha * 255).astype(np.uint8)])


def glow(size, radius, blur, colour):
    """A soft light around a card."""
    out = np.zeros((size + 4 * blur, size + 4 * blur), np.uint8)
    a, b = 2 * blur, size + 2 * blur
    cv2.rectangle(out, (a + radius, a), (b - radius, b), 255, -1)
    cv2.rectangle(out, (a, a + radius), (b, b - radius), 255, -1)
    for x in (a + radius, b - radius):
        for y in (a + radius, b - radius):
            cv2.circle(out, (x, y), radius, 255, -1)
    out = np.clip(cv2.GaussianBlur(out, (0, 0), blur * 0.75).astype(float) * 1.5, 0, 255).astype(np.uint8)
    return np.dstack([np.full((*out.shape, 3), colour, np.uint8), out])


def pack(pieces, name, width=1024):
    """All pieces in one picture (the phone draws a whole window at one go), and a list where they are."""
    x = y = tall = 0
    places = {}
    for key, art in sorted(pieces.items(), key=lambda kv: -kv[1].shape[0]):
        h, w = art.shape[:2]
        if x + w > width:
            x, y, tall = 0, y + tall + 4, 0
        places[key] = [x, y, w, h]
        x, tall = x + w + 4, max(tall, h)
    sheet = np.zeros((y + tall, width, 4), np.uint8)
    for key, (x, y, w, h) in places.items():
        sheet[y:y + h, x:x + w] = pieces[key]
    save(name, sheet)
    with open(os.path.join(OUT, name + ".json"), "w") as file:
        json.dump(places, file, indent="\t")
        file.write("\n")


def ice():
    """Windows, cards, wide buttons, bars and the ribbon in one picture: scripts/ui/ice_box.gd puts them together."""
    art = reference("ui_windows")
    pieces = {}
    window = art[80:710, 80:560]
    pieces["window"] = ring(window, (140 - 80, 492 - 80, 646 - 80, 40), 96, (150, 500))
    pieces["window_snow"] = snow_of(window[:150], [(160, 40)])
    card = art[745:1045, 90:375]
    pieces["card"] = ring(card, (132 - 90, 333 - 90, 998 - 745, 29), 76, (104, 200))
    pieces["card_snow"] = snow_of(card[:105], [(100, 40)])
    pieces["glow"] = glow(256, 62, 14, (60, 170, 255))
    pieces["frost"] = frost_of(art[801:999, 749:950], (34, 32, 166, 158))
    for name, box in {"orange": (1045, 355, 1461, 545), "blue": (1493, 355, 1908, 545), "plate": (1045, 583, 1461, 745),
            "ribbon": (1040, 95, 1685, 325), "trough": (1045, 780, 1908, 905)}.items():
        x0, y0, x1, y1 = box
        cut_ = cut_out(art[y0:y1, x0:x1], shape(art[y0:y1, x0:x1]))
        x, y, w, h = cv2.boundingRect((cut_[..., 3] > 8).astype(np.uint8))
        pieces[name] = cut_[y:y + h, x:x + w]
    # long things: only the ends and a bit of the middle are needed
    trough = pieces["trough"]
    pieces["trough"] = np.hstack([trough[:, :300], trough[:, -80:]])
    bar = art[944:1021, 1062:1750].copy()
    end = np.zeros(bar.shape[:2], np.uint8)
    cv2.rectangle(end, (38, 0), (bar.shape[1], bar.shape[0]), 255, -1)
    cv2.circle(end, (38, 38), 38, 255, -1, cv2.LINE_AA)
    bar = cut_out(bar, end / 255.0)[:, :340]
    pieces["gold"] = bar
    pack(pieces, "ice")

    buttons = reference("ui_buttons")
    for i, name in enumerate(["games", "igloo", "album", "daily", "map", "shop", None, "wear"]):
        if name:
            x, y = 130 + round(i % 4 * 451.3), 100 + i // 4 * 447
            part = buttons[y:y + 392, x:x + 388]
            cut_ = cut_out(part, shape(part))
            x, y, w, h = cv2.boundingRect((cut_[..., 3] > 8).astype(np.uint8))
            save("button_" + name, cv2.resize(cut_[y:y + h, x:x + w], (240, round(240 * h / w)), interpolation=cv2.INTER_AREA))
    part = buttons[1086:1318, 1110:1342]
    disc = np.zeros((232 * 4, 232 * 4), np.uint8)
    cv2.circle(disc, (463, 463), 104 * 4, 255, -1)
    save("badge", cv2.resize(cut_out(part, cv2.resize(disc, (232, 232), interpolation=cv2.INTER_AREA) / 255.0)[8:224, 8:224], (112, 112), interpolation=cv2.INTER_AREA))
    part = buttons[1076:1335, 225:425]
    cut_ = cut_out(part, shape(part, dark=178))
    x, y, w, h = cv2.boundingRect((cut_[..., 3] > 8).astype(np.uint8))
    save("lock", cv2.resize(cut_[y:y + h, x:x + w], (130, round(130 * h / w)), interpolation=cv2.INTER_AREA))

    games = reference("ui_games")
    for name, (picture, box) in {"close": (art, (1712, 100, 1914, 325)), "button_return": (games, (44, 36, 242, 254))}.items():
        x0, y0, x1, y1 = box
        part = picture[y0:y1, x0:x1]
        cut_ = cut_out(part, shape(part))
        x, y, w, h = cv2.boundingRect((cut_[..., 3] > 8).astype(np.uint8))
        save(name, cut_[y:y + h, x:x + w])
    for i, name in enumerate(["slide", "battle", "hockey", "fishing"]):
        x = 175 + round(i * 446.4)
        cv2.imwrite(os.path.join(OUT, "game_%s.jpg" % name), games[397:868, x:x + 312], [cv2.IMWRITE_JPEG_QUALITY, 93])
        print("ui game_" + name)
    # the bay behind the list: the cards give way to what is seen between them
    small = cv2.resize(games, (1024, 576), interpolation=cv2.INTER_AREA)
    hide = np.zeros(small.shape[:2], np.uint8)
    hide[14:130, 20:124] = 255
    calm = cv2.GaussianBlur(cv2.inpaint(small, hide, 5, cv2.INPAINT_TELEA), (0, 0), 5)
    a = cv2.GaussianBlur(hide, (0, 0), 3)[..., None] / 255.0
    small = small * (1 - a) + calm * a
    rows = np.mean([small[:, round(x * 0.512)] for x in list(range(545, 570, 3)) + list(range(988, 1012, 3)) + list(range(1434, 1460, 3))], axis=0)
    rows = np.repeat(cv2.GaussianBlur(rows[:, None], (1, 0), sigmaX=0.1, sigmaY=5), 1024, axis=1)
    t = np.linspace(0, 1, 576 - 400)[:, None, None]
    rows[400:] = rows[400:401, :1] * (1 - t) + small[560:575, :60].mean(axis=(0, 1)) * t
    hide = np.zeros(small.shape[:2])
    hide[148:576, 48:980] = 1
    a = cv2.GaussianBlur(hide, (0, 0), 9)[..., None]
    cv2.imwrite(os.path.join(OUT, "games_back.jpg"), (small * (1 - a) + rows * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])


def race():
    """The belly race: race_powers.jpg, race_scene.jpg, race_tracks.jpg, and two arenas of the battle for the tracks that look like them."""
    art, size, r = reference("race_powers"), 192, 245
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(242.5 / r * size / 2 - np.hypot(xs, ys) + 0.5, 0, 1)
    for i, name in enumerate("rocket snowball bubble magnet slime ball storm wings".split()):
        x, y = 426 + round(i % 4 * 574.3), 365 + i // 4 * 558
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
        save("race_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    # the card: the frame is the same as in the other cards, only the middle is new
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    inset, corner = 2.5, 60
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - inset - corner), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(corner - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    picture = cv2.resize(reference("race_scene")[453:1449, 1082:1742], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_race.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("ui game_race")
    for name, (sheet, x, y, wide) in {"mountain": ("race_tracks", 330, 60, 1048), "cave": ("race_tracks", 100, 780, 1110), "aurora": ("race_tracks", 120, 1550, 1125),
            "pirate": ("battle_arena_2", 205, 205, 915), "candy": ("battle_arena_3", 440, 62, 860)}.items():
        part = reference(sheet)[y:y + round(wide * 2 / 3), x:x + wide]
        cv2.imwrite(os.path.join(OUT, "race_track_%s.jpg" % name), cv2.resize(part, (480, 320), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print("ui race_track_" + name)


def on_grey(part):
    """The alpha of a thing painted on the plain light grey of the reference sheets, without the soft shadow under it."""
    h, w = part.shape[:2]
    lab = cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32)
    away = lab - np.median(lab[:12].reshape(-1, 3), axis=0)
    # the shadow is only darker grey: no colour of its own, soft edges
    grey = (np.hypot(away[..., 1], away[..., 2]) < 9) & (away[..., 0] > -75)
    soft = cv2.morphologyEx(cv2.cvtColor(part, cv2.COLOR_BGR2GRAY), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) < 16
    free = ((grey & soft) | (np.linalg.norm(away, axis=2) < 6)).astype(np.uint8)
    _, labels = cv2.connectedComponents(free, connectivity=4)
    edge = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    solid = (~(np.isin(labels, edge) & (free > 0))).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
    big = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > h * w * 0.004]
    return cv2.GaussianBlur((np.isin(labels, big) * 255).astype(np.uint8), (0, 0), 1.2)


def everyone_alone():
    """Three penguins, each in its own colour, with snowballs flying between them."""
    n = 768
    ys, xs = np.mgrid[0:n, 0:n] - (n - 1) / 2
    far, turn = np.hypot(xs, ys), np.degrees(np.arctan2(ys, xs)) % 360
    out = np.zeros((n, n, 4), np.float32)
    for i, color in enumerate([(92, 90, 255), (60, 206, 255), (255, 168, 80)]):  # BGR
        out[((turn - 210 - 120 * i) % 360) < 120] = (*color, 255)
    for k in range(3):
        a = np.radians(210 + 120 * k)
        out[(np.abs(xs * np.sin(a) - ys * np.cos(a)) < 11) & (xs * np.cos(a) + ys * np.sin(a) > 0)] = 255
    out[(far > n / 2 - 34)] = 255
    out[..., 3] *= np.clip(n / 2 - 1 - far, 0, 1)

    def put(picture, x, y, wide):
        h, w = picture.shape[:2]
        k = wide / max(h, w)
        picture = cv2.resize(picture, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA).astype(np.float32)
        h, w = picture.shape[:2]
        x, y = int(x - w / 2), int(y - h / 2)
        a = picture[..., 3:] / 255
        out[y:y + h, x:x + w, :3] = out[y:y + h, x:x + w, :3] * (1 - a) + picture[..., :3] * a
    for who, x, y in (("penguin_kaniek", 384, 205), ("penguin_king", 565, 490), ("penguin_chick", 203, 500)):
        put(cv2.imread(os.path.join(OUT, who + ".png"), cv2.IMREAD_UNCHANGED), x, y, 300)
    for x, y in ((258, 330), (512, 318), (384, 590)):
        cv2.circle(out, (x, y), 46, (150, 96, 40, 255), -1, cv2.LINE_AA)
        cv2.circle(out, (x, y), 37, (255, 255, 255, 255), -1, cv2.LINE_AA)
    return np.clip(cv2.resize(out, (192, 192), interpolation=cv2.INTER_AREA), 0, 255).astype(np.uint8)


def floe():
    """The last one on the floe: launchers and things from floe_launchers.jpg, floe_catfish.jpg and floe_things.jpg, the card from floe_scene.jpg, the map."""
    sheets = {"floe_launchers": (4, 2, "sling crank trumpet straw fish melon dryer rod"), "floe_things": (4, 3, "chest open crate cocoa shield basket heap barrel sled jelly cube crown"), "floe_catfish": (2, 2, "catfish - - -")}
    for sheet, (cols, rows, names) in sheets.items():
        art = reference(sheet)
        h, w = art.shape[:2]
        for i, name in enumerate(names.split()):
            if name in ("-", "chest", "open", "heap", "barrel", "sled", "jelly"):  # only models
                continue
            part = art[i // cols * h // rows:(i // cols + 1) * h // rows + (40 if name == "crate" else 0), i % cols * w // cols:(i % cols + 1) * w // cols]
            alpha = on_grey(part)
            x, y, wide, tall = cv2.boundingRect((alpha > 40).astype(np.uint8))
            side = max(wide, tall) + 12
            box = np.zeros((side, side, 4), np.float32)
            left, top = (side - wide) // 2, (side - tall) // 2
            a = alpha[y:y + tall, x:x + wide, None] / 255.0
            box[top:top + tall, left:left + wide] = np.dstack([part[y:y + tall, x:x + wide] * a, a * 255])
            box = cv2.resize(box, (192, 192), interpolation=cv2.INTER_AREA)
            box[..., :3] /= np.maximum(box[..., 3:] / 255, 0.01)
            save("floe_" + name, np.clip(box, 0, 255).astype(np.uint8))
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    art = reference("floe_scene")
    tall = 1080
    wide = tall * w // h
    picture = cv2.resize(art[330:330 + tall, 395:395 + wide], (w, h), interpolation=cv2.INTER_AREA)
    # modes of the small arenas and the medals of the maps, and a card for every map
    art = reference("floe_modes")
    h, w = art.shape[:2]
    k = w / 2000.0
    ys, xs = np.mgrid[0:192, 0:192] - 95.5
    alpha = np.clip(94.5 - np.hypot(xs, ys), 0, 1)
    for name, x, y in (("mode_last", 292, 495), ("mode_team", 764, 495), ("mode_boss", 1707, 495)):
        x, y, r = int(x * k), int(y * k), int(203 * k)
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (192, 192), interpolation=cv2.INTER_AREA)
        save("floe_" + name, np.dstack([part, alpha * 255]).astype(np.uint8))
    save("floe_mode_solo", everyone_alone())
    for name in ("castle", "port", "candy"):
        art = reference("floe_" + name)
        h, w = art.shape[:2]
        side = int(h * 0.80)
        x, y = (w - side) // 2, int(h * 0.05)
        cv2.imwrite(os.path.join(OUT, "floe_card_%s.jpg" % name), cv2.resize(art[y:y + side, x:x + side], (440, 440), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    # the ways to play: a high piece of a picture each (x, y, height, all in parts of the picture)
    for name, sheet, x, y, tall in (("last", "floe_drop", 0.585, 0.0, 1.0), ("team", "floe_team", 0.33, 0.0, 1.0), ("solo", "floe_boss", 0.075, 0.33, 0.67), ("boss", "floe_boss", 0.395, 0.0, 1.0)):
        art = reference(sheet)
        h, w = art.shape[:2]
        high = int(h * tall)
        part = art[int(h * y):int(h * y) + high, int(w * x):int(w * x) + int(high * 0.72)]
        cv2.imwrite(os.path.join(OUT, "floe_play_%s.jpg" % name), cv2.resize(part, (374, 520), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    one_more()
    cv2.imwrite(os.path.join(OUT, "game_floe.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def one_more():
    """The shadow of a penguin with a plus (another friend may come along), and a small round minus."""
    ghost = cv2.imread(os.path.join(OUT, "penguin_kaniek.png"), cv2.IMREAD_UNCHANGED)
    ys, xs = np.nonzero(ghost[..., 3] > 20)
    ghost = ghost[ys.min():ys.max() + 1, xs.min():xs.max() + 1, 3]
    k = min(380 / ghost.shape[0], 290 / ghost.shape[1])
    ghost = cv2.resize(ghost, (int(ghost.shape[1] * k), int(ghost.shape[0] * k)), interpolation=cv2.INTER_AREA)

    def sign(size, plus, color):
        ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
        far = np.hypot(xs, ys)
        out = np.zeros((size, size, 4), np.float32)
        out[..., :3] = 255
        out[..., 3] = np.clip(size / 2 - 1 - far, 0, 1) * 255
        inner = np.clip(size * 0.43 - far, 0, 1)
        t, l = size * 0.065, size * 0.25
        bar = (np.abs(ys) < t) & (np.abs(xs) < l)
        if plus:
            bar |= (np.abs(xs) < t) & (np.abs(ys) < l)
        inner = inner * ~bar
        for c in range(3):
            out[..., c] = out[..., c] * (1 - inner) + color[c] * inner
        return out

    canvas = np.zeros((400, 300, 4), np.float32)
    canvas[..., :3] = (140, 92, 42)
    x = (300 - ghost.shape[1]) // 2
    canvas[390 - ghost.shape[0]:390, x:x + ghost.shape[1], 3] = ghost * 0.55
    plus = cv2.resize(sign(560, True, (74, 190, 84)), (140, 140), interpolation=cv2.INTER_AREA)
    a = plus[..., 3:] / 255
    part = canvas[150:290, 80:220]
    part[..., :3] = part[..., :3] * (1 - a) + plus[..., :3] * a
    part[..., 3:] = np.maximum(part[..., 3:], plus[..., 3:])
    save("floe_more", canvas.astype(np.uint8))
    save("floe_less", cv2.resize(sign(512, False, (88, 98, 240)), (128, 128), interpolation=cv2.INTER_AREA).astype(np.uint8))


def square(part, alpha, name, big):
    """A cut out picture in the middle of its own square."""
    x, y, wide, tall = cv2.boundingRect((alpha > 40).astype(np.uint8))
    side = max(wide, tall) + 12
    box = np.zeros((side, side, 4), np.float32)
    left, top = (side - wide) // 2, (side - tall) // 2
    a = alpha[y:y + tall, x:x + wide, None] / 255.0
    box[top:top + tall, left:left + wide] = np.dstack([part[y:y + tall, x:x + wide] * a, a * 255])
    box = cv2.resize(box, (big, big), interpolation=cv2.INTER_AREA)
    box[..., :3] /= np.maximum(box[..., 3:] / 255, 0.01)
    save(name, np.clip(box, 0, 255).astype(np.uint8))


def trail():
    """The snowy trail: little pictures from trail_icons.jpg, trail_shouts.jpg and trail_trails.jpg."""
    sheets = {"trail_icons": (4, 3, "task_hit task_sledge task_glide task_chest task_catfish task_geyser task_help - trail_foot trail_path trail_gift trail_done", 192),
              "trail_shouts": (3, 3, "shout_laugh shout_stars shout_oh shout_heart shout_five shout_cup shout_snowball shout_sleep shout_fish", 256),
              "trail_trails": (4, 2, "smoke_bubbles smoke_stars smoke_hearts smoke_confetti smoke_rainbow smoke_fish smoke_fire smoke_comet", 256)}
    for sheet, (cols, rows, names, big) in sheets.items():
        art = reference(sheet)
        h, w = art.shape[:2]
        for i, name in enumerate(names.split()):
            if name == "-":  # hiding in a tree: not in the game yet
                continue
            edge = 12 if sheet == "trail_trails" else 0  # white lines between the pictures
            part = art[i // cols * h // rows + edge:(i // cols + 1) * h // rows - edge, i % cols * w // cols + edge:(i % cols + 1) * w // cols - edge]
            white = name in ("task_help", "trail_path", "shout_snowball")  # as pale as the paper: only their outlines can be seen
            if sheet == "trail_trails" or white:
                part = part[:, 6:-6]
                away = np.linalg.norm(cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32) - np.median(cv2.cvtColor(part[:12], cv2.COLOR_BGR2LAB).reshape(-1, 3), axis=0), axis=2)
                solid = cv2.morphologyEx((away > (4.5 if white else 7)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                if white:
                    solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
                lines, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                alpha = np.zeros(part.shape[:2], np.uint8)
                cv2.drawContours(alpha, [line for line in lines if cv2.contourArea(line) > 60], -1, 255, -1)
                alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
            else:
                alpha = on_grey(part)
            square(part, alpha, name, big)
    # a present in the empty bubble of the heart
    bubble = cv2.imread(os.path.join(OUT, "shout_heart.png"), -1)
    size = bubble.shape[0]
    ys, xs = np.mgrid[0:size, 0:size]
    inside = (((xs - size * 0.51) / (size * 0.37)) ** 2 + ((ys - size * 0.47) / (size * 0.36)) ** 2 < 1)
    inside |= (bubble[:, :, 2].astype(int) - bubble[:, :, 0] > 12)  # the little sparks beside the heart
    bubble[inside, :3] = np.median(bubble[int(size * 0.12):int(size * 0.17), int(size * 0.45):int(size * 0.55), :3].reshape(-1, 3), axis=0)
    box = cv2.resize(cv2.imread(os.path.join(OUT, "trail_gift.png"), -1), (int(size * 0.6),) * 2, interpolation=cv2.INTER_AREA)
    x, y = int(size * 0.215), int(size * 0.15)
    a = box[:, :, 3:] / 255.0
    part = bubble[y:y + box.shape[0], x:x + box.shape[1], :3]
    part[:] = (box[:, :, :3] * a + part * (1 - a)).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, "shout_gift.png"), bubble)


def football():
    """Penguin football: medals from football_icons.jpg, the cup, cards of the pitches and of the game."""
    art, size, r = reference("football_icons"), 192, 238
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(size / 2 - 1.5 - np.hypot(xs, ys), 0, 1)
    for i, name in enumerate("shot pass slide super boot fish big freeze".split()):
        x, y = 336 + round(i % 4 * 542.7), 566 + i // 4 * 583
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
        save("football_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    art = reference("football_things")
    part = art[640:1130, 1190:1670]
    alpha = on_grey(part)
    x, y, w, h = cv2.boundingRect((alpha > 40).astype(np.uint8))
    a = alpha[y:y + h, x:x + w, None] / 255.0
    box = np.zeros((max(w, h) + 12,) * 2 + (4,), np.float32)
    left, top = (box.shape[1] - w) // 2, (box.shape[0] - h) // 2
    box[top:top + h, left:left + w] = np.dstack([part[y:y + h, x:x + w] * a, a * 255])
    box = cv2.resize(box, (192, 192), interpolation=cv2.INTER_AREA)
    box[..., :3] /= np.maximum(box[..., 3:] / 255, 0.01)
    save("football_cup", np.clip(box, 0, 255).astype(np.uint8))
    art = reference("football_stadiums")
    for name, (x, y) in {"snow": (120, 80), "candy": (1410, 80), "pirate": (120, 810), "aurora": (1410, 810)}.items():
        part = art[y:y + 624, x:x + 936]
        cv2.imwrite(os.path.join(OUT, "football_field_%s.jpg" % name), cv2.resize(part, (480, 320), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    tall = 760
    wide = tall * w // h
    picture = cv2.resize(reference("football_scene")[300:300 + tall, 880:880 + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_football.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def kart():
    """Kart racing: medals from kart_icons.jpg, cards of the tracks and of the game."""
    art, size, r = reference("kart_icons"), 192, 229
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(size / 2 - 1.5 - np.hypot(xs, ys), 0, 1)
    for i, name in enumerate("chili bubble snowball fish magnet cloud rainbow giant drift horn car cup".split()):
        x, y = 356 + i % 4 * 530, 349 + i // 4 * 516
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
        save("kart_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    for sheet, three in {"town": (("town", 330), ("village", 230), ("mountain", 210)), "room": (("carpet", 330), ("room", 230), ("desk", 260)),
                         "dino": (("falls", 270), ("bones", 220), ("dino", 200)), "space": (("moon", 330), ("space", 230), ("station", 240)),
                         "candy": (("milk", 280), ("choco", 260), ("cake", 230)), "sea": (("reef", 300), ("wreck", 440), ("atlantis", 440)), "castle": (("pumpkins", 560), ("hall", 350), ("towers", 380))}.items():
        art = reference("kart_tracks_" + sheet)
        for k, (name, y) in enumerate(three):  # the liveliest part of every island
            part = art[y:y + 535, 6 + 861 * k:6 + 861 * k + 842]
            cv2.imwrite(os.path.join(OUT, "kart_track_%s.jpg" % name), cv2.resize(part, (480, 305), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    tall = 1000
    wide = tall * w // h
    picture = cv2.resize(reference("kart_scene")[400:400 + tall, 880:880 + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_kart.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def no_shadow(part, alpha):
    """Takes away the flat grey shadow below a thing and the paper seen through its handles."""
    lab = cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32)
    paper = np.median(lab[:12].reshape(-1, 3), axis=0)
    h, w = alpha.shape
    away = lab - paper
    pale = np.hypot(away[..., 1], away[..., 2]) < 7
    x, y, wide, tall = cv2.boundingRect((alpha > 40).astype(np.uint8))
    low = np.arange(h)[:, None] > y + tall * 0.72
    free = (np.linalg.norm(away, axis=2) < 9) | (low & pale & (away[..., 0] < 3) & (away[..., 0] > -62))
    free = cv2.morphologyEx(free.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    count, labels, stats, _ = cv2.connectedComponentsWithStats(free)
    gone = np.isin(labels, [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] > h * w * 0.0012]).astype(np.uint8)
    solid = ((alpha > 127) & (cv2.dilate(gone, np.ones((5, 5), np.uint8)) == 0)).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(solid * 255, (0, 0), 1.2)


def career():
    """The career of the karts: cups, screws and parts from kart_career_icons.jpg, the map as it is."""
    art = reference("kart_career_icons")
    h, w = art.shape[:2]
    for i, name in enumerate("cup_snow cup_room cup_dino cup_space cup_gold screw screws tools engine start tyres turbo".split()):
        part = art[i // 4 * h // 3 + (60 if i < 4 else 0):(i // 4 + 1) * h // 3, i % 4 * w // 4:(i % 4 + 1) * w // 4]
        if name == "cup_room":  # the other sheet has it of plain blocks
            two = reference("kart_champions")
            part = two[720:1000, 1390:1690]
        square(part, no_shadow(part, on_grey(part)), "kart_" + name, 256 if name.startswith("cup") else 192)
    cv2.imwrite(os.path.join(OUT, "kart_career.jpg"), cv2.resize(reference("kart_career_map"), (1600, 900), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    cv2.imwrite(os.path.join(OUT, "kart_career_2.jpg"), cv2.resize(reference("kart_career_map_2"), (1600, 900), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    for name, card in (("kart_career_card", reference("kart_career_map")[300:1000, 950:1790]), ("kart_career_2_card", reference("kart_career_map_2")[230:1040, 30:1002])):
        cv2.imwrite(os.path.join(OUT, name + ".jpg"), cv2.resize(card, (336, 280), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])


def looks():
    """What a kart can wear: wheels, tails and stickers from the author's sheets, the picture of the workshop."""
    for sheet_, names, rows, big in (("kart_wheels", "donut melon star daisy snow orange neon cookie", 2, 224), ("kart_spoilers", "wing wings fish dino jets key rainbow balloons", 2, 224),
                                     ("kart_stickers", "flame bolt star heart fish flag penguin paw flake rainbow bones planet", 3, 256)):
        art = reference(sheet_)
        h, w = art.shape[:2]
        for i, name in enumerate(names.split()):
            part = art[i // 4 * h // rows:(i // 4 + 1) * h // rows, i % 4 * w // 4:(i % 4 + 1) * w // 4]
            if rows == 3:  # the white edge belongs to it, the thin shadow does not
                lab = cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32)
                paper = np.median(lab[:12].reshape(-1, 3), axis=0)
                near = ((np.hypot(lab[..., 1] - paper[1], lab[..., 2] - paper[2]) < 7) & (lab[..., 0] < paper[0] + 9) & (lab[..., 0] > 120)).astype(np.uint8)
                _, labels = cv2.connectedComponents(near, connectivity=4)
                edge = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
                solid = (~(np.isin(labels, edge) & (near > 0))).astype(np.uint8)
                solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
                alpha = cv2.GaussianBlur(cv2.erode(solid, np.ones((3, 3), np.uint8)) * 255, (0, 0), 1.2)
            elif name in ("daisy", "snow", "wings", "rainbow"):  # white as the paper: only what the paper reaches from outside is gone
                alpha = on_grey(part)
            else:
                alpha = no_shadow(part, on_grey(part))
            square(part, alpha, "kart_" + {"kart_wheels": "wheel_", "kart_spoilers": "tail_", "kart_stickers": "sticker_"}[sheet_] + name, big)
    room = reference("kart_workshop")
    cv2.imwrite(os.path.join(OUT, "kart_shop_card.jpg"), cv2.resize(room[300:1100, 60:1020], (336, 280), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])


def season():
    """The sticker of the kart career: a golden badge with laurels, and the digits that KartLook puts on it."""
    from PIL import Image, ImageDraw, ImageFont
    k, size = 4, 256
    art = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
    pen = ImageDraw.Draw(art)
    c = size * k / 2

    def star(r, wave, colour, n=16):
        pen.polygon([(c + r * (1 + wave * np.cos(n * a)) * np.sin(a), c - r * (1 + wave * np.cos(n * a)) * np.cos(a)) for a in np.linspace(0, 2 * np.pi, 720, endpoint=False)], fill=colour)
    for r, wave, colour in ((122, 0.035, "#ffffff"), (113, 0.037, "#8a4a08"), (107, 0.038, "#ffb81f"), (98, 0.036, "#ffd84d")):
        star(r * k, wave, colour)
    for r, colour in ((84, "#8a4a08"), (79, "#2f6fd6"), (70, "#4a90f2")):
        pen.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], fill=colour)
    pen.pieslice([c - 70 * k, c - 70 * k, c + 70 * k, c + 70 * k], 200, 340, fill="#6aa8ff")
    pen.ellipse([c - 74 * k, c - 44 * k, c + 74 * k, c + 74 * k], fill="#4a90f2")
    for a in (-0.62, 0.0, 0.62):  # three little stars above the number
        x, y, r = c + 57 * k * np.sin(a), c - 57 * k * np.cos(a), (13 if a == 0 else 10) * k
        for grow, colour in ((1.35, "#26486b"), (1.0, "#ffe14d")):
            pen.polygon([(x + r * grow * (1 if i % 2 == 0 else 0.5) * np.sin(i * np.pi / 5), y - r * grow * (1 if i % 2 == 0 else 0.5) * np.cos(i * np.pi / 5)) for i in range(10)], fill=colour)
    art.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, "kart_sticker_season.png"))
    font = ImageFont.truetype(os.path.join(ROOT, "ui/fonts/baloo2_800.ttf"), 112 * k)
    digits = Image.new("RGBA", (62 * 10 * k, 100 * k), (0, 0, 0, 0))
    pen = ImageDraw.Draw(digits)
    for i in range(10):
        pen.text(((i + 0.5) * 62 * k, 88 * k), str(i), font=font, fill="#ffffff", anchor="ms", stroke_width=6 * k, stroke_fill="#26486b")
    digits.resize((620, 100), Image.LANCZOS).save(os.path.join(OUT, "kart_digits.png"))


def balloons():
    """The balloon battle: its card and the cards of the arenas."""
    scene = cv2.imread(os.path.join(ROOT, "docs/references/kart_balloons.jpg"))
    h, w = scene.shape[:2]
    cv2.imwrite(os.path.join(OUT, "kart_balloons_card.jpg"), cv2.resize(scene[int(h * 0.37):int(h * 0.94), int(w * 0.36):int(w * 0.71)], (330, 306), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    sheet_ = cv2.imread(os.path.join(ROOT, "docs/references/kart_arenas.jpg"))
    h, w = sheet_.shape[:2]
    for i, name in enumerate(("snow", "room", "dino", "space")):
        x, y = w * (0.507 if i % 2 else 0.0), h * (0.51 if i > 1 else 0.0)
        part = sheet_[int(y + h * 0.01):int(y + h * 0.485), int(x + w * 0.055):int(x + w * 0.44)]
        cv2.imwrite(os.path.join(OUT, "kart_arena_%s.jpg" % name), cv2.resize(part, (330, 230), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    for name in ("candy", "sea", "castle"):
        one = cv2.imread(os.path.join(ROOT, "docs/references/kart_arena_%s.jpg" % name))
        h, w = one.shape[:2]
        x0 = int(w * 0.5 - h * 0.92 * 330 / 230 / 2)
        part = one[int(h * 0.02):int(h * 0.94), x0:w - x0]
        cv2.imwrite(os.path.join(OUT, "kart_arena_%s.jpg" % name), cv2.resize(part, (330, 230), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])


def battle_season():
    """The season road of the snowball battle: four maps, stops, the chest, medals, twelve snowballs and eight frames for the portrait."""
    quality = [cv2.IMWRITE_JPEG_QUALITY, 88]
    for land in ("winter", "pirates", "sea", "castle"):
        cv2.imwrite(os.path.join(OUT, "battle_season_%s.jpg" % land), cv2.resize(reference("battle_season_" + land), (1600, 900), interpolation=cv2.INTER_AREA), quality)
    sheets = {"things": (4, 3, "season_stop season_stop_gold season_chest season_chest_open medal_winter medal_pirates medal_sea medal_castle", 224),
              "balls": (4, 3, "ball_hat ball_flake ball_ginger ball_bauble ball_coconut ball_puffer ball_pearl ball_beach ball_dragon ball_cheese ball_doughnut ball_planet", 192),
              "frames": (4, 2, "frame_ice frame_rope frame_coral frame_stone frame_candy frame_flowers frame_night frame_gold", 288)}
    # where the rows of a sheet are cut, in parts of its height
    cuts = {"things": (0.1, 0.5, 0.92), "balls": (0.09, 0.372, 0.648, 0.92), "frames": (0.13, 0.5, 0.92)}
    for sheet_, (cols, _rows, names, big) in sheets.items():
        art = reference("battle_season_" + sheet_)
        h, w = art.shape[:2]
        for i, name in enumerate(names.split()):
            row, col = i // cols, i % cols
            low, high = cuts[sheet_][row:row + 2]
            x0 = col * w // cols - (int(0.018 * w) if name == "ball_planet" else 0)  # its ring is wider than its place
            part = art[int(low * h):int(high * h), x0:(col + 1) * w // cols]
            # glass, ice and pearl are nearly as pale as the paper: round things are cut by their circle (middle and radius in parts of the width of the sheet)
            circle = {"ball_flake": (0.3867, 0.1900, 0.0728), "ball_pearl": (0.6169, 0.3978, 0.0695), "ball_beach": (0.8457, 0.3945, 0.0735)}.get(name)
            alpha = on_grey(part) if sheet_ == "frames" or name in ("medal_winter", "season_stop", "ball_pearl", "ball_flake", "ball_beach") else no_shadow(part, on_grey(part))
            if circle:
                disc = np.zeros(part.shape[:2], np.uint8)
                cv2.circle(disc, (int(circle[0] * w - col * w // cols), int(circle[1] * w - int(low * h))), int(circle[2] * w), 255, -1, cv2.LINE_AA)
                if name == "ball_pearl":  # with its bubbles
                    keep = np.ones_like(disc)
                    keep[int(disc.shape[0] * 0.86):] = 0
                    alpha = np.maximum(disc, np.where(cv2.dilate(disc, np.ones((9, 9), np.uint8)) > 0, 0, alpha * keep))
                else:
                    alpha = disc
            if sheet_ == "frames":  # the hole in the middle; all frames keep the same place in their square, so a face fits into every one
                lab = cv2.cvtColor(part, cv2.COLOR_BGR2LAB).astype(np.float32)
                ph, pw = part.shape[:2]
                cy, cx = ph // 2, pw // 2
                middle = np.median(lab[cy - 20:cy + 20, cx - 20:cx + 20].reshape(-1, 3), axis=0)
                near = (np.linalg.norm(lab - middle, axis=2) < 16).astype(np.uint8)
                _, labels = cv2.connectedComponents(near, connectivity=4)
                hole = cv2.morphologyEx((labels == labels[cy, cx]).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
                hole = cv2.dilate(hole, np.ones((5, 5), np.uint8))
                x, y, wide, tall = cv2.boundingRect(hole)
                alpha = np.minimum(alpha, 255 - cv2.GaussianBlur(hole * 255, (0, 0), 1.2))
                side = int(max(wide, tall) * 2.04)
                mx, my = x + wide // 2, y + tall // 2
                rgba = cv2.copyMakeBorder(np.dstack([part, alpha]), side, side, side, side, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
                rgba = rgba[my + side - side // 2:my + side + side - side // 2, mx + side - side // 2:mx + side + side - side // 2].astype(np.float32)
                rgba[..., :3] *= rgba[..., 3:] / 255
                rgba = cv2.resize(rgba, (big, big), interpolation=cv2.INTER_AREA)
                rgba[..., :3] /= np.maximum(rgba[..., 3:] / 255, 0.01)
                save("battle_" + name, np.clip(rgba, 0, 255).astype(np.uint8))
                print("   hole %.2f x %.2f of the square" % (wide / side, tall / side))
                continue
            square(part, alpha, "battle_" + name, big)


def factory():
    """The factory of inventions: medals from factory_icons.jpg, the card of the game. (Pictures of machines and goods: tools/factory/pictures.gd.)"""
    size, r = 192, 229
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(size / 2 - 1.5 - np.hypot(xs, ys), 0, 1)
    art = reference("factory_icons")
    for i, name in enumerate("belt arm gear chest_medal hammer rotate trash wing order target bulb hall".split()):
        x, y = 356 + i % 4 * 530, 349 + i // 4 * 516
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
        save("factory_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    tall = 1300
    wide = tall * w // h
    picture = cv2.resize(reference("factory_hall")[60:60 + tall, 900:900 + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_factory.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def flock():
    """The penguin crowd: medals from flock_icons.jpg, the card of the game."""
    size, r = 192, 238
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(size / 2 - 1.5 - np.hypot(xs, ys), 0, 1)
    art = reference("flock_icons")
    for i, name in enumerate("three one magnet shield gate flag walrus tower".split()):
        x, y = 336 + i % 4 * 544, 570 + i // 4 * 584
        part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
        save("flock_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    art = reference("flock_gates")  # the glass of the gates, made wide without stretching its corners
    for name, x in {"plus": 158, "minus": 713, "gold": 1271, "rainbow": 1829}.items():
        part = art[419:716, x:x + 321]
        if name != "rainbow":
            part = np.hstack([part[:, :110], cv2.resize(part[:, 110:211], (380, part.shape[0]), interpolation=cv2.INTER_CUBIC), part[:, 211:]])
        part = cv2.resize(part, (384, 192), interpolation=cv2.INTER_AREA)
        for tag, glass in [(name, part)] + ([("more", part)] if name == "plus" else []):
            if tag == "more":  # the second good gate is blue
                hsv = cv2.cvtColor(part, cv2.COLOR_BGR2HSV)
                hsv[..., 0] = (hsv[..., 0].astype(int) + 40) % 180
                glass = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
            rim = np.minimum(np.mgrid[0:192, 0:384][0], 191 - np.mgrid[0:192, 0:384][0])
            side = np.minimum(np.mgrid[0:192, 0:384][1], 383 - np.mgrid[0:192, 0:384][1])
            solid = np.clip(1.0 - np.minimum(rim, side) / 60, 0, 1) ** 1.5
            save("gate_" + tag, np.dstack([glass, (255 * (0.80 + 0.20 * solid)).astype(np.uint8)]))
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    art = reference("flock_run")
    tall = art.shape[0] - 40
    wide = min(tall * w // h, art.shape[1] - 20)
    tall = wide * h // w
    left = (art.shape[1] - wide) // 2
    picture = cv2.resize(art[-tall - 10:-10, left:left + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_flock.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def site():
    """The building site: round buttons from site_icons.jpg (two more made of its empty ring and pictures of tools/site/pictures.gd), the card of the game."""
    size, r = 224, 243
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    art = reference("site_icons")
    names = "excavator tip dozer truck crane jaws roller drill tank hook house check".split()
    empty_ring = None

    def cut_out(part):
        """The ring has a wavy edge of snow: everything that is not the grey background round it."""
        far = np.abs(part.astype(int) - np.array([236, 229, 227])).sum(axis=2)
        mask = ((far > 34)).astype(np.uint8)
        shapes, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        mask[:] = 0
        cv2.drawContours(mask, [cv2.convexHull(max(shapes, key=cv2.contourArea))], -1, 1, -1)
        mask = cv2.erode(mask, np.ones((9, 9), np.uint8))
        small = cv2.resize(part, (size, size), interpolation=cv2.INTER_AREA)
        return np.dstack([small, (cv2.resize(mask.astype(np.float32), (size, size), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)])

    for i, name in enumerate(names):
        x, y = round((180 + i % 4 * 282.3) * 1.92), round((177 + i // 4 * 276) * 1.92)
        part = art[y - r:y + r, x - r:x + r].copy()
        if name != "check":
            save("site_" + name, cut_out(part))
        if name == "crane":  # its middle without the ball: the soft blue of the ice
            yy, xx = np.mgrid[0:2 * r, 0:2 * r] - r
            inside = np.clip((1.0 - np.hypot(xx / 168.0, (yy - 2) / 158.0)) * 14, 0, 1)[..., None]
            ice_ = np.array([250, 233, 205]) - (yy[..., None] / r) * np.array([4, 10, 22])
            snow = (part.min(axis=2) > 228)[..., None] * (np.hypot(xx, yy) > 120)[..., None]
            soft = cv2.GaussianBlur((inside * (1 - snow)).astype(np.float32), (0, 0), 3)[..., None]
            empty_ring = cut_out((part * (1 - soft) + ice_ * soft).astype(np.uint8))

    def put(name, picture, tall):
        x, y, w, h = cv2.boundingRect((picture[..., 3] > 8).astype(np.uint8))
        k = tall / max(w, h)
        small = cv2.resize(picture[y:y + h, x:x + w], (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
        out = empty_ring.astype(float)
        y, x = (size - small.shape[0]) // 2, (size - small.shape[1]) // 2
        a = small[..., 3:] / 255
        out[y:y + small.shape[0], x:x + small.shape[1], :3] = out[y:y + small.shape[0], x:x + small.shape[1], :3] * (1 - a) + small[..., :3] * a
        save("site_" + name, out.astype(np.uint8))

    art = reference("site_icons_2")
    names = "barrel ramp magnet drop robot vacuum snowball monster house_new tree_new night place".split()
    for i, name in enumerate(names):
        x, y = round((180 + i % 4 * 282.3) * 1.92), round((177 + i // 4 * 276) * 1.92)
        save("site_" + name, cut_out(art[y - r:y + r, x - r:x + r].copy()))
    toys = "barrel rocket box button ramp jump trampoline cushion ball domino pump fire duck".split()
    decor = "tree pine flowers fence lamp bench snowman flag fountain letters gate bridge".split()
    for name, raw, tall in [("find", "chest", 128), ("pool", "t_pool", 144), ("mixer", "mixer", 140)] + [("put_" + t, "f_" + t, 138) for t in toys] \
            + [("put_" + t, "pine" if t == "pine" else "d_" + t, 138) for t in decor]:
        picture = cv2.imread(os.path.join(ROOT, "build/site/%s.png" % raw), cv2.IMREAD_UNCHANGED)
        if picture is not None:
            put(name, picture, tall)
        elif not os.path.exists(os.path.join(OUT, "site_%s.png" % name)):
            save("site_" + name, empty_ring)
    brick = cv2.imread(os.path.join(ROOT, "build/site/b_brick.png"), cv2.IMREAD_UNCHANGED)
    if brick is not None:  # the vacuum cleaner shoots with bricks
        out = cv2.imread(os.path.join(OUT, "site_vacuum.png"), cv2.IMREAD_UNCHANGED).astype(float)
        for x, y, wide in [(0.58, 0.40, 0.24), (0.74, 0.30, 0.20), (0.75, 0.52, 0.18)]:
            k = wide * out.shape[1] / brick.shape[1]
            small = cv2.resize(brick, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
            top, left = round(y * out.shape[0] - small.shape[0] / 2), round(x * out.shape[1] - small.shape[1] / 2)
            part = out[top:top + small.shape[0], left:left + small.shape[1]]
            a = small[..., 3:] / 255
            part[..., :3] = part[..., :3] * (1 - a) + small[..., :3] * a
        save("site_spit", out.astype(np.uint8))
    yy, xx = np.mgrid[0:128, 0:128] - 63.5  # a twinkle over hidden things
    shine = np.clip(sum(np.exp(-(np.abs(u) / 3.2)) * np.clip(1 - np.abs(v) / 62, 0, 1) for u, v in ((xx, yy), (yy, xx))) + np.exp(-np.hypot(xx, yy) ** 2 / 180), 0, 1)
    save("site_glint", np.dstack([np.full((128, 128), 150 + 105 * shine), np.full((128, 128), 225 + 30 * shine), np.full((128, 128), 255), shine * 255]).astype(np.uint8))
    arrow = np.zeros((400, 400, 4), np.uint8)
    points = np.array([(60, 140), (200, 140), (200, 50), (360, 200), (200, 350), (200, 260), (60, 260)])
    cv2.fillPoly(arrow, [points], (30, 110, 20, 255), cv2.LINE_AA)
    cv2.polylines(arrow, [points], True, (30, 110, 20, 255), 34, cv2.LINE_AA)
    cv2.fillPoly(arrow, [points], (92, 211, 79, 255), cv2.LINE_AA)
    put("next", arrow, 120)
    sun = np.zeros((600, 600, 4), np.uint8)  # the other side of the moon button
    for k in range(12):
        a, b = 2 * np.pi * k / 12, 0.13
        points = np.array([(300 + r_ * np.cos(a + d), 300 + r_ * np.sin(a + d)) for r_, d in ((190, -b), (285 if k % 2 == 0 else 255, 0), (190, b))]).astype(int)
        cv2.polylines(sun, [points], True, (20, 125, 225, 255), 22, cv2.LINE_AA)
        cv2.fillPoly(sun, [points], (70, 205, 255, 255), cv2.LINE_AA)
    cv2.circle(sun, (300, 300), 168, (20, 125, 225, 255), -1, cv2.LINE_AA)
    cv2.circle(sun, (300, 300), 154, (75, 215, 255, 255), -1, cv2.LINE_AA)
    cv2.ellipse(sun, (262, 240), (70, 44), -35, 0, 360, (165, 240, 255, 255), -1, cv2.LINE_AA)
    for x in (245, 355):  # it smiles like the moon
        cv2.ellipse(sun, (x, 292), (17, 24), 0, 0, 360, (30, 70, 120, 255), -1, cv2.LINE_AA)
    cv2.ellipse(sun, (300, 322), (46, 40), 0, 20, 160, (30, 70, 120, 255), 13, cv2.LINE_AA)
    put("day", sun, 150)
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    tall = 1420
    wide = tall * w // h
    picture = cv2.resize(reference("site_scene")[-tall - 6:-6, 560:560 + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_site.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def sea():
    """The open sea: medals from sea_icons.jpg and sea_marks.jpg, the treasure map, the card of the game."""
    size, r = 192, 229
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    alpha = np.clip(size / 2 - 1.5 - np.hypot(xs, ys), 0, 1)
    for sheet, names in {"sea_icons": "cannon sail wheel spyglass rod hammer soup chest map ship flag anchor",
                         "sea_marks": "treasure rival rescue parcel pier steps shovel shake whale bottle ladder star"}.items():
        art = reference(sheet)
        for i, name in enumerate(names.split()):
            x, y = 356 + i % 4 * 530, 349 + i // 4 * 516
            part = cv2.resize(art[y - r:y + r, x - r:x + r], (size, size), interpolation=cv2.INTER_AREA)
            save("sea_" + name, np.dstack([part, (alpha * 255).astype(np.uint8)]))
    # below the deck: round pictures cut out of sea_rooms.jpg, in the ring of another medal
    rooms, ring = reference("sea_rooms"), cv2.imread(os.path.join(OUT, "sea_steps.png"), cv2.IMREAD_UNCHANGED)
    inside = np.clip(size / 2 * 0.80 - np.hypot(xs, ys) + 0.5, 0, 1)[..., None]
    for name, (x, y, r2) in {"globe": (262, 470, 135), "bed": (975, 420, 175), "hammock": (300, 1180, 190), "music": (1068, 1095, 105), "dice": (900, 1185, 120), "barrel": (1995, 1115, 110),
                             "below": (2165, 960, 200)}.items():
        part = cv2.resize(rooms[y - r2:y + r2, x - r2:x + r2], (size, size), interpolation=cv2.INTER_AREA)
        medal = ring.copy()
        medal[..., :3] = (ring[..., :3] * (1 - inside) + np.clip(part * 1.12, 0, 255) * inside).astype(np.uint8)
        save("sea_" + name, medal)
    art = cv2.resize(reference("sea_map"), (1600, 900), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "sea_chart.jpg"), art, [cv2.IMWRITE_JPEG_QUALITY, 88])
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    tall = 1390
    wide = tall * w // h
    picture = cv2.resize(reference("sea_voyage")[30:30 + tall, 820:820 + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_sea.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def _alone(part, tight=4):
    """Cut out of the calm grey of a sheet: the grey is filled from the edges, the biggest piece stays."""
    h, w = part.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    for at in [(x, y) for x in range(0, w, 12) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 12) for x in (0, w - 1)]:
        if mask[at[1] + 1, at[0] + 1] == 0:
            cv2.floodFill(part.copy(), mask, at, 0, (tight,) * 3, (tight,) * 3, cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    solid = np.where(mask[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
    solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
    solid = np.where(labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    full = cut_out(part, cv2.GaussianBlur(cv2.erode(solid, np.ones((3, 3), np.uint8)), (3, 3), 0) / 255.0)
    ys, xs = np.nonzero(solid)
    return full[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def yard():
    """The shipyard: its hall (sea_new_shipyard.jpg), sails, figures and flags (sea_new_looks.jpg: cards, and cloths for the ships), round buttons (sea_new_badges.jpg)."""
    cv2.imwrite(os.path.join(OUT, "sea_dock.jpg"), cv2.resize(reference("sea_new_shipyard"), (1600, 900), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    k = 2304 / 2000
    art = reference("sea_new_badges")
    r, size = round(155 * k), 208
    names = "ammo_ball ammo_triple ammo_giant ammo_rocket ammo_bubble part_sail part_guns part_hull yard paint storm kraken whirl dolphin rainbow rank_0 rank_1 rank_2 rank_3 rank_4".split()
    for i, name in enumerate(names):
        x, y = round((271 + i % 5 * 364.6) * k), round((244 + i // 5 * 338.6) * k)
        save("sea_" + name, cv2.resize(_square(_alone(art[y - r:y + r, x - r:x + r])), (size, size), interpolation=cv2.INTER_AREA))
        if name == "kraken":  # also a kind of shot
            save("sea_ammo_kraken", cv2.resize(_square(_alone(art[y - r:y + r, x - r:x + r])), (size, size), interpolation=cv2.INTER_AREA))
    art = reference("sea_new_looks")
    for i, name in enumerate("bones rainbow stars heart dino pirate fire frost crown checks".split()):
        x, y = (260 + i % 5 * 369.7) * k, (243 + i // 5 * 357.5) * k
        save("sea_sail_" + name, cv2.resize(_square(_alone(art[round(y - 158 * k):round(y + 158 * k), round(x - 165 * k):round(x + 165 * k)])), (180, 180), interpolation=cv2.INTER_AREA))
        part = art[round(y - 74 * k):round(y + 108 * k), round(x - 118 * k):round(x + 118 * k)]  # only cloth, without its hem
        cv2.imwrite(os.path.join(ROOT, "assets/models/sea/cloth_%s.jpg" % name), cv2.resize(part, (256, 256), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 92])
    for i, name in enumerate("penguin dragon unicorn shark catfish".split()):
        x, y = (265 + i % 5 * 369.7) * k, 952 * k
        save("sea_figure_" + name, cv2.resize(_square(_alone(art[round(y - 160 * k):round(y + 160 * k), round(x - 165 * k):round(x + 165 * k)])), (180, 180), interpolation=cv2.INTER_AREA))
    art_2 = reference("sea_new_kraken")
    save("sea_figure_kraken", cv2.resize(_square(_alone(art_2[round(art_2.shape[0] * 0.535):round(art_2.shape[0] * 0.955), round(art_2.shape[1] * 0.69):round(art_2.shape[1] * 0.985)])), (180, 180), interpolation=cv2.INTER_AREA))
    for i, name in enumerate("bones star heart bolt sun".split()):
        x, y = (265 + i % 5 * 369.7) * k, 1290 * k
        whole = _alone(art[round(y - 145 * k):round(y + 145 * k), round(x - 150 * k):round(x + 150 * k)])
        save("sea_flag_" + name, cv2.resize(_square(whole), (180, 180), interpolation=cv2.INTER_AREA))
        # only the cloth, without its pole, for the ship
        x0, y0 = round((158 + i * 369.7) * k), round(1172 * k)
        part = _alone_cloth(art[y0:round(1362 * k), x0:round((408 + i * 369.7) * k)], k)
        tall = round(256 * part.shape[0] / part.shape[1])
        cv2.imwrite(os.path.join(ROOT, "assets/models/sea/flag_%s.png" % name), cv2.resize(part, (256, tall), interpolation=cv2.INTER_AREA))


def _alone_cloth(part, k):
    """A flag without its pole, which leans: everything left of its edge goes away."""
    full = np.dstack([part, np.full(part.shape[:2], 255, np.uint8)])
    grey = part[2, part.shape[1] // 2].astype(int)
    far = np.abs(part.astype(int) - grey).max(2)
    solid = (far > 26).astype(np.uint8) * 255
    ys, xs = np.mgrid[0:part.shape[0], 0:part.shape[1]]
    solid[xs < 20 * k + ys * 0.112] = 0
    solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    _, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
    solid = np.where(labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    edges, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    solid = cv2.drawContours(np.zeros_like(solid), edges, -1, 255, -1)
    full[..., 3] = cv2.GaussianBlur(solid, (3, 3), 0)
    ys, xs = np.nonzero(solid)
    return full[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _square(cut):
    h, w = cut.shape[:2]
    n = max(h, w)
    out = np.zeros((n, n, 4), np.uint8)
    out[(n - h) // 2:(n - h) // 2 + h, (n - w) // 2:(n - w) // 2 + w] = cut
    return out


def slide():
    """The new powers of the belly slide and what comes next: round buttons of slide_icons.jpg."""
    art = reference("slide_icons")
    r, size = 236, 232
    ys, xs = np.mgrid[0:size, 0:size] - (size - 1) / 2
    names = "shop_heli shop_balloons shop_whale shop_roller shop_friends shop_goldfish shop_ufo slide_gift slide_belly slide_workshop slide_turn slide_fork".split()
    for i, name in enumerate(names):
        x, y = round((300.5 + i % 4 * 469.5) * 1.152), round((295 + i // 4 * 459.5) * 1.152)
        part = art[y - r:y + r, x - r:x + r].copy()
        mask = np.zeros((2 * r + 2, 2 * r + 2), np.uint8)  # the grey round the button goes away, from all four corners
        for at in ((0, 0), (2 * r - 1, 0), (0, 2 * r - 1), (2 * r - 1, 2 * r - 1)):
            cv2.floodFill(part.copy(), mask, at, 0, (4, 4, 4), (4, 4, 4), cv2.FLOODFILL_MASK_ONLY | (255 << 8))
        solid = np.where(mask[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
        far = np.hypot(*(np.mgrid[0:2 * r, 0:2 * r] - r + 0.5))
        solid[far > 0.99 * r] = 0
        solid = cv2.erode(cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((3, 3), np.uint8))
        full = np.dstack([part, cv2.GaussianBlur(solid, (3, 3), 0)])
        save(name, cv2.resize(full, (size, size), interpolation=cv2.INTER_AREA))
    # the things to slide on: cut along their dark outline
    art = reference("slide_gear")
    cuts = [(110, 110, 740, 610), (800, 170, 1530, 580), (1590, 110, 2230, 610), (105, 670, 760, 1100), (785, 640, 1560, 1105), (1570, 640, 2230, 1115), (130, 1150, 720, 1620), (820, 1130, 1500, 1640), (1580, 1140, 2240, 1650)]
    for name, (x0, y0, x1, y1) in zip("ring tray tub surf carpet bob melon cloud sledge".split(), cuts):
        part = art[y0:y1, x0:x1].copy()
        h, w = part.shape[:2]
        mask = np.zeros((h + 2, w + 2), np.uint8)
        for at in [(x, y) for x in range(0, w, 20) for y in (0, h - 1)] + [(x, y) for y in range(0, h, 20) for x in (0, w - 1)]:
            if mask[at[1] + 1, at[0] + 1] == 0:
                cv2.floodFill(part.copy(), mask, at, 0, (3, 3, 3), (3, 3, 3), cv2.FLOODFILL_MASK_ONLY | (255 << 8))
        solid = np.where(mask[1:-1, 1:-1] > 0, 0, 255).astype(np.uint8)
        solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        _, labels, stats, _ = cv2.connectedComponentsWithStats(solid)
        solid = np.where(labels == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
        full = cut_out(part, cv2.GaussianBlur(cv2.erode(solid, np.ones((3, 3), np.uint8)), (3, 3), 0) / 255.0)
        ys, xs = np.nonzero(solid)
        full = full[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = 230 / max(full.shape[:2])
        save("gear_" + name, cv2.resize(full, None, fx=k, fy=k, interpolation=cv2.INTER_AREA))
    room = cv2.resize(reference("slide_workshop"), (1600, 900), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "slide_room.jpg"), room, [cv2.IMWRITE_JPEG_QUALITY, 88])


def hugs():
    """The hug game: twenty round medals (hug_icons.jpg), three cards of ice (hug_cards.jpg), the card of the game."""
    art = cv2.resize(reference("hug_icons"), (2304, 1728), interpolation=cv2.INTER_CUBIC)  # the numbers below are for this size
    k, size, r = 2304 / 2000, 208, 186
    names = "orbit boomerang fish cloud fire hedgehog bubble ball drone accordion cocoa rocket speed heart magnet strong quick big coins hug".split()
    for i, name in enumerate(names):
        x, y = round((271 + i % 5 * 364.5) * k), round((248 + i // 5 * 338.7) * k)
        part = art[y - r:y + r, x - r:x + r]
        far = np.abs(part.astype(int) - np.array([236, 230, 226])).sum(axis=2)
        mask = (far > 40).astype(np.uint8)
        shapes, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        mask[:] = 0
        cv2.drawContours(mask, [cv2.convexHull(max(shapes, key=cv2.contourArea))], -1, 1, -1)
        ys, xs = np.mgrid[0:2 * r, 0:2 * r]
        mask *= (np.hypot(xs - r, (ys - r) * 1.0) < 178).astype(np.uint8)  # without the shadow under it
        mask = cv2.erode(mask, np.ones((7, 7), np.uint8))
        save("hugs_" + name, np.dstack([cv2.resize(part, (size, size), interpolation=cv2.INTER_AREA),
                                        (cv2.resize(mask.astype(np.float32), (size, size), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)]))
    art = reference("hug_cards")
    k = 2576 / 2000
    for name, x in (("blue", 258), ("violet", 775), ("gold", 1292)):
        box = [round(v * k) for v in (x - 14, 222, x + 462, 930)]
        part = art[box[1]:box[3], box[0]:box[2]]
        h, w = part.shape[:2]
        n = 2
        big = cv2.resize(part, None, fx=n, fy=n, interpolation=cv2.INTER_CUBIC)
        # surely the card: its body and the snow on it; surely not: outside of a frame round it. The line between is found by the picture itself.
        sure = np.full((h, w), cv2.GC_BGD, np.uint8)
        at = lambda x_, y_: (round((x_ + 14) * k), round((y_ - 222) * k))
        cv2.fillPoly(sure, [np.array([at(-4, 262), at(20, 236), at(60, 228), at(400, 228), at(436, 240), at(454, 270), at(450, 345), at(444, 890), at(452, 918), at(-4, 918), at(6, 890), at(8, 340), at(-3, 335)])], cv2.GC_PR_BGD)
        cv2.fillPoly(sure, [np.array([at(14, 270), at(40, 246), at(410, 246), at(436, 268), at(436, 325), at(430, 330), at(430, 895), at(20, 895), at(20, 335), at(12, 325)])], cv2.GC_FGD)
        a, b = np.zeros((1, 65)), np.zeros((1, 65))
        cv2.grabCut(part, sure, None, a, b, 4, cv2.GC_INIT_WITH_MASK)
        mask = ((sure == 1) | (sure == 3)).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
        mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2.2)
        mask = np.clip((mask - 0.45) * 6, 0, 1)
        out = np.dstack([part, (mask * 255).astype(np.uint8)])
        save("hugs_card_" + name, cv2.resize(out, (340, round(340 * h / w)), interpolation=cv2.INTER_AREA))
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    art = reference("hug_scene")
    tall = 960
    wide = tall * w // h
    left = 1270 - wide // 2
    picture = cv2.resize(art[380:380 + tall, left:left + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_hugs.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    art = reference("hug_lands")  # the six lands on their cards
    for i, name in enumerate("meadow fair candy beach room moon".split()):
        x, y = round((i % 3) * 669 * k), round((i // 3) * 567 * k)
        part = art[y + 6:y + 706, x + 8:x + 840]
        save_jpg = cv2.resize(part, (380, 320), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(OUT, "hugs_land_%s.jpg" % name), save_jpg, [cv2.IMWRITE_JPEG_QUALITY, 90])
    hugs_chests()


def hero():
    """The superheroes: thirty round medals (hero_icons.jpg) and the card of the game."""
    art = reference("hero_icons")
    names = ("cape rope slide wings wave shoe paw jet bat portal up down glove knot frost bees water bolt snowball rocket boomerang crystal beetle bubble "
             "kitten flame ring fish masked cave").split()
    ready = ("cape", "rope", "slide", "down", "glove", "knot", "frost", "fish", "wave", "bees", "water", "kitten", "flame", "masked", "beetle", "up", "cave", "shoe", "paw", "jet", "bat", "portal", "bolt", "snowball", "rocket", "boomerang", "crystal")  # the rest is not needed yet
    r = 150
    for i, name in enumerate(names):
        if name not in ready:
            continue
        x, y = round((278 + i % 6 * 331.3) * 1.0416), round((226 + i // 6 * 302.3) * 1.0416)
        part = art[y - r:y + r, x - r:x + r]
        ys, xs = np.mgrid[0:2 * r, 0:2 * r]
        mask = np.clip(145.5 - np.hypot(xs - r, ys - r), 0, 1).astype(np.float32)
        save("hero_" + name, np.dstack([cv2.resize(part, (208, 208), interpolation=cv2.INTER_AREA), (cv2.resize(mask, (208, 208), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)]))
    x, y, r = round((278 + 3 * 331.3) * 1.0416), round((226 + 302.3) * 1.0416), 104  # only the whirl of the portal, soft at its edge
    part = cv2.resize(art[y - r:y + r, x - r:x + r], (256, 256), interpolation=cv2.INTER_AREA).astype(np.float32)
    ys, xs = np.mgrid[0:256, 0:256]
    far = np.hypot(xs - 127.5, ys - 127.5) / 128
    save("hero_swirl", np.dstack([part, 255 * np.clip((1.0 - far) / 0.22, 0, 1)]).astype(np.uint8))
    art = reference("hero_base")  # the picture on the great screen of the base
    k = art.shape[1] / 2576
    cv2.imwrite(os.path.join(OUT, "hero_screen.jpg"), cv2.resize(art[round(272 * k):round(628 * k), round(966 * k):round(1766 * k)], (1024, 456), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    art = reference("robot_icons")
    big = art.shape[1] / 2000
    r = round(150 * big)
    names = "spider gorilla rhino shark tiger jet truck tank submarine bike shift rocket fist crystal mech".split()
    for i, name in enumerate(names):
        if name not in ("spider", "jet", "gorilla", "truck", "rhino", "tank", "shark", "tiger", "bike", "fist", "shift", "rocket", "crystal", "mech"):  # the others wait for their robots
            continue
        x, y = round((271 + i % 5 * 364.5) * big), round((284, 732, 1202)[i // 5] * big)
        part = art[y - r:y + r, x - r:x + r]
        ys, xs = np.mgrid[0:2 * r, 0:2 * r]
        mask = np.clip(r - 1.5 * big - np.hypot(xs - r, ys - r), 0, 1).astype(np.float32)
        save("robot_" + name, np.dstack([cv2.resize(part, (208, 208), interpolation=cv2.INTER_AREA), (cv2.resize(mask, (208, 208), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)]))
    # the charge and the stamp of the rhino: its head and its hoof from the picture of the robots, in the same ring of ice
    sheet_ = reference("robot_four")
    k = sheet_.shape[1] / 4 / 645
    ring = cv2.imread(os.path.join(OUT, "hero_up.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    size = ring.shape[0]
    ys, xs = np.mgrid[0:size, 0:size].astype(np.float32)
    far = np.hypot(xs - size / 2, ys - size * 0.49) / (size / 2)
    inner = np.clip((0.70 - far) * size / 2, 0, 1)[..., None]
    ice = np.dstack([255 - far * 4, 247 - far * 22, 232 - far * 50])
    for name, (x, y, half) in {"charge": (168, 372, 168), "stamp": (362, 560, 112)}.items():
        part = sheet_[round((y - half) * k):round((y + half) * k), round(645 * k + (x - half) * k):round(645 * k + (x + half) * k)].astype(np.float32)
        picture = ice * np.clip(cv2.resize(part, (size, size), interpolation=cv2.INTER_AREA) / np.array([222, 218, 214], np.float32), 0, 1)
        picture = np.ascontiguousarray(picture.astype(np.float32))
        if name == "stamp":  # the ground shakes
            for a in (-2.75, -2.35, -0.8, -0.4):
                p, q = ((int((size / 2 + np.cos(a) * size * d) * 16), int((size * 0.66 + np.sin(a) * size * d * 0.8) * 16)) for d in (0.235, 0.315))
                cv2.line(picture, p, q, (40, 120, 250), 7, cv2.LINE_AA, 4)
        icon = ring.copy()
        icon[..., :3] = ring[..., :3] * (1 - inner) + picture * inner
        save("robot_" + name, np.clip(icon, 0, 255).astype(np.uint8))
    # the hovercraft has a picture of its own; the teeth, the fan and the leap of the shark come from its sheet
    art = reference("robot_hovercraft_icon")
    k = art.shape[1] / 500
    r = round(186 * k)
    x, y = round(252 * k), round(252 * k)
    ys, xs = np.mgrid[0:2 * r, 0:2 * r]
    mask = np.clip(r - 1.5 * k - np.hypot(xs - r, ys - r), 0, 1).astype(np.float32)
    save("robot_hovercraft", np.dstack([cv2.resize(art[y - r:y + r, x - r:x + r], (208, 208), interpolation=cv2.INTER_AREA), (cv2.resize(mask, (208, 208), interpolation=cv2.INTER_AREA) * 255).astype(np.uint8)]))
    sheet_ = reference("robot_shark")
    k = sheet_.shape[1] / 1300
    for name, (x, y, half, turn) in {"bite": (108, 215, 84, 0), "cushion": (1202, 126, 68, 0), "breach": (222, 186, 226, 38)}.items():
        whole = np.full((round(2 * half * k), round(2 * half * k), 3), (222, 218, 214), np.float32)
        y0, x0, n = round((y - half) * k), round((x - half) * k), len(whole)
        a0, b0, a1, b1 = max(0, -y0), max(0, -x0), min(n, round(360 * k) - y0), min(n, (round(430 * k) if x < 430 else sheet_.shape[1]) - x0)
        whole[a0:a1, b0:b1] = sheet_[y0 + a0:y0 + a1, x0 + b0:x0 + b1]
        if turn:
            whole = cv2.warpAffine(whole, cv2.getRotationMatrix2D((n / 2, n / 2), -turn, 1.0), (n, n), flags=cv2.INTER_LINEAR, borderValue=(222, 218, 214))
        picture = ice * np.clip(cv2.resize(whole, (size, size), interpolation=cv2.INTER_AREA) / np.array([222, 218, 214], np.float32), 0, 1)
        icon = ring.copy()
        icon[..., :3] = ring[..., :3] * (1 - inner) + picture * inner
        save("robot_" + name, np.clip(icon, 0, 255).astype(np.uint8))
    # the tiger: its leap and the somersault of the motorcycle from the picture of the robots, its blades are drawn
    sheet_ = reference("robot_four")
    k = sheet_.shape[1] / 4 / 489
    for name, (y0, x, y, half, turn) in {"pounce": (0, 245, 290, 250, 28), "flip": (551, 250, 282, 250, 42)}.items():
        panel_ = sheet_[round(y0 * k) + 6:round((y0 + 545) * k) - 6, round(3 * 489 * k) + 10:].astype(np.float32)
        n = round(2 * half * k)
        move = np.float32([[1, 0, n / 2 - x * k], [0, 1, n / 2 - y * k]])
        whole = cv2.warpAffine(panel_, move, (n, n), borderValue=(222, 218, 214))
        whole = cv2.warpAffine(whole, cv2.getRotationMatrix2D((n / 2, n / 2), -turn, 0.92), (n, n), flags=cv2.INTER_LINEAR, borderValue=(222, 218, 214))
        picture = ice * np.clip(cv2.resize(whole, (size, size), interpolation=cv2.INTER_AREA) / np.array([222, 218, 214], np.float32), 0, 1)
        icon = ring.copy()
        icon[..., :3] = ring[..., :3] * (1 - inner) + picture * inner
        save("robot_" + name, np.clip(icon, 0, 255).astype(np.uint8))
    for name in ("blades", "slash", "sword", "beam"):
        big_ = 4
        m = size * big_
        picture = cv2.resize(ice.astype(np.float32), (m, m))
        def shape(points, color, grow=0):
            pts = (np.array(points) * m).round().astype(np.int32)
            if grow:
                cv2.polylines(picture, [pts], True, (28, 84, 205), grow * big_, cv2.LINE_AA)
            cv2.fillPoly(picture, [pts], color, cv2.LINE_AA)
        def crescent(cx, cy, r, fat, a0, a1, color, grow=0):
            out_ = [(cx + r * np.cos(a), cy + r * np.sin(a)) for a in np.linspace(a0, a1, 40)]
            in_ = [(cx + (r - fat * np.sin((a - a0) / (a1 - a0) * np.pi)) * np.cos(a), cy + (r - fat * np.sin((a - a0) / (a1 - a0) * np.pi)) * np.sin(a)) for a in np.linspace(a1, a0, 40)]
            shape(out_ + in_, color, grow)
        if name == "sword":  # of the mech
            for r_, color, grow in ((0.085, (70, 165, 255), 6), (0.04, (215, 245, 255), 0)):
                shape([(0.36 - r_ * 0.7, 0.64 - r_ * 0.7), (0.70 - r_ * 0.7, 0.24 - r_ * 0.1), (0.76, 0.22), (0.76 - r_ * 0.0, 0.28 + r_ * 0.2), (0.36 + r_ * 0.7, 0.64 + r_ * 0.7)], color, grow)
            shape([(0.27, 0.53), (0.33, 0.50), (0.49, 0.67), (0.46, 0.73)], (46, 130, 250), 5)
            shape([(0.34, 0.60), (0.40, 0.66), (0.29, 0.77), (0.23, 0.71)], (90, 78, 66), 5)
        elif name == "beam":  # out of its chest
            for r_, color, grow in ((0.15, (70, 165, 255), 6), (0.08, (190, 236, 255), 0)):
                shape([(0.30 - r_ * 0.35, 0.70 - r_ * 0.35), (0.66 - r_ * 0.8, 0.30 - r_ * 0.8), (0.70 + r_ * 0.8, 0.34 + r_ * 0.8), (0.30 + r_ * 0.35, 0.70 + r_ * 0.35)], color, grow)
            points = [(0.68 + (0.21 if k % 2 == 0 else 0.11) * np.cos(k * np.pi / 8), 0.32 + (0.21 if k % 2 == 0 else 0.11) * np.sin(k * np.pi / 8)) for k in range(16)]
            shape(points, (80, 205, 255), 5)
            shape([(0.68 + 0.08 * np.cos(k * np.pi / 8), 0.32 + 0.08 * np.sin(k * np.pi / 8)) for k in range(16)], (255, 255, 255))
            shape([(0.28 + 0.10 * np.cos(k * np.pi / 8), 0.72 + 0.10 * np.sin(k * np.pi / 8)) for k in range(16)], (60, 66, 220), 5)
            shape([(0.28 + 0.05 * np.cos(k * np.pi / 8), 0.72 + 0.05 * np.sin(k * np.pi / 8)) for k in range(16)], (205, 242, 255))
        elif name == "slash":
            for color, fat, r, grow in (((70, 165, 255), 0.17, 0.30, 5), ((185, 235, 255), 0.09, 0.285, 0)):
                crescent(0.44, 0.60, r, fat, -2.35, 0.45, color, grow)
        else:
            for dx, dy in ((-0.15, -0.09), (0.0, 0.0), (0.15, 0.09)):
                x, y = 0.5 + dx, 0.5 + dy
                blade_ = [(x - 0.13, y + 0.17), (x - 0.06, y + 0.17), (x + 0.15, y - 0.15), (x + 0.16, y - 0.20), (x + 0.05, y - 0.12)]
                shape(blade_, (70, 165, 255), 5)
                shape([(x - 0.085, y + 0.15), (x - 0.06, y + 0.15), (x + 0.14, y - 0.155), (x + 0.10, y - 0.13)], (205, 240, 255))
        picture = cv2.resize(picture, (size, size), interpolation=cv2.INTER_AREA)
        icon = ring.copy()
        icon[..., :3] = ring[..., :3] * (1 - inner) + picture * inner
        save("robot_" + name, np.clip(icon, 0, 255).astype(np.uint8))
    cards = [cv2.imread(os.path.join(OUT, "game_%s.jpg" % name)) for name in ("slide", "battle", "fishing")]
    frame = np.median(cards, axis=0)
    h, w = frame.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = (np.maximum(np.abs(v - (n - 1) / 2) - (n / 2 - 62.5), 0) for v, n in ((xs, w), (ys, h)))
    a = np.clip(60 - np.hypot(dx, dy) + 0.5, 0, 1)[..., None]
    art = reference("hero_scene")
    tall = 1080
    wide = tall * w // h
    left = 1090 - wide // 2
    picture = cv2.resize(art[330:330 + tall, left:left + wide], (w, h), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(OUT, "game_hero.jpg"), (frame * (1 - a) + picture * a).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])


def hugs_chests():
    """Two chests of the hug game, shut and open (hug_things.jpg). There is no open golden one in the picture: it is the wooden one in other colours."""
    art = reference("hug_things")
    k = art.shape[1] / 2048
    pictures = {}
    for name, box in (("chest", (104, 788, 440, 1118)), ("chest_open", (606, 784, 942, 1114)), ("gold", (1112, 804, 1448, 1118))):
        x0, y0, x1, y1 = [round(v * k) for v in box]
        part = art[y0:y1, x0:x1]
        h, w = part.shape[:2]
        flat = np.abs(part.astype(int) - np.median(np.concatenate([part[:6].reshape(-1, 3), part[-3:].reshape(-1, 3)]), axis=0)).sum(axis=2)
        grey = part.max(axis=2).astype(int) - part.min(axis=2)
        shadow = (grey < 26) & (part.min(axis=2) > 150)  # the soft shadow on the paper
        mask = ((flat > 105) & ~shadow).astype(np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        shapes, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        mask[:] = 0
        cv2.drawContours(mask, [max(shapes, key=cv2.contourArea)], -1, 1, -1)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        mask = np.clip((cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.6) - 0.55) * 4, 0, 1)
        pictures[name] = np.dstack([part, (mask * 255).astype(np.uint8)])
    hsv = cv2.cvtColor(pictures["chest_open"][:, :, :3], cv2.COLOR_BGR2HSV).astype(int)
    hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    h, w = hue.shape
    heap = np.zeros((h, w), np.uint8)  # the coins and their glow stay as they are
    cv2.fillPoly(heap, [(np.array([(0.13, 0.52), (0.2, 0.42), (0.31, 0.37), (0.45, 0.35), (0.6, 0.38), (0.71, 0.45), (0.76, 0.54), (0.6, 0.57), (0.5, 0.63), (0.4, 0.61), (0.3, 0.59)]) * (w, h)).astype(np.int32)], 1)
    wood = (sat > 70) & (heap == 0)
    steel = (sat <= 70) & (val < 215) & (heap == 0)
    hsv[..., 0] = np.where(wood, 113, np.where(steel, 22, hue))
    hsv[..., 1] = np.where(wood, np.clip(sat * 1.05, 0, 215), np.where(steel, 190, sat))
    hsv[..., 2] = np.where(wood, np.clip(val * 0.95, 0, 255), np.where(steel, np.clip(val * 1.45, 0, 255), val))
    soft = cv2.GaussianBlur(heap.astype(np.float32), (0, 0), 5)[..., None]
    blue = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR) * (1 - soft) + pictures["chest_open"][:, :, :3] * soft
    pictures["gold_open"] = np.dstack([blue.astype(np.uint8), pictures["chest_open"][:, :, 3]])
    for name, picture in pictures.items():
        save("hugs_box_" + name, cv2.resize(picture, (336, round(336 * picture.shape[0] / picture.shape[1])), interpolation=cv2.INTER_AREA))


if __name__ == "__main__":
    if sys.argv[1:] in (["hugs"], ["hero"], ["house"], ["ice"], ["battle"], ["medals"], ["gadgets"], ["race"], ["floe"], ["football"], ["kart"], ["sea"], ["yard"], ["factory"], ["flock"], ["site"], ["trail"], ["career"], ["looks"], ["balloons"], ["season"], ["battle_season"], ["slide"]):
        {"hugs": hugs, "hero": hero, "house": house_buttons, "ice": ice, "battle": battle_pictures, "medals": medals, "gadgets": gadgets, "race": race, "floe": floe, "football": football, "kart": kart, "sea": sea, "yard": yard, "factory": factory, "trail": trail, "flock": flock, "site": site, "career": career, "looks": looks, "balloons": balloons, "season": season, "battle_season": battle_season, "slide": slide}[sys.argv[1]]()
        sys.exit()
    battle_pictures()
    medals()
    gadgets()
    TOOLS = {"hand": (527, 850, 738, 1075), "sponge": (772, 850, 984, 1075), "brush": (1017, 850, 1229, 1075), "fish": (1261, 850, 1473, 1075)}
    for tool, box in TOOLS.items():
        save("button_" + tool, cut(box, 220))
    save("button_gear", cut((1775, 53, 1941, 234), 180))
    ICONS = {"hand": (583, 906, 687, 1016), "sponge": (820, 910, 946, 1014), "brush": (1062, 904, 1184, 1018), "fish": (1306, 902, 1428, 1016)}
    for tool, box in ICONS.items():
        icon = cut(box, 200, 0.18, 4)
        save("tool_" + tool, icon)
        save("wish_" + tool, wish(icon))
    save("button_egg", cut((1558, 672, 1944, 1080), 360))
    save("coin", cut((61, 56, 241, 243), 128, 0.46, 2))
    save("coin_bar", empty((61, 57, 527, 243), (252, 102, 470, 188), 460, 0.40))
    plain = empty((1775, 53, 1941, 234), (1803, 96, 1909, 192), 180)
    save("button_back", symbol(plain, lines([[(70, 56), (32, 56)], [(47, 42), (31, 56), (47, 70)]], [False, False])))
    save("button_home", symbol(plain, lines([[(50, 38), (72, 56), (66, 56), (66, 72), (34, 72), (34, 56), (28, 56)]], [True], True)))
    star = [(50 + r * np.sin(k * np.pi / 5), 57 - 0.92 * r * np.cos(k * np.pi / 5)) for k in range(10) for r in [31 if k % 2 == 0 else 14.5]]
    gold = symbol(plain, lines([star], [True], True))
    canvas = np.zeros((*plain.shape[:2], 4), np.uint8)
    lines([[(50 + (x - 50) * 0.86, 56 + (y - 56) * 0.86) for x, y in star]], [True], True)(canvas, 9, (46, 200, 255, 255))
    m = canvas[..., 3:] / 255
    gold[..., :3] = gold[..., :3] * (1 - m) + canvas[..., :3] * m
    save("button_star", gold)
    art = cv2.imread(os.path.join(ROOT, "build/slide_art.png"), cv2.IMREAD_UNCHANGED)  # from tools/portraits.gd too
    x, y, w, h = cv2.boundingRect((art[..., 3] > 8).astype(np.uint8))
    art = cv2.resize(art[y:y + h, x:x + w], (int(228), round(228 * h / w)), interpolation=cv2.INTER_AREA)
    save("task_slide", cv2.resize(art, None, fx=0.8, fy=0.8, interpolation=cv2.INTER_AREA).astype(np.uint8))
    save("button_powers", on_button(plain, cv2.imread(os.path.join(OUT, "shop_turbo.png"), cv2.IMREAD_UNCHANGED), 170))  # from tools/shop_pictures.gd
    ice()
    race()
    house_buttons()
    app_icon()
