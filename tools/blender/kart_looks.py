"""What the player puts on his kart and where he does it (docs/references/kart_wheels.jpg, kart_spoilers.jpg, kart_workshop.jpg), all in assets/models/kart/:
wheel_<id>.glb (kart_wheels.py), tail_<id>.glb, what stands on the back of a kart (kart_tails.py), and shop.glb, the workshop in the igloo (kart_shop.py).
Usage: tools/blender/build.sh "kart_looks.py [wheel_donut tail_fish shop ...]"; pictures: tools/kart/looks_sheet.gd"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kart_shop  # noqa: E402
import kart_tails  # noqa: E402
import kart_wheels  # noqa: E402
from shapes import export, reset  # noqa: E402

THINGS = {"wheel_" + k: (kart_wheels.build, k) for k in kart_wheels.WHEELS} | {"tail_" + k: (kart_tails.build, k) for k in kart_tails.TAILS} | {"shop": (kart_shop.build, "shop")}

if __name__ == "__main__":
    for one in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []) or THINGS:
        reset()
        build, which = THINGS[one]
        build(which)
        export("kart/" + one)
        print("model kart/%s: %s" % (one, ", ".join("%s %d" % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in bpy.data.objects if o.type == "MESH")))
