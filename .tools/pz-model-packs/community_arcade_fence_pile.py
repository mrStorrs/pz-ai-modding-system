"""Arcade-and-fence junk pile (DylansJunkstacks01_63) built from real parts.

A tall arcade cabinet facing west (-X) with its painted side panel to the
south-west (+Y): lower body, control deck and a recessed screen section under
the top. On it stand a cardboard box carrying a red can and a plastic bag,
and a tyre stood on edge behind the box. Two wooden fence panels lean against
the cabinet's back (+X): a dark stained one behind and a weathered light one
in front. Dimensions are world-space tile units fitted with source_fit.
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
    tyre,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_63"
CANVAS = [627, 248, 117, 238, 0, 14, 128, 256]

P = {
    # cabinet: front (-X) and back X, Y extent, height; control deck height,
    # its overhang past the lower body, screen recess
    "cx0": -0.5, "cx1": 0.13, "cy0": 0.0, "cy1": 0.3325, "ch": 1.9325,
    "cz": 0.8, "cp": 0.1925, "rs": 0.0075,
    # box on the cabinet top (x0, x1, y0, y1 and height)
    "bx0": -0.4425, "bx1": -0.2625, "by0": 0.065, "by1": 0.3, "bh": 0.365,
    # red can on the box (x, y); crate carrying the bag (x, y, half size, height)
    "nx": -0.2775, "ny": 0.21, "gx": -0.2625, "gy": -0.25, "gs": 0.1, "gh": 0.3775,
    # tyre on edge on the cabinet top: centre x, y, radius, lean from upright
    "ux": 0.06, "uy": -0.095, "ur": 0.2025, "ul": 0.1325,
    # fence panels: foot X, Y extent, height and top tilt (the lean follows
    # from what each rests on); d for the dark rear one, l for the light one
    "dfx": 0.155, "dy0": -0.5, "dy1": 0.375, "dh": 1.9325, "dt": -0.0675,
    "lfx": 0.3125, "ly0": -0.5, "ly1": 0.46, "lh": 1.2775, "lt": 0.085,
}

DECK = 0.1
PANEL_T = 0.04


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cabinet(p):
    """Cabinet kept inside the tile at its front, and wide enough that the
    tyre's foot and the bag stand on its top."""
    y0 = min(p["cy0"], p["uy"] - 0.04, p["gy"] - p["gs"])
    return max(p["cx0"], -0.5), p["cx1"], y0, p["cy1"], p["ch"]


def panel_corners(p, tag):
    """Front (+X) face of a fence panel: bottom-left, bottom-right, top-right,
    top-left as seen from +X. The panel leans back by k per unit height and
    its top edge drops by t towards +Y."""
    y0, y1, h, t = (p[tag + s] for s in ("y0", "y1", "h", "t"))
    fx, k = foot(p, tag), lean(p, tag)
    top0, top1 = h + t, h - t
    return [(fx, y1, 0.0), (fx, y0, 0.0), (fx - k * top0, y0, top0), (fx - k * top1, y1, top1)]


def _behind(p, tag, z):
    """X of the surface a panel leans on, at height z: the cabinet's back for
    the dark panel, the dark panel's front for the light one."""
    if tag == "d":
        return _cabinet(p)[1]
    return foot(p, "d") - lean(p, "d") * z


def foot(p, tag):
    """Panel foot X, kept clear of what it leans on."""
    return max(p[tag + "fx"], _behind(p, tag, 0.0) + PANEL_T)


def lean(p, tag):
    """Lean (X per unit height) that rests a panel's top on what is behind it."""
    h = p[tag + "h"]
    return max(0.0, (foot(p, tag) - PANEL_T - _behind(p, tag, h)) / h)


def tyre_centre(p):
    """Tyre centre, kept over the cabinet top."""
    return min(p["ux"], _cabinet(p)[1] - 0.09), p["uy"]


