"""What the models of "the last one on the floe" share (scripts/world/floe/). Every model is a file of its own, assets/models/floe/<name>.glb, with ONE
mesh and ONE material painted with vertex colours, so the phone draws all firs of a part of the island at once. The alpha of the colour
(assets/shaders/floe_paint.gdshader): 0 plain, up to 0.5 moves in the wind, TINT takes the colour of the thing in the game (containers, sweets), 0.8 to 1
shines by itself (materials whose name begins with "glow"). Blender axes: Z up, the front is -Y (in the game +Z), metres.
Sizes: FloeLayout.KINDS in scripts/world/floe/floe_layout.gd.
Usage: tools/blender/build.sh "floe_kit.py [name ...]" builds the plain things below; the other floe_*.py have their own."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, blob, export, reset  # noqa: E402
from slide_kit import M, SNOW, WOOD, finish, put, turned  # noqa: E402,F401

TINT = 0.65


def build(models):
    """models: {name: function that returns the finished mesh object}. Only the names after "--", or all."""
    os.makedirs(os.path.join(OUT, "floe"), exist_ok=True)
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in names or models:
        reset()
        obj = models[name]()
        obj.name = obj.data.name = name
        export("floe/" + name)


def tint_where(obj, test):
    """The points for which test(point) is true take the colour of the thing in the game: paint them white or light grey."""
    layer = obj.data.color_attributes.active_color
    for v in obj.data.vertices:
        if test(v.co):
            layer.data[v.index].color[3] = TINT
    return obj


def fir(tall, wide, floors):
    def make():
        green, light = ("fir", "#2f8a63"), ("firlight", "#58b184")
        parts = [turned([(0.26, 0.0), (0.20, 0.9)], ("trunk", "#8a5a3a"), 7)]
        for i in range(floors):
            t = i / floors
            low, r = 0.65 + t * (tall - 1.0), wide * (1 - 0.72 * t)
            high = low + (tall - 0.65) / floors * 1.35
            parts.append(turned([(r * 0.55, low + 0.10), (r, low), (0.02, high)], light if i % 2 else green, 11, 0.16, 5, phase=i))
            parts.append(turned([(r * 0.88, low + 0.10), (r * 0.52, low + (high - low) * 0.42), (0.0, high + 0.05)], SNOW, 11, 0.24, 5, phase=i))
        return finish("fir", parts, lambda p: 0.5 * max(0.0, p.z / tall - 0.3), dirt=0.15)
    return make


def heap():
    parts = [blob("a", (1.5, 1.35, 1.25), (0, 0, 0.12), M(SNOW), around=14, rings=8), blob("b", (0.95, 0.85, 0.8), (0.85, -0.45, 0.1), M(SNOW), around=12, rings=7),
             blob("c", (0.8, 0.75, 0.62), (-0.95, -0.5, 0.05), M(SNOW), around=12, rings=7)]
    obj = finish("heap", parts, dirt=0.25)
    for v in obj.data.vertices:
        v.co.z = max(v.co.z, -0.3)
    return obj


if __name__ == "__main__":
    build({"fir": fir(4.8, 1.55, 4), "fir_small": fir(2.8, 1.05, 3), "heap": heap})
