"""Brass bartender automaton (RaccoonCityB42 shisan_bar_7) built from real parts.

A brass service robot stands in a serving pose. A boxy helmet with a dark
top plate, a dark visor and a red sensor eye on its right side sits on a
steel collar. The brass chest frame is strapped in steel with a steel hoop
at the waist and a rust-brass pauldron on the right shoulder. The left arm,
brass segments on steel joints, is held out to the side and ends in an open
three-finger claw; the right arm hangs and its forearm crosses in front to
grip a green bottle. A grey plaid apron flares from a belt over black
mechanical legs with brass knee caps, rear pistons and brass feet, the
right foot stepping forward.

Each joint's screen position is fitted to the sprite and its depth toward
the viewer is set, so its height follows from the projection. Faces toward
the viewer print their part's own source pixels; hidden faces take a swatch
of the material they are made of (brass, steel, iron, plaid, glass; the
sensor eye is a flat deep red).
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from fitted_parts import (
    Model,
    assemble,
    faces_viewer,
    flat_fill,
    make_plane,
    swatch,
    view_plane,
)
from source_fit import source_canvas

NAME = SPRITE = "shisan_bar_7"
CANVAS = [853, 270, 85, 155, 0, 101, 128, 256]

# Joint depths toward the viewer (X + Y) in tile units. The body stands in one
# plane; the right leg strides forward and the right forearm crosses in front.
DEPTH = {
    "head": 0.0, "neck": 0.0, "chest": 0.0, "waist": 0.0, "hem": 0.04,
    "lsh": 0.0, "lel": 0.0, "lwr": 0.04, "lpalm": 0.05,
    "rsh": 0.0, "rel": 0.1, "rwr": 0.3,
    "lhip": 0.0, "lkn": 0.03, "lan": 0.0, "ltoe": 0.08,
    "rhip": 0.0, "rkn": 0.1, "ran": 0.2, "rtoe": 0.32,
}

P = {
    # joint screen positions in sprite pixels / 100
    "head_x": 0.6075, "head_y": 1.145, "neck_x": 0.6075, "neck_y": 1.225,
    "chest_x": 0.6025, "chest_y": 1.485, "waist_x": 0.6175, "waist_y": 1.4725,
    "hem_x": 0.6225, "hem_y": 1.86,
    "lsh_x": 0.485, "lsh_y": 1.2075, "lel_x": 0.37, "lel_y": 1.33,
    "lwr_x": 0.2325, "lwr_y": 1.42, "lpalm_x": 0.1175, "lpalm_y": 1.46,
    "rsh_x": 0.72, "rsh_y": 1.165, "rel_x": 0.8175, "rel_y": 1.5,
    "rwr_x": 0.635, "rwr_y": 1.6925,
    "lhip_x": 0.59, "lhip_y": 1.8, "lkn_x": 0.58, "lkn_y": 2.15,
    "lan_x": 0.51, "lan_y": 2.2075, "ltoe_x": 0.48, "ltoe_y": 2.19,
    "rhip_x": 0.685, "rhip_y": 1.945, "rkn_x": 0.755, "rkn_y": 2.065,
    "ran_x": 0.785, "ran_y": 2.3, "rtoe_x": 0.71, "rtoe_y": 2.31,
    # across half-widths in tile units (depths follow as fixed ratios)
    "head_w": 0.0585, "head_h": 0.1425, "chest_w": 0.18, "waist_w": 0.1575, "hem_w": 0.1875,
}

PARTS = ("head", "torso", "larm", "rarm", "apron", "legs", "bottle")
ACROSS = (1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)
TOWARD = (1 / math.sqrt(2), 1 / math.sqrt(2), 0.0)


def joint(p, k):
    """World point of joint k: its fitted screen pixel at its depth."""
    along = DEPTH[k]
    across = (p[k + "_x"] * 100 - 64) / 64
    z = max((32 * along - p[k + "_y"] * 100 + 224) / 78.383666, 0.04)
    return ((along + across) / 2, (along - across) / 2, z)


def _ring(c, w, d, sides, phase=0.0):
    return [tuple(c[j] + w * math.cos(t) * ACROSS[j] + d * math.sin(t) * TOWARD[j]
                  for j in range(3))
            for t in (phase + math.tau * i / sides for i in range(sides))]


def loft(m, sections, part, sides=12, phase=0.0):
    """Horizontal elliptical sections (centre, across radius, depth radius)."""
    rings = [_ring(c, w, d, sides, phase) for c, w, d in sections]
    for (c0, _, _), (c1, _, _), lo, hi in zip(sections, sections[1:], rings, rings[1:]):
        mid = [(c0[k] + c1[k]) / 2 for k in range(3)]
        for i in range(sides):
            j = (i + 1) % sides
            face = [lo[i], lo[j], hi[j], hi[i]]
            out = [sum(q[k] for q in face) / 4 - mid[k] for k in range(3)]
            m.quad(face, part, None, None, out)
    m.quad(rings[0], part, None, None, (0, 0, -1))
    m.quad(rings[-1], part, None, None, (0, 0, 1))


def ball(m, c, r, part, sides=8):
    """A low-poly sphere for a joint, bearing or knee cap."""
    secs = [((c[0], c[1], c[2] + r * s), r * math.sqrt(max(1 - s * s, 0.04)),
             r * math.sqrt(max(1 - s * s, 0.04))) for s in (-0.9, -0.5, 0.0, 0.5, 0.9)]
    loft(m, secs, part, sides)


def limb(m, a, b, r0, r1, part, sides=8):
    """Tapered round limb from a (radius r0) to b (radius r1)."""
    ax = [b[i] - a[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in ax)) or 1e-6
    ax = [v / n for v in ax]
    ref = (0, 0, 1) if abs(ax[2]) < 0.8 else (1, 0, 0)
    u = [ax[1] * ref[2] - ax[2] * ref[1], ax[2] * ref[0] - ax[0] * ref[2],
         ax[0] * ref[1] - ax[1] * ref[0]]
    un = math.sqrt(sum(v * v for v in u))
    u = [v / un for v in u]
    v = [ax[1] * u[2] - ax[2] * u[1], ax[2] * u[0] - ax[0] * u[2],
         ax[0] * u[1] - ax[1] * u[0]]

    def ring(c, r):
        return [tuple(c[j] + r * (u[j] * math.cos(t) + v[j] * math.sin(t))
                      for j in range(3))
                for t in (math.tau * i / sides for i in range(sides))]

    lo, hi = ring(a, r0), ring(b, r1)
    centre = [(a[k] + b[k]) / 2 for k in range(3)]
    for i in range(sides):
        j = (i + 1) % sides
        face = [lo[i], lo[j], hi[j], hi[i]]
        out = [sum(q[k] for q in face) / 4 - centre[k] for k in range(3)]
        m.quad(face, part, None, None, out)
    m.quad(lo, part, None, None, [-x for x in ax])
    m.quad(hi, part, None, None, ax)


def _lerp(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def _off(a, w=0.0, d=0.0, z=0.0):
    return tuple(a[k] + w * ACROSS[k] + d * TOWARD[k] for k in range(2)) + (a[2] + z,)


def _backward(pts):
    """True when a face looks mostly away from the figure's front."""
    a = [pts[1][i] - pts[0][i] for i in range(3)]
    b = [pts[2][i] - pts[0][i] for i in range(3)]
    n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    size = math.sqrt(sum(v * v for v in n)) or 1e-9
    return sum(n[i] * TOWARD[i] for i in range(3)) / size < -0.35


