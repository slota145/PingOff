"""The common skeleton of all penguins. A species (tools/blender/species/*.py) is a dictionary, see DEFAULTS, plus functions
that paint it and dress it. Every penguin has the same moving parts under the same names, so scripts/world/penguin.gd moves
all of them: Body, Head, EyeL/R, HappyL/R, Jaw, WingL/R, FootL/R. Things that dangle (scarf ends, a pompom, a cape) can be
extra parts called Sway<Something> (see Penguin.sway): the game swings them round their origin. More such parts: Spin...
(a propeller), Flame... (flickers), Flap... (a hinge) and Hold... (a thing in a wing, stays upright), see Penguin.spin, flame, flap and hold.
Blender axes: Z up, the penguin looks towards -Y (+Z in Godot), its left wing is at +X. Units: metres.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from shapes import blob, egg_normal, egg_point, export, join, lathe, material, painted, parent, reset, rgb, sheet

DEPTH = 0.92  # front to back / side to side
DEFAULTS = dict(
    body=(0.43, 0.49, 0.20), full=0.80,   # radius, half height, pear; how barrel-like
    head=0.40, head_z=1.20,               # radius and height of the middle
    head_full=0.92,
    top=None,                             # height of the top including a hat (default: the head)
    back="#434959", belly="#f8eedb", under="#d9cfcf",  # under: inner side of the wings
    eye=0.072, eye_at=(0.50, 0.545), iris="#4a3a36",   # size; angle from the front and height v on the head
    beak=(0.125, 0.170, 0.075), beak_at=0.455,         # half width, length, half height; height v on the head
    beak_color="#f7a030", jaw_color="#dd7a1c",
    foot_color="#f59a2c", foot=1.0,
    wing=0.64, wing_wide=0.140, wing_out=0.78,         # length, half width, angle from the body; wing_out=(L, R): different
    tail_long=0.20, neck=0.92,           # the tail that grows out of the back; width of the neck / head; tail_long=0: a plain egg
    tail=0,                               # a separate spike instead
    light_arcs=False,                     # white closed eyes for penguins with a dark face
    paint_body=None, paint_head=None,     # paint(p, a, v, spec) -> colours, see face_and_cap() and belly_and_back()
    dress=None,                           # dress(penguin): hats, clothes, feathers
)


# --- painting: masks are arrays 0..1, positions p are in units of the radius of the part ---

def smooth(x, soft):
    """1 where x > 0, 0 where x < 0, with a soft edge of the given width."""
    return np.clip(x / soft + 0.5, 0.0, 1.0)


def oval(x, y, x0, y0, rx, ry, soft=0.05):
    d = np.sqrt(((x - x0) / rx) ** 2 + ((y - y0) / ry) ** 2)
    return smooth((1.0 - d) * min(rx, ry), soft)


def lay(colors, color, mask):
    """Paints a colour ("#rrggbb" or an array) over the others through the mask."""
    top = np.array(rgb(color)) if isinstance(color, str) else color
    return colors * (1 - mask[..., None]) + top * mask[..., None]


def plain(p, color):
    return np.ones(p.shape) * rgb(color)


def belly_and_back(p, a, v, s):
    """Dark back, light belly up to the chin, a soft shade at the bottom."""
    c = plain(p, s["back"])
    aa = np.abs(a)
    edge = 1.12 - 0.30 * np.clip((0.22 - v) / 0.22, 0, 1) ** 2 - 0.42 * np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5
    c = lay(c, s["belly"], smooth(edge - aa, 0.05) * smooth(v - 0.045, 0.03))
    return c * (1 - 0.10 * np.clip((0.30 - v) / 0.30, 0, 1))[..., None]


def face_mask(p):
    """Two white ovals round the eyes that meet in a muzzle under the beak, seen from the front."""
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.12
    return np.maximum(oval(x, z, 0.47, 0.12, 0.37, 0.50), oval(x, z, 0.0, -0.44, 0.84, 0.42)) * front


def face_and_cap(p, a, v, s):
    c = plain(p, s.get("cap", s["back"]))
    c = lay(c, s.get("face", s["belly"]), face_mask(p))
    x, z = np.abs(p[..., 0]), p[..., 2]
    return lay(c, "#f6a99b", oval(x, z, 0.62, -0.20, 0.17, 0.10, 0.16) * (p[..., 1] < 0) * 0.75)


# --- the silhouette: soft shoulders instead of a thin neck, and a tail that grows out of the back ---

def shaped(p, a, v):
    """The skin of the body after shoulders and tail are pulled out of the egg (in the space of the body)."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
    q = p.egg(a, v)
    rad = np.hypot(q[..., 0], q[..., 1])
    away = q[..., :2] / np.maximum(rad, 1e-6)[..., None]
    # shoulders: from the widest place up to the neck, hidden in the head; less at the chin
    low, high, wide = -0.05 * p.h, p.s["head_z"] - 0.42 * p.hr - p.body_z, p.hr * p.s["neck"]
    top = p.h
    u = np.clip((q[..., 2] - low) / (high - low), 0, 1)
    start = np.linalg.norm(p.egg(math.pi / 2, math.acos(-low / p.h) / math.pi)[:2])
    line = start + (wide - start) * (0.35 * u + 0.65 * u * u * (3 - 2 * u))
    line = line * np.sqrt(np.clip(1 - ((q[..., 2] - high) / max(top - high, 0.01)).clip(0) ** 2, 0, 1))
    line = line * np.hypot(away[..., 0], away[..., 1])
    egg = np.hypot(q[..., 0], q[..., 1] / 0.92)
    grow = np.where(q[..., 2] > low, np.maximum(line - egg, 0), 0) * (1 - np.clip(np.cos(a), 0, 1))
    grow = grow - egg * 0.36 * np.clip(np.cos(a), 0, 1) ** 1.5 * u * u * (3 - 2 * u)  # room for the chin
    # tail
    off = np.abs(np.pi - np.abs(a))
    long = p.s["tail_long"]
    side = np.exp(-(off / 0.27) ** 2)
    up = np.where(v > 0.235, np.clip(1 - (v - 0.235) / 0.30, 0, 1) ** 2.6, np.clip(1 - (0.235 - v) / 0.17, 0, 1) ** 0.9)
    out = np.array(q)
    out[..., 0] += away[..., 0] * grow
    out[..., 1] += away[..., 1] * grow * 0.92 + long * side * up
    return out


