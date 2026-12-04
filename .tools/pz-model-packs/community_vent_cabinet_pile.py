"""Vent-cabinet junk pile (DylansJunkstacks02_11) built from real parts.

A green-grey steel utility cabinet on a plinth with a cap band and recessed
lattice vents, an open perforated green crate on top with a few orange bits
inside, a hollow traffic cone behind the crate, and a split wooden plank
leaning against the cabinet's east face. Dimensions are world-space tile units
fitted with source_fit; visible faces carry the sprite's own pixels and hidden
faces reuse the same part's wear.
"""

import numpy as np
from PIL import Image

from fitted_parts import (
    Model,
    _cross,
    _sub,
    bounds_uv,
    flat,
    median,
    plane_uv,
    traffic_cone,
    weathered,
)
from source_fit import rectify, source_canvas

NAME = "DylansJunkstacks02_11"
CANVAS = [861, 668, 94, 173, 3, 67, 128, 256]

P = {
    # cabinet
    "cx0": -0.4, "cx1": -0.0225, "cy0": -0.4525, "cy1": 0.4875, "ch": 1.245,
    # crate: centre, size and height
    "rx": -0.28, "ry": 0.15, "rw": 0.4075, "rd": 0.32, "rh": 0.295,
    # cone behind the crate
    "kx": -0.155, "ky": -0.1475, "kh": 0.6,
    # plank against the east face: near edge (Y), width, foot distance out
    "py": 0.37, "pw": 0.4375, "pl": 0.1075, "pt": 0.06,
}

PLINTH = 0.05
CAP = 0.06
# Recessed vents as fractions of each visible face: (u0, u1, z0, z1), u along
# the face from its bottom-left corner seen from outside, z up the face.
VENTS = {
    "+y": [(0.17, 0.9, 0.38, 0.7)],
    "+x": [(0.635, 0.885, 0.04, 0.88)],
}
RECESS = 0.012


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"]
    m.box(x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0, PLINTH, "cabinet",
          {"*": "cab_dark"})
    body = {"*": "cab_plain", "+y": "cab_y", "+x": "cab_x", "+z": "cab_top"}
    # The body is split around the vent recesses on its two visible faces.
    _vented_body(m, x0, x1, y0, y1, PLINTH, h - CAP, body)
    o = 0.012
    m.box(x0 - o, x1 + o, y0 - o, y1 + o, h - CAP, h, "cabinet",
          {"*": "cab_plain", "+y": "cab_y", "+x": "cab_x", "+z": "cab_top"})
    # Open crate: a floor, four perforated walls and a top rim.
    rx, ry, rw, rd, rh = p["rx"], p["ry"], p["rw"], p["rd"], p["rh"]
    a0, a1, b0, b1, z0 = rx - rw / 2, rx + rw / 2, ry - rd / 2, ry + rd / 2, h
    t = 0.022
    m.box(a0, a1, b0, b1, z0, z0 + 0.02, "crate", {"*": "crate_inside"})
    walls = [
        (a0, a1, b1 - t, b1, {"*": "crate_inside", "+y": "crate_y", "+z": "crate_rim"}),
        (a0, a1, b0, b0 + t, {"*": "crate_inside", "-y": "crate_far", "+z": "crate_rim"}),
        (a1 - t, a1, b0 + t, b1 - t, {"*": "crate_inside", "+x": "crate_x", "+z": "crate_rim"}),
        (a0, a0 + t, b0 + t, b1 - t, {"*": "crate_inside", "-x": "crate_back", "+z": "crate_rim"}),
    ]
    for c0, c1, d0, d1, roles in walls:
        m.box(c0, c1, d0, d1, z0, z0 + rh, "crate", roles)
    # A few orange bits lying in the crate.
    for u, v, s in ((0.35, 0.4, 0.03), (0.55, 0.62, 0.025), (0.7, 0.35, 0.028),
                    (0.45, 0.75, 0.022), (0.62, 0.48, 0.02)):
        cx, cy = a0 + (a1 - a0) * u, b0 + (b1 - b0) * v
        m.box(cx - s, cx + s, cy - s * 0.7, cy + s * 0.7, z0 + 0.02, z0 + 0.04,
              "crate", {"*": "bits"})
    traffic_cone(m, p["kx"], p["ky"], h, p["kh"], 0.16, 0.15, 0.045, "cone", "cone",
                 "cone_inside")
    # Plank: foot on the floor out from the east face, top resting on the cap.
    py, pw, pl = p["py"], p["pw"], p["pl"]
    th = 0.028
    top_x = x1 + o
    foot_x = x1 + pl
    split = 0.22  # the lower part of the board is split in two
    gap = 0.012
    near = (py - pw, py)
    top_z = h + p["pt"]
    def board(yy0, yy1, z_lo, z_hi):
        def at(z):
            f = z / top_z
            return foot_x + (top_x - foot_x) * f
        lo, hi = at(z_lo), at(z_hi)
        pts_out = [(lo + th, yy1, z_lo), (lo + th, yy0, z_lo), (hi + th, yy0, z_hi),
                   (hi + th, yy1, z_hi)]
        pts_in = [(lo, yy1, z_lo), (lo, yy0, z_lo), (hi, yy0, z_hi), (hi, yy1, z_hi)]
        m.quad(pts_out, "plank", "plank_x", None, (1, 0, 0.1))
        m.quad(pts_in[::-1], "plank", "plank_back", None, (-1, 0, -0.1))
        m.quad([pts_in[0], pts_out[0], pts_out[3], pts_in[3]], "plank", "plank_edge",
               None, (0, 1, 0))
        m.quad([pts_out[1], pts_in[1], pts_in[2], pts_out[2]], "plank", "plank_edge",
               None, (0, -1, 0))
        m.quad([pts_in[3], pts_out[3], pts_out[2], pts_in[2]], "plank", "plank_edge",
               None, (0, 0, 1))
        m.quad([pts_in[0], pts_in[1], pts_out[1], pts_out[0]], "plank", "plank_edge",
               None, (0, 0, -1))
    cut = near[0] + pw * 0.42
    board(near[0], near[1], top_z * split, top_z)
    board(cut + gap / 2, near[1], 0.0, top_z * split)
    board(near[0], cut - gap / 2, 0.035, top_z * split)
    return m


