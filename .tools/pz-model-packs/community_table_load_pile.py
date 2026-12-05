"""Table-load junk pile (DylansJunkstacks02_15) built from real parts.

A dark side table on four square legs carries a wooden carton with a white
cool box on it, a red tray of small cartons and a jar in front, a blue paint
tin at its +Y end, a grey speaker at its +X end and an orange soda bottle
at its front corner. Every part takes the sprite through its own plane
square to the view, masked to that part. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_15"
CANVAS = [382, 0, 124, 181, 1, 73, 128, 256]

P = {
    # table top footprint and height
    "x0": -0.48, "x1": 0.455, "y0": -0.4475, "y1": 0.47, "h": 0.685,
    # carton on the table: footprint and height
    "kx0": -0.48, "kx1": 0.2875, "ky0": -0.46, "ky1": 0.0925, "kh": 0.495,
    # cool box on the carton: footprint and height
    "cx0": -0.4325, "cx1": 0.215, "cy0": -0.335, "cy1": 0.15, "ch": 0.4425,
    # red tray on the table: footprint and height
    "rx0": -0.135, "rx1": 0.3775, "ry0": 0.16, "ry1": 0.435, "rh": 0.21,
    # paint tin: centre, radius, height
    "ux": -0.39, "uy": 0.315, "ur": 0.125, "uh": 0.3275,
    # speaker: footprint and height
    "sx0": 0.2, "sx1": 0.48, "sy0": -0.4125, "sy1": -0.1925, "sh": 0.39,
    # bottle: centre, radius, height
    "bx": 0.41, "by": 0.15, "br": 0.09, "bh": 0.3675,
}

TOP = 0.05
LEG = 0.08
PARTS = ("table", "carton", "cooler", "tray", "tin", "speaker", "bottle")


def _table(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _on(lo, a0, a1, b0, b1, z, h, least=0.06):
    """A box (x0, x1, y0, y1, z0, z1) on the footprint `lo`, from height z."""
    a0, a1 = max(a0, lo[0]), min(a1, lo[1])
    b0, b1 = max(b0, lo[2]), min(b1, lo[3])
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), z, z + max(h, 0.04)


def _boxes(p):
    t = _table(p)
    carton = _on(t, p["kx0"], p["kx1"], p["ky0"], p["ky1"], t[4], p["kh"], 0.15)
    cooler = _on(carton, p["cx0"], p["cx1"], p["cy0"], p["cy1"], carton[5], p["ch"], 0.15)
    tray = _on(t, p["rx0"], p["rx1"], p["ry0"], p["ry1"], t[4], p["rh"])
    speaker = _on(t, p["sx0"], p["sx1"], p["sy0"], p["sy1"], t[4], p["sh"])
    return {"carton": carton, "cooler": cooler, "tray": tray, "speaker": speaker}


def _round(p, k, t):
    """A cylinder (x, y, z, r, h) standing on the table top, inside it."""
    r = min(max(p[k + "r"], 0.03), 0.2)
    x = min(max(p[k + "x"], t[0] + r), t[1] - r)
    y = min(max(p[k + "y"], t[2] + r), t[3] - r)
    return x, y, t[4], r, max(p[k + "h"], 0.08)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _table(p)
    m.box(x0, x1, y0, y1, h - TOP, h, "table", {"*": "table"})
    for lx in (x0 + 0.03, x1 - 0.03 - LEG):
        for ly in (y0 + 0.03, y1 - 0.03 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - TOP, "table", {"*": "table"})
    view_roles(m, start, "table", "table_plain")
    for part, box in _boxes(p).items():
        start = len(m.faces)
        m.box(*box, part, {"*": part})
        view_roles(m, start, part, part + "_plain")
    t = _table(p)
    for part, k in (("tin", "u"), ("bottle", "b")):
        start = len(m.faces)
        x, y, z, r, hh = _round(p, k, t)
        m.cylinder((x, y, z), (x, y, z + hh), r, part, part, sides=12)
        if part == "bottle":
            m.cylinder((x, y, z + hh), (x, y, z + hh + 0.05), r * 0.4, part, part, sides=8)
        view_roles(m, start, part, part + "_plain")
    return m


COOLER = [(30, 85), (46, 72), (99, 89), (99, 127), (72, 141), (30, 119)]
TRAY = [(20, 160), (30, 150), (70, 165), (70, 193), (56, 193), (20, 177)]
TIN = [(9, 140), (19, 136), (31, 140), (31, 170), (20, 173), (9, 168)]
SPEAKER = [(95, 141), (108, 136), (121, 141), (121, 176), (108, 181), (95, 176)]
BOTTLE = [(70, 155), (77, 152), (85, 157), (85, 192), (70, 192)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def _dark(canvas):
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    return (mx < 110) & (mx - mn < 25)


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    out = {}
    taken = np.zeros(opaque.shape, bool)
    for part, pts in (("bottle", BOTTLE), ("tin", TIN), ("speaker", SPEAKER),
                      ("tray", TRAY), ("cooler", COOLER)):
        out[part] = _poly(canvas, pts) & opaque & ~taken
        taken |= out[part]
    yy = np.arange(canvas.shape[0])[:, None]
    out["table"] = opaque & ~taken & _dark(canvas) & (yy >= 150)
    out["carton"] = opaque & ~taken & ~out["table"]
    return out


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the table-load pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_table_load_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _table(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 201 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 0.95), mask, (128, 128), 0.02,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Dark side table loaded with a carton and cool box, a red tray, a paint tin, a "
        "speaker and a soda bottle",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