def cabinet_side(p, y=None):
    x0, x1, y0, y1, h = _cabinet(p)
    y = y1 if y is None else y
    return [(x0 - p["cp"], y, 0.0), (x1, y, 0.0), (x1, y, h), (x0 - p["cp"], y, h)]


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _cabinet(p)
    cz, cp, rs = p["cz"], p["cp"], p["rs"]
    side = {"*": "cab_dark", "+y": "cab_side", "-y": "cab_side_far"}
    m.box(x0, x1, y0, y1, 0, cz, "cabinet", dict(side, **{"-x": "cab_front"}))
    m.box(x0 - cp, x1, y0, y1, cz, cz + DECK, "cabinet",
          dict(side, **{"+z": "deck", "-x": "cab_dark"}))
    m.box(x0 + rs, x1, y0, y1, cz + DECK, h, "cabinet", dict(side, **{"+z": "cab_top"}))
    # Screen recessed in the upper front, under a marquee band.
    m.faces = [q for q in m.faces if not (q[3] == "-x" and q[2] == "cab_dark"
                                         and q[0][0][2] >= cz + DECK - 1e-9)]
    holed_face(m, lambda s, z, d: (x0 + rs + d, s, z), (y1, y0), (cz + DECK, h),
               (y1 - 0.06, y0 + 0.06, cz + DECK + 0.08, h - 0.32), "cabinet", "cab_dark",
               "cab_dark", "screen", (-1, 0, 0), 0.05)
    # Box, can and bag on the top.
    bx0, bx1, by0, by1, bh = p["bx0"], p["bx1"], p["by0"], p["by1"], p["bh"]
    m.box(bx0, bx1, by0, by1, h, h + bh, "box",
          {"*": "card", "+y": "box_y", "+x": "box_x", "+z": "box_top"})
    m.cylinder((p["nx"], p["ny"], h + bh), (p["nx"], p["ny"], h + bh + 0.16), 0.06, "can",
               "can", sides=10, cap_role="can_top")
    # A small crate behind the box, with the plastic bag slumped on it.
    g, gx, gy, gh = p["gs"], min(p["gx"], x1 - p["gs"]), p["gy"], p["gh"]
    m.box(gx - g, gx + g, gy - g, gy + g, h, h + gh, "bag", {"*": "card", "+z": "crate_top"})
    m.box(gx - g * 0.8, gx + g * 0.7, gy - g * 0.7, gy + g * 0.8, h + gh, h + gh + 0.1,
          "bag", {"*": "bag"})
    m.box(gx - g * 0.5, gx + g * 0.4, gy - g * 0.4, gy + g * 0.5, h + gh + 0.1,
          h + gh + 0.16, "bag", {"*": "bag"})
    # Tyre on edge, its axis along X, leaning back against the box.
    r = p["ur"]
    ux, uy = tyre_centre(p)
    tyre(m, (ux, uy, h + r * 0.97), r, r * 0.55, 0.17, "tyre", "rubber",
         sides=16, tilt=np.pi / 2 - p["ul"], axis=1)
    # Fence panels.
    for tag, part in (("d", "fence_dark"), ("l", "fence_light")):
        c = panel_corners(p, tag)
        k = lean(p, tag)
        n = (1.0, 0.0, k)
        back = [(q[0] - PANEL_T, q[1], q[2]) for q in c]
        m.quad(c, part, part + "_front", None, n)
        m.quad(back, part, part + "_back", None, (-1.0, 0.0, -k))
        mid = [sum(q[i] for q in c) / 4 for i in range(3)]
        for i in range(4):
            j = (i + 1) % 4
            out = tuple((c[i][a] + c[j][a]) / 2 - mid[a] for a in range(3))
            m.quad([c[i], c[j], back[j], back[i]], part, part + "_edge", None, out)
    return m


