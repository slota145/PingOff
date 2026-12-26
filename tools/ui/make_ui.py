"""Cuts the buttons and tool icons out of the author's mockup (docs/references/ui_game.jpg) into assets/ui/,
and makes the app icon from docs/references/icon.jpg. Needs Pillow, numpy, opencv-python-headless.
Usage: python3 tools/ui/make_ui.py, or only the buttons of the ice house: python3 tools/ui/make_ui.py house"""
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


if __name__ == "__main__":
    if sys.argv[1:] == ["house"]:
        house_buttons()
        sys.exit()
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
    face = cv2.imread(os.path.join(OUT, "penguin_kaniek.png"), cv2.IMREAD_UNCHANGED)  # from tools/portraits.gd
    face = cv2.resize(face, None, fx=0.52, fy=0.52, interpolation=cv2.INTER_AREA)
    album = plain.astype(float)
    y, x = 48, (album.shape[1] - face.shape[1]) // 2
    a = face[..., 3:] / 255
    part = album[y:y + face.shape[0], x:x + face.shape[1]]
    part[..., :3] = part[..., :3] * (1 - a) + face[..., :3] * a
    save("button_album", album.astype(np.uint8))
    art = cv2.imread(os.path.join(ROOT, "build/slide_art.png"), cv2.IMREAD_UNCHANGED)  # from tools/portraits.gd too
    x, y, w, h = cv2.boundingRect((art[..., 3] > 8).astype(np.uint8))
    art = cv2.resize(art[y:y + h, x:x + w], (int(228), round(228 * h / w)), interpolation=cv2.INTER_AREA)
    save("task_slide", cv2.resize(art, None, fx=0.8, fy=0.8, interpolation=cv2.INTER_AREA).astype(np.uint8))
    slide = cv2.resize(plain, None, fx=1.7, fy=1.7, interpolation=cv2.INTER_CUBIC).astype(float)
    mid_y, mid_x = int(slide.shape[0] * 0.55), slide.shape[1] // 2
    for k, (dy, long) in enumerate(((-34, 60), (4, 84), (42, 56))):  # wind behind the penguin
        for colour, thick in (((107, 72, 38, 255), 13), ((255, 255, 255, 255), 6)):
            layer = np.zeros(slide.shape, np.uint8)
            cv2.line(layer, (slide.shape[1] - 44 - long, mid_y + dy), (slide.shape[1] - 44, mid_y + dy), colour, thick, cv2.LINE_AA)
            m = layer[..., 3:] / 255
            slide[..., :3] = slide[..., :3] * (1 - m) + np.array(colour[:3]) * m
    y, x = mid_y - art.shape[0] // 2, mid_x - art.shape[1] // 2 - 8
    a = art[..., 3:] / 255
    part = slide[y:y + art.shape[0], x:x + art.shape[1]]
    part[..., :3] = part[..., :3] * (1 - a) + art[..., :3] * a
    save("button_slide", slide.astype(np.uint8))
    for name, file, tall in (("button_shop", "build/shop_art.png", 150), ("button_powers", "assets/ui/shop_turbo.png", 170), ("button_wear", "assets/ui/thing_tophat.png", 128)):  # from tools/shop_pictures.gd
        art = cv2.imread(os.path.join(ROOT, file), cv2.IMREAD_UNCHANGED)
        x, y, w, h = cv2.boundingRect((art[..., 3] > 8).astype(np.uint8))
        art = cv2.resize(art[y:y + h, x:x + w], (round(tall * w / h), tall), interpolation=cv2.INTER_AREA)
        shop = cv2.resize(plain, None, fx=1.4, fy=1.4, interpolation=cv2.INTER_CUBIC).astype(float)
        y, x = int(shop.shape[0] * 0.56) - art.shape[0] // 2, (shop.shape[1] - art.shape[1]) // 2
        a = art[..., 3:] / 255
        part = shop[y:y + art.shape[0], x:x + art.shape[1]]
        part[..., :3] = part[..., :3] * (1 - a) + art[..., :3] * a
        save(name, shop.astype(np.uint8))
    # the tasks of the day: a sheet of paper with ticks
    n = 4
    sheet = np.zeros((plain.shape[0] * n, plain.shape[1] * n, 4), np.uint8)
    cx, cy = plain.shape[1] * n // 2, int(plain.shape[0] * n * 0.56)
    w, h = int(plain.shape[1] * n * 0.21), int(plain.shape[0] * n * 0.25)
    for grow, colour in ((14, (107, 72, 38, 255)), (0, (250, 253, 255, 255))):
        cv2.rectangle(sheet, (cx - w - grow, cy - h - grow), (cx + w + grow, cy + h + grow), colour, -1)
    cv2.rectangle(sheet, (cx - w // 2, cy - h - 34), (cx + w // 2, cy - h + 22), (46, 154, 255, 255), -1)
    for i in range(3):
        y = cy - h + 62 + i * (2 * h - 70) // 3
        cv2.polylines(sheet, [np.array([(cx - w + 18, y + 6), (cx - w + 34, y + 24), (cx - w + 66, y - 16)])], False, (90, 190, 70, 255), 13, cv2.LINE_AA)
        cv2.line(sheet, (cx - w + 92, y + 6), (cx + w - 22, y + 6), (214, 190, 150, 255), 13, cv2.LINE_AA)
    sheet = cv2.resize(sheet, (plain.shape[1], plain.shape[0]), interpolation=cv2.INTER_AREA).astype(float)
    a = sheet[..., 3:] / 255
    daily = plain.astype(float)
    daily[..., :3] = daily[..., :3] * (1 - a) + sheet[..., :3] * a
    save("button_daily", daily.astype(np.uint8))
    # the map: islands in the sea, a dotted way and a red cross
    sheet = np.zeros((plain.shape[0] * n, plain.shape[1] * n, 4), np.uint8)
    w, h = int(plain.shape[1] * n * 0.27), int(plain.shape[0] * n * 0.21)
    fold = 26
    left, third = cx - w, 2 * w // 3
    shade = ((222, 196, 92, 255), (240, 216, 120, 255), (222, 196, 92, 255))
    for grow, inside in ((20, False), (0, True)):
        for i in range(3):
            x0, x1 = left + i * third, left + (i + 1) * third
            y0, y1 = (0, fold) if i % 2 == 0 else (fold, 0)
            page = np.array([(x0 - grow, cy - h + y0 - grow), (x1 + grow, cy - h + y1 - grow), (x1 + grow, cy + h + y1 + grow), (x0 - grow, cy + h + y0 + grow)])
            cv2.fillPoly(sheet, [page], shade[i] if inside else (225, 246, 255, 255), cv2.LINE_AA)
    for x, y, a_, b_ in ((-0.52, -0.25, 58, 40), (0.10, 0.42, 66, 42), (0.55, -0.30, 50, 36)):
        cv2.ellipse(sheet, (cx + int(x * w), cy + 12 + int(y * h)), (a_, b_), 0, 0, 360, (253, 250, 246, 255), -1, cv2.LINE_AA)
    for t in np.linspace(0.12, 0.88, 7):
        x = -0.52 * (1 - t) ** 2 + 2 * 0.15 * t * (1 - t) + 0.55 * t * t
        y = -0.25 * (1 - t) ** 2 + 2 * 1.0 * t * (1 - t) - 0.30 * t * t
        cv2.circle(sheet, (cx + int(x * w), cy + 12 + int(y * h)), 8, (46, 120, 255, 255), -1, cv2.LINE_AA)
    x, y = cx + int(0.55 * w), cy + 12 - int(0.30 * h)
    for s in (-1, 1):
        cv2.line(sheet, (x - 22, y - 20 * s), (x + 22, y + 20 * s), (66, 62, 236, 255), 14, cv2.LINE_AA)
    sheet = cv2.resize(sheet, (plain.shape[1], plain.shape[0]), interpolation=cv2.INTER_AREA).astype(float)
    a = sheet[..., 3:] / 255
    chart = plain.astype(float)
    chart[..., :3] = chart[..., :3] * (1 - a) + sheet[..., :3] * a
    save("button_map", chart.astype(np.uint8))
    house_buttons()
    app_icon()
