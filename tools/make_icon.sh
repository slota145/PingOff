#!/usr/bin/env bash
# Renders the app icon in Blender and puts it on a blue background (needs Pillow). Changing it needs a BASE_LEVEL bump.
set -euo pipefail
cd "$(dirname "$0")/.."
blender --background --python-exit-code 1 --python tools/blender/icon.py >/dev/null
python3 - <<'PY'
from PIL import Image, ImageDraw

art = Image.open("assets/icon_front.png").convert("RGBA")
art = art.crop(art.getbbox())
back = Image.new("RGB", (512, 512))
draw = ImageDraw.Draw(back)
draw.rectangle((0, 0, 512, 512), fill=(22, 96, 190))
for r in range(380, 0, -2):
    k = r / 380
    near, far = (120, 222, 245), (22, 96, 190)
    draw.ellipse((256 - r, 256 - r, 256 + r, 256 + r), fill=tuple(round(a + (b - a) * k) for a, b in zip(near, far)))


def front(size, fill):
    out = Image.new("RGBA", (size, size))
    k = size * fill / max(art.size)
    small = art.resize((round(art.width * k), round(art.height * k)), Image.LANCZOS)
    out.alpha_composite(small, ((size - small.width) // 2, (size - small.height) // 2))
    return out


front(432, 0.62).save("assets/icon_front.png")  # Android cuts the edges: only the middle 2/3 is safe
back.resize((432, 432)).save("assets/icon_back.png")
icon = back.convert("RGBA")
icon.alpha_composite(front(512, 0.92))
icon.convert("RGB").save("assets/icon.png")
PY