def shaped_normal(p, a, v):
    e = 0.012
    n = np.cross(shaped(p, a + e, v) - shaped(p, a - e, v), shaped(p, a, np.minimum(v + e, 1)) - shaped(p, a, np.maximum(v - e, 0)))
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def shape_body(p):
    """Moves the points of the finished lathe, gives it smooth normals again and moves the wings to the new shoulders."""
    mesh = p.parts["Body"].data
    around, rings = 40, len(mesh.vertices) // 41 - 1
    a = np.tile((np.arange(around + 1) / around - 0.5) * 2 * math.pi, rings + 1)
    v = np.repeat(np.arange(rings + 1) / rings, around + 1)
    mesh.vertices.foreach_set("co", shaped(p, a, v).ravel())
    mesh.update()  # the custom normals are stored relative to the real ones
    n = shaped_normal(p, a, v)
    n[v == 0] = (0, 0, -1)
    n[v == 1] = (0, 0, 1)
    mesh.normals_split_custom_set_from_vertices(n.tolist())
    mesh.update()
    for side, tag in ((-1, "L"), (1, "R")):
        wing = p.parts["Wing" + tag]
        wing.data.transform(Matrix.Rotation(0.50 * side, 4, "Z"))  # shows a bit of the light inner side to the front
        spot = shaped(p, math.pi / 2 * side, 0.70)
        wing.location = (spot[0] - side * 0.045, 0.0, p.body_z + spot[2])


