"""Builds the penguins (assets/models/penguin_*.glb). Run through tools/blender/build.sh.

Every penguin has the same parts under the same names (Body, Head, EyeL, EyeR, HappyL, HappyR, Jaw, WingL, WingR, FootL, FootR),
so scripts/world/penguin.gd moves all of them, while shape, colours and extras differ per species.
Blender axes: Z up, the penguin looks towards -Y (which is +Z in Godot).
"""
import json
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shapes import OUT, blob, export, join, lathe, material, painted, parent, reset, rgb  # noqa: E402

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
    # --- from eggs: common ---
    "blue": dict(body=(0.34, 0.37, 0.25), head=0.32, head_z=0.82, back="#4b86d6", belly="#f7fbff", face="#fffdf8",
                 beak=(0.075, 0.13, 0.05), wing=0.36, eye=0.082, tuft=True),
    "gentoo": dict(body=(0.42, 0.54, 0.20), head=0.35, head_z=1.15, back="#2f3340", belly="#fdf6ea", face="#2f3340",
                   beak=(0.085, 0.24, 0.055), wing=0.56, eye=0.078, band="#ffffff"),
    "chubby": dict(body=(0.68, 0.47, 0.20), head=0.40, head_z=0.99, back="#6a5568", belly="#fff3e2", face="#fffdf8",
                   beak=(0.130, 0.13, 0.07), wing=0.30, eye=0.080, tuft=True),
    # --- rare ---
    "beanie": dict(body=(0.45, 0.44, 0.25), head=0.42, head_z=0.97, back="#3d6f78", belly="#fdf6ea", face="#fffdf8",
                   beak=(0.105, 0.14, 0.06), wing=0.42, eye=0.090, hat="beanie"),
    "hawaii": dict(body=(0.45, 0.52, 0.22), head=0.39, head_z=1.10, back="#3b3d4b", belly="#fdf6ea", face="#fffdf8",
                   beak=(0.105, 0.15, 0.06), wing=0.50, eye=0.086, hat="hawaii"),
    # --- epic ---
    "pirate": dict(body=(0.55, 0.50, 0.16), head=0.42, head_z=1.09, back="#33343f", belly="#fdf6ea", face="#fffdf8",
                   beak=(0.115, 0.16, 0.065), wing=0.48, eye=0.090, hat="pirate"),
    "astronaut": dict(body=(0.50, 0.48, 0.18), head=0.40, head_z=1.07, back="#eef1f6", belly="#d5dce8", face="#fffdf8", cap="#3b3d4b",
                      beak=(0.105, 0.13, 0.06), wing=0.46, eye=0.088, hat="astronaut", top=1.60),
    # --- legendary ---
    "ice": dict(body=(0.46, 0.50, 0.22), head=0.40, head_z=1.07, back="#5cc6f0", belly="#e9fbff", face="#f4fdff",
                beak=(0.105, 0.15, 0.06), wing=0.48, eye=0.088, hat="ice", beak_color="#ffd36b"),
    "rainbow": dict(body=(0.47, 0.50, 0.24), head=0.42, head_z=1.07, back="#ff6f91", belly="#fffaf0", face="#fffdf8",
                    beak=(0.110, 0.15, 0.06), wing=0.48, eye=0.092, hat="rainbow"),
    # --- the grand prize ---
    "king": dict(body=(0.54, 0.54, 0.22), head=0.45, head_z=1.18, back="#2b1f5c", belly="#5a34b0", face="#fffdf8",
                 beak=(0.115, 0.16, 0.065), wing=0.52, eye=0.098, hat="king", beak_color="#ffc63b"),
}
RAINBOW = ("#ff5f6d", "#ff9a3c", "#ffd93b", "#5fd068", "#3fb7f0", "#8f6be8")


def bands(v):
    """Soft rainbow stripes for v = 0..1."""
    colors = np.array([rgb(c) for c in RAINBOW])
    x = np.clip(v, 0, 0.9999) * len(colors) - 0.5
    i = np.floor(x).astype(int)
    f = np.clip((x - i - 0.35) / 0.3, 0, 1)[..., None]
    return colors[np.clip(i, 0, 5)] * (1 - f) + colors[np.clip(i + 1, 0, 5)] * f


