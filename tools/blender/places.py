"""Builds the places of the big island: assets/models/places/<name>.glb and .json, and the bridge between them.
tools/blender/build.sh places.py            all of them, or some: tools/blender/build.sh "places.py lighthouse bridge" """
import importlib
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import place_base as base  # noqa: E402
import shapes  # noqa: E402


def bridge(name="bridge", half=1.5):
    """Three (or five) metres of a bridge along x, with an arch; the game stretches it a little."""
    shapes.reset()
    wood, rope, snow = shapes.material("wood", "#9a6038", 0.85), shapes.material("rope", "#c9a87a", 0.95), shapes.material("snow", "#f6faff", 0.85)
    plank = shapes.material("plank", "#b8784a", 0.85)

    def y(x):
        return 0.42 * math.cos(x / half * math.pi / 2)
    count = round(half / 0.12)
    for i in range(count + 1):
        x = (half - 0.06) * (2 * i / count - 1)
        base.box((x, 0, y(x) - 0.05), (0.21, 1.5, 0.08), plank if i % 3 else wood, tilt=0.42 * math.pi / 2 / half * math.sin(x / half * math.pi / 2))
    for side in (-1, 1):
        shapes.tube("side", [(x, side * 0.68, y(x) - 0.13) for x in (-half, -half / 2, 0, half / 2, half)], 0.07, wood, around=6)
        tops = []
        for x in (-1.4, 0.0, 1.4) if half < 2 else (-2.4, -0.85, 0.85, 2.4):
            base.beam((x, side * 0.78, y(x) - 0.3), (x, side * 0.78, y(x) + 0.62), 0.10, wood, 8)
            shapes.blob("cap", (0.11, 0.11, 0.05), (x, side * 0.78, y(x) + 0.63), snow, around=8, rings=4)
            tops.append((x, side * 0.78, y(x) + 0.5))
        for a, b in zip(tops, tops[1:]):
            shapes.tube("rope", [(a[0] + (b[0] - a[0]) * t, a[1], a[2] + (b[2] - a[2]) * t - 0.6 * t * (1 - t)) for t in (0, 0.25, 0.5, 0.75, 1)], 0.032, rope, around=4, steps=1)
    import bpy
    base._bake(base.Land._join([o for o in bpy.data.objects if o.type == "MESH"], "Bridge"))
    shapes.export("places/" + name)


os.makedirs(os.path.join(shapes.OUT, "places"), exist_ok=True)
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else \
    ["bridge", "bridge_long"] + sorted(f[:-3] for f in os.listdir(os.path.join(HERE, "lands")) if f.endswith(".py"))
for name in names:
    if name.startswith("bridge"):
        bridge(name, 1.5 if name == "bridge" else 2.5)
    else:
        importlib.import_module("lands." + name).build()
