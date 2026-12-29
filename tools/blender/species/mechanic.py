"""The mechanic of the kart workshop (docs/references/kart_workshop.jpg): blue dungarees with yellow buttons and a spanner. Nobody's pet: not in Catalog.RARITY."""
import math

import numpy as np

import shapes
from penguin_base import belly_and_back, lay, smooth, tuft
from shapes import blob, material, tube
from species.champions import BLACK
from species.friends import in_wing, lively_eyes, smile
from species.special import button
from species.wild import clear_face, dark_wings

DENIM, WASHED, DEEP, THREAD = "#4a80b8", "#74a6d6", "#33608f", "#f2dcae"
WAIST, BIB = 0.445, 0.590


def smooth_step(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def edge(a):
    """How high the dungarees reach at the angle a from the front: a bib in front, a lower one behind."""
    a = np.abs(a)
    front = 1 - smooth_step((a - 0.56) / 0.34)
    behind = smooth_step((a - 2.30) / 0.40)
    return WAIST + 0.012 + (BIB - WAIST - 0.012) * front + 0.105 * behind


def overalls(p, a, v, s):
    c = belly_and_back(p, a, v, s)
    top, side = edge(a), np.abs(a)
    cloth = np.ones(p.shape) * shapes.rgb(DENIM)
    cloth = lay(cloth, WASHED, np.exp(-((side - 0.35) / 0.55) ** 2 - ((v - 0.33) / 0.13) ** 2) * 0.55)
    cloth = lay(cloth, DEEP, np.clip((0.22 - v) / 0.22, 0, 1) * 0.55 + np.exp(-((side - 1.55) / 0.35) ** 2) * 0.30)
    cloth = lay(cloth, WASHED, 0.18 * (np.sin(a * 41 + 5 * np.sin(v * 23)) * np.sin(v * 95) > 0.35))
    dash = (np.sin(a * 62) > -0.25)
    cloth = lay(cloth, DEEP, smooth(0.0065 - np.abs(v - WAIST), 0.004) * 0.9)  # the belt
    for line in (WAIST - 0.018, WAIST + 0.018):
        cloth = lay(cloth, THREAD, smooth(0.0032 - np.abs(v - line), 0.003) * dash * 0.9)
    cloth = lay(cloth, THREAD, smooth(0.0032 - np.abs(v - top + 0.022), 0.003) * dash * (v > WAIST + 0.03) * 0.9)
    seam = (v < WAIST) & (side < 1)
    cloth = lay(cloth, DEEP, smooth(0.012 - side, 0.008) * seam * 0.9)
    cloth = lay(cloth, THREAD, smooth(0.008 - np.abs(side - 0.045), 0.006) * seam * (np.sin(v * 210) > -0.25) * 0.8)
    for x in (0.62, 1.62):  # the pockets at the hips and the seams at the sides
        curve = 0.10 * np.sin(np.clip((v - 0.30) / 0.13, 0, 1) * math.pi) if x < 1 else 0.0
        inside = (v < WAIST - 0.01) & ((v > 0.33) | (x > 1))
        cloth = lay(cloth, DEEP, smooth(0.012 - np.abs(side - x - curve), 0.008) * inside * 0.8)
        cloth = lay(cloth, THREAD, smooth(0.008 - np.abs(side - x - curve + 0.040), 0.006) * inside * (np.sin(v * 210) > -0.25) * 0.8)
    c = lay(c, cloth, smooth(top - v, 0.006))
    tail = ((np.pi - side) / 0.30) ** 2 + ((v - 0.225) / 0.050) ** 2  # the tail looks out
    c = lay(c, DEEP, smooth(1.22 - tail, 0.10))
    return lay(c, s["back"], smooth(1.0 - tail, 0.10))


def plate(name, outline, thick, mat):
    """A flat piece of steel: outline = (x, z) against the clock seen from the front, with cut edges."""
    q = np.array(outline, float)
    n = len(q)
    small = q * 1.0
    for k in range(n):  # a little smaller in front and behind: light runs along the edge
        d = q[(k + 1) % n] - q[k - 1]
        d = np.array((-d[1], d[0])) / max(np.linalg.norm(d), 1e-6)
        small[k] = q[k] + d * thick * 0.35
    rows = ((small, thick / 2), (q, thick * 0.18), (q, -thick * 0.18), (small, -thick / 2))
    v = [(x, y, z) for line, y in rows for x, z in line]
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)]
    f += [list(range(n))[::-1], [3 * n + k for k in range(n)]]
    o = shapes._object(name, v, shapes._outwards(v, f), mat)
    for part in o.data.polygons:
        part.use_smooth = False
    return o


def spanner(p):
    w, h, r = 0.026, 0.215, 0.066
    jaw = [(w, h - r * 1.15), (r * 0.92, h - r * 0.55), (r * 1.05, h + r * 0.25), (r * 0.72, h + r * 0.95), (r * 0.36, h + r * 0.80), (r * 0.40, h + r * 0.10), (0.0, h - r * 0.18),
           (-r * 0.40, h + r * 0.10), (-r * 0.36, h + r * 0.80), (-r * 0.72, h + r * 0.95), (-r * 1.05, h + r * 0.25), (-r * 0.92, h - r * 0.55), (-w, h - r * 1.15)]
    line = jaw + [(-x, -z) for x, z in jaw]
    o = plate("spanner", line, 0.042, material("steel", "#b9c4d0", 0.30))
    lean = 0.95
    for q in o.data.vertices:
        x, z = q.co.x, q.co.z
        q.co.x, q.co.z = x * math.cos(lean) + z * math.sin(lean), -x * math.sin(lean) + z * math.cos(lean)
    p.hold("Spanner", "R", in_wing(p, "R", 0.86) + np.array((0, -0.050, 0)), [o])


