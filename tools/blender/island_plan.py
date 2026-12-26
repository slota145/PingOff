"""The shape of the big island as one whole. The plan (assets/models/places/island.json) says where the places lie and which ones have
grown together. From it every place gets its own shore: the oval on which its things stand, capes in free directions, and a neck of
land to each neighbour it has grown together with. The neck belongs to the place that is bought later.
Everything here is in metres of the whole world, (x, z) as in Godot. python3 island_plan.py <picture.png> draws the plan."""
import json
import math
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.normpath(os.path.join(HERE, "../../assets/models"))
RX, RZ = 5.3, 4.5  # half width and half depth of the oval
CALM = {"harbor": (-35, 125)}  # no capes here (degrees, 90 = towards the camera): the boat needs the water

with open(os.path.join(MODELS, "places/island.json")) as f:
    PLAN = json.load(f)
with open(os.path.join(MODELS, "enclosure_2.json")) as f:
    BAY = np.array(json.load(f)["outline"])
MIDDLE = {k: tuple(v) for k, v in PLAN["middle"].items()}
ORDER = list(MIDDLE)


def _oval(n=168):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    # a little squarer than an ellipse, with a wavy edge
    calm = np.abs(np.sin(2 * a)) ** 0.7
    r = 1 + 0.03 * np.sin(12 * a) * calm + 0.035 * calm
    return np.stack([RX * r * np.cos(a), RZ * r * np.sin(a)], axis=1)


OVAL = _oval()