def galaxy(a, v, seed=4):
    """Night sky with a swirl and stars."""
    rng = np.random.default_rng(seed)
    x, y = a * 0.9, (v - 0.48) * 3.2
    rad, ang = np.hypot(x, y), np.arctan2(y, x)
    swirl = 0.5 + 0.5 * np.sin(2 * ang + 5.5 * np.sqrt(rad + 0.02))
    glow = np.clip(1.15 - rad, 0, 1)
    c = np.array(rgb("#2a1a66")) * (1 - glow[..., None]) + np.array(rgb("#7b3fd0")) * glow[..., None]
    k = (swirl ** 3 * glow)[..., None]
    c = c * (1 - k) + np.array(rgb("#ff8fe0")) * k
    k = np.clip(1 - rad / 0.28, 0, 1)[..., None]
    c = c * (1 - k) + np.array(rgb("#fff6c8")) * k
    for _ in range(90):
        sa, sv, sr = rng.uniform(-3.1, 3.1), rng.uniform(0.05, 0.95), rng.uniform(0.012, 0.035)
        k = np.clip(1.4 - np.hypot(a - sa, (v - sv) * 3.0) / sr, 0, 1)[..., None]
        c = c * (1 - k) + k
    return c


def ellipse(a, v, a0, v0, ra, rv, soft=0.10):
    d = np.sqrt(((a - a0) / ra) ** 2 + ((v - v0) / rv) ** 2)
    return np.clip((1.0 - d) / soft + 0.5, 0.0, 1.0)


def suit(a, v, s):
    """The space suit: a control panel on the belly, orange stripes."""
    c = np.ones(a.shape + (3,)) * rgb(s["back"])
    box = ((np.abs(a) < 0.62) & (np.abs(v - 0.50) < 0.13))[..., None]
    c = np.where(box, rgb("#8fa1bd"), c)
    for x, color in ((-0.36, "#ff5f5f"), (0.0, "#ffd93b"), (0.36, "#5fd068")):
        k = ellipse(a, v, x, 0.54, 0.13, 0.042)[..., None]
        c = c * (1 - k) + np.array(rgb(color)) * k
    c = np.where((np.abs(v - 0.44) < 0.022)[..., None] & (np.abs(a) < 0.48)[..., None], rgb("#3a4660"), c)
    c = np.where((np.abs(v - 0.20) < 0.030)[..., None], rgb("#ff8a3c"), c)
    return c, np.zeros(a.shape + (1,))


def paint_body(s):
    def paint(a, v):
        c = np.ones(a.shape + (3,)) * rgb(s["back"])
        m = ellipse(a, v, 0.0, 0.46, 1.12, 0.50)[..., None]
        belly = np.ones_like(c) * rgb(s["belly"])
        if "gold" in s:  # golden glow under the chin
            glow = np.clip((v - 0.66) / 0.24, 0.0, 1.0)[..., None]
            belly = belly * (1 - glow) + np.array(rgb(s["gold"])) * glow
        if s.get("hat") == "rainbow":
            c = bands(1 - v)
        elif s.get("hat") == "king":
            belly = galaxy(a, v)
            c = c * 0.75 + galaxy(a * 1.7 + 1.0, v, 9) * 0.25
        elif s.get("hat") == "astronaut":
            c, m = suit(a, v, s)
        return c * (1 - m) + belly * m
    return paint


def paint_head(s):
    def paint(a, v):
        c = np.ones(a.shape + (3,)) * rgb(s.get("cap", s["back"]))
        aa = np.abs(a)
        if s.get("hat") == "rainbow":
            c = bands(1 - v)
        if "band" in s:  # a white band from eye to eye over the top
            m = (ellipse(aa, v, 0.62, 0.66, 0.30, 0.17) + np.clip(1 - np.abs(v - 0.80) / 0.05, 0, 1) * (aa < 1.7)).clip(0, 1)[..., None]
            c = c * (1 - m) + np.array(rgb(s["band"])) * m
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