def _vented_body(m, x0, x1, y0, y1, z0, z1, roles):
    """Body box whose two visible faces have vents recessed into them."""
    skip = dict(roles, **{"+y": None, "+x": None})
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, "cabinet", skip)
    m.faces[start:] = [f for f in m.faces[start:] if f[2] is not None]
    faces = {
        # face: (point from (s, z), s range, outward normal, inward step)
        "+y": (lambda s, z, d=0.0: (s, y1 - d, z), (x0, x1), (0, 1, 0)),
        "+x": (lambda s, z, d=0.0: (x1 - d, s, z), (y1, y0), (1, 0, 0)),
    }
    for face, (at, (s0, s1), normal) in faces.items():
        role = roles[face]
        holes = []
        for u0, u1, v0, v1 in VENTS[face]:
            holes.append((s0 + (s1 - s0) * u0, s0 + (s1 - s0) * u1,
                          z0 + (z1 - z0) * v0, z0 + (z1 - z0) * v1))
        (a, b, za, zb), = holes
        # Frame round the opening.
        for (p0, p1, q0, q1) in ((s0, s1, z0, za), (s0, s1, zb, z1),
                                 (s0, a, za, zb), (b, s1, za, zb)):
            m.quad([at(p0, q0), at(p1, q0), at(p1, q1), at(p0, q1)], "cabinet",
                   role, face, normal)
        # Reveal walls and the set-back lattice panel.
        d = RECESS
        m.quad([at(a, za), at(b, za), at(b, za, d), at(a, za, d)], "cabinet",
               "vent_reveal", None, (0, 0, 1))
        m.quad([at(a, zb), at(b, zb), at(b, zb, d), at(a, zb, d)], "cabinet",
               "vent_reveal", None, (0, 0, -1))
        m.quad([at(a, za), at(a, zb), at(a, zb, d), at(a, za, d)], "cabinet",
               "vent_reveal", None, _sub(at(b, za), at(a, za)))
        m.quad([at(b, za), at(b, zb), at(b, zb, d), at(b, za, d)], "cabinet",
               "vent_reveal", None, _sub(at(a, za), at(b, za)))
        m.quad([at(a, za, d), at(b, za, d), at(b, zb, d), at(a, zb, d)], "cabinet",
               role, face, normal)