def _upward(pts):
    a = [pts[1][i] - pts[0][i] for i in range(3)]
    b = [pts[2][i] - pts[0][i] for i in range(3)]
    n = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    return n[2] / (math.sqrt(sum(v * v for v in n)) or 1e-9) > 0.7


def _paint(m, start, material, back=None, tops=True):
    """Faces since `start` print their part where they face the viewer and take
    the part's material swatch where they face away (`back` on the rear).
    With tops=False, faces looking up take the material too."""
    for k in range(start, len(m.faces)):
        pts, part, _, plane = m.faces[k]
        if faces_viewer(pts) and (tops or not _upward(pts)):
            role = part
        else:
            role = "m_" + (back if back and _backward(pts) else material)
        m.faces[k] = (pts, part, role, plane)


def _surf(c, w, d, t, extra=0.0):
    """Point at angle t on the horizontal ellipse (w across, d toward) round c."""
    return tuple(c[j] + (w + extra) * math.cos(t) * ACROSS[j]
                 + (d + extra) * math.sin(t) * TOWARD[j] for j in range(3))


def shell(m, sections, a0, a1, thick, part, steps=8):
    """An open curved sheet `thick` deep over angles a0..a1 of elliptical
    sections (centre, across radius, depth radius): a plate or an apron."""
    ts = [a0 + (a1 - a0) * i / steps for i in range(steps + 1)]
    outer = [[_surf(c, w, d, t) for t in ts] for c, w, d in sections]
    inner = [[_surf(c, w, d, t, -thick) for t in ts] for c, w, d in sections]
    for s in range(len(sections) - 1):
        mid = [(sections[s][0][k] + sections[s + 1][0][k]) / 2 for k in range(3)]
        for i in range(steps):
            face = [outer[s][i], outer[s][i + 1], outer[s + 1][i + 1], outer[s + 1][i]]
            out = [sum(q[k] for q in face) / 4 - mid[k] for k in range(2)] + [0.0]
            m.quad(face, part, None, None, out)
            m.quad([inner[s][i], inner[s][i + 1], inner[s + 1][i + 1], inner[s + 1][i]],
                   part, None, None, [-v for v in out])
        for i, sign in ((0, -1), (steps, 1)):
            t = ts[i]
            side = [sign * (-math.sin(t) * ACROSS[k] + math.cos(t) * TOWARD[k])
                    for k in range(3)]
            m.quad([outer[s][i], inner[s][i], inner[s + 1][i], outer[s + 1][i]], part, None,
                   None, side)
    for s, up in ((0, -1), (len(sections) - 1, 1)):
        for i in range(steps):
            m.quad([outer[s][i], outer[s][i + 1], inner[s][i + 1], inner[s][i]], part, None,
                   None, (0, 0, up))


