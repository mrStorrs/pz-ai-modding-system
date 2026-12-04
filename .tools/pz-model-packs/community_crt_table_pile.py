"""CRT-table junk pile (DylansJunkstacks02_50) built from real parts.

Two grey CRT televisions stand one behind the other on a four-legged wooden
table, both facing away (-Y). Each has a tall bezel round its screen, a top
that slopes down to a shorter rear casing (vents and buttons on the +Y back)
and a rear that tapers in towards its base. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    holed_face,
    make_plane,
    median,
    swatch,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_50"
CANVAS = [128, 0, 125, 181, 0, 73, 128, 256]

P = {
    # table footprint, top height and depth of top plus apron
    "tx0": -0.4275, "tx1": 0.48, "ty0": -0.3625, "ty1": 0.48, "tz": 0.84, "ts": 0.2,
    # televisions: shared X extent, front (-Y) edge of each, depth, bezel
    # height, rear height, base taper (inset and height)
    "cx0": -0.4225, "cx1": 0.4125, "ya": 0.055, "yb": -0.3475, "cd": 0.385,
    "hb": 0.7325, "hr": 0.59, "ci": 0.09, "ch": 0.19,
}

BEZEL = 0.05
LEG = 0.06


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _units(p):
    """(part, front y) of the two sets, the rear one first."""
    return [("crt_b", p["yb"]), ("crt_a", p["ya"])]


def _profile(p, y0):
    """End-cap outline in (y, z above the table): front bottom, base inset,
    rear bottom of the casing, rear top, bezel top at the front."""
    y1 = y0 + p["cd"]
    return [(y0, 0.0), (y1 - p["ci"], 0.0), (y1, p["ch"]), (y1, p["hr"]),
            (y0 + BEZEL, p["hb"])]


def tv_faces(p, y0):
    """World corners of the rectified faces of one set: top, back, +X end."""
    tz, x0, x1 = p["tz"], p["cx0"], p["cx1"]
    f0, f1, f2, f3, f4 = _profile(p, y0)
    top = [(x0, f3[0], tz + f3[1]), (x1, f3[0], tz + f3[1]), (x1, f4[0], tz + f4[1]),
           (x0, f4[0], tz + f4[1])]
    back = [(x0, f2[0], tz + f2[1]), (x1, f2[0], tz + f2[1]), (x1, f3[0], tz + f3[1]),
            (x0, f3[0], tz + f3[1])]
    end = [(x1, f3[0], tz), (x1, y0, tz), (x1, y0, tz + p["hb"]), (x1, f3[0], tz + p["hb"])]
    return top, back, end


def build(p=P):
    m = Model()
    x0, x1, y0, y1, tz = p["tx0"], p["tx1"], p["ty0"], p["ty1"], p["tz"]
    # A 5 cm top on an apron frame; ts is the depth of top and apron together.
    s = 0.05
    for x in (x0, x1 - LEG):
        for y in (y0, y1 - LEG):
            m.box(x, x + LEG, y, y + LEG, 0, tz - s, "table", {"*": "leg"})
    m.box(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, tz - p["ts"], tz - s, "table",
          {"*": "apron", "-z": "under", "+z": "under"})
    m.box(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, tz - s, tz, "table",
          {"*": "slab_edge", "+z": "slab_top", "-z": "under"})
    cx0, cx1 = p["cx0"], p["cx1"]
    for part, f in _units(p):
        pr = _profile(p, f)
        w = [(y, tz + z) for y, z in pr]
        tag = part[-1]
        # Bezel round the screen at the front.
        e0, e1, top = cx0 - 0.012, cx1 + 0.012, tz + p["hb"] + 0.012
        m.box(e0, e1, f, f + BEZEL, tz, top, part, {"*": "bezel", "+z": "bezel_top"})
        m.faces = [q for q in m.faces if not (q[1] == part and q[3] == "-y")]
        holed_face(m, lambda s, z, d: (s, f + d, z), (e0, e1), (tz, top),
                   (e0 + 0.07, e1 - 0.07, tz + 0.09, top - 0.07), part, "bezel", "bezel",
                   "screen", (0, -1, 0), 0.035)
        # Casing: sloping top, vertical back, base taper; end caps as two quads.
        (ya, za), (yb, zb), (yc, zc), (yd, zd), (ye, ze) = w
        m.quad([(cx0, ye, ze), (cx1, ye, ze), (cx1, yd, zd), (cx0, yd, zd)], part,
               "top_" + tag, None, (0, 0.3, 1))
        m.quad([(cx0, yc, zc), (cx1, yc, zc), (cx1, yd, zd), (cx0, yd, zd)], part,
               "back_" + tag, None, (0, 1, 0))
        m.quad([(cx0, yb, zb), (cx1, yb, zb), (cx1, yc, zc), (cx0, yc, zc)], part,
               "taper", None, (0, 1, -0.5))
        m.quad([(cx0, ya, za), (cx1, ya, za), (cx1, yb, zb), (cx0, yb, zb)], part,
               "casing", None, (0, 0, -1))
        for x, sign in ((cx1, 1), (cx0, -1)):
            role = "end_" + tag if sign > 0 else "end_far"
            m.quad([(x, ya, za), (x, yb, zb), (x, yc, zc), (x, ya, zc)], part, role, None,
                   (sign, 0, 0))
            m.quad([(x, ya, zc), (x, yc, zc), (x, yd, zd), (x, ye, ze), (x, ya, ze)], part,
                   role, None, (sign, 0, 0))
    return m


def classify(canvas):
    """1 wood, 2 light grey, 3 mid grey, 4 dark grey."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > b + 12) & (r >= g)] = 1
    lab[op & (lab == 0) & (mx >= 130)] = 2
    lab[op & (lab == 0) & (mx >= 75)] = 3
    lab[op & (lab == 0)] = 4
    del mn
    return lab