def ring(radius, thick, z, mat, count=22, squash=1.0):
    """A rounded hoop made of balls round the Z axis."""
    return [blob("hoop", (thick * 1.25, thick * 1.25, thick * squash), (radius * 1.04 * math.sin(a), -radius * 0.96 * math.cos(a), z), mat, around=9, rings=6)
            for a in np.linspace(0, 2 * math.pi, count, endpoint=False)]


def headwear(s, hr, eye):
    """Hats and other things on the head (built round the middle of the head)."""
    kind = s.get("hat")
    out = []
    if kind == "beanie":
        wool, light = material("wool", "#f2614b", 0.95), material("wool2", "#fff2df", 0.95)
        out.append(blob("cap", (hr * 1.02, hr * 0.98, hr * 0.80), (0, 0.02, hr * 0.42), wool, rot=(-0.10, 0, 0), around=28, rings=14))
        out += ring(hr * 0.93, 0.062, hr * 0.47, light, 26)
        out.append(blob("pompom", (0.13, 0.13, 0.13), (0, 0.06, hr * 1.30), light))
    elif kind == "hawaii":
        frame, glass = material("frame", "#ff5fa2", 0.3), material("glass", "#2b2f45", 0.08)
        for side in (-1, 1):
            p = surface(hr * 1.04, 0.42 * side, 0.86)
            out.append(blob("rim", (0.135, 0.05, 0.105), p, frame, rot=(-0.75, 0, 0.42 * side), around=18))
            out.append(blob("lens", (0.108, 0.05, 0.080), (p[0], p[1] - 0.022, p[2] + 0.018), glass, rot=(-0.75, 0, 0.42 * side), around=18))
        p = surface(hr * 1.06, 0, 0.90)
        out.append(blob("bridge", (0.07, 0.025, 0.025), p, frame))
        p = surface(hr * 1.02, 1.35, 0.62)
        for k in range(5):
            a = 2 * math.pi * k / 5
            out.append(blob("petal", (0.035, 0.066, 0.066), (p[0] + 0.02, p[1] + 0.075 * math.cos(a), p[2] + 0.075 * math.sin(a)), material("petal", "#ffd93b")))
        out.append(blob("middle", (0.05, 0.045, 0.045), (p[0] + 0.045, p[1], p[2]), material("middle", "#ff7a3c")))
    elif kind == "pirate":
        felt, gold = material("felt", "#7a2230", 0.8), material("goldtrim", "#ffc63b", 0.4)
        out.append(blob("crown", (hr * 0.72, hr * 0.62, hr * 0.62), (0, 0.03, hr * 0.92), felt, around=24, rings=12))
        for k in range(17):  # the turned-up brim
            t = k / 16 * 2 - 1
            x = t * hr * 1.18
            z = hr * (1.02 - 0.42 * t * t)
            tall = 0.15 * (1 - 0.45 * abs(t)) + 0.03
            y = -hr * 0.66 * math.sqrt(max(0.05, 1 - t * t * 0.9))
            out.append(blob("brim", (0.062, 0.045, tall), (x, y, z), felt, around=9, rings=6))
            out.append(blob("trim", (0.055, 0.036, 0.026), (x, y - 0.018, z + tall * 0.92), gold, around=8, rings=5))
            out.append(blob("brim", (0.062, 0.045, tall), (x, -y * 0.92, z), felt, around=9, rings=6))
        bone = material("bone", "#fffdf5", 0.6)
        y = -hr * 0.66 - 0.05
        out.append(blob("skull", (0.066, 0.03, 0.06), (0, y, hr * 1.08), bone))
        for side in (-1, 1):
            out.append(blob("socket", (0.017, 0.012, 0.02), (side * 0.024, y - 0.028, hr * 1.08), material("socket", "#7a2230")))
            out.append(blob("bone", (0.10, 0.018, 0.018), (0, y + 0.004, hr * 0.93), bone, rot=(0, 0.45 * side, 0)))
        patch = material("patch", "#23232b", 0.6)
        p = surface(hr * 1.02, -0.47, 0.16)
        out.append(blob("patch", (eye * 1.55, eye * 0.62, eye * 1.65), p, patch, rot=(0, 0, -0.47), around=20))
        for k in range(44):
            a = -math.pi + 2 * math.pi * k / 44
            q = surface(hr * 1.015, a, 0.16 + 0.42 * math.sin(a + 0.47))
            out.append(blob("strap", (0.040, 0.040, 0.022), q, patch, around=7, rings=5))
    elif kind == "astronaut":
        out += ring(hr * 0.92, 0.075, -hr * 0.88, material("collar", "#ff8a3c", 0.5), 24)
        glass = material("helmet", "#cfeeff", 0.05)
        glass.blend_method = "BLEND"
        glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.20
        out.append(blob("glass", (hr * 1.36, hr * 1.36, hr * 1.30), (0, -0.02, hr * 0.10), glass, around=32, rings=18))
        out.append(blob("glint", (0.035, 0.02, 0.13), (-hr * 0.86, -hr * 0.98, hr * 0.62), material("shine", "#ffffff", 0.2), rot=(-0.5, 0.65, -0.6)))
        out.append(blob("antenna", (0.018, 0.018, 0.13), (hr * 0.5, 0, hr * 1.42), material("metal", "#9aa8bd", 0.4), rot=(0, 0.35, 0)))
        out.append(blob("bulb", (0.05, 0.05, 0.05), (hr * 0.5 + 0.05, 0, hr * 1.42 + 0.14), material("bulb", "#ff5f5f", 0.3)))
    elif kind == "ice":
        crystal = material("crystal", "#a9ecff", 0.05)
        for i, (x, tall, lean) in enumerate(((-0.20, 0.20, -0.5), (-0.10, 0.27, -0.22), (0, 0.36, 0), (0.10, 0.27, 0.22), (0.20, 0.20, 0.5))):
            spike = blob("crystal", (0.062, 0.062, tall), (x, -0.04, hr * (0.98 - abs(x) * 0.8) + tall * 0.35), crystal, rot=(0, lean, 0), taper=0.85, axis=2, around=5, rings=3)
            for p in spike.data.polygons:
                p.use_smooth = False
            out.append(spike)
    elif kind == "rainbow":
        for i, color in enumerate(RAINBOW):
            t = i / 5
            q = (0, -hr * 0.55 + hr * 1.35 * t, hr * (0.92 + 0.22 * math.sin(math.pi * (0.15 + 0.75 * t))))
            out.append(blob("mohawk", (0.055, 0.085, 0.17), q, material("hair%d" % i, color), rot=(0.55 - 1.5 * t, 0, 0), taper=0.4, axis=2))
    elif kind == "king":
        gold = material("gold", "#ffc63b", 0.25)
        out += ring(hr * 0.60, 0.058, hr * 0.88, gold, 20)
        for k in range(7):
            a = 2 * math.pi * k / 7
            x, y = hr * 0.62 * math.sin(a), -hr * 0.58 * math.cos(a)
            out.append(blob("point", (0.060, 0.060, 0.145), (x, y, hr * 0.88 + 0.13), gold, taper=0.75, axis=2))
            out.append(blob("pearl", (0.034, 0.034, 0.034), (x, y, hr * 0.88 + 0.29), material("pearl", "#ffffff", 0.2), around=9, rings=6))
            out.append(blob("gem", (0.034, 0.030, 0.034), (x * 1.13, y * 1.13, hr * 0.88), material("gem%d" % (k % 2), ("#ff4f7b", "#46d3ff")[k % 2], 0.1), around=9, rings=6))
    return out


