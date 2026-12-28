"""What a penguin needs for its victory dances (scripts/world/tricks/dance_gear.gd): assets/models/dance/<name>.glb.
tools/blender/build.sh dance_props.py, only some: "dance_props.py fish_guitar"."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shapes  # noqa: E402
from battle_props import ball, dye, look, lumpy, made, mix, rope, slab, smooth, stick  # noqa: E402

ICE, DEEP, PALE, LINE = "#8fd0e8", "#4f9fca", "#e6f8ff", "#2f6f9c"


def fish_guitar():
    """A frozen fish, 1.2 m long: the strings run from its belly out of its mouth, over the neck, to a small tail with pegs. The neck goes to +X,
    the strings look to -Y (= +Z in the game); the origin is the middle of the belly, on the back side, where it leans against the penguin."""
    y = -0.075
    parts = []

    def scales(p, n, c):
        c = mix(mix(c, PALE, 0.75 * smooth(0.02, -0.16, p.z)), DEEP, 0.55 * smooth(0.06, 0.17, p.z))
        arcs = max(0.0, math.sin(34 * p.x + 5 * math.cos(30 * p.z))) ** 6 * (p.x < 0.10) * (abs(p.z) < 0.13)
        return mix(mix(c, LINE, 0.35 * arcs), "#ffffff", 0.5 * smooth(0.55, 0.95, n.z))
    # pointed at the mouth, thin before the tail
    body = ball((0, 0, 0), (0.36, 0.085, 0.185), ICE, "shine", 18, 12)
    for v in body.data.vertices:
        t = v.co.x / 0.36
        v.co.z *= 1.0 - 0.28 * max(0.0, -t) ** 1.5 - 0.10 * max(0.0, t)
        v.co.y += y
    parts.append(dye(body, scales))
    fin = lambda p, n, c: mix(mix(c, PALE, 0.45 * abs(math.sin(60 * p.x + 25 * p.z)) ** 3), LINE, 0.25 * max(0.0, -n.z))  # noqa: E731
    parts.append(dye(slab([(-0.30, 0.03), (-0.40, 0.05), (-0.55, 0.19), (-0.60, 0.17), (-0.525, 0.0), (-0.60, -0.17), (-0.55, -0.19), (-0.40, -0.05), (-0.30, -0.03)],
                          y - 0.022, y + 0.022, "#6dbbdc", "shine", bevel=0.012), fin))
    parts.append(dye(slab([(-0.16, 0.15), (0.12, 0.17), (0.06, 0.25), (-0.08, 0.28), (-0.17, 0.25)], y - 0.018, y + 0.018, "#6dbbdc", "shine", bevel=0.010), fin))
    parts.append(dye(slab([(-0.06, -0.15), (-0.13, -0.27), (-0.03, -0.26), (0.05, -0.15)], y - 0.018, y + 0.018, "#6dbbdc", "shine", bevel=0.010), fin))
    parts.append(dye(slab([(0.10, -0.13), (0.03, -0.22), (0.12, -0.21), (0.17, -0.12)], y - 0.018, y + 0.018, "#6dbbdc", "shine", bevel=0.010), fin))
    # the face: an eye above, gills, a wide open mouth
    front = y - 0.085
    parts.append(ball((0.215, front + 0.028, 0.055), (0.048, 0.026, 0.048), "#ffffff", "shine", 12, 7))
    parts.append(ball((0.222, front + 0.008, 0.056), (0.028, 0.014, 0.030), "#1f3348", "shine", 9, 6))
    parts.append(ball((0.213, front - 0.003, 0.067), (0.010, 0.006, 0.010), "#ffffff", "shine", 6, 4))
    parts.append(rope([(0.125, front + 0.020, 0.10), (0.095, front + 0.008, 0.04), (0.095, front + 0.008, -0.03), (0.125, front + 0.022, -0.09)], 0.009, LINE, "shine", around=6))
    parts.append(ball((0.345, y, 0.0), (0.045, 0.062, 0.062), "#b9e6f5", "shine", 12, 8))
    # the neck with frets, and the pegs on the small tail
    neck = stick((0.33, y, 0), (0.74, y, 0), 0.036, "#cfeefa", "shine", around=10, end=0.030)
    parts.append(dye(neck, lambda p, n, c: mix(c, LINE, 0.55 * (abs(((p.x - 0.36) % 0.062) - 0.031) > 0.026))))
    parts.append(dye(slab([(0.72, 0.03), (0.78, 0.045), (0.90, 0.135), (0.935, 0.12), (0.885, 0.0), (0.935, -0.12), (0.90, -0.135), (0.78, -0.045), (0.72, -0.03)],
                          y - 0.020, y + 0.020, "#6dbbdc", "shine", bevel=0.010), fin))
    parts += [ball((x, y - 0.026, s * z), (0.014, 0.014, 0.014), "#ffffff", "shine", 6, 4) for x, z in ((0.80, 0.036), (0.85, 0.062)) for s in (-1, 1)]
    for k in (-1, 0, 1):  # strings in the air above the belly
        parts.append(stick((-0.17, front - 0.012, k * 0.022), (0.37, front - 0.006, k * 0.016), 0.0045, "#ffffff", "shine", around=4))
        parts.append(stick((0.37, front - 0.006, k * 0.016), (0.80, y - 0.030, k * 0.015), 0.0045, "#ffffff", "shine", around=4))
    parts.append(stick((-0.17, front, -0.055), (-0.17, front, 0.055), 0.015, LINE, "shine", around=7))
    made("Guitar", parts)


def snowball():
    """Radius 0.15 m, the origin in the middle."""
    made("Ball", [lumpy(0.15, 14, 10, 5, 0.09)])


if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(os.path.join(shapes.OUT, "dance"), exist_ok=True)
    for piece in (fish_guitar, snowball):
        if not names or piece.__name__ in names:
            shapes.reset()
            piece()
            shapes.export("dance/" + piece.__name__)