class Penguin:
    """Passed to dress(): parts already built, and places on the skin."""

    def __init__(self, name, s):
        self.name, self.s = name, s
        self.r, self.h, pear = s["body"]
        self.hr = s["head"]
        self.body_z = 0.09 + self.h
        self.body_shape = (self.r, self.h, pear, s["full"], DEPTH)
        self.head_shape = (self.hr, self.hr * 0.95, 0.08, s["head_full"], DEPTH)
        self.root = bpy.data.objects.new("Penguin", None)
        bpy.context.collection.objects.link(self.root)
        self.on = {"Head": [], "Body": []}
        self.parts = {}

    def at(self, part, a, v, out=0.0):
        """A place on the skin of "Body" or "Head", in the space of that part: a = angle from the front (+ = its left, +X),
        v = 0 (bottom) .. 1 (top), the same as in the paintings; out = metres above the skin."""
        if part == "Body" and self.s["tail_long"]:
            return shaped(self, a, v) + shaped_normal(self, a, v) * out
        shape = self.body_shape if part == "Body" else self.head_shape
        return egg_point(a, v, *shape) + egg_normal(a, v, *shape) * out

    def egg(self, a, v):
        """The body before shaped() pulls out the shoulders and the tail."""
        return egg_point(a, v, *self.body_shape)

    def normal(self, part, a, v):
        if part == "Body" and self.s["tail_long"]:
            return shaped_normal(self, a, v)
        return egg_normal(a, v, *(self.body_shape if part == "Body" else self.head_shape))

    def add(self, part, *objects):
        """Fixes objects (modelled round the middle of the part) to "Body" or "Head"."""
        self.on[part] += objects

    def sway(self, name, part, pivot, objects):
        """A dangling thing: objects are modelled round (0, 0, 0) = the pivot, a place in the space of the part."""
        return self._loose("Sway" + name, part, pivot, objects)

    def spin(self, name, part, pivot, objects):
        """Turns round its own Z axis (the game: slowly all the time, quickly in tricks, channel "spin")."""
        return self._loose("Spin" + name, part, pivot, objects)

    def flame(self, name, part, pivot, objects):
        """Flickers: the game stretches it up from the pivot (channel "flame")."""
        return self._loose("Flame" + name, part, pivot, objects)

    def hold(self, name, tag, at, objects):
        """A thing held in the wing "L" (at -X, on the left of a front view) or "R": modelled round (0, 0, 0) = the place where
        it is held, as it should look in the rest pose (upright!); at = the place in the space of the wing (hangs along -Z).
        The game keeps it upright when the wing moves (channel "grip" = 1: it turns with the wing) and hides it when the
        penguin swims or slides."""
        thing = self._loose("Hold" + name, "Wing" + tag, at, objects)
        thing.rotation_euler = self.parts["Wing" + tag].rotation_euler.to_matrix().inverted().to_euler()
        return thing

    def flap(self, name, part, pivot, axis, objects):
        """A hinge: turns round the given axis (wings on a back, a visor) by the channel "flame", in radians. "Flap" + "Wing..." also beats a little by itself."""
        thing = self._loose("Flap" + name, part, pivot, objects)
        turn = Vector((0, 0, 1)).rotation_difference(Vector(axis)).to_matrix().to_4x4()
        thing.data.transform(turn.inverted())
        thing.rotation_euler = turn.to_euler()
        return thing

    def _loose(self, name, part, pivot, objects):
        first = objects[0]
        join(first, objects[1:])
        first.name = name
        first.location = pivot
        parent(first, self.parts[part])
        return first


def flipper(p, s, side, tag):
    """A wing with a round shoulder, a narrow tip bent a little to the back and a light inner side."""
    long, wide = s["wing"], s["wing_wide"]

    def point(u, v):
        a = 2 * math.pi * u
        t = 0.01 + 0.99 * math.sin(math.pi / 2 * v)
        w = wide * min(1.0, (t / 0.16) ** 0.5) * (1 - 0.62 * max(0.0, t - 0.30) ** 1.3) * max(0.0, 1 - max(0.0, (t - 0.80) / 0.20) ** 2) ** 0.5
        thick = 0.052 * min(1.0, (t / 0.10) ** 0.5) * (1 - 0.55 * t) * max(0.0, 1 - max(0.0, (t - 0.85) / 0.15) ** 2) ** 0.5
        curl = 0.10 * long * t * t
        return (math.cos(a) * thick + side * 0.07 * math.sin(math.pi * t), math.sin(a) * w + curl, 0.05 - long * t)
    wing = sheet("Wing" + tag, point, 16, 14, material("back", s["back"]), closed=True, caps=True)
    wing.data.materials.append(material("under", s["under"]))
    for f in wing.data.polygons:
        if f.normal.x * side < -0.35:
            f.material_index = 1
    top = 0.75
    place = egg_point(math.pi / 2 * side, top, *p.body_shape)
    wing.location = (place[0] - side * 0.035, 0.0, p.body_z + place[2])
    out = s["wing_out"] if isinstance(s["wing_out"], float) else s["wing_out"][0 if tag == "L" else 1]
    wing.rotation_euler = (0, -out * side, 0)
    p.parts["Wing" + tag] = wing
    parent(wing, p.root)