# The front set's outline on the sprite: rear-top ridge, +X end and base.
FRONT = [(8, 112), (29, 88), (89, 117), (86, 178), (62, 191), (8, 156)]


def masks(canvas):
    lab = classify(canvas)
    front = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(front).polygon(FRONT, fill=255)
    front = np.asarray(front) > 0
    grey = lab >= 2
    return {
        "table": lab == 1,
        "crt_a": grey & front,
        "crt_b": grey & ~front,
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the CRT-table pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_crt_table_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    grey = median(image, values, (lab == 2) & opaque)
    x0, x1, y0, y1, tz = p["tx0"], p["tx1"], p["ty0"], p["ty1"], p["tz"]
    wood = parts["table"]
    slab_top = plane("slab_top", [(x0, y1, tz), (x1, y1, tz), (x1, y0, tz), (x0, y0, tz)],
                     wood, (64, 64), 0.15, flat_fill(median(image, values, wood & opaque)))
    # Legs and apron take the leg timber, not the sunlit top.
    yy = _grid(canvas)[1]
    images[prefix + "wood"] = swatch(canvas, wood & (yy >= 195), 32, 32, 61)
    roles = {"slab_top": slab_top}
    # The front set's back is the only one in view.
    for part, f in reversed(_units(p)):
        tag = part[-1]
        top, back, end = tv_faces(p, f)
        region = parts[part] & (lab >= 2)
        roles["top_" + tag] = plane("top_" + tag, top, region, (64, 32), 0.2, flat_fill(grey))
        roles["end_" + tag] = plane("end_" + tag, end, region, (32, 40), 0.2,
                                    flat_fill(grey))
        if tag == "a":
            roles["back_a"] = plane("back_a", back, region, (64, 32), 0.2, flat_fill(grey))
        else:
            images[prefix + "back_b"] = weathered(images[roles["back_a"]], 64, 32, 64)
            roles["back_b"] = prefix + "back_b"
    images[prefix + "casing_plain"] = swatch(canvas, lab == 2, 48, 32, 62)
    images[prefix + "end_far"] = weathered(images[roles["end_a"]], 32, 40, 63)
    dark = median(image, values, (lab == 4) & opaque)
    roles.update({
        "leg": prefix + "wood",
        "apron": prefix + "wood",
        "slab_edge": prefix + "wood",
        "under": flat(images, prefix + "under", (70, 46, 26)),
        "bezel": prefix + "casing_plain",
        "bezel_top": prefix + "casing_plain",
        "end_far": prefix + "end_far",
        "screen": flat(images, prefix + "screen", (34, 38, 40)),
        "taper": flat(images, prefix + "taper", dark),
        "casing": flat(images, prefix + "casing", dark),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Two grey CRT televisions facing away on a wooden table",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