def dress(p):
    lively_eyes(p, "#5b82c4")
    tuft(p, BLACK, size=0.12)
    denim, deep, thread = material("denim", DENIM, 0.9), material("denim_deep", DEEP, 0.9), material("thread", THREAD, 0.9)
    gold = material("gold", "#fbb927", 0.3)
    # the upper edge is thick
    around = np.linspace(-math.pi, math.pi, 56, endpoint=False)
    p.add("Body", tube("hem", [p.at("Body", a, float(edge(a)), 0.004) for a in around], 0.0125, denim, 6, 1, closed=True))
    for side in (-1, 1):
        way = [(0.40, 0.575), (0.50, 0.625), (0.72, 0.690), (1.10, 0.750), (1.60, 0.765), (2.10, 0.725), (2.50, 0.640), (2.72, 0.555)]
        pts = [p.at("Body", side * a, v, 0.012) for a, v in way]
        # a flat strap lying on the shoulder: a tube pressed onto the skin
        path = [np.array(q) for q in pts]
        n, rings = 8, []
        fine = [path[0]]
        for k in range(len(path) - 1):
            q = [path[min(max(k + i, 0), len(path) - 1)] for i in (-1, 0, 1, 2)]
            for t in (0.5, 1.0):
                fine.append(0.5 * (2 * q[1] + (q[2] - q[0]) * t + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * t * t + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * t ** 3))
        for k, q in enumerate(fine):
            d = fine[min(k + 1, len(fine) - 1)] - fine[max(k - 1, 0)]
            up = q * (1, 1, 0.35)
            across = np.cross(d, up)
            across /= np.linalg.norm(across)
            up = np.cross(across, d)
            up /= np.linalg.norm(up)
            rings.append([tuple(q + across * 0.046 * math.copysign(abs(math.cos(b)) ** 0.5, math.cos(b)) + up * 0.014 * math.sin(b)) for b in np.arange(n) * 2 * math.pi / n])
        v = [q for ring in rings for q in ring]
        f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(len(rings) - 1) for k in range(n)] + [list(range(n))[::-1], [(len(rings) - 1) * n + k for k in range(n)]]
        p.add("Body", shapes._object("strap", v, shapes._outwards(v, f), denim))
        at, out = p.at("Body", side * 0.415, 0.578, 0.018), p.normal("Body", side * 0.415, 0.578)
        p.add("Body", button("button", at, out, 0.036, 0.022, gold, 16))
        # trouser legs with a turned-up edge
        x = side * p.r * 0.49
        low = -p.body_z
        p.add("Body", blob("leg", (0.168, 0.170, 0.120), (x, -0.050, low + 0.165), denim, around=16, rings=8),
              tube("cuff", [(x + 0.140 * math.cos(b), -0.050 + 0.142 * math.sin(b), low + 0.095) for b in np.arange(14) * 2 * math.pi / 14], 0.024, deep, 7, 1, closed=True))
    # the pocket on the bib: a patch that follows the skin
    def patch(k, out):
        line = [(-1, 1), (-0.33, 1), (0.33, 1), (1, 1), (1, 0.1), (0.93, -0.55), (0.6, -0.93), (0.2, -1), (-0.2, -1), (-0.6, -0.93), (-0.93, -0.55), (-1, 0.1)]
        return [tuple(p.at("Body", 0.225 * x * k, 0.500 + 0.045 * z * k, out)) for x, z in line]
    rows = patch(1.0, 0.001) + patch(0.97, 0.012) + patch(0.86, 0.014) + patch(0.45, 0.015)
    n = 12
    f = [[j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k] for j in range(3) for k in range(n)] + [[3 * n + k for k in range(n)]]
    o = shapes._object("pocket", rows, f, material("denim_light", "#5a90c6", 0.9))
    if sum(q.normal.y * q.area for q in o.data.polygons) > 0:
        o.data.flip_normals()
    p.add("Body", o)
    ring = patch(0.84, 0.0165)
    for k in range(n):  # its stitches
        a, b = np.array(ring[k]), np.array(ring[(k + 1) % n])
        count = max(1, round(np.linalg.norm(b - a) / 0.032))
        for i in range(count):
            p.add("Body", tube("stitch", [a + (b - a) * (i + 0.2) / count, a + (b - a) * (i + 0.8) / count], 0.0036, thread, 4, 1))
    spanner(p)
    smile(p, 0.42)
    dark_wings(p)


SPECIES = {"mechanic": dict(back=BLACK, belly="#fbf8f2", under="#4d5265", cap=BLACK, face="#fdfbf7", iris="#2b3d63", leg=DENIM, top=1.70, paint_head=clear_face, paint_body=overalls, dress=dress)}