def foot(p, s, side, tag):
    """A webbed foot: three round toes that grow out of a heel."""
    k = s["foot"]
    skin = material("foot", s["foot_color"], 0.5)
    obj = blob("Foot" + tag, (0.095 * k, 0.120 * k, 0.055 * k), (0, -0.02 * k, 0), skin)
    join(obj, [blob("toe", (0.052 * k, 0.115 * k, 0.042 * k), (i * 0.070 * k, (-0.125 + abs(i) * 0.022) * k, -0.012 * k), skin, rot=(0, 0, i * 0.42))
               for i in (-1, 0, 1)] + [
                   # a short leg that reaches into the body and lifts together with the foot
                   blob("leg", (0.090, 0.080, 0.11), (-side * p.r * 0.02, 0, 0.140 - 0.052 * k), material("leg", s.get("leg", s["belly"])))])
    obj.location = (side * p.r * 0.50, -p.r * 0.20, 0.052 * k)
    obj.rotation_euler = (0, 0, 0.30 * side)
    p.parts["Foot" + tag] = obj
    parent(obj, p.root)


def eyes(p, s):
    e = s["eye"]
    angle, height = s["eye_at"]
    for side, tag in ((-1, "L"), (1, "R")):
        turn = angle * side
        c, n = math.cos(turn), math.sin(turn)

        def place(x, y, z):  # y = towards the viewer
            return (x * c + y * n, x * n - y * c, z)

        def disc(name, size, at, mat, thick=0.35):
            return blob(name, (size[0] * e, thick * e, size[1] * e), place(at[0] * e, at[1] * e, at[2] * e), mat, rot=(0, 0, turn), around=22, rings=10)
        obj = disc("Eye" + tag, (1.0, 1.16), (0, 0.16, 0), material("eye", "#15110f", 0.12))
        join(obj, [disc("line", (1.42, 1.60), (0, -0.10, 0), material("line", "#4c4650")),
                   disc("white", (1.33, 1.51), (0, 0.0, 0), material("white", "#ffffff", 0.3)),
                   disc("iris", (0.80, 0.62), (0, 0.30, -0.38), material("iris", s["iris"], 0.15), 0.27),
                   disc("shine", (0.34, 0.38), (-0.28, 0.50, 0.46), material("shine", "#ffffff", 0.2), 0.12),
                   disc("shine", (0.15, 0.16), (0.34, 0.52, -0.42), material("shine", "#ffffff", 0.2), 0.10)])
        spot = p.at("Head", turn, height, -0.10 * e)
        obj.location = spot
        p.parts["Eye" + tag] = obj
        parent(obj, p.parts["Head"])
        # the closed, laughing eye: an arc, turned upside down for sleeping
        dark = s["light_arcs"]
        ink = material("arc_light" if dark else "arc", "#ffffff" if dark else "#2b2830")

        def arc(u, v):
            t = math.pi * (0.06 + 0.88 * v)
            a = 2 * math.pi * u
            thick = e * 0.20 * (0.35 + 0.65 * math.sin(math.pi * v) ** 0.5)
            reach = e * 1.22 + thick * math.cos(a)
            return place(math.cos(t) * reach, e * 0.34 + thick * 0.7 * math.sin(a), math.sin(t) * reach - e * 0.62)
        happy = sheet("Happy" + tag, arc, 8, 18, ink, closed=True, caps=True)
        happy.location = spot
        p.parts["Happy" + tag] = happy
        parent(happy, p.parts["Head"])


