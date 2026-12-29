"""Builds the penguins (assets/models/penguin_*.glb) and penguins.json. Run through tools/blender/build.sh; only some of them:
tools/blender/build.sh "penguins.py kaniek king". The common skeleton is in penguin_base.py, the penguins in species/. Every penguin
built gets its light twin too (light.py)."""
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from light import light  # noqa: E402
from penguin_base import build, data  # noqa: E402
from shapes import OUT  # noqa: E402

SPECIES = {}
for family in ("kaniek", "classic", "colorful", "dressed", "special", "king",
               "faces", "heroes", "wild", "matter", "friends", "forest", "heaven", "night", "buddies", "ladies", "silly", "champions", "champions_2", "mechanic"):
    SPECIES.update(importlib.import_module("species." + family).SPECIES)

for name in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SPECIES:
    build(name, SPECIES[name])
    light(name)
with open(os.path.join(OUT, "penguins.json"), "w") as out:
    json.dump({name: data(s) for name, s in SPECIES.items()}, out, indent=1)