def _ventless(panel, body0, body1, vent):
    """The panel with its vent band filled from the plain metal round it.

    The tone blends from the row above the vent to the row below; the grain
    is the plain band below's own detail, so the fill keeps the panel's wear
    without repeating its dirty lower edge.
    """
    a = np.asarray(panel.convert("RGB"), float).copy()
    h = a.shape[0]
    _, _, v0, v1 = vent
    top = round(h * (1 - (body0 + (body1 - body0) * v1))) - 1
    bottom = round(h * (1 - (body0 + (body1 - body0) * v0))) + 1
    span = bottom - top
    above = a[max(0, top - 2):top].mean(axis=0)
    below = a[bottom:bottom + 2].mean(axis=0)
    grain = a[bottom:min(h, bottom + span)]
    grain = grain - grain.mean(axis=(0, 1), keepdims=True)
    for i in range(span):
        t = i / max(1, span - 1)
        a[top + i] = (1 - t) * above + t * below + grain[i % len(grain)]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def classify(canvas):
    """1 cabinet, 3 cone, 4 plank, 5 crate."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    op = a >= 200
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    lab = np.zeros(r.shape, int)
    lab[op & (r > 150) & (r > g + 50) & (g > b)] = 3
    lab[op & (lab == 0) & (r > g + 7) & (r > b + 12)] = 4
    lab[op & (lab == 0) & (g > b + 10) & (g > r + 6) & (yy < 136) & (xx < 66)] = 5
    lab[op & (lab == 0)] = 1
    return lab


def masks(canvas):
    lab = classify(canvas)
    return {"cabinet": lab == 1, "crate": lab == 5, "cone": lab == 3, "plank": lab == 4}


def make(name, values, source, images):
    """Return (Mesh, description) for the salvage builder."""
    from model_geometry import Mesh

    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the vent-cabinet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    opaque = canvas[..., 3] >= 200
    model = build()
    prefix = "salvage_vent_cabinet_"
    p = P
    planes = {}

    def plane(key, corners, region, size, coverage=0.5, fill=None):
        if key not in planes:
            images[prefix + key] = rectify(
                image, values, corners, region, *size, min_coverage=coverage,
                nearest=True, fill=fill,
            )
            planes[key] = corners
        return prefix + key

    x0, x1, y0, y1, h = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"]
    cab = parts["cabinet"]
    cab_colour = median(image, values, cab & opaque)
    # The plank hides much of the east face: fill what it hides with wear
    # from the face's own unvented columns, rectified first without a fill.
    cab_y = plane("cab_y", [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)],
                  cab, (80, 144))
    plain = _ventless(images[cab_y], PLINTH / h, (h - CAP) / h, VENTS["+y"][0])
    east_plain = weathered(plain, 64, 144, 31, cols=(0.25, 0.85))
    cab_x = plane("cab_x", [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)],
                  cab, (64, 144), coverage=0.3, fill=east_plain)
    density = images[cab_y].width / (x1 - x0)
    images[prefix + "cab_far"] = weathered(plain, images[cab_y].width, 144, 32,
                                           cols=(0.25, 0.85))
    images[prefix + "cab_back"] = weathered(
        plain, max(16, round((y1 - y0) * density)), 144, 33, cols=(0.25, 0.85))
    o = 0.012
    cap_fill = weathered(plain, 80, 64, 34, rows=(0.15, 0.3), cols=(0.25, 0.85))
    cab_top = plane("cab_top", [(x0 - o, y0 - o, h), (x1 + o, y0 - o, h),
                                (x1 + o, y1 + o, h), (x0 - o, y1 + o, h)],
                    cab, (80, 64), coverage=0.02, fill=cap_fill)
    rx, ry, rw, rd, rh = p["rx"], p["ry"], p["rw"], p["rd"], p["rh"]
    a0, a1, b0, b1 = rx - rw / 2, rx + rw / 2, ry - rd / 2, ry + rd / 2
    crate = parts["crate"]
    green = median(image, values, crate & opaque)
    crate_fill = Image.new("RGBA", (48, 32), tuple(green) + (255,))
    crate_y = plane("crate_y", [(a0, b1, h), (a1, b1, h), (a1, b1, h + rh),
                                (a0, b1, h + rh)], crate, (56, 32), coverage=0.3,
                    fill=crate_fill)
    crate_x = plane("crate_x", [(a1, b1, h), (a1, b0, h), (a1, b0, h + rh),
                                (a1, b1, h + rh)], crate, (48, 32), coverage=0.2,
                    fill=crate_fill)
    orange = median(image, values, parts["cone"] & opaque)
    plank = parts["plank"]
    wood = median(image, values, plank & opaque)
    py, pw, pl, tz = p["py"], p["pw"], p["pl"], h + p["pt"]
    plank_x = plane("plank_x", [(x1 + pl + 0.028, py, 0), (x1 + pl + 0.028, py - pw, 0),
                                (x1 + o + 0.028, py - pw, tz), (x1 + o + 0.028, py, tz)],
                    plank, (40, 144), coverage=0.3,
                    fill=Image.new("RGBA", (40, 144), tuple(wood) + (255,)))
    roles = {
        "cab_y": cab_y,
        "cab_x": cab_x,
        "cab_top": cab_top,
        "cab_dark": flat(images, prefix + "dark", tuple(int(c * 0.6) for c in cab_colour)),
        "vent_reveal": flat(images, prefix + "reveal",
                            tuple(int(c * 0.45) for c in cab_colour)),
        "crate_y": crate_y,
        "crate_x": crate_x,
        "crate_far": prefix + "crate_far",
        "crate_back": prefix + "crate_back",
        "crate_inside": flat(images, prefix + "crate_inside",
                             tuple(int(c * 0.7) for c in green)),
        "crate_rim": flat(images, prefix + "crate_rim",
                          tuple(min(255, int(c * 1.15)) for c in green)),
        "bits": flat(images, prefix + "bits", orange),
        "cone": flat(images, prefix + "cone", orange),
        "cone_inside": flat(images, prefix + "cone_inside",
                            tuple(int(c * 0.45) for c in orange)),
        "plank_x": plank_x,
        "plank_back": prefix + "plank_back",
        "plank_edge": flat(images, prefix + "plank_edge",
                           tuple(int(c * 0.75) for c in wood)),
    }
    # The crate's perforations run round all four walls; its hidden walls take
    # reshuffled strips of the visible ones. The plank's back is its own grain.
    images[prefix + "crate_far"] = weathered(images[crate_y], 56, 32, 35)
    images[prefix + "crate_back"] = weathered(images[crate_x], 48, 32, 36)
    images[prefix + "plank_back"] = weathered(images[plank_x], 40, 144, 37)
    planar = {roles[k]: planes[k] for k in planes}
    bounds = ((x0, x1), (y0, y1), (0.0, h))
    mesh = Mesh()
    for pts, part, role, _ in model.faces:
        if role == "cab_plain":
            n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
            axis = max(range(3), key=lambda i: abs(n[i]))
            if axis == 2:
                mesh.face(pts, roles["cab_dark"], bounds_uv(pts))
                continue
            material = prefix + ("cab_back" if axis == 0 else "cab_far")
            across = 1 if axis == 0 else 0
            lo, hi = bounds[across]
            uv = [(min(1.0, max(0.0, (q[across] - lo) / (hi - lo))),
                   min(1.0, max(0.0, 1 - q[2] / h))) for q in pts]
            mesh.face(pts, material, uv)
            continue
        material = roles[role]
        if material in planar:
            uv = [plane_uv(planar[material], q) for q in pts]
        else:
            uv = bounds_uv(pts)
        mesh.face(pts, material, uv)
    return (
        mesh,
        "Steel utility cabinet with recessed vents, an open perforated crate, "
        "a hollow traffic cone and a split plank leaning against it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