def beak(p, s):
    w, length, high = s["beak"]
    root = p.at("Head", 0.0, s["beak_at"])
    upper = material("beak", s["beak_color"], 0.38)
    lower = material("jaw", s["jaw_color"], 0.42)

    def wedge(name, mat, down, size, drop):
        """Half of a beak: round at the face, pointed in front, bent down a little at the tip."""
        def point(u, v):
            a = math.pi * 2 * u
            t = v
            k = max(0.0, 1 - t ** 1.7) ** 0.75
            up = math.sin(a)
            z = up * high * size * k * ((1.0 if not down else 0.10) if up > 0 else (0.22 if not down else 0.80))
            return (math.cos(a) * w * size * k, 0.06 - (length + 0.06) * t, z - drop * t * t)
        return sheet(name, point, 18, 9, mat, closed=True, caps=True)
    top = wedge("beak", upper, False, 1.0, high * 0.45)
    inside = blob("mouth", (w * 0.72, length * 0.55, high * 0.30), (0, 0, -high * 0.20), material("mouth", "#7d2430"), taper=0.5)
    for o in (top, inside):
        o.data.transform(__import__("mathutils").Matrix.Translation(root))
    p.add("Head", top, inside)
    jaw = wedge("Jaw", lower, True, 0.86, high * 0.05)
    join(jaw, [blob("tongue", (w * 0.45, length * 0.36, high * 0.16), (0, -length * 0.28, high * 0.06), material("tongue", "#f0707a"), taper=0.4)])
    jaw.name = "Jaw"
    jaw.location = root + np.array((0, 0, -high * 0.20))
    p.parts["Jaw"] = jaw
    parent(jaw, p.parts["Head"])


def tuft(p, color, count=3, size=0.13):
    """Three soft feathers on the top of the head."""
    for i in range(count):
        k = i - (count - 1) / 2
        p.add("Head", blob("tuft", (0.034, 0.024, size * (0.62 if k > 0 else 0.55 if k < 0 else 0.60)), (k * 0.050, 0.02, p.hr * 0.98),
                           material("tuft", color), rot=(-0.30, 0.62 * k - 0.15, 0), taper=0.75, axis=2, around=10))


def build(name, species):
    s = dict(DEFAULTS, **species)
    reset()
    p = Penguin(name, s)
    painter = {"Body": s["paint_body"] or belly_and_back, "Head": s["paint_head"] or face_and_cap}
    for part, shape, z in (("Body", p.body_shape, p.body_z), ("Head", p.head_shape, s["head_z"])):
        def paint(a, v, q, part=part, shape=shape):
            return painter[part](q / shape[0], a, v, s)
        r, h, pear, full, depth = shape
        obj = lathe(part, r, h, pear, painted(part.lower(), paint, shape=shape), depth=depth, full=full, rings=26)
        obj.location = (0, 0, z)
        p.parts[part] = obj
        parent(obj, p.root)
    back = material("back", s["back"])
    if s["tail"]:
        at = p.egg(math.pi, 0.20) - np.array((0, 0.06, 0))
        p.add("Body", blob("tail", (0.150, s["tail"], 0.105), at + np.array((0, s["tail"] * 0.30, 0.0)), back, rot=(0.10, 0, math.pi), taper=0.92, around=16))
    eyes(p, s)
    beak(p, s)
    for side, tag in ((-1, "L"), (1, "R")):
        flipper(p, s, side, tag)
        foot(p, s, side, tag)
    if s["tail_long"]:
        shape_body(p)
    if s["dress"]:
        s["dress"](p)
    for part in ("Body", "Head"):
        for o in p.on[part]:  # the parts are modelled round their own middle: join() keeps that
            o.location = (0, 0, 0)
        join(p.parts[part], p.on[part])
        p.parts[part].name = part
    export("penguin_%s" % name)


def data(species):
    """What the game needs to know (assets/models/penguins.json)."""
    s = dict(DEFAULTS, **species)
    return {"body": s["body"], "full": s["full"], "head": s["head"], "head_full": s["head_full"], "head_z": s["head_z"], "back": s["back"], "belly": s["belly"],
            "top": s["top"] or s["head_z"] + s["head"]}