def polygon(points, x, z):
    """Distance to the edge, positive inside."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    best, inside = np.full(x.shape, 1e9), np.zeros(x.shape, bool)
    for a, b in zip(points, np.roll(points, -1, axis=0)):
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1)
        best = np.minimum(best, np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1]))
        if a[1] != b[1]:
            inside ^= ((a[1] > z) != (b[1] > z)) & (x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0])
    return np.where(inside, best, -best)


def blend(a, b, k=1.3):
    """Both pieces of land together, with a round corner between them."""
    h = np.clip(0.5 + 0.5 * (a - b) / k, 0, 1)
    return b + (a - b) * h + k * h * (1 - h)


def _side(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    return ("e" if dx > 0 else "w") if abs(dx) > abs(dz) else ("s" if dz > 0 else "n")


def gate(name, side):
    """Where the way out of a place begins, a little inside its fence."""
    x, z = MIDDLE[name]
    return {"w": (x - RX * 0.84, z), "e": (x + RX * 0.84, z), "n": (x, z - RZ * 0.82), "s": (x, z + RZ * 0.82)}[side]


def _links():
    out = []
    for a, b, grown in PLAN["links"]:
        if a == "bay":
            side, x, z = PLAN["bay"][b]
            out.append((a, b, (x, z), gate(b, side), bool(grown)))
        else:
            if ORDER.index(a) > ORDER.index(b):
                a, b = b, a
            out.append((a, b, gate(a, _side(MIDDLE[a], MIDDLE[b])), gate(b, _side(MIDDLE[b], MIDDLE[a])), bool(grown)))
    return out


LINKS = _links()  # (older, younger, point, point, grown together)


def _to_way(p, a, b):
    a, b, p = np.array(a), np.array(b), np.array(p)
    t = np.clip((p - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
    return float(np.hypot(*(p - a - t * (b - a))))


def _capes():
    out = {k: [] for k in ORDER}
    for name in ORDER:
        rnd = random.Random("cape " + name)
        x0, z0 = MIDDLE[name]
        taken = []
        for _ in range(60):
            if len(out[name]) == 5:
                break
            a = rnd.uniform(0, 360)
            low, high = CALM.get(name, (0, 0))
            if any(abs((a - b + 180) % 360 - 180) < 38 for b in taken) or low < (a + 180) % 360 - 180 < high:
                continue
            far = rnd.uniform(0.86, 1.10)
            x, z = x0 + RX * far * math.cos(math.radians(a)), z0 + RZ * far * math.sin(math.radians(a))
            r = rnd.uniform(1.5, 2.5)
            for other in ORDER:  # water between the neighbours
                if other != name and math.hypot(x - MIDDLE[other][0], z - MIDDLE[other][1]) < 12.0:
                    ox, oz = MIDDLE[other]
                    r = min(r, -float(polygon(OVAL[::4], np.array([x - ox]), np.array([z - oz]))[0]) - 1.5)
                    for cx, cz, cr in out[other]:
                        r = min(r, math.hypot(x - cx, z - cz) - cr - 1.3)
            r = min(r, -float(polygon(BAY[::4], np.array([x]), np.array([z]))[0]) - 1.5)
            for _a, _b, p, q, grown in LINKS:
                r = min(r, _to_way((x, z), p, q) - (0.4 if grown else 1.2))
            if r > 1.1 and r + math.hypot((x - x0) / RX, (z - z0) / RZ) * 4.5 > 5.2:
                out[name].append((x, z, r))
                taken.append(a)
    return out


CAPES = _capes()


def alone(name, x, z):
    """A place without its necks."""
    if name == "bay":
        return polygon(BAY, x, z)
    d = polygon(OVAL, np.asarray(x) - MIDDLE[name][0], np.asarray(z) - MIDDLE[name][1])
    for cx, cz, r in CAPES[name]:
        d = blend(d, r - np.hypot(x - cx, z - cz))
    return d


def neck(link, x, z):
    a, b, p, q, _grown = link
    p, q = np.array(p), np.array(q)
    along = (q - p) / np.hypot(*(q - p))
    bow = random.Random(a + b).choice((-0.7, 0.7)) * np.array((-along[1], along[0]))
    d = np.full(np.shape(x), -1e9)
    for t, r, side in ((0.0, 2.3, 0.0), (0.3, 2.1, 0.7), (0.55, 1.95, 1.0), (0.8, 2.1, 0.6), (1.0, 2.4, 0.0)):
        c = p + (q - p) * t + bow * side
        d = blend(d, r - np.hypot(x - c[0], z - c[1]), 0.9)
    return d


def neighbours(name, older=True, younger=True):
    return [(link, link[0] if link[1] == name else link[1]) for link in LINKS
            if link[4] and ((link[1] == name and older) or (link[0] == name and younger))]


def land(name, x, z, all_=False):
    """The land of a place with the necks to its older neighbours and their shores (all_: to the younger ones too)."""
    d = alone(name, x, z)
    for link, other in neighbours(name, True, all_):
        d = blend(blend(d, neck(link, x, z), 1.6), alone(other, x, z), 1.6)
    return d


def _to_shore(link):
    """A bridge reaches from shore to shore: its ends move along the way to where the snow stops."""
    a, b, p, q, grown = link
    if grown:
        return link
    p, q = np.array(p), np.array(q)
    t = np.linspace(-0.25, 1.25, 240)  # from a little further inside
    x, z = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    first = 40 if a == "bay" else int(np.flatnonzero(land(a, x, z) > 0.85)[-1])
    last = int(np.flatnonzero(land(b, x, z) > 0.85)[0])
    return a, b, (float(x[first]), float(z[first])), (float(x[last]), float(z[last])), grown


LINKS = [_to_shore(link) for link in LINKS]


def ways(name):
    """Bridges and necks of a place: {neighbour: (point here, point there, grown together)}."""
    return {**{b: (p, q, grown) for a, b, p, q, grown in LINKS if a == name}, **{a: (q, p, grown) for a, b, p, q, grown in LINKS if b == name}}


if __name__ == "__main__":
    import sys

    from PIL import Image
    gx, gz = np.meshgrid(np.arange(-50, 50, 0.1), np.arange(-24, 24, 0.1))
    d = alone("bay", gx, gz)
    for n in ORDER:
        d = np.maximum(d, land(n, gx, gz))
    c = np.where(d[..., None] > 0, (245, 250, 255), np.where(d[..., None] > -1, (110, 210, 230), (45, 160, 200))).astype(np.uint8)
    for a, b, p, q, grown in LINKS:
        for t in np.linspace(0, 1, 60):
            i, j = int((p[0] + (q[0] - p[0]) * t + 50) * 10), int((p[1] + (q[1] - p[1]) * t + 24) * 10)
            c[j - 1:j + 2, i - 1:i + 2] = (90, 180, 90) if grown else (150, 90, 50)
    Image.fromarray(c).save(sys.argv[1])