def build(p=P):
    m = Model()
    j = {k: joint(p, k) for k in DEPTH}
    marks = []

    def mark():
        marks.append(len(m.faces))

    def paint(material, back=None, tops=True):
        _paint(m, marks.pop(), material, back, tops)

    front, rear = math.pi / 2, 3 * math.pi / 2

    # Helmet: brass box turned corner-on, dark top plate, dark visor on its
    # +Y face, red eye on its +X face, steel ear bolts and a rear vent grille.
    hx, hy, hz = j["head"]
    hw = min(max(p["head_w"], 0.04), 0.12)
    hh = min(max(p["head_h"], 0.1), 0.3)
    z0, z1 = hz - hh / 2, hz + hh / 2
    mark()
    m.box(hx - hw, hx + hw, hy - hw, hy + hw, z0, z1, "head", {"*": None})
    paint("brass")
    mark()
    m.box(hx - hw * 0.8, hx + hw * 0.5, hy + hw, hy + hw + 0.012, z0 + hh * 0.25,
          z0 + hh * 0.8, "head", {"*": None})
    m.box(hx - hw * 0.9, hx + hw * 0.9, hy - hw * 0.9, hy + hw * 0.9, z1, z1 + 0.025,
          "head", {"*": None})
    paint("iron")
    mark()
    limb(m, (hx + hw, hy + hw * 0.1, hz + hh * 0.1),
         (hx + hw + 0.025, hy + hw * 0.1, hz + hh * 0.1), 0.03, 0.03, "head", 10)
    paint("red")
    mark()
    for sx, sy in ((1, -1), (-1, 1)):
        a = (hx + sx * hw * 0.6, hy + sy * hw * 0.6, hz)
        limb(m, a, (a[0] + sx * 0.035, a[1] + sy * 0.035, hz), 0.02, 0.016, "head", 8)
    for k in range(3):
        z = z0 + hh * (0.3 + 0.2 * k)
        m.box(hx - hw - 0.012, hx - hw, hy - hw * 0.7, hy + hw * 0.7, z, z + 0.012, "head",
              {"*": None})
        m.box(hx - hw * 0.7, hx + hw * 0.7, hy - hw - 0.012, hy - hw, z, z + 0.012, "head",
              {"*": None})
    paint("steel")

    # Neck: steel post with two cables, steel collar.
    neck = j["neck"]
    mark()
    limb(m, neck, (hx, hy, z0 + 0.01), 0.026, 0.026, "torso", 8)
    for s in (-1, 1):
        limb(m, _off(neck, w=s * 0.04, d=-0.01), (hx + s * 0.02, hy - s * 0.02, z0 + 0.01),
             0.008, 0.008, "torso", 5)
    loft(m, [(neck, 0.075, 0.065), (_off(neck, z=0.03), 0.065, 0.055)], "torso", 10)
    paint("steel")

    # Torso: an iron core between a brass breastplate and a brass back plate,
    # with dark seams down the sides.
    cw = min(max(p["chest_w"], 0.08), 0.25)
    ww = min(max(p["waist_w"], 0.06), 0.2)
    waist, chest = j["waist"], j["chest"]
    top = _off(neck, z=-0.02)
    upper = _lerp(chest, top, 0.6)
    core = [(waist, ww * 0.9, ww * 0.72), (chest, cw * 0.92, cw * 0.66),
            (upper, cw * 0.94, cw * 0.66), (top, cw * 0.58, cw * 0.46)]
    mark()
    loft(m, core, "torso", 10)
    paint("iron")
    plates = [(c, w + 0.014, d + 0.014) for c, w, d in core]
    mark()
    shell(m, plates, 0.25, math.pi - 0.25, 0.012, "torso", 8)
    paint("brass")
    mark()
    shell(m, plates[:3] + [(_lerp(upper, top, 0.6), cw * 0.75, cw * 0.56)],
          math.pi + 0.3, math.tau - 0.3, 0.012, "torso", 8)
    paint("brass")
    # Steel hoops round the waist, ribs and chest.
    mark()
    for t, grow in ((0.0, 0.03), (0.45, 0.026), (0.8, 0.026)):
        if t < 0.7:
            c = _lerp(waist, chest, t / 0.7)
        else:
            c = _lerp(chest, upper, (t - 0.7) / 0.3)
        w = ww * 0.9 + (cw * 0.92 - ww * 0.9) * min(t / 0.7, 1.0)
        d = ww * 0.72 + (cw * 0.66 - ww * 0.72) * min(t / 0.7, 1.0)
        loft(m, [(_off(c, z=-0.011), w + grow, d + grow), (_off(c, z=0.011), w + grow,
                                                           d + grow)], "torso", 12)
    # Harness: steel straps from each shoulder down to the waist, front and back.
    for side in (front, rear):
        for s in (-1, 1):
            a = _surf(top, cw * 0.58, cw * 0.46, side - s * 0.85, 0.03)
            b = _surf(chest, cw * 0.92, cw * 0.66, side - s * 0.45, 0.03)
            c = _surf(waist, ww * 0.9, ww * 0.72, side, 0.03)
            limb(m, a, b, 0.011, 0.011, "torso", 5)
            limb(m, b, c, 0.011, 0.011, "torso", 5)
    paint("steel")
    # Back: riveted spine and two short vent stacks between the shoulders.
    mark()
    for k in range(5):
        c = _lerp(waist, upper, 0.1 + 0.2 * k)
        w = ww * 0.9 + (cw * 0.92 - ww * 0.9) * min(0.1 + 0.2 * k, 1.0)
        d = ww * 0.72 + (cw * 0.66 - ww * 0.72) * min(0.1 + 0.2 * k, 1.0)
        ball(m, _surf(c, w, d, rear, 0.03), 0.02, "torso", 6)
    paint("iron")
    # Rivets down both edges of the back plate.
    mark()
    for k in range(4):
        t = 0.15 + 0.22 * k
        c = _lerp(waist, upper, t)
        w = ww * 0.9 + (cw * 0.92 - ww * 0.9) * min(t / 0.7, 1.0) + 0.014
        d = ww * 0.72 + (cw * 0.66 - ww * 0.72) * min(t / 0.7, 1.0) + 0.014
        for s in (-1, 1):
            ball(m, _surf(c, w, d, rear + s * 1.05, 0.006), 0.011, "torso", 4)
    paint("steel")
    mark()
    for s in (-1, 1):
        base = _surf(_lerp(chest, upper, 0.5), cw * 0.5, cw * 0.66, rear + s * 0.5, 0.04)
        limb(m, base, (base[0], base[1], base[2] + 0.17), 0.026, 0.022, "torso", 8)
        tip = (base[0], base[1], base[2] + 0.17)
        loft(m, [(tip, 0.03, 0.03), ((tip[0], tip[1], tip[2] + 0.02), 0.03, 0.03)],
             "torso", 8)
    paint("steel")

    # Shoulders: three stacked rust-brass plates on the right, a steel bearing
    # under a brass cap on the left.
    rsh, lsh = j["rsh"], j["lsh"]
    mark()
    dome = _off(rsh, w=0.015, z=-0.045)
    loft(m, [(_off(dome, z=z), w, w * 0.92) for z, w in
             ((-0.05, 0.084), (-0.015, 0.088), (0.015, 0.074), (0.035, 0.05), (0.045, 0.02))],
         "torso", 12)
    lame = _off(rsh, w=0.035, z=-0.115)
    loft(m, [(_off(lame, z=-0.02), 0.07, 0.066), (_off(lame, z=0.02), 0.078, 0.074)],
         "torso", 12)
    paint("brass", tops=False)
    mark()
    ball(m, lsh, 0.045, "torso")
    paint("steel")
    mark()
    loft(m, [(_off(lsh, z=0.0), 0.055, 0.055), (_off(lsh, z=0.03), 0.04, 0.04),
             (_off(lsh, z=0.045), 0.015, 0.015)], "torso", 8)
    paint("brass")

    # Left arm: brass segments on steel joints with a forearm piston and an
    # open three-finger claw.
    lel, lwr, lpalm = j["lel"], j["lwr"], j["lpalm"]
    mark()
    limb(m, lsh, lel, 0.04, 0.035, "larm")
    limb(m, lel, lwr, 0.035, 0.03, "larm")
    limb(m, lwr, lpalm, 0.028, 0.025, "larm", 6)
    dx = [lpalm[k] - lwr[k] for k in range(3)]
    for bend in (-0.05, 0.0, 0.05):
        tip = (lpalm[0] + dx[0] * 0.5, lpalm[1] + dx[1] * 0.5, lpalm[2] - 0.06 + bend)
        limb(m, lpalm, tip, 0.012, 0.008, "larm", 5)
    paint("brass")
    mark()
    ball(m, lel, 0.042, "larm")
    ball(m, lwr, 0.032, "larm")
    limb(m, _off(_lerp(lel, lwr, 0.15), z=-0.04), _off(_lerp(lel, lwr, 0.8), z=-0.035),
         0.01, 0.01, "larm", 5)
    paint("steel")

    # Right arm: hanging upper arm, forearm crossing to the bottle.
    rel, rwr = j["rel"], j["rwr"]
    mark()
    limb(m, rsh, rel, 0.042, 0.036, "rarm")
    limb(m, rel, rwr, 0.036, 0.03, "rarm")
    ball(m, rwr, 0.036, "rarm")
    paint("brass")
    mark()
    ball(m, rel, 0.042, "rarm")
    limb(m, _off(_lerp(rel, rwr, 0.15), d=-0.035), _off(_lerp(rel, rwr, 0.8), d=-0.03),
         0.01, 0.01, "rarm", 5)
    paint("steel")
    # Bottle in the right hand, neck up through the fist.
    base = _off(rwr, w=-0.035, d=0.02, z=-0.05)
    shoulder = _off(rwr, w=-0.03, d=0.02, z=0.11)
    mark()
    limb(m, base, shoulder, 0.024, 0.024, "bottle", 8)
    limb(m, shoulder, _off(shoulder, w=0.005, z=0.08), 0.022, 0.009, "bottle", 8)
    paint("glass")

    # Pelvis: an iron hip block with brass hip discs, a dark belt with a
    # brass buckle, and an open plaid apron tied at the back.
    hem = j["hem"]
    hw2 = min(max(p["hem_w"], 0.1), 0.3)
    lhip, rhip = j["lhip"], j["rhip"]
    # The pelvis ends well above the hem; the thighs hang from its hip discs.
    pelvis = _lerp(waist, _lerp(lhip, rhip, 0.5), 0.5)
    mark()
    loft(m, [(_off(waist, z=-0.02), ww * 0.88, ww * 0.7), (_off(pelvis, z=0.04), ww * 0.95,
                                                           ww * 0.72),
             (_off(pelvis, z=-0.03), ww * 0.7, ww * 0.55)], "apron", 10)
    paint("iron")
    mark()
    for hip, s in ((lhip, -1), (rhip, 1)):
        c = (hip[0], hip[1], pelvis[2])
        limb(m, _off(c, w=s * 0.02), _off(c, w=s * 0.05), 0.04, 0.04, "apron", 10)
    shell(m, [(_off(pelvis, z=-0.01), ww * 0.95, ww * 0.74),
              (_off(waist, z=-0.06), ww * 0.95, ww * 0.76)], rear - 1.0, rear + 1.0, 0.012,
          "apron", 8)
    paint("brass")
    belt = _off(waist, z=-0.03)
    mark()
    loft(m, [(_off(belt, z=-0.02), ww * 0.95 + 0.012, ww * 0.78 + 0.012),
             (_off(belt, z=0.015), ww * 0.95 + 0.012, ww * 0.78 + 0.012)], "apron", 14)
    for s in (-1, 1):
        a = _surf(belt, ww * 0.95, ww * 0.78, rear + s * 0.25, 0.02)
        limb(m, a, _off(a, w=s * 0.02, z=-0.13), 0.012, 0.01, "apron", 5)
    ball(m, _surf(belt, ww * 0.95, ww * 0.78, rear, 0.025), 0.022, "apron", 6)
    paint("plaid")
    mark()
    shell(m, [(_off(belt, d=0.01, z=-0.02), ww + 0.02, ww * 0.8 + 0.02),
              (_lerp(belt, hem, 0.5), (ww + hw2) / 2, ww * 0.85),
              (_off(hem, d=0.02), hw2, hw2 * 0.62)], -0.35, math.pi + 0.35, 0.01, "apron",
          14)
    paint("plaid")

    # Legs: black thighs and shins, brass knee caps on steel hinges, rear
    # pistons, steel ankles and brass shoes with toe caps.
    for side in "lr":
        hip, kn, an, toe = (j[side + k] for k in ("hip", "kn", "an", "toe"))
        mark()
        limb(m, (hip[0], hip[1], pelvis[2]), kn, 0.05, 0.042, "legs")
        limb(m, kn, an, 0.042, 0.032, "legs")
        paint("iron")
        mark()
        ball(m, _off(kn, d=0.03), 0.042, "legs")
        heel = (an[0] + (an[0] - toe[0]) * 0.35, an[1] + (an[1] - toe[1]) * 0.35, 0.035)
        limb(m, heel, (toe[0], toe[1], 0.03), 0.036, 0.03, "legs", 6)
        ball(m, (toe[0], toe[1], 0.03), 0.032, "legs", 6)
        paint("brass")
        mark()
        limb(m, _off(kn, w=-0.045), _off(kn, w=0.045), 0.022, 0.022, "legs", 8)
        limb(m, _off(kn, d=-0.045, z=-0.03), _off(an, d=-0.04, z=0.04), 0.013, 0.013,
             "legs", 6)
        limb(m, (hip[0], hip[1], pelvis[2] - 0.04), _off(kn, d=-0.045, z=0.03), 0.011,
             0.011, "legs", 6)
        ball(m, an, 0.033, "legs")
        paint("steel")
    return m


