"""Signs on the banks of the belly slide (assets/models/slide_bob.glb): TurnRight and TurnLeft, a board with two big arrows on two posts, for the outer
side of a turn. Blender axes: Z up, the penguin comes from -Y and sees the front (-Y). Usage: tools/blender/build.sh slide_bob.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from site_clay import SNOW, Clay, made, reset  # noqa: E402


def board(name, way):
    c = Clay()
    for x in (-0.62, 0.62):
        c.box((x, 0.10, 0.35), (0.16, 0.16, 1.1), "#a9683c", 0.03)
    c.box((0, 0, 1.12), (2.0, 0.16, 0.98), "#ffffff", 0.07)
    c.box((0, -0.05, 1.12), (1.84, 0.12, 0.82), "#ef5148", 0.05)
    for k in (-0.42, 0.40):
        for side in (-1, 1):
            tip, back, thick = 0.26, -0.18, 0.24
            pts = [(tip, 0.0), (back + 0.06, side * 0.31), (back - thick + 0.06, side * 0.31), (tip - thick, 0.0)]
            c.face([(way * (k + x), -0.125, 1.12 + z) for x, z in pts], "#fff8e6", out=(0, -1, 0))
    c.box((0, 0.02, 1.68), (2.08, 0.32, 0.18), SNOW, 0.07)
    made(name, [c.part()])


reset()
board("TurnRight", 1)
board("TurnLeft", -1)
shapes.export("slide_bob")
