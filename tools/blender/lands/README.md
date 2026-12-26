# How to make a place of the big island

One place = `tools/blender/lands/<id>.py` (model, map) + `scripts/world/places/<id>.gd` (the fun). Pattern: `lighthouse`.
Read `tools/blender/place_base.py`, `scripts/world/place.gd`, `scripts/world/resident.gd` (steps) and `scripts/world/toys.gd` (examples of rides) first.

- Look: as close to the reference as possible (`docs/references/island_1.jpg` … `island_3.jpg`), chunky and rounded, details that
  a child notices. The player looks from the front and above (camera tilted 39 degrees down): the front, the top and the right silhouette matter.
- Size: things stand on an oval of 10.6 x 9 m (capes and necks to the neighbours come from `island_plan.py`), penguins are 1.0-1.7 m tall and up to 1.1 m wide. The attraction stands behind the middle (z from -3.6 to 0.5),
  free snow in front (z from 1 to 3.5), and a way for penguins to all gates: `build.sh` prints the map and says so.
- Budget: up to 25 000 triangles with the ground (it has 8 000, the fence 5 000). Low `around`/`rings` for small things. Few materials that are
  shining, smooth (roughness under 0.3) or see-through: all others are painted into one.
- Moving things are `land.part("Name", [...], pivot)`; the script finds them with `node("Name")`. Animate them in `_live()` (runs only when seen).
- The fun: a tap has to answer at once (`_tapped()`: something moves, sounds, sparkles) and penguins come within 2 seconds. A play takes 6-20 s,
  ends with `leave()`, and is funny and different from every other place. Different numbers at once are fine: `seats`.
  Penguins alone play too. Being called away at any moment has to be safe: the state lives in the steps or is checked against `users()` every frame.
- Sounds: `sound("clip")`, `loop("clip")` from `assets/sounds/`; loops play only while something is going on.
- Texts on the screen: none.
- `sin(PI)` is a little above 0: test the time, not `sin(...) > 0`.

```bash
tools/blender/build.sh "places.py <id>"                                          # model, one second
timeout 60 godot --headless --path . --import                                    # after every build
timeout 100 godot --headless --fixed-fps 30 --path . -s res://tests/test_places.gd -- <id>
tools/screenshot.sh build/shots pl 1280x720 "place_<id>"                         # build/shots/place_<id>*.png: look at them, compare with the reference
```
