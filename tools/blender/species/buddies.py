"""waldek, tofina, pug (docs/references/penguins_17.jpg)."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

from penguin_base import lay, oval, plain, smooth
from shapes import blob, join, lathe, material, sheet, tube
from species.dressed import unit
from species.faces import new_mesh, skin
from species.forest import props
from species.friends import chubby, lashes, lively_eyes
from species.heroes import band, flat, shift
from species.heroes import skin as body_skin
from species.special import button, turned
from species.wild import dark_wings, locks, strands

TAU = 2 * math.pi


# --- shared ---

def curved(x, table):
    """A soft line through (x, y) pairs."""
    xs, ys = np.array(table).T
    fine = np.linspace(xs[0], xs[-1], 600)
    y = np.interp(fine, xs, ys)
    pad = 11
    k = np.hanning(2 * pad + 1)
    y[pad:-pad] = np.convolve(y, k / k.sum(), "valid")
    return np.interp(x, fine, y)


def stroke(x, z, line, wide, soft=0.006):
    """A painted line through points (x, z); thin at both ends."""
    q = np.array(line, float)
    best = np.full(np.shape(x), 9.0)
    n = len(q) - 1
    for i in range(n):
        d = q[i + 1] - q[i]
        t = np.clip(((x - q[i][0]) * d[0] + (z - q[i][1]) * d[1]) / max(np.dot(d, d), 1e-9), 0, 1)
        far = np.hypot(x - q[i][0] - d[0] * t, z - q[i][1] - d[1] * t)
        k = (i + t) / n
        best = np.minimum(best, far + wide * (1 - np.clip(4 * np.minimum(k, 1 - k) + 0.25, 0, 1)))
    return smooth(wide - best, soft)


def no_beak(p):
    for o in [o for o in p.on["Head"] if o.name.split(".")[0] in ("beak", "mouth")]:
        p.on["Head"].remove(o)
        bpy.data.objects.remove(o)


def collar(p, height, half, cloth, edge, tag_at, tag, out=0.034):
    """A band round the neck with a golden ring and a tag (objects round (0, 0, 0) = the ring)."""
    def place(a, z, out=0.0):
        return skin(p, a, z, out)
    p.add("Body", band(place, height, flat(half, 0.022, -0.03), [edge, cloth, cloth, cloth, cloth, edge, cloth], 44))
    gold = material("gold", "#eeb636", 0.28)
    at = place(0.0, height(0.0) + tag_at, out)
    p.add("Body", tube("ring", [at + np.array((0, 0.030 * math.cos(t), 0.034 * math.sin(t))) for t in np.linspace(0, TAU, 10, endpoint=False)], 0.0085, gold, 6, 2,
                       closed=True, up=(1, 0, 0)))
    p.sway("Tag", "Body", at + np.array((0, -0.026, -0.022)), tag)


def hand_of(p):
    """The wings: only the inner side is light."""
    dark_wings(p)


# --- waldek: the strongest of them all ---

NAVY, SNOW, RED = "#3d4a66", "#fbfbfd", "#cc3a40"
#         height: half width, half depth
TORSO = ((0.090, 0.00, 0.00), (0.110, 0.20, 0.17), (0.150, 0.295, 0.250), (0.220, 0.345, 0.285), (0.330, 0.340, 0.275), (0.430, 0.325, 0.262), (0.530, 0.330, 0.268),
         (0.640, 0.355, 0.292), (0.760, 0.392, 0.325), (0.890, 0.418, 0.345), (1.000, 0.405, 0.330), (1.080, 0.385, 0.290), (1.140, 0.325, 0.235), (1.185, 0.22, 0.15), (1.210, 0.0, 0.0))
SCOOP = ((0.612, -0.02), (0.622, 0.045), (0.645, 0.110), (0.70, 0.172), (0.80, 0.226), (0.90, 0.250), (1.00, 0.255), (1.21, 0.245))
ARMHOLE = ((0.60, 0.60), (0.635, 0.44), (0.665, 0.385), (0.72, 0.352), (0.90, 0.336), (1.00, 0.330), (1.21, 0.325))
BEHIND = ((0.60, 0.60), (0.650, 0.46), (0.700, 0.395), (0.78, 0.375), (0.90, 0.365), (1.00, 0.350), (1.21, 0.325))


def torso(p, a, v):
    """A V instead of an egg: a big chest, a small waist, the tail."""
    a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float))
    z = -p.h * np.cos(math.pi * np.clip(v, 0, 1))
    high = z + p.body_z
    rows = np.array(TORSO)
    wide, deep = curved(high, rows[:, :2]), curved(high, rows[:, [0, 2]])
    aa, front, back = np.abs(a), np.cos(a) > 0, np.cos(a) < 0
    more = front * 0.042 * np.exp(-((aa - 0.47) / 0.36) ** 2 - (np.where(high > 0.87, high - 0.87, (high - 0.87) * 1.35) / 0.115) ** 2)  # chest
    more = more + front * 0.010 * np.exp(-((aa - 0.18) / 0.13) ** 2 - ((high - 0.665) / 0.035) ** 2)  # belly
    more = more + back * 0.026 * np.exp(-((math.pi - aa - 0.55) / 0.34) ** 2 - ((high - 0.90) / 0.13) ** 2)  # shoulder blades
    off = math.pi - aa
    up = np.where(high > 0.28, np.clip(1 - (high - 0.28) / 0.17, 0, 1) ** 2.2, np.clip(1 - (0.28 - high) / 0.13, 0, 1) ** 0.9)
    tail = 0.20 * np.exp(-(off / 0.30) ** 2) * up
    s, c = np.sin(a), np.cos(a)
    return np.stack((s * (wide + more), -c * (deep + more) + tail, z), axis=-1)


def torso_normal(p, a, v):
    e = 0.008
    v = np.clip(np.asarray(v, float), 0.004, 0.996)
    n = np.cross(torso(p, a + e, v) - torso(p, a - e, v), torso(p, a, v + e / 3) - torso(p, a, v - e / 3))
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def waldek_body(q, a, v, s):
    class P:
        h, body_z = s["body"][1], 0.09 + s["body"][1]
    xyz = torso(P, a, v)
    x, z, front = np.abs(xyz[..., 0]), xyz[..., 2] + P.body_z, np.cos(a) > 0
    aa = np.abs(a)
    c = plain(q, NAVY)
    c = lay(c, "#2f3a53", np.clip((0.33 - z) / 0.3, 0, 1) * 0.5)
    chest = smooth(1.22 - aa - 1.1 * np.clip((z - 0.93) / 0.28, 0, 1) ** 1.3, 0.03) * (z > 0.45)
    chest = np.maximum(chest, oval(x, z, 0, 0.34, 0.225, 0.155, 0.012) * front)
    white = lay(plain(q, SNOW), "#d5dae8", np.clip((0.95 - z) / 0.8, 0, 1) * 0.6)
    lines = [[(0.0, 0.745), (0.0, 0.86), (0.0, 0.985)], [(0.0, 0.752), (0.05, 0.735), (0.12, 0.735), (0.19, 0.765), (0.235, 0.82)], [(0.0, 0.615), (0.0, 0.67), (0.0, 0.725)],
             [(0.012, 0.672), (0.05, 0.665), (0.095, 0.680)], [(0.07, 1.005), (0.14, 1.035), (0.215, 1.045)]]
    for line, wide in zip(lines, (0.0055, 0.0065, 0.0045, 0.0045, 0.0045)):
        white = lay(white, "#8f9ab8", stroke(x, z, line, wide * 2.2, 0.018) * 0.30 * front)
        white = lay(white, "#7a86a6", stroke(x, z, line, wide) * 0.85 * front)
    c = lay(c, white, chest)
    # the top
    inner, outer, rear = (np.interp(z, *np.array(t).T) for t in (SCOOP, ARMHOLE, BEHIND))
    cloth = np.where(front, smooth(x - inner, 0.006) * smooth(outer - x, 0.006), smooth(rear - x, 0.006) * smooth(1.105 + 0.22 * np.maximum(0, x - 0.12) - z, 0.006))
    cloth = cloth * smooth(z - 0.40, 0.01)
    red = lay(plain(q, RED), "#9c2430", np.clip(0.5 + 0.5 * np.sin(aa * 9 + z * 30), 0, 1) * np.clip((0.66 - z) / 0.16, 0, 1) * 0.35)
    red = lay(red, "#a3262f", (1 - front) * stroke(x, z, [(0.06, 0.70), (0.13, 0.78), (0.17, 0.90)], 0.010, 0.02) * 0.5)
    return lay(c, red, cloth)


def waldek_head(p, a, v, s):
    x, z, front = np.abs(p[..., 0]), p[..., 2], smooth(0.16 - p[..., 1] - 0.25 * np.clip(-0.5 - p[..., 2], 0, 1), 0.04)
    c = plain(p, NAVY)
    face = np.maximum(oval(x, z, 0.40, 0.17, 0.33, 0.46, 0.03), oval(x, z, 0.0, -0.50, 0.92, 0.50, 0.03))
    face = np.maximum(face, oval(x, z, 0.60, -0.28, 0.34, 0.36, 0.03))
    return lay(c, lay(plain(p, SNOW), "#d5dae8", np.clip((-0.45 - z) / 0.5, 0, 1) * 0.6), face * front)


def new_body(p):
    """A finer skin: muscles need more points than an egg."""
    old = p.parts["Body"]
    around, rings = 48, 36
    new = lathe("torso", p.r, p.h, 0.0, old.data.materials[0], around=around, rings=rings)
    a = np.tile((np.arange(around + 1) / around - 0.5) * TAU, rings + 1)
    v = np.repeat(np.arange(rings + 1) / rings, around + 1)
    new.data.vertices.foreach_set("co", torso(p, a, v).ravel())
    new.data.update()
    n = torso_normal(p, a, v)
    n[v == 0], n[v == 1] = (0, 0, -1), (0, 0, 1)
    new.data.normals_split_custom_set_from_vertices(n.tolist())
    new.data.update()
    old.data = new.data
    bpy.data.objects.remove(new)
    egg = p.at, p.normal
    p.at = lambda part, a, v, out=0.0: torso(p, a, v) + torso_normal(p, a, v) * out if part == "Body" else egg[0](part, a, v, out)
    p.normal = lambda part, a, v: torso_normal(p, a, v) if part == "Body" else egg[1](part, a, v)


def on_torso(p, x, z, out=0.0, back=False):
    """A place on the skin with this x (metres from the middle)."""
    v = math.acos(min(1.0, max(-1.0, (p.body_z - z) / p.h))) / math.pi
    low, high = 0.0, math.pi / 2
    for _ in range(24):
        mid = (low + high) / 2
        q = torso(p, math.pi - mid if back else mid, v)
        low, high = (mid, high) if q[0] < abs(x) else (low, mid)
    a = math.copysign(math.pi - low if back else low, x if x else 1)
    return p.at("Body", a, v, out)


def gym_top(p):
    """The top is painted on the chest; its hems are round."""
    hem = material("hem", "#a92831", 0.8)
    for side in (-1, 1):
        scoop = [on_torso(p, side * x, z, 0.001) for z, x in ((0.622, 0.045), (0.645, 0.110), (0.70, 0.172), (0.80, 0.226), (0.90, 0.250), (1.00, 0.255), (1.09, 0.250), (1.14, 0.246))]
        hole = [on_torso(p, side * np.interp(z, *np.array(t).T), z, 0.001, back) for t, back, zs in
                ((ARMHOLE, False, (1.10, 1.03, 0.90, 0.80, 0.73, 0.70)), (BEHIND, True, (0.785, 0.84, 0.90, 1.00, 1.08, 1.12))) for z in zs]
        hole.insert(6, p.at("Body", side * math.pi / 2, math.acos((p.body_z - 0.715) / p.h) / math.pi, 0.001))
        p.add("Body", tube("hem", hole, 0.0085, hem, 5, 2), tube("hem", scoop, 0.0085, hem, 5, 3))
    bow = [on_torso(p, x, z, 0.001) for x, z in ((-0.045, 0.622), (-0.02, 0.612), (0.02, 0.612), (0.045, 0.622))]
    neck = [on_torso(p, x, 1.105 + 0.22 * max(0.0, abs(x) - 0.12), 0.001, True) for x in np.linspace(-0.27, 0.27, 9)]
    p.add("Body", tube("hem", bow, 0.0085, hem, 5, 2), tube("hem", neck, 0.0085, hem, 5, 2))


def weight_belt(p):
    leather, dark = material("belt", "#8a5230", 0.6), material("belt_dark", "#643820", 0.7)
    gold = material("gold", "#eeb636", 0.28)
    middle, half = 0.430, 0.092
    place = body_skin(p)

    def around(a, z, out=0.0):  # stiff: it does not follow the tail
        q = place(a, z, out)
        far = 0.36 + out if abs(a) > 2.2 else 9.0
        r = math.hypot(q[0], q[1])
        return q * np.array((min(1.0, far / r), min(1.0, far / r), 1.0))

    def high(_a):
        return middle
    p.add("Body", band(around, high, flat(half, 0.030, -0.03), [dark, leather, leather, leather, leather, dark, leather], 56))
    for k in (-1, 1):  # stitches
        for i in range(30):
            a = TAU * i / 30 + 0.05
            if abs((a + math.pi) % TAU - math.pi) > 0.32:
                p.add("Body", tube("stitch", [around(a + d, middle + k * half * 0.74, 0.0315) for d in (-0.050, 0.050)], 0.0036, material("stitch", "#c79468", 0.8), 3, 1))

    def front(x, z, out):
        w = np.interp(z, *np.array(TORSO)[:, :2].T)
        return around(math.asin(x / w), z, out)
    frame = [front(x * 0.088, middle + z * 0.108, 0.052) for x, z in ((-1, -0.75), (-1, 0.75), (-0.78, 1), (0.78, 1), (1, 0.75), (1, -0.75), (0.78, -1), (-0.78, -1))]
    p.add("Body", tube("buckle", frame, 0.0165, gold, 8, 3, closed=True, up=(0, 1, 0)),
          tube("prong", [front(-0.088, middle, 0.056), front(-0.03, middle, 0.064), front(0.012, middle, 0.052)], [0.015, 0.012, 0.010], gold, 8, 4),
          tube("loop", [front(0.150, middle + z, out) for z, out in ((-0.100, 0.02), (-0.095, 0.045), (0.0, 0.048), (0.095, 0.045), (0.100, 0.02))], 0.013, leather, 7, 3, wide=1.7, up=(0, 1, 0)))
    for x in (-0.20, -0.145, 0.045):
        p.add("Body", blob("hole", (0.011, 0.006, 0.011), front(x, middle, 0.031), material("hole", "#3f2214", 0.8), around=8, rings=5))

    def tongue(u, v):  # the round end of the belt
        x, z = 0.085 + 0.175 * v, (2 * u - 1) * half * 0.80 * math.sqrt(max(0.0, 1 - max(0.0, (v - 0.6) / 0.4) ** 2))
        return front(x, middle + z, 0.031 + 0.012 * (1 - abs(2 * u - 1) ** 4))
    p.add("Body", sheet("tongue", tongue, 8, 10, dark, both=True))


def thighs(p):
    navy = material("back", NAVY)
    for side in (-1, 1):
        p.add("Body", blob("thigh", (0.158, 0.170, 0.145), (side * 0.182, -0.045, 0.200 - p.body_z), navy, around=18, rings=12))


def arms(p):
    """Shoulder, upper arm, a forearm on a hinge (channel "flame": bent) and a biceps that pops up with it. Laid out as it hangs, seen from the front."""
    skin_, line = material("back", NAVY), material("muscle", "#455373", 0.62)
    for side, tag in ((-1, "L"), (1, "R")):
        wing = p.parts["Wing" + tag]
        origin = np.array((side * 0.455, 0.030, 1.015))
        turn = Matrix.Rotation(-0.13 * side, 3, "Y")

        def local(x, y, z, side=side, origin=origin, turn=turn):
            return np.array(turn.inverted() @ Vector(np.array((side * x, y, z)) - origin))
        shoulder, middle, elbow = (0.455, 0.030, 1.010), (0.570, 0.045, 0.825), (0.632, 0.045, 0.640)
        parts = [blob("upper", (0.170, 0.172, 0.190), local(0.472, 0.030, 0.985), skin_, rot=(0, side * 0.50, 0), around=18, rings=12),
                 tube("arm", [local(*shoulder), local(*middle), local(0.608, 0.045, 0.72), local(*elbow)], [0.120, 0.138, 0.126, 0.106], skin_, 14, 4, up=(0, 1, 0)),
                 blob("biceps", (0.108, 0.112, 0.142), local(0.560, -0.025, 0.795), line, rot=(0, side * 0.26, 0), around=14, rings=10),
                 blob("triceps", (0.112, 0.100, 0.135), local(0.622, 0.090, 0.825), skin_, rot=(0, side * 0.30, 0), around=14, rings=9)]
        new_mesh(wing, parts)
        wing.location = origin
        wing.rotation_euler = (0, -0.13 * side, 0)
        # one more biceps: flat in the arm, a ball when the arm is bent; it lies on the outer side, which is the upper one of a lifted arm
        at = local(0.600, 0.005, 0.80)
        p.flame("Biceps" + tag, "Wing" + tag, at, [blob("pop", (0.105, 0.098, 0.046), (0, 0, 0), line, around=14, rings=9)])
        pivot = local(*elbow)

        def low(x, y, z, local=local, pivot=pivot):
            return local(x, y, z) - pivot
        fore = [blob("elbow", (0.107, 0.107, 0.107), (0, 0, 0), skin_, around=12, rings=9),
                tube("fore", [low(0.632, 0.045, 0.650), low(0.652, 0.030, 0.560), low(0.640, 0.0, 0.460), low(0.612, -0.025, 0.365), low(0.598, -0.035, 0.320)],
                     [0.108, 0.134, 0.122, 0.086, 0.074], skin_, 14, 3, up=(0, 1, 0)),
                blob("cord", (0.066, 0.076, 0.125), low(0.708, 0.010, 0.535), skin_, rot=(0, -side * 0.10, 0), around=12, rings=9),
                blob("fist", (0.082, 0.092, 0.080), low(0.585, -0.045, 0.285), skin_, around=14, rings=9)]
        for i in range(4):  # fingers rolled in, to the front
            fore.append(blob("finger", (0.040, 0.0265, 0.042), low(0.548 - 0.004 * abs(i - 1.5), -0.108 + 0.041 * i, 0.262 - 0.004 * abs(i - 1.5)), skin_, rot=(0, side * 0.35, 0), around=8, rings=6))
        fore.append(tube("thumb", [low(0.600, -0.105, 0.315), low(0.565, -0.140, 0.290), low(0.535, -0.128, 0.262)], [0.026, 0.028, 0.022], skin_, 9, 4))
        fore.append(blob("tip", (0.022, 0.022, 0.022), low(0.535, -0.128, 0.262), skin_, around=9, rings=6))
        p.flap("Fore" + tag, "Wing" + tag, pivot, (0, -side, 0), fore)
        if side > 0:
            p.fist = pivot + np.array(Matrix.Rotation(-BENT, 3, "Y") @ Vector(low(0.585, -0.045, 0.285)))  # with the arm bent


def headband(p):
    blue, dark = material("headband", "#3f86cf", 0.75), material("headband_dark", "#2d68a8", 0.8)
    hr, hh = p.hr, p.hr * 0.95

    def place(a, z, out=0.0):
        v = math.acos(min(1.0, max(-1.0, -z / hh))) / math.pi
        n = p.normal("Head", a, v)
        return p.at("Head", a, v) + unit((n[0], n[1], 0)) * out

    def high(a):
        return 0.150 + 0.022 * math.cos(a)
    half = 0.050
    p.add("Head", band(place, high, [(-half, -0.02), (-half, 0.014), (-half * 0.7, 0.024), (-0.006, 0.021), (0.002, 0.017), (0.012, 0.022), (half * 0.75, 0.022), (half, 0.010), (half, -0.03)],
                       [dark, blue, blue, dark, blue, blue, blue, dark, dark], 40))
    for a0, a1, dz in ((-0.95, -0.35, 0.014), (0.35, 1.05, -0.018), (1.9, 2.7, 0.012), (-2.7, -1.9, -0.014)):
        p.add("Head", tube("fold", [place(a0 + (a1 - a0) * t, high(a0) + dz + 0.010 * math.sin(3 * t), 0.0235) for t in (0, 0.33, 0.66, 1)], [0.001, 0.005, 0.005, 0.001], dark, 5, 3))
    # short hair: a cap and thick locks combed up and to its left
    hair, shine = material("tuft", "#302c34", 0.55), material("tuft_light", "#4a444d", 0.55)

    def cap(u, v):
        a = TAU * u
        z0 = high(a) + 0.030
        z = z0 + (hh * 1.0 - z0) * math.sin(math.pi / 2 * v)
        q = place(a, min(z, hh * 0.9999), 0.0)
        ripple = 0.006 * math.sin(a * 13 + 5 * v)
        return q + np.array((q[0], q[1], q[2] * 0.6)) / hr * (0.040 + ripple) + np.array((0, 0, 0.018 * v))
    p.add("Head", sheet("hair", cap, 40, 8, hair, closed=True, caps=True))
    #          x, y, length, lean to its left, to the front
    spikes = ((-0.165, -0.095, 0.085, -0.75, 0.10), (-0.115, -0.165, 0.090, -0.30, 0.55), (-0.050, -0.185, 0.095, 0.15, 0.65), (0.020, -0.175, 0.105, 0.45, 0.60), (0.085, -0.140, 0.140, 0.55, 0.30),
              (0.140, -0.095, 0.110, 0.85, 0.2), (0.185, -0.02, 0.080, 1.20, 0.0), (-0.185, 0.02, 0.070, -1.05, -0.2), (-0.085, -0.05, 0.110, -0.10, 0.1), (0.02, -0.04, 0.130, 0.35, 0.05),
              (0.100, 0.02, 0.115, 0.75, -0.1), (-0.12, 0.115, 0.075, -0.55, -0.7), (0.0, 0.120, 0.090, 0.25, -0.75), (0.115, 0.125, 0.080, 0.85, -0.7))
    for i, (x, y, long, lean, ahead) in enumerate(spikes):
        z = hh * math.sqrt(max(0.02, 1 - (x / hr) ** 2 - (y / hr / 0.92) ** 2)) + 0.014
        way = unit((math.sin(lean), -math.sin(ahead) * 0.8, 0.85 * math.cos(lean)))
        side = np.array((0.50, 0.0, 0.10))
        at = np.array((x, y, z))
        p.add("Head", tube("spike", [at - way * 0.06, at + way * long * 0.30, at + way * long * 0.70 + side * long * 0.20, at + way * long + side * long * 0.60],
                           [0.056, 0.058, 0.036, 0.003], shine if i in (3, 8, 10) else hair, 8, 2, wide=1.3, up=(0, 1, 0)))


def waldek_face(p):
    ink = material("brow", "#2a262e", 0.6)
    for side in (-1, 1):  # friendly brows, a little raised outside
        def on(a, v, out=0.012, side=side):
            return p.at("Head", side * a, v, out)
        p.add("Head", tube("brow", [on(0.20, 0.578), on(0.30, 0.613), on(0.46, 0.638), on(0.66, 0.615)], [0.008, 0.017, 0.019, 0.004], ink, 8, 5, wide=0.8))
    for o in p.on["Head"] + [p.parts["Jaw"]]:  # the corners of the beak go up: a grin
        if o.name.split(".")[0] in ("beak", "mouth", "Jaw"):
            for q in o.data.vertices:
                q.co.z += 0.042 * min(1.0, abs(q.co.x) / 0.13) ** 2
            o.data.update()
    p.parts["Jaw"].rotation_euler = (0.16, 0, 0)


BENT = 0.9  # how much the arms are bent (channel "flame") under the barbell, see scripts/world/tricks/buddies.gd


def barbell(finger=False):
    """A fish frozen in a block of ice at each end."""
    steel, ice, edge = material("steel", "#9aa6b8", 0.3), material("ice_block", "#a9dcf5", 0.15), material("ice_edge", "#e3f6ff", 0.2)
    fish, eye = material("fish", "#f08a34", 0.5), material("arc", "#2b2830")
    up = 0.115 if finger else 0.0
    parts = [tube("bar", [(-0.84, 0, up), (0, 0, up), (0.84, 0, up)], 0.024, steel, 8, 1, up=(0, 1, 0))]
    for side in (-1, 1):
        x = side * 0.715
        parts.append(turned("ice", (x, 0, up - 0.145), (0, 0, 1), ((-0.02, 0), (0, 0.02), (0, 0.27), (-0.02, 0.29)), ice, (0.140, 0.140), up=(0, 1, 0), corner=0.42, around=16))
        for look in (-1,):  # only the front is ever seen
            y = look * 0.134
            parts += [blob("fish", (0.078, 0.014, 0.046), (x - side * 0.012, y, up), fish, around=12, rings=7), blob("fish", (0.030, 0.012, 0.050), (x + side * 0.075, y, up), fish, around=8, rings=6),
                      blob("eye", (0.011, 0.008, 0.011), (x - side * 0.052, y + look * 0.010, up + 0.012), eye, around=6, rings=5), blob("glint", (0.012, 0.007, 0.045), (x - 0.095, y, up + 0.075), edge, rot=(0, 0.5, 0), around=6, rings=5)]
    if finger:
        parts.append(tube("finger", [(0, 0, -0.02), (0, 0, 0.055), (0, 0, 0.088)], [0.036, 0.034, 0.024], material("back", NAVY), 9, 3, up=(0, 1, 0)))
    return parts


def gym(p):
    """The barbell of the trick: 1 = on the ground, 2 = over the head, 3 = on one finger, 4 = before the chest."""
    foot = p.parts["FootR"]
    lying = barbell()
    turn = foot.rotation_euler.to_matrix().to_4x4().inverted()
    for o in lying:
        o.data.transform(turn)
    props(p, "1", "BarbellA", "FootR", turn @ (Vector((0, -0.60, 0.150)) - foot.location), lying)
    props(p, "2", "BarbellB", "Body", (0, -0.045, 1.830 - p.body_z), barbell())
    props(p, "4", "BarbellD", "Body", (0, -0.560, 1.020 - p.body_z), barbell())
    props(p, "3", "BarbellC", "WingR", p.fist, barbell(True), hold="R")


def waldek(p):
    lively_eyes(p, "#35507d", 0.0)
    new_body(p)
    gym_top(p)
    weight_belt(p)
    thighs(p)
    arms(p)
    waldek_face(p)
    chubby(p, 0.10, -0.12, 0.13)
    headband(p)
    gym(p)


# --- tofina: a spaniel ---

HONEY, CREAM, DARK_HONEY = "#dba561", "#fae7c4", "#bb7f40"


def tofina_body(p, a, v, s):
    aa = np.abs(a)
    c = strands(plain(p, HONEY), a, v, 0.035)
    c = lay(c, DARK_HONEY, np.clip((0.30 - v) / 0.3, 0, 1) * 0.40)
    edge = 0.92 - 0.42 * np.clip((0.22 - v) / 0.22, 0, 1) ** 2 - 0.10 * np.clip((v - 0.62) / 0.38, 0, 1)
    mask = smooth(edge + locks(2 - v + 0.10 * aa, 12, 0.07) - aa, 0.03) * smooth(v - 0.045, 0.03)
    light = lay(strands(plain(p, CREAM), a, v, 0.012), "#e3c79a", np.clip((0.32 - v) / 0.32, 0, 1) * 0.6)
    return lay(c, light, mask)


def tofina_head(p, a, v, s):
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.05
    c = strands(plain(p, HONEY), a, v, 0.035)
    c = lay(c, DARK_HONEY, oval(x, z, 0.50, 0.08, 0.30, 0.36, 0.25) * front * 0.22)
    blaze = np.interp(z, (-0.3, 0.0, 0.25, 0.55, 0.80, 0.95), (0.40, 0.155, 0.13, 0.19, 0.17, 0.0))
    c = lay(c, "#f4d9a9", smooth(blaze - x, 0.07) * front * 0.9)
    c = lay(c, strands(plain(p, CREAM), a, v, 0.012), oval(x, z, 0.0, -0.58, 0.72, 0.42, 0.06) * front)
    brow = stroke(x, z, [(0.34, 0.45), (0.46, 0.52), (0.60, 0.47)], 0.028, 0.02)
    c = lay(c, "#7a4a22", brow * front * 0.9)
    return lay(c, "#f59a86", oval(x, z, 0.72, -0.27, 0.17, 0.10, 0.14) * front * 0.65)


def tofina_muzzle(p):
    no_beak(p)
    cream, ink, nose = material("muzzle", CREAM), material("ink", "#6b4027", 0.6), material("nose", "#46281d", 0.22)
    middle, size = np.array((0, -0.270, -0.098)), np.array((0.142, 0.160, 0.088))

    def at(a, h, out=1.0):
        r = math.sqrt(max(0.0, 1 - h * h))
        y = -math.cos(a) * r
        pads = 1 + 0.10 * math.exp(-((abs(a) - 0.55) / 0.35) ** 2 - ((h + 0.35) / 0.4) ** 2)
        x = math.sin(a) * r * (1 - 0.32 * max(0.0, -y) ** 2) * pads
        return middle + np.array((x, y * pads, h - 0.10 * abs(math.sin(a)) * 0)) * size * out
    p.add("Head", sheet("muzzle", lambda u, v: at(TAU * u, -math.cos(math.pi * min(0.999, max(0.001, v)))), 28, 14, cream, closed=True),
          blob("bridge", (0.066, 0.150, 0.062), (0, -0.270, -0.035), cream, rot=(0.30, 0, 0), around=14),
          blob("nose", (0.054, 0.042, 0.039), (0, -0.422, -0.060), nose, rot=(-0.20, 0, 0), around=18, rings=11),
          blob("glint", (0.020, 0.008, 0.010), (-0.014, -0.452, -0.036), material("shine", "#ffffff", 0.2), rot=(-0.7, 0, 0), around=8, rings=6),
          tube("lip", [(0, -0.434, -0.092), (0, -0.430, -0.110), (0, -0.421, -0.128)], 0.0055, ink, 6, 3, up=(1, 0, 0)))
    for side in (-1, 1):
        smile = [at(side * a, h, 1.012) for a, h in ((0.0, -0.36), (0.25, -0.60), (0.60, -0.66), (0.95, -0.46), (1.18, -0.10), (1.26, 0.10))]
        p.add("Head", tube("smile", smile, [0.005, 0.0065, 0.0065, 0.0065, 0.006, 0.003], ink, 6, 4))
        for a, h in ((0.55, -0.08), (0.72, 0.02), (0.66, -0.26)):
            p.add("Head", blob("dot", (0.0052, 0.0040, 0.0052), at(side * a, h, 1.0), ink, around=6, rings=5))
    # below the smile: the beak
    root = np.array((0, -0.235, -0.165))
    orange, mouth = material("jaw", "#f0962c", 0.4), material("mouth", "#7d2430")
    p.add("Head", blob("throat", (0.085, 0.110, 0.022), (0, -0.290, -0.160), mouth, around=14))

    def lower(u, v):
        a, t = TAU * u, v
        k = max(0.0, 1 - max(0.0, (t - 0.30) / 0.70) ** 2.2) ** 0.6 * (0.8 + 0.2 * min(1.0, t / 0.3))
        up = math.sin(a)
        return (math.cos(a) * 0.092 * k, 0.03 - 0.200 * t, (0.012 if up > 0 else 0.046) * up * k + 0.004)
    new_mesh(p.parts["Jaw"], [sheet("jaw", lower, 18, 9, orange, closed=True, caps=True),
                              blob("tongue", (0.050, 0.075, 0.012), (0, -0.085, 0.012), material("tongue", "#f0707a"), around=12)])
    p.parts["Jaw"].location = root


def spaniel_ears(p):
    """Long wavy ears: a soft thick leaf, combed into waves, with curls along its edge."""
    fur, dark = material("fur_ear", "#d2954e", 0.85), material("fur_dark", "#c4863f", 0.9)
    for side, tag in ((-1, "L"), (1, "R")):
        pivot = np.array((side * 0.232, 0.045, 0.165))
        long = 0.600

        wide, thick = unit((side * 0.66, 0.75, 0)), unit((side * 0.75, -0.66, 0))  # it opens to the front

        def spine(v, side=side):
            """The middle line: out over the cheek, then down."""
            return np.array((side * (0.115 * math.sin(math.pi / 2 * min(1.0, v / 0.42)) + 0.020 * v), 0.050 * v, 0.045 - long * v + 0.045 * math.sin(math.pi * min(1.0, v / 0.3))))

        def half(v):
            return float(np.interp(v, (0, 0.10, 0.30, 0.55, 0.80, 0.93, 1.0), (0.050, 0.088, 0.128, 0.160, 0.158, 0.115, 0.045)))

        def leaf(u, v, side=side):
            a = TAU * u
            c, s = math.cos(a), math.sin(a)  # c = to the back, s = to the outside
            w, t = half(v), 0.044 + 0.040 * math.sin(math.pi * min(1.0, 0.12 + 0.80 * v))
            wave = math.sin(9 * c + 2.2 * math.sin(9.5 * v + 0.6) + 1.0) * 0.0095 * min(1.0, 4 * v) * (abs(s) ** 0.5)
            edge = 0.016 * math.sin(17 * v + 1.5 * (c > 0)) * min(1.0, 3 * v)
            return spine(v) + thick * (s * t + math.copysign(wave, s)) + wide * c * (w + edge * c * c) - np.array((0, 0, 0.05 * v ** 3 * (1 - c * c)))
        parts = [sheet("ear", leaf, 26, 16, fur, closed=True, caps=True)]
        curls = [(v, c) for v in (0.34, 0.56, 0.78) for c in (-1, 1)] + [(1.0, k) for k in (-0.75, -0.1, 0.55)]
        for i, (v, c) in enumerate(curls):  # curls that leave the edge
            q, w = spine(v), half(v)
            at = q + wide * c * w * 0.80 + np.array((0, 0, 0.005 if v > 0.95 else 0.030))
            down, out = np.array((0, 0, -1.0)), wide * c + thick * 0.2
            size = 0.036 if v < 1 else 0.050
            parts.append(tube("curl", [at + (0, 0, 0.055), at + out * 0.022, at + down * 0.050 + out * 0.030, at + down * 0.080 + out * 0.060, at + down * 0.070 + out * 0.085],
                              [size * 0.7, size, size * 0.78, size * 0.40, 0.003], fur, 7, 2, wide=1.25, up=thick))
        for k, c0 in enumerate((-0.55, 0.02, 0.56)):  # waves on the outside
            line = []
            for v in np.linspace(0.16, 0.92, 9):
                c = c0 + 0.20 * math.sin(9.5 * v + k)
                line.append(np.array(leaf(math.acos(c) / TAU, v)) + thick * 0.002)
            parts.append(tube("wave", line, [0.002] + [0.0085] * 7 + [0.002], dark, 5, 1, up=(0, 1, 0)))
        for x, y, lean in ((0.012, -0.045, -0.5), (0.035, 0.0, 0.1), (0.015, 0.045, 0.6)):  # where it grows out of the head
            at = np.array((side * x, y, 0.040))
            parts.append(tube("root", [at + (-side * 0.03, 0, -0.03), at + (side * 0.02, 0, 0.024), at + (side * 0.062, lean * 0.05, 0.018), at + (side * 0.092, lean * 0.08, 0.034)], [0.036, 0.036, 0.020, 0.003], fur, 7, 2))
        p.sway("PlaitEar" + tag, "Head", pivot, parts)  # (like a plait: it never hangs through the ground)


def tofina_fluff(p):
    honey, cream = material("fur_ear", "#d2954e", 0.85), material("muzzle", CREAM)
    top = p.hr * 0.95
    for points, sizes in (
                          (((0.0, 0.01, -0.02), (0.012, -0.02, 0.050), (-0.020, -0.03, 0.085), (0.000, -0.04, 0.125)), (0.036, 0.036, 0.022, 0.003)),
                          (((0.02, -0.02, -0.02), (0.045, -0.070, 0.012), (0.030, -0.115, -0.010), (-0.005, -0.130, -0.045)), (0.030, 0.034, 0.020, 0.003))):
        p.add("Head", tube("tuft", [np.array(q) + (0, 0, top) for q in points], sizes, material("tuft", "#dda864", 0.85), 10, 5, up=(0, 1, 0)))
    # the fluffy chest: three rows of pointed locks, the upper ones over the lower ones
    rows = ((0.700, 0.50, 5, 0.125, 0.004), (0.760, 0.70, 7, 0.120, 0.010), (0.825, 0.68, 6, 0.105, 0.014))
    for r, (z, wide, count, long, out) in enumerate(rows):
        for i in range(count):
            k = (i + 0.5 * (r % 2)) / (count - 1) * 2 - 1
            if abs(k) > 1.01:
                continue
            a = k * wide
            low = z - 0.040 * (1 - k * k)
            line = [skin(p, a * (1 - 0.10 * t), low + 0.030 - t * long * (1 + 0.18 * math.sin(i * 2.4 + r)), out * (1 - t * 0.6) + 0.006 * math.sin(math.pi * t) - 0.010) for t in (0, 0.35, 0.7, 1.0)]
            p.add("Body", tube("fluff", line, [0.022, 0.024, 0.017, 0.003], cream, 6, 2, wide=2.0, up=(0, 1, 0)))


def feather_tail(p):
    honey, cream = material("fur_ear", "#d2954e", 0.85), material("muzzle", CREAM)
    line = np.array([(0, -0.08, 0.02), (0, 0.06, 0.0), (0, 0.160, 0.040), (0, 0.225, 0.120), (0, 0.250, 0.215)])
    size = (0.052, 0.064, 0.084, 0.078, 0.036)
    parts = [tube("tail", line, size, honey, 12, 4, up=(1, 0, 0)),
             tube("tip", [line[3] + (0, 0.008, 0.02), line[4] - (0, 0.004, 0.03), line[4] + (0, 0.010, 0.05), line[4] + (0, -0.012, 0.115)], [0.066, 0.056, 0.034, 0.003], cream, 12, 4, up=(1, 0, 0))]
    for n in range(7):  # feathers on the lower side
        t = 1.2 + n * 0.36
        k = int(t)
        q, d = line[k] * (1 - t % 1) + line[k + 1] * (t % 1), unit(line[k + 1] - line[k])
        r = size[k] * (1 - t % 1) + size[k + 1] * (t % 1)
        o = np.array((0, d[2], -d[1]))
        parts.append(tube("feather", [q + o * r * 0.4 - d * 0.03, q + o * r * 0.9 + d * 0.015, q + o * (r + 0.018) + d * 0.060, q + o * (r + 0.034) + d * 0.105], [r * 0.55, r * 0.5, r * 0.28, 0.003],
                          cream if n % 2 else honey, 8, 3, wide=1.0, up=(1, 0, 0)))
    p.flap("WingTail", "Body", p.at("Body", math.pi, 0.24, -0.01), (0, 0, 1), parts)


def tennis_ball(radius):
    """Green, with the white seam and a paw; the paw looks to the front."""
    green, white, brown = material("ball", "#a9d62e", 0.85), material("seam", "#fbfdf0", 0.8), material("ball_paw", "#5f7d14", 0.8)
    line = []
    for t in np.linspace(0, TAU, 25)[:-1]:  # the seam goes twice up and down
        z = 0.72 * math.sin(2 * t)
        q = math.sqrt(1 - z * z)
        line.append(np.array((q * math.cos(t), q * math.sin(t), z)) * radius * 0.985)
    out = [blob("ball", (radius, radius, radius), (0, 0, 0), green, around=18, rings=12), tube("seam", line, radius * 0.075, white, 5, 1, closed=True)]
    for x, z, size in ((0.0, -0.16, 0.26), (-0.32, 0.10, 0.12), (-0.12, 0.29, 0.13), (0.12, 0.29, 0.13), (0.32, 0.10, 0.12)):
        out.append(blob("paw", (size * radius, 0.05 * radius, size * radius * (0.8 if z < 0 else 1.2)), (x * radius, -math.sqrt(1 - x * x - z * z) * radius, z * radius), brown, rot=(-z * 1.1, 0, x * 1.1), around=8, rings=5))
    return out


def paw_tag(p):
    gold, brown = material("gold", "#eeb636", 0.28), material("paw", "#8a5a1c", 0.5)
    face = np.array((0, -0.012, -0.060))
    parts = [button("tag", face + (0, 0.010, 0), (0, -1, 0), 0.062, 0.018, gold, 24), blob("pad", (0.022, 0.006, 0.017), face + (0, -0.009, -0.014), brown, around=12, rings=6)]
    for x, z in ((-0.030, 0.006), (-0.011, 0.024), (0.011, 0.024), (0.030, 0.006)):
        parts.append(blob("toe", (0.0085, 0.006, 0.012), face + (x, -0.0085, z), brown, around=8, rings=5))
    return parts


def tofina(p):
    dark_wings(p)
    lively_eyes(p, "#c98a45")
    lashes(p)
    tofina_muzzle(p)
    chubby(p, 0.06, -0.10, 0.14)
    spaniel_ears(p)
    tofina_fluff(p)
    collar(p, lambda a: 0.868 + 0.010 * math.cos(a), 0.034, material("collar", "#23a096", 0.55), material("collar_dark", "#167a73", 0.6), -0.012, paw_tag(p), 0.060)
    feather_tail(p)
    props(p, "1", "BallA", "Head", (0, -0.405, -0.200), tennis_ball(0.082))
    props(p, "2", "BallB", "Body", (0, -0.62, 0.145 - p.body_z), tennis_ball(0.082))


# --- pug ---

SAND, MILK, MASK = "#dcc3a0", "#f6e6c9", "#453b3a"


def pug_body(p, a, v, s):
    aa = np.abs(a)
    c = strands(plain(p, SAND), a, v, 0.008)
    c = lay(c, "#b3936b", np.clip((0.30 - v) / 0.3, 0, 1) * 0.45)
    edge = 0.98 - 0.36 * np.clip((0.22 - v) / 0.22, 0, 1) ** 2 - 0.36 * np.clip((v - 0.62) / 0.38, 0, 1) ** 1.5
    mask = smooth(edge + locks(2 - v + 0.10 * aa, 14, 0.04) - aa, 0.05) * smooth(v - 0.045, 0.03)
    return lay(c, lay(plain(p, MILK), "#d9bd94", np.clip((0.30 - v) / 0.30, 0, 1) * 0.6), mask)


def pug_head(p, a, v, s):
    x, z, front = np.abs(p[..., 0]), p[..., 2], p[..., 1] < 0.05
    c = strands(plain(p, SAND), a, v, 0.008)
    c = lay(c, "#ecd9ba", oval(x, z, 0.0, 0.65, 0.45, 0.35, 0.4) * front * 0.7)
    for line in ([(0.10, 0.36), (0.13, 0.56), (0.28, 0.70), (0.44, 0.66)], [(0.24, 0.34), (0.28, 0.50), (0.42, 0.56), (0.58, 0.50)], [(0.0, 0.74), (0.12, 0.80), (0.26, 0.86)]):
        c = lay(c, "#a98a66", stroke(x, z, line, 0.040, 0.08) * front * 0.55)
        c = lay(c, "#8d6f50", stroke(x, z, line, 0.014, 0.02) * front * 0.85)
    dark = np.maximum(oval(x, z, 0.55, 0.0, 0.29, 0.31, 0.05), oval(x, z, 0.0, -0.36, 0.66, 0.40, 0.05))
    dark = np.maximum(dark, oval(x, z, 0.42, 0.29, 0.11, 0.13, 0.05))  # little brows, up in the middle: please?
    return lay(c, MASK, dark * front)


def pug_face(p):
    no_beak(p)
    dark, soft, ink = material("mask", MASK, 0.75), material("mask_light", "#544847", 0.75), material("ink", "#1f1a1b", 0.6)
    nose = material("nose", "#2b2425", 0.2)
    fold = material("fold", SAND, 0.75)
    for side in (-1, 1):
        def on(a, v, out, side=side):
            return p.at("Head", side * a, v, out)
        pad = np.array((side * 0.076, -0.262, -0.118))
        p.add("Head", blob("jowl", (0.128, 0.114, 0.104), pad, dark, rot=(0, side * 0.42, side * 0.30), around=20, rings=13))
        # lips: from the nose down, then out and down: a little sad, very kind
        lip = [(0.0, -0.362, -0.088), (side * 0.010, -0.366, -0.118), (side * 0.045, -0.378, -0.150), (side * 0.095, -0.368, -0.178), (side * 0.145, -0.330, -0.186)]
        p.add("Head", tube("lip", lip, [0.004, 0.0075, 0.0075, 0.007, 0.003], ink, 6, 4))
        for x, y, z in ((0.075, -0.374, -0.098), (0.105, -0.366, -0.112), (0.082, -0.374, -0.130)):
            p.add("Head", blob("dot", (0.0055, 0.0050, 0.0055), (side * x, y, z), ink, around=6, rings=5))
        # folds of skin
        p.add("Head", tube("fold", [on(0.13, 0.560, -0.006), on(0.20, 0.655, -0.004), on(0.34, 0.715, -0.004), on(0.58, 0.700, -0.010)], [0.008, 0.022, 0.024, 0.008], fold, 9, 4),
              tube("fold", [on(0.06, 0.700, -0.010), on(0.17, 0.760, -0.006), on(0.38, 0.800, -0.012)], [0.010, 0.020, 0.008], fold, 9, 4))
    p.add("Head", tube("fold_nose", [(-0.132, -0.280, -0.062), (-0.082, -0.306, -0.006), (0, -0.303, 0.022), (0.082, -0.306, -0.006), (0.132, -0.280, -0.062)], [0.014, 0.024, 0.027, 0.024, 0.014], soft, 9, 4),
          blob("snub", (0.105, 0.100, 0.082), (0, -0.262, -0.048), dark, around=16),
          blob("nose", (0.056, 0.040, 0.036), (0, -0.354, -0.046), nose, around=18, rings=11), blob("glint", (0.018, 0.007, 0.009), (-0.014, -0.386, -0.024), material("shine", "#ffffff", 0.2), rot=(-0.6, 0, 0), around=8, rings=6),
          blob("chin", (0.090, 0.060, 0.055), (0, -0.262, -0.190), dark, around=14))
    root = np.array((0, -0.215, -0.150))
    new_mesh(p.parts["Jaw"], [blob("jaw", (0.092, 0.118, 0.052), np.array((0, -0.258, -0.182)) - root, soft, around=18, rings=11),
                              blob("gum", (0.078, 0.098, 0.018), np.array((0, -0.258, -0.150)) - root, material("mouth", "#7d2430"), around=14),
                              blob("tongue", (0.046, 0.084, 0.018), np.array((0, -0.262, -0.139)) - root, material("tongue", "#f0707a"), around=12)])
    p.parts["Jaw"].location = root


def pug_ears(p):
    """A short stem and a triangle folded over it."""
    dark, inner = material("ear", "#40383a", 0.8), material("ear_hair", "#57494a", 0.85)
    for side, tag in ((-1, "L"), (1, "R")):
        pivot = p.at("Head", side * 1.02, 0.80, -0.020)
        #        middle line (out, back, up), half width
        rows = ((-0.050, 0.012, -0.055, 0.070), (0.015, 0.0, 0.015, 0.100), (0.080, -0.012, 0.046, 0.118), (0.150, -0.028, 0.030, 0.122), (0.196, -0.040, -0.035, 0.108), (0.204, -0.048, -0.110, 0.074),
                (0.192, -0.050, -0.180, 0.026), (0.188, -0.050, -0.196, 0.004))
        table = np.array(rows)
        n = len(rows) - 1

        def middle(v):
            k = np.linspace(0, 1, n + 1)
            fine = np.array([curved(v, np.stack((k, table[:, j]), axis=1)) for j in range(4)])
            return fine

        def flap(u, v, side=side):
            a = TAU * u
            q, q2 = middle(v), middle(min(1.0, v + 0.03)) - middle(max(0.0, v - 0.03))
            along = unit((q2[0], q2[1], q2[2]))
            across = unit((-0.35, -1.0, 0.0))
            out = unit(np.cross(across, along))
            c, s = math.cos(a), math.sin(a)
            w = q[3]
            bow = -0.030 * (c * c) * min(1.0, 3 * v)
            r = np.array(q[:3]) + across * c * w + out * (s * 0.017 * min(1.0, w / 0.02) + bow)
            return (side * r[0], r[1], r[2])
        o = sheet("ear", flap, 18, 22, dark, closed=True, caps=True)
        p.sway("Ear" + tag, "Head", pivot, [o])


def curl_tail(p):
    fur, line_ = material("tail_fur", SAND, 0.85), material("tail_line", "#a98a66", 0.9)
    line, sizes = [], []
    for t in np.linspace(0, 1, 13):
        a = -1.9 + t * 8.2
        r = 0.082 * (1 - t) ** 0.72 + 0.006
        line.append(np.array((0.055 * t, 0.090 + math.cos(a) * r, 0.045 + math.sin(a) * r)))
        sizes.append(0.050 * (1 - 0.62 * t))
    parts = [tube("tail", [(0, -0.06, -0.01)] + line, [0.058] + sizes, fur, 12, 4, up=(1, 0, 0)), blob("end", (0.018, 0.020, 0.020), line[-1], fur, around=9, rings=7)]
    for side in (-1, 1):
        q = [w + np.array((side * s * 0.90, 0, 0)) + (np.array((0, 0.09, 0.045)) - w * (0, 1, 1)) * 0.30 for w, s in zip(line[1:], sizes[1:])]
        parts.append(tube("curl", q, [0.001] + [0.005] * 10 + [0.001], line_, 5, 3))
    for o in parts:  # turned, to be seen from behind too
        o.data.transform(Matrix.Rotation(-0.75, 4, "Z"))
    p.flap("WingTail", "Body", p.at("Body", math.pi, 0.36, -0.015), (0, 0, 1), parts)


def plain_tag():
    gold = material("gold", "#eeb636", 0.28)
    face = np.array((0, -0.012, -0.056))
    shine = material("gold_light", "#ffdf80", 0.25)
    return [button("tag", face + (0, 0.010, 0), (0, -1, 0), 0.058, 0.018, gold, 24), tube("shine", [face + (-0.028, -0.010, -0.012), face + (0.016, -0.010, 0.030)], 0.0055, shine, 6, 2, up=(0, 1, 0)),
            tube("shine", [face + (-0.010, -0.010, -0.026), face + (0.032, -0.010, 0.014)], 0.0035, shine, 6, 2, up=(0, 1, 0))]


def snore_bubbles(p):
    """A bubble out of the nose in five sizes, one after another (channel "prop" 1..5)."""
    skin_, shine = material("bubble", "#bfe9ff", 0.05), material("shine", "#ffffff", 0.2)
    skin_.blend_method = "BLEND"
    skin_.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
    for i, r in enumerate((0.035, 0.065, 0.100, 0.140, 0.185)):
        at = np.array((0.030, -0.385 - 0.90 * r, -0.052 + 0.25 * r))
        props(p, str(i + 1), "Bubble%d" % i, "Head", at, [blob("bubble", (r, r, r), (0, 0, 0), skin_, around=16, rings=10),
              blob("shine", (0.20 * r, 0.06 * r, 0.12 * r), (-0.38 * r, -0.72 * r, 0.52 * r), shine, rot=(-0.6, 0.6, 0), around=8, rings=5)])


def pug(p):
    dark_wings(p)
    lively_eyes(p, "#a8683a")
    pug_face(p)
    chubby(p, 0.10, -0.12, 0.15)
    pug_ears(p)
    collar(p, lambda a: 0.722 - 0.030 * math.cos(a), 0.034, material("collar", "#cc2f38", 0.55), material("collar_dark", "#96222b", 0.6), -0.012, plain_tag(), 0.050)
    curl_tail(p)
    snore_bubbles(p)


SPECIES = {
    "waldek": dict(body=(0.370, 0.560, -0.06), full=0.62, head=0.285, head_z=1.385, top=1.76, back=NAVY, belly=SNOW, under=NAVY, leg=NAVY,
                   eye=0.049, eye_at=(0.45, 0.530), iris="#2c3d5c", beak=(0.128, 0.150, 0.066), beak_at=0.405, foot=1.08, wing=0.66, wing_wide=0.120, wing_out=0.13, tail_long=0.0,
                   paint_body=waldek_body, paint_head=waldek_head, dress=waldek),
    "tofina": dict(body=(0.360, 0.445, 0.22), full=0.78, head=0.320, head_z=1.185, top=1.57, back=HONEY, belly=CREAM, under="#f0d9ae", leg=HONEY,
                   eye=0.053, eye_at=(0.50, 0.505), iris="#7a4526", beak_at=0.40, foot=0.95, wing=0.52, wing_wide=0.108, wing_out=0.68, tail_long=0.03, neck=0.80,
                   paint_body=tofina_body, paint_head=tofina_head, dress=tofina),
    "pug": dict(body=(0.392, 0.385, 0.14), full=0.72, head=0.325, head_z=0.970, top=1.29, back=SAND, belly=MILK, under="#ecd8b8", leg=SAND,
                eye=0.056, eye_at=(0.54, 0.515), light_arcs=True, iris="#5a3320", beak_at=0.42, foot=0.90, wing=0.44, wing_wide=0.112, wing_out=0.78, tail_long=0.03,
                paint_body=pug_body, paint_head=pug_head, dress=pug),
}