def clothes(s, r, h, foot_z):
    """Things on the body that stay still while it breathes."""
    kind = s.get("hat")
    parts = []
    if kind == "hawaii":  # a garland of flowers
        for k in range(16):
            a = 2 * math.pi * k / 16
            color = ("#ff5fa2", "#ffd93b", "#ffffff", "#ff7a3c")[k % 4]
            at = (0.36 * math.sin(a), -0.35 * math.cos(a) - 0.03, foot_z + h * 1.62 - 0.09 * math.cos(a))
            parts.append(blob("flower", (0.090, 0.075, 0.075), at, material("flower%d" % (k % 4), color)))
            parts.append(blob("dot", (0.03, 0.03, 0.03), (at[0] * 1.2, at[1] * 1.2, at[2]), material("dot", "#ffb52e"), around=8, rings=5))
    elif kind == "pirate":  # a belt with a buckle
        for part in ring(r * 0.99, 0.055, foot_z + h * 0.72, material("belt", "#4a2f24", 0.6), 40, 1.4):
            parts.append(part)
        parts.append(blob("buckle", (0.11, 0.045, 0.10), (0, -r * 1.02 - 0.03, foot_z + h * 0.72), material("goldtrim", "#ffc63b", 0.4)))
        parts.append(blob("hole", (0.06, 0.03, 0.05), (0, -r * 1.02 - 0.06, foot_z + h * 0.72), material("belt", "#4a2f24", 0.6)))
    elif kind == "astronaut":  # a backpack with two bottles
        for side in (-1, 1):
            parts.append(blob("bottle", (0.14, 0.14, 0.30), (0.15 * side, r * 0.95, foot_z + h * 1.1), material("bottle", "#c3ccda", 0.35)))
            parts.append(blob("nozzle", (0.07, 0.07, 0.07), (0.15 * side, r * 0.95, foot_z + h * 0.45), material("collar", "#ff8a3c", 0.5)))
    elif kind == "ice":  # crystals along the back
        for i in range(4):
            c = blob("crystal", (0.07, 0.07, 0.24 - 0.03 * i), (0, r * (0.80 + 0.10 * i), foot_z + h * (1.75 - 0.42 * i)), material("crystal", "#a9ecff", 0.05),
                     rot=(-0.9, 0, 0), taper=0.85, axis=2, around=5, rings=3)
            for p in c.data.polygons:
                p.use_smooth = False
            parts.append(c)
    elif kind == "king":  # a royal cape with a white collar
        red, fur = material("cape", "#d8344f", 0.85), material("fur", "#fffaf0", 0.95)
        parts.append(blob("cape", (r * 1.12, r * 0.74, h * 1.02), (0, r * 0.52, foot_z + h * 0.92), red, around=26, rings=14))
        for k in range(15):
            a = math.pi * 0.20 + math.pi * 1.60 * k / 14
            parts.append(blob("fur", (0.105, 0.10, 0.085), (0.39 * math.sin(a), -0.36 * math.cos(a) + 0.03, foot_z + h * 1.60 + 0.03 * math.cos(a)), fur))
        parts.append(blob("clasp", (0.07, 0.05, 0.07), (0, -0.40, foot_z + h * 1.52), material("gold", "#ffc63b", 0.25)))
    if not parts:
        return []
    join(parts[0], parts[1:])
    parts[0].name = "Clothes"
    return [parts[0]]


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
    beak_mat = material("beak", s.get("beak_color", ORANGE), 0.35)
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
    extras += headwear(s, hr, eye)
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
    for part in clothes(s, r, h, foot_z):
        parent(part, root)
    export("penguin_%s" % name)


names = [n for n in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else list(SPECIES)
for key in names:
    build(key, SPECIES[key])
# sizes and colours for the game (scripts/world/penguin.gd)
with open(os.path.join(OUT, "penguins.json"), "w") as out:
    json.dump({k: {"body": s["body"], "head": s["head"], "head_z": s["head_z"], "back": s["back"], "belly": s["belly"],
                   "top": s.get("top", s["head_z"] + s["head"] + (0.25 if s.get("hat") in ("beanie", "pirate", "ice", "king") else 0.0))}
               for k, s in SPECIES.items()}, out, indent=1)
