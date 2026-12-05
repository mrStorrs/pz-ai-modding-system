"""Table-freezer junk pile (DylansJunkstacks01_55) built from real parts.

A wooden desk fills the back of the tile with a white chest freezer
standing in front of it; on the table a white microwave carries a green
cash register, a grey speaker stands at its +X end and three pipes lie
along its front. Every part takes the sprite through its own plane square
to the view, masked to that part. Dimensions are world-space tile units
fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_55"
CANVAS = [250, 335, 120, 157, 0, 91, 128, 256]

P = {
    # table top footprint and height
    "x0": -0.44, "x1": 0.4175, "y0": -0.4275, "y1": 0.3975, "h": 0.75,
    # freezer: footprint and height
    "fx0": -0.4575, "fx1": 0.415, "fy0": 0.0275, "fy1": 0.3825, "fh": 0.645,
    # microwave: footprint and height
    "mx0": -0.47, "mx1": 0.01, "my0": -0.335, "my1": 0.07, "mh": 0.44,
    # register on the microwave: half size and height
    "rs": 0.135, "rh": 0.21,
    # speaker: footprint and height
    "sx0": 0.2025, "sx1": 0.39, "sy0": -0.19, "sy1": -0.0025, "sh": 0.3425,
    # pipes: x span, y, radius
    "px0": -0.305, "px1": 0.275, "py": 0.2975, "pr": 0.07,
}

TOP = 0.04
LEG = 0.04
PARTS = ("table", "freezer", "microwave", "register", "speaker", "pipes")


def _box(p, k, least=0.1, lim=0.5):
    a0, a1 = max(p[k + "x0"], -lim), min(p[k + "x1"], lim)
    b0, b1 = max(p[k + "y0"], -lim), min(p[k + "y1"], lim)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.3)
    h = max(p["h"], 0.3)
    m.box(x0, x1, y0, y1, h - TOP, h, "table", {"*": "table"})
    for lx in (x0 + 0.02, x1 - 0.02 - LEG):
        for ly in (y0 + 0.02, y1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - TOP, "table", {"*": "table"})
    # A closed desk body under the top: the source shows solid wood at its +X end.
    m.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, 0.12, h - TOP, "table",
          {"*": "table"})
    view_roles(m, start, "table", "table_plain")
    start = len(m.faces)
    m.box(*_box(p, "f", 0.2), 0, max(p["fh"], 0.2), "freezer", {"*": "freezer"})
    view_roles(m, start, "freezer", "freezer_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "m", 0.15)
    mh = h + max(p["mh"], 0.1)
    m.box(a0, a1, b0, b1, h, mh, "microwave", {"*": "microwave"})
    view_roles(m, start, "microwave", "microwave_plain")
    start = len(m.faces)
    rs = min(max(p["rs"], 0.05), (a1 - a0) / 2)
    cx, cy = (a0 + a1) / 2, (b0 + b1) / 2
    m.box(cx - rs, cx + rs, cy - rs, cy + rs, mh, mh + max(p["rh"], 0.04), "register",
          {"*": "register"})
    view_roles(m, start, "register", "register_plain")
    start = len(m.faces)
    m.box(*_box(p, "s", 0.06), h, h + max(p["sh"], 0.08), "speaker", {"*": "speaker"})
    view_roles(m, start, "speaker", "speaker_plain")
    start = len(m.faces)
    pr = min(max(p["pr"], 0.03), 0.09)
    c0, c1 = max(p["px0"], -0.5), min(p["px1"], 0.5)
    c1 = max(c1, c0 + 0.2)
    py = min(max(p["py"], y0 + 2 * pr), y1)
    for dy, dz in ((-pr, pr), (pr, pr), (0, pr * 2.7)):
        m.cylinder((c0, py + dy, h + dz), (c1, py + dy, h + dz), pr, "pipes", "pipes",
                   sides=8)
    view_roles(m, start, "pipes", "pipes_plain")
    return m


REGISTER = [(38, 104), (52, 92), (74, 100), (74, 116), (58, 127), (38, 118)]
SPEAKER = [(77, 144), (92, 138), (102, 142), (102, 174), (90, 178), (77, 172)]
PIPES = [(16, 160), (26, 152), (48, 154), (70, 166), (70, 186), (54, 188), (16, 172)]
FREEZER = [(6, 180), (14, 172), (60, 194), (88, 186), (88, 246), (60, 249), (6, 226)]
MICRO = [(29, 124), (44, 112), (98, 130), (98, 168), (70, 180), (29, 162)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    grey = mx - mn < 30
    wood = r > b + 40
    register = _poly(canvas, REGISTER) & opaque
    speaker = _poly(canvas, SPEAKER) & opaque & grey
    pipes = _poly(canvas, PIPES) & opaque & grey & (mn < 190)
    freezer = _poly(canvas, FREEZER) & opaque & ~wood & ~pipes
    microwave = _poly(canvas, MICRO) & opaque & ~register & ~speaker & ~pipes & ~wood
    table = opaque & ~register & ~speaker & ~pipes & ~freezer & ~microwave
    return {"table": table, "freezer": freezer, "microwave": microwave,
            "register": register, "speaker": speaker, "pipes": pipes}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the table-freezer pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_table_freezer_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 671 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.9), mask, (128, 136), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Wooden table with a microwave, cash register, speaker and pipes on it "
        "and a chest freezer in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