def classify(canvas):
    """1 wood, 2 cardboard, 3 red, 4 light (bag), 5 dark, 6 painted colours."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    xx, _ = _grid(canvas)
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 5) & (g > b + 4) & (mx < 125) & (xx >= 41)] = 1
    lab[op & (lab == 0) & (r > g + 8) & (g > b + 8) & (mx >= 100)] = 2
    lab[op & (lab == 0) & (r > g + 40) & (r > b + 30)] = 3
    lab[op & (lab == 0) & (mx >= 140) & (mx - mn < 40)] = 4
    lab[op & (lab == 0) & (mx - mn < 22)] = 5
    lab[op & (lab == 0)] = 6
    return lab


LIGHT = [(49, 148), (108, 105), (115, 109), (115, 217), (57, 250), (49, 248)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    top = yy < 72
    ring = ((xx - 80) / 23.0) ** 2 + ((yy - 57) / 30.0) ** 2 <= 1.0
    tyre_px = ring & (xx >= 57) & ((lab == 5) | (lab == 6)) & (yy < 92)
    can = (lab == 3) & (yy < 42)
    crate = top & (xx >= 58) & (yy < 44) & (lab == 2)
    bag = (top & (xx >= 38) & (yy < 44) & ((lab == 4) | (lab == 6) | (lab == 5)) & ~tyre_px
           | crate)
    box = top & (xx < 66) & (lab == 2) & ~can & ~crate
    light = _poly(canvas, LIGHT) & (lab == 1)
    dark = (lab == 1) & ~light
    cab = (lab > 0) & ~tyre_px & ~can & ~bag & ~box & ~light & ~dark & (xx < 66)
    return {"cabinet": cab, "box": box, "can": can, "bag": bag, "tyre": tyre_px,
            "fence_dark": dark, "fence_light": light}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the arcade-and-fence pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_arcade_fence_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    cab = parts["cabinet"]
    dark = median(image, values, cab & (lab == 5) & opaque)
    roles = {"cab_side": plane("cab_side", cabinet_side(p), cab, (40, 112), 0.4,
                               flat_fill(dark))}
    # The far side carries the same painted panel, seen mirrored from -Y.
    x0, x1, y0, y1, h = _cabinet(p)
    far = cabinet_side(p, y0)
    planes["cab_side_far"] = [far[1], far[0], far[3], far[2]]
    images[prefix + "cab_side_far"] = weathered(images[roles["cab_side"]], 40, 112, 41)
    roles["cab_side_far"] = prefix + "cab_side_far"
    images[prefix + "cab_dark"] = swatch(canvas, cab & (lab == 5), 32, 32, 42)
    bx0, bx1, by0, by1, bh = p["bx0"], p["bx1"], p["by0"], p["by1"], p["bh"]
    z0, z1 = h, h + bh
    box = parts["box"]
    card = median(image, values, box & opaque)
    roles["box_y"] = plane("box_y", [(bx0, by1, z0), (bx1, by1, z0), (bx1, by1, z1),
                                     (bx0, by1, z1)], box, (40, 32), 0.3, flat_fill(card))
    roles["box_x"] = plane("box_x", [(bx1, by1, z0), (bx1, by0, z0), (bx1, by0, z1),
                                     (bx1, by1, z1)], box, (40, 32), 0.2, flat_fill(card))
    roles["box_top"] = plane("box_top", [(bx0, by1, z1), (bx1, by1, z1), (bx1, by0, z1),
                                         (bx0, by0, z1)], box, (40, 40), 0.05, flat_fill(card))
    images[prefix + "card"] = swatch(canvas, box, 32, 32, 43)
    for tag, part in (("d", "fence_dark"), ("l", "fence_light")):
        wood = parts[part]
        fill = flat_fill(median(image, values, wood & opaque), (48, 96))
        key = plane(part + "_front", panel_corners(p, tag), wood, (48, 96), 0.3, fill)
        roles[part + "_front"] = key
        images[prefix + part + "_back"] = weathered(images[key], 48, 96, 44 + len(tag))
        images[prefix + part + "_edge"] = swatch(canvas, wood, 16, 32, 46 + len(part))
        roles[part + "_back"] = prefix + part + "_back"
        roles[part + "_edge"] = prefix + part + "_edge"
    images[prefix + "rubber"] = swatch(canvas, parts["tyre"], 24, 24, 48)
    images[prefix + "bag"] = swatch(canvas, parts["bag"] & (lab == 4), 24, 24, 49)
    images[prefix + "can"] = swatch(canvas, parts["can"], 16, 24, 50)
    roles.update({
        "cab_dark": prefix + "cab_dark",
        "cab_front": prefix + "cab_dark",
        "cab_top": prefix + "cab_dark",
        "deck": flat(images, prefix + "deck", (52, 50, 54)),
        "screen": flat(images, prefix + "screen", (24, 28, 30)),
        "card": prefix + "card",
        "crate_top": prefix + "card",
        "can": prefix + "can",
        "can_top": flat(images, prefix + "can_top", (150, 146, 140)),
        "bag": prefix + "bag",
        "rubber": prefix + "rubber",
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Painted arcade cabinet with a box, can, bag and tyre on top and two "
        "wooden fence panels leaning on its back",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