HEAD = [(51, 102), (60, 99), (69, 104), (69, 121), (52, 121)]
LARM = [(4, 146), (10, 141), (20, 137), (36, 129), (42, 122), (48, 123), (48, 131),
        (40, 137), (24, 146), (14, 153), (5, 153)]
RARM = [(71, 124), (85, 127), (85, 153), (72, 172), (58, 176), (57, 165), (71, 150)]
APRON = [(42, 156), (82, 152), (84, 190), (46, 192), (42, 176)]
BOTTLE = [(55, 150), (64, 150), (64, 178), (55, 178)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def _channels(canvas):
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    return r, g, b, mx, mn


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b, mx, _ = _channels(canvas)
    yy = np.arange(canvas.shape[0])[:, None]
    brass = (r > b + 30) & (mx > 60)
    bottle_ = _poly(canvas, BOTTLE) & opaque & (g > r + 10) & (g > b)
    head = _poly(canvas, HEAD) & opaque
    larm = _poly(canvas, LARM) & opaque & ~head
    rarm = _poly(canvas, RARM) & opaque & brass & ~bottle_
    apron = _poly(canvas, APRON) & opaque & ~rarm & ~bottle_
    legs = opaque & (yy >= 186) & ~apron & ~rarm
    torso = opaque & ~head & ~larm & ~rarm & ~apron & ~legs & ~bottle_
    return {"head": head, "torso": torso, "larm": larm, "rarm": rarm, "apron": apron,
            "legs": legs, "bottle": bottle_}


def materials(canvas, parts):
    """Source pixels of each material, for the swatches on hidden faces."""
    opaque = canvas[..., 3] >= 200
    r, g, b, mx, mn = _channels(canvas)
    yy = np.arange(canvas.shape[0])[:, None]
    return {
        "brass": opaque & (r > b + 45) & (r > 110) & (g > 70),
        "steel": opaque & (mn > 120) & (mx - mn < 30) & (yy < 152),
        "iron": opaque & (mx < 55) & (yy >= 186),
        "plaid": parts["apron"] & opaque,
        "glass": parts["bottle"] & opaque,
    }


def mottled(canvas, mask, seed, size=32):
    """Worn metal from a material's own body tones: its source pixels scattered
    at random, softened and pulled toward their median so hidden faces carry
    the metal's mottling without any painted feature."""
    rng = np.random.default_rng(seed)
    rgb = canvas[..., :3].astype(float)
    lum = rgb.mean(axis=2)
    keep = mask & (canvas[..., 3] >= 200)
    keep &= np.abs(lum - np.median(lum[keep])) <= 30
    tones = rgb[keep]
    med = np.median(tones, axis=0)
    grain = tones[rng.integers(0, len(tones), (size, size))]
    img = Image.fromarray(grain.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9))
    out = np.asarray(img, float) * 0.6 + med * 0.4
    # Vertical grime: each column a little darker or lighter, darker low down.
    out *= (1 + rng.normal(0, 0.04, (1, size, 1)))
    out *= np.linspace(0.92, 0.8, size)[:, None, None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != SPRITE:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the bar robot")
    image = image.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "bartender_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = _centre()
    roles = {}
    for k, (key, mask) in enumerate(materials(canvas, parts).items()):
        if key in ("brass", "iron"):
            images[prefix + "m_" + key] = mottled(canvas, mask, 731 + k)
        else:
            images[prefix + "m_" + key] = swatch(canvas, mask, 32, 32, 731 + k,
                                                 tolerance=18)
        roles["m_" + key] = prefix + "m_" + key
    # The sensor eye is a handful of pixels: its hidden faces take its deep red.
    images[prefix + "m_red"] = flat_fill((150, 32, 28))
    roles["m_red"] = prefix + "m_red"
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 701 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.55, 0.95), mask, (128, 224), 0.001,
                            plain)
    return (
        assemble(build(), roles, planes, prefix),
        "Brass bartender automaton with a boxy helmet and red eye, steel-strapped chest, "
        "pauldron, open claw, plaid apron and jointed legs, holding a bottle",
    )


def _centre():
    """World point under the figure's middle at sprite pixel (48, 168)."""
    z = 0.8
    across = (48 - 64) / 64
    along = (168 - 224 + 78.383666 * z) / 32
    return ((along + across) / 2, (along - across) / 2, z)


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
