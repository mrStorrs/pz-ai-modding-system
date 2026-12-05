"""Brass bartender automaton (RaccoonCityB42 shisan_bar_7) built from real parts.

A brass service robot stands in a serving pose: boxy helmet with a red eye,
a ribbed chest frame, a grey apron flaring from its belt, its left arm held
out to the side and its right forearm crossed in front holding a green
bottle; jointed black legs end in brass feet. Each limb is fitted joint by
joint to the sprite: a joint's screen position is fitted and its depth is
set, so its height follows from the projection. Every part takes the
sprite through its own plane square to the view, masked to that part, and
its hidden faces take a worn swatch of its own pixels.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, bottle, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = SPRITE = "shisan_bar_7"
CANVAS = [853, 270, 85, 155, 0, 101, 128, 256]

# Joint depths toward the viewer (X + Y) in tile units: the body stands in one
# plane with the right leg striding forward and the right forearm crossing in
# front. A joint's height follows from its fitted screen position.
DEPTH = {
    "head": 0.0, "neck": 0.0, "chest": 0.02, "waist": 0.02, "hem": 0.08,
    "lsh": 0.0, "lel": 0.0, "lwr": 0.05, "lpalm": 0.06,
    "rsh": 0.0, "rel": 0.12, "rwr": 0.32,
    "lhip": 0.0, "lkn": 0.02, "lan": 0.0, "ltoe": 0.1,
    "rhip": 0.0, "rkn": 0.1, "ran": 0.2, "rtoe": 0.32,
}

P = {
    # joint screen positions in sprite pixels / 100
    "head_x": 0.5925, "head_y": 1.1425, "neck_x": 0.585, "neck_y": 1.2,
    "chest_x": 0.61, "chest_y": 1.42, "waist_x": 0.605, "waist_y": 1.5,
    "hem_x": 0.63, "hem_y": 1.85,
    "lsh_x": 0.4775, "lsh_y": 1.245, "lel_x": 0.3775, "lel_y": 1.315,
    "lwr_x": 0.2175, "lwr_y": 1.435, "lpalm_x": 0.08, "lpalm_y": 1.475,
    "rsh_x": 0.7525, "rsh_y": 1.255, "rel_x": 0.785, "rel_y": 1.56,
    "rwr_x": 0.635, "rwr_y": 1.655,
    "lhip_x": 0.55, "lhip_y": 1.78, "lkn_x": 0.59, "lkn_y": 2.015,
    "lan_x": 0.54, "lan_y": 2.2125, "ltoe_x": 0.4675, "ltoe_y": 2.2425,
    "rhip_x": 0.71, "rhip_y": 1.8025, "rkn_x": 0.75, "rkn_y": 2.03,
    "ran_x": 0.78, "ran_y": 2.2775, "rtoe_x": 0.715, "rtoe_y": 2.35,
    # sizes in tile units
    "head_w": 0.0575, "head_h": 0.1625, "chest_w": 0.2, "chest_d": 0.245, "waist_w": 0.1525,
    "hem_w": 0.1875, "arm_r": 0.045, "fore_r": 0.0375, "thigh_r": 0.065, "shin_r": 0.05,
    "foot_r": 0.04,
}

PARTS = ("head", "torso", "arms", "apron", "legs", "bottle")
ACROSS = (1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)
TOWARD = (1 / math.sqrt(2), 1 / math.sqrt(2), 0.0)


def joint(p, k):
    """World point of joint k: its fitted screen pixel at its depth."""
    along = DEPTH[k]
    across = (p[k + "_x"] * 100 - 64) / 64
    z = max((32 * along - p[k + "_y"] * 100 + 224) / 78.383666, 0.04)
    return ((along + across) / 2, (along - across) / 2, z)


def _ring(c, w, d, sides):
    return [tuple(c[j] + w * math.cos(t) * ACROSS[j] + d * math.sin(t) * TOWARD[j]
                  for j in range(3)) for t in (math.tau * i / sides for i in range(sides))]


def loft(m, sections, part, role, sides=14):
    """Horizontal elliptical sections (centre, across radius, depth radius)."""
    rings = [_ring(c, w, d, sides) for c, w, d in sections]
    for (c0, _, _), (c1, _, _), lo, hi in zip(sections, sections[1:], rings, rings[1:]):
        mid = [(c0[k] + c1[k]) / 2 for k in range(3)]
        for i in range(sides):
            j = (i + 1) % sides
            face = [lo[i], lo[j], hi[j], hi[i]]
            out = [sum(q[k] for q in face) / 4 - mid[k] for k in range(3)]
            m.quad(face, part, role, None, out)
    m.quad(rings[0], part, role, None, (0, 0, -1))
    m.quad(rings[-1], part, role, None, (0, 0, 1))


def limb(m, a, b, r0, r1, part, role, sides=8):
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
        m.quad(face, part, role, None, out)
    m.quad(lo, part, role, None, [-x for x in ax])
    m.quad(hi, part, role, None, ax)


def _r(p, k, lo=0.015, hi=0.3):
    return min(max(p[k], lo), hi)


def build(p=P):
    m = Model()
    j = {k: joint(p, k) for k in DEPTH}
    start = len(m.faces)
    hx, hy, hz = j["head"]
    hw, hh = _r(p, "head_w", 0.04, 0.15), _r(p, "head_h", 0.06, 0.25)
    m.box(hx - hw, hx + hw, hy - hw, hy + hw, hz - hh / 2, hz + hh / 2, "head",
          {"*": "head"})
    view_roles(m, start, "head", "head_plain")
    start = len(m.faces)
    cw, cd = _r(p, "chest_w", 0.08, 0.3), _r(p, "chest_d", 0.06, 0.25)
    ww = _r(p, "waist_w", 0.06, 0.25)
    loft(m, [(j["waist"], ww, ww * 0.8), (j["chest"], cw, cd),
             (j["neck"], cw * 0.55, cd * 0.6)], "torso", "torso")
    limb(m, j["neck"], (hx, hy, hz - hh / 2), 0.03, 0.03, "torso", "torso", 6)
    view_roles(m, start, "torso", "torso_plain")
    start = len(m.faces)
    ar, fr = _r(p, "arm_r"), _r(p, "fore_r")
    for chain in (("lsh", "lel", "lwr", "lpalm"), ("rsh", "rel", "rwr")):
        pts = [j[k] for k in chain]
        limb(m, pts[0], pts[1], ar * 1.25, ar, "arms", "arms")
        limb(m, pts[1], pts[2], fr, fr * 0.8, "arms", "arms")
        if len(pts) > 3:
            limb(m, pts[2], pts[3], fr * 0.8, fr * 0.6, "arms", "arms", 6)
    view_roles(m, start, "arms", "arms_plain")
    start = len(m.faces)
    hem_w = _r(p, "hem_w", 0.1, 0.35)
    loft(m, [(j["waist"], ww + 0.01, ww * 0.85), (j["hem"], hem_w, hem_w * 0.7)],
         "apron", "apron", 18)
    view_roles(m, start, "apron", "apron_plain")
    start = len(m.faces)
    tr, sr, fo = _r(p, "thigh_r"), _r(p, "shin_r"), _r(p, "foot_r")
    for side in "lr":
        hip, kn, an, toe = (j[side + k] for k in ("hip", "kn", "an", "toe"))
        limb(m, hip, kn, tr, tr * 0.8, "legs", "legs")
        limb(m, kn, an, sr, sr * 0.75, "legs", "legs")
        heel = (an[0] + (an[0] - toe[0]) * 0.4, an[1] + (an[1] - toe[1]) * 0.4, fo)
        limb(m, heel, (toe[0], toe[1], fo), fo, fo * 0.8, "legs", "legs", 8)
    view_roles(m, start, "legs", "legs_plain")
    start = len(m.faces)
    bx, by, bz = j["rwr"]
    bottle(m, bx - 0.02, by + 0.02, bz - 0.12, 0.03, 0.3, "bottle", "bottle")
    view_roles(m, start, "bottle", "bottle_plain")
    return m


HEAD = [(50, 103), (58, 101), (69, 104), (69, 121), (52, 121)]
APRON = [(42, 156), (82, 152), (84, 189), (46, 191), (42, 176)]
LARM = [(6, 142), (20, 134), (30, 128), (45, 121), (49, 130), (36, 141), (22, 149),
        (6, 151)]
RARM = [(71, 124), (85, 127), (85, 153), (72, 172), (58, 176), (57, 165), (71, 150)]
BOTTLE = [(55, 150), (64, 150), (64, 178), (55, 178)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    yy = np.arange(canvas.shape[0])[:, None]
    brass = (r > b + 30) & (mx > 60)
    bottle_ = _poly(canvas, BOTTLE) & opaque & (g > r + 10) & (g > b)
    head = _poly(canvas, HEAD) & opaque
    arms = (_poly(canvas, LARM) | (_poly(canvas, RARM) & brass)) & opaque
    arms &= ~bottle_ & ~head
    # The apron is grey plaid with dark checks: take its whole outline.
    apron = _poly(canvas, APRON) & opaque & ~arms & ~bottle_
    legs = opaque & (yy >= 186) & ~apron & ~arms
    torso = opaque & ~head & ~arms & ~apron & ~legs & ~bottle_
    return {"head": head, "torso": torso, "arms": arms, "apron": apron, "legs": legs,
            "bottle": bottle_}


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
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 701 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.55, 0.95), mask, (128, 224), 0.001,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Brass bartender automaton with a boxy helmet, ribbed chest, apron and jointed "
        "legs, holding out one arm and a bottle in the other hand",
    )


def _centre():
    """World point under the figure's middle at sprite pixel (48, 168)."""
    z = 0.8
    across = (48 - 64) / 64
    along = (168 - 224 + 78.383666 * z) / 32
    return ((along + across) / 2, (along - across) / 2, z)


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
