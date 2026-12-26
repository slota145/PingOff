"""Builds the penguins (assets/models/penguin_*.glb). Run through tools/blender/build.sh.

Every penguin has the same parts under the same names (Body, Head, EyeL, EyeR, HappyL, HappyR, Jaw, WingL, WingR, FootL, FootR),
so scripts/world/penguin.gd moves all of them, while shape, colours and extras differ per species.
Blender axes: Z up, the penguin looks towards -Y (which is +Z in Godot).
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import blob, export, join, lathe, material, painted, parent, reset, rgb  # noqa: E402

ORANGE = "#ff9a2e"
SPECIES = {
    # the round one with a scarf: the player's first penguin
    "kaniek": dict(body=(0.50, 0.46, 0.27), head=0.44, head_z=1.01, back="#3b3d4b", belly="#fdf6ea", face="#fffdf8",
                   beak=(0.120, 0.15, 0.065), wing=0.46, eye=0.092, scarf="#e8433f", tuft=True),
    # tall and proud, golden cheeks
    "emperor": dict(body=(0.47, 0.68, 0.20), head=0.33, head_z=1.42, back="#2c2e3a", belly="#fff6e2", face="#2c2e3a",
                    beak=(0.062, 0.25, 0.045), wing=0.62, eye=0.070, gold="#ffb52e"),
    # small, slim, with wild eyebrows
    "rockhopper": dict(body=(0.38, 0.43, 0.22), head=0.33, head_z=0.93, back="#3a4152", belly="#fdf6ea", face="#3a4152",
                       beak=(0.090, 0.16, 0.070), wing=0.40, eye=0.082, crest="#ffd531"),
    # a grey ball of fluff
    "chick": dict(body=(0.36, 0.32, 0.22), head=0.33, head_z=0.70, back="#a9b2c0", belly="#e3e6ea", face="#fffdf8",
                  beak=(0.060, 0.09, 0.045), wing=0.25, eye=0.080, cap="#41434f", tuft=True),
}


def ellipse(a, v, a0, v0, ra, rv, soft=0.10):
    d = np.sqrt(((a - a0) / ra) ** 2 + ((v - v0) / rv) ** 2)
    return np.clip((1.0 - d) / soft + 0.5, 0.0, 1.0)


def paint_body(s):
    def paint(a, v):
        c = np.ones(a.shape + (3,)) * rgb(s["back"])
        m = ellipse(a, v, 0.0, 0.46, 1.12, 0.50)[..., None]
        belly = np.ones_like(c) * rgb(s["belly"])
        if "gold" in s:  # golden glow under the chin
            glow = np.clip((v - 0.66) / 0.24, 0.0, 1.0)[..., None]
            belly = belly * (1 - glow) + np.array(rgb(s["gold"])) * glow
        return c * (1 - m) + belly * m
    return paint


def paint_head(s):
    def paint(a, v):
        c = np.ones(a.shape + (3,)) * rgb(s.get("cap", s["back"]))
        aa = np.abs(a)
        if s["face"] != s["back"]:
            m = np.maximum(ellipse(aa, v, 0.42, 0.50, 0.56, 0.21), ellipse(a, v, 0.0, 0.32, 0.92, 0.25))[..., None]
            c = c * (1 - m) + np.array(rgb(s["face"])) * m
            blush = ellipse(aa, v, 0.86, 0.40, 0.17, 0.055, 0.7)[..., None] * 0.75
            c = c * (1 - blush) + np.array(rgb("#ff9fae")) * blush
        else:
            m = ellipse(a, v, 0.0, 0.05, 1.0, 0.23)[..., None]
            c = c * (1 - m) + np.array(rgb(s.get("gold", s["belly"]))) * m
        if "gold" in s:
            m = ellipse(aa, v, 1.30, 0.42, 0.34, 0.17)[..., None]
            c = c * (1 - m) + np.array(rgb(s["gold"])) * m
        return c
    return paint


def surface(radius, a, up):
    """A point on the (slightly flattened) head: a = angle from the front, up = angle above the middle."""
    return (radius * 1.04 * math.sin(a) * math.cos(up), -radius * 0.96 * math.cos(a) * math.cos(up),
            radius * 0.94 * math.sin(up))


def build(name, s):
    reset()
    root = bpy.data.objects.new("Penguin", None)
    bpy.context.collection.objects.link(root)
    r, h, pear = s["body"]
    foot_z = 0.07
    body = lathe("Body", r, h, pear, depth=0.92, mat=painted("body", paint_body(s)))
    body.location = (0, 0, foot_z + h)
    tail = blob("tail", (0.13, 0.17, 0.05), (0, r * 0.95, -h * 0.72), material("back", s["back"]), rot=(-0.5, 0, 0))
    parent(body, root)
    join(body, [tail])

    hr = s["head"]
    head = lathe("Head", hr * 1.04, hr * 0.94, 0.06, depth=0.92, mat=painted("head", paint_head(s)))
    head.location = (0, 0, s["head_z"])
    parent(head, root)
    dark = s["face"] == s["back"]
    eye = s["eye"]
    for side, tag in ((-1, "L"), (1, "R")):
        turn = 0.47 * side
        p = surface(hr * 0.985, turn, 0.16)
        e = blob("Eye" + tag, (eye, eye * 0.50, eye * 1.18), (0, 0, 0), material("eye", "#1b1713", 0.12), rot=(0, 0, turn), around=24)
        parts = [blob("white", (eye * 1.24, eye * 0.42, eye * 1.42), (0, eye * 0.09, 0), material("rim", "#ffffff", 0.3), rot=(0, 0, turn), around=24)]
        if not dark:  # a thin dark line round the eye, as in the pictures
            parts.append(blob("line", (eye * 1.34, eye * 0.36, eye * 1.53), (0, eye * 0.10, 0), material("line", "#3a3640"), rot=(0, 0, turn), around=24))
        for size, x, z in ((0.33, -0.28, 0.48), (0.15, 0.34, -0.46)):
            q = (x * eye, -eye * 0.42, z * eye)
            parts.append(blob("shine", (eye * size, eye * 0.13, eye * size * 1.1),
                              (q[0] * math.cos(turn) - q[1] * math.sin(turn), q[0] * math.sin(turn) + q[1] * math.cos(turn), q[2]),
                              material("shine", "#ffffff", 0.2)))
        join(e, parts)
        e.location = p
        parent(e, head)
        # the closed, laughing eye: an arc, turned upside down for sleeping
        ink = material("arc_light" if dark else "arc", "#ffffff" if dark else "#2b2830")
        arc = []
        for k in range(17):
            t = math.pi * (0.10 + 0.80 * k / 16)
            x, z = math.cos(t) * eye * 1.15, (math.sin(t) - 0.55) * eye * 1.15
            lift = -hr * 0.015 - (eye * 0.25)
            arc.append(blob("arc", (eye * 0.22, eye * 0.22, eye * 0.22),
                            (x * math.cos(turn) - lift * math.sin(turn), x * math.sin(turn) + lift * math.cos(turn), z), ink, around=7, rings=5))
        happy = arc[0]
        happy.name = "Happy" + tag
        join(happy, arc[1:])
        happy.location = p
        parent(happy, head)
    bw, bl, bh = s["beak"]
    front = -hr * 0.90
    beak_mat = material("beak", ORANGE, 0.35)
    upper = blob("beak", (bw, bl, bh), (0, front, -hr * 0.10), beak_mat, taper=0.55, rot=(0.12, 0, 0))
    extras = [upper, blob("mouth", (bw * 0.70, bl * 0.72, bh * 0.75), (0, front + bl * 0.12, -hr * 0.10 - bh * 0.55), material("mouth", "#7d2430"), taper=0.5)]
    if "crest" in s:
        crest = material("crest", s["crest"])
        for side in (-1, 1):
            for i in range(5):  # eyebrows that fly off sideways
                p = surface(hr, (0.62 + i * 0.17) * side, 0.62 + i * 0.05)
                extras.append(blob("brow", (0.030, 0.030, 0.17 + 0.02 * i), (p[0] * 1.10, p[1], p[2] + 0.05), crest,
                                   rot=(0.35, (0.55 + i * 0.20) * side, 0), taper=0.7, axis=2))
        for i in range(-2, 3):
            extras.append(blob("spike", (0.045, 0.045, 0.15), (i * 0.075, 0.02, hr * 0.95), material("back", s["back"]),
                               rot=(0.25, i * 0.22, 0), taper=0.8, axis=2))
    if s.get("tuft"):
        for i in (-1, 0, 1):
            extras.append(blob("tuft", (0.028, 0.028, 0.10), (i * 0.045, 0.0, hr * 0.98), material("cap", s.get("cap", s["back"])),
                               rot=(0.2, i * 0.45, 0), taper=0.7, axis=2))
    join(head, extras)
    jaw = blob("Jaw", (bw * 0.82, bl * 0.80, bh * 0.55), (0, -bl * 0.55, 0), material("jaw", "#f07d1c", 0.4), taper=0.5)
    join(jaw, [blob("tongue", (bw * 0.50, bl * 0.55, bh * 0.35), (0, -bl * 0.45, bh * 0.38), material("tongue", "#f0707a"), taper=0.4)])
    jaw.location = (0, front + bl * 0.45, -hr * 0.10 - bh * 0.62)
    parent(jaw, head)

    shoulder = foot_z + h * 1.52
    top = r * 0.84
    for side, tag in ((-1, "L"), (1, "R")):
        length = s["wing"]
        wing = blob("Wing" + tag, (0.060, 0.150 if name != "chick" else 0.115, length * 0.52), (0, 0, -length * 0.44),
                    material("back", s["back"]))
        wing.location = (side * top, 0, shoulder)
        wing.rotation_euler = (0, -0.38 * side, 0)
        parent(wing, root)
        foot = blob("Foot" + tag, (0.105, 0.13, 0.05), (0, -0.05, 0), material("foot", ORANGE, 0.5))
        join(foot, [blob("toe", (0.048, 0.085, 0.040), (i * 0.075, -0.155 + abs(i) * 0.03, -0.006), material("foot", ORANGE, 0.5),
                         rot=(0, 0, i * 0.30)) for i in (-1, 0, 1)])
        foot.location = (side * r * 0.45, -r * 0.42, 0.05)
        foot.rotation_euler = (0, 0, 0.22 * side)
        parent(foot, root)

    if "scarf" in s:
        wool = material("scarf", s["scarf"], 0.9)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.325, minor_radius=0.085, major_segments=40, minor_segments=14)
        scarf = bpy.context.object
        scarf.name = "Scarf"
        scarf.data.materials.append(wool)
        for p in scarf.data.polygons:
            p.use_smooth = True
        ends = [blob("knot", (0.085, 0.075, 0.08), (0.17, -0.33, -0.01), wool),
                blob("end", (0.075, 0.035, 0.17), (0.205, -0.385, -0.17), wool, rot=(-0.12, -0.16, 0)),
                blob("stripe", (0.079, 0.039, 0.030), (0.222, -0.402, -0.26), material("stripe", "#fff2df", 0.9), rot=(-0.12, -0.16, 0))]
        join(scarf, ends)
        scarf.location = (0, 0, 0.755)
        scarf.rotation_euler = (0.06, 0, 0)
        parent(scarf, root)
    export("penguin_%s" % name)


for key, spec in SPECIES.items():
    build(key, spec)
