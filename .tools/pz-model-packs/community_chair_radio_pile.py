"""Chair-and-radio junk pile (DylansJunkstacks01_34) built from real parts.

A wooden pallet carrying a low brown cabinet whose east side is open shelving.
On the cabinet stand a grey metal chair facing east, a grey speaker with its
woofer to the east and a radio behind it; beside the cabinet, on the pallet,
a toilet faces south-west (+Y) with a standpipe and tap rising from its
cistern. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_34"
CANVAS = [258, 166, 123, 167, 0, 87, 128, 256]

P = {
    # pallet footprint and height
    "px0": -0.49, "px1": 0.455, "py0": -0.4975, "py1": 0.3775, "ph": 0.1425,
    # cabinet footprint and height
    "cx0": -0.205, "cx1": 0.305, "cy0": -0.4725, "cy1": 0.3775, "ch": 0.415,
    # chair seat centre, size and height above the cabinet; back height
    "sx": 0.11, "sy": -0.16, "sw": 0.4275, "sd": 0.51, "sh": 0.42, "bh": 0.57,
    # speaker (x, y, width along X, depth along Y, height)
    "kx": -0.02, "ky": 0.1975, "kw": 0.135, "kd": 0.2275, "kh": 0.345,
    # radio directly behind (west of) the speaker
    "ry": 0.095, "rw": 0.29, "rd": 0.18, "rh": 0.325,
    # toilet against the cabinet's west side: bowl y, radius, seat height,
    # cistern top height
    "ty": 0.2825, "tr": 0.15, "th": 0.445, "kk": 0.5175,
}


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cabinet(p):
    """Cabinet footprint, kept on the pallet."""
    return (max(p["cx0"], p["px0"]), min(p["cx1"], p["px1"]), max(p["cy0"], p["py0"]),
            min(p["cy1"], p["py1"]), p["ch"])


def _derived(p):
    """Placements that follow from contact: radio against the speaker's back,
    toilet cistern against the cabinet's west side."""
    rx = p["kx"] - p["kw"] / 2 - 0.005 - p["rw"] / 2
    tx = _cabinet(p)[0] - 0.005 - p["tr"] * 1.1
    return rx, tx


def build(p=P):
    m = Model()
    x0, x1, y0, y1, ph = p["px0"], p["px1"], p["py0"], p["py1"], p["ph"]
    wood = {"*": "pallet_plain", "+x": "pallet_x", "+y": "pallet_y", "+z": "pallet_top"}
    t, sw = 0.03, 0.09
    for yc in (y0 + sw / 2, (y0 + y1) / 2, y1 - sw / 2):
        m.box(x0 + 0.01, x1 - 0.01, yc - sw / 2, yc + sw / 2, 0, ph - t, "pallet", wood)
    n, gap = 6, 0.03
    width = ((x1 - x0) - gap * (n - 1)) / n
    for i in range(n):
        a = x0 + i * (width + gap)
        m.box(a, a + width, y0, y1, ph - t, ph, "pallet", wood)
    # Cabinet: closed top, bottom, back and sides; open shelving to the east.
    a0, a1, b0, b1, ch = _cabinet(p)
    z0, z1 = ph, ph + ch
    w = 0.025
    shell = {"*": "cab_plain", "+y": "cab_y", "+z": "cab_top", "+x": "cab_edge"}
    m.box(a0, a1, b0, b1, z1 - w, z1, "cabinet", shell)
    m.box(a0, a1, b0, b1, z0, z0 + 0.05, "cabinet", shell)
    m.box(a0, a0 + w, b0, b1, z0, z1, "cabinet", shell)
    m.box(a0, a1, b1 - w, b1, z0, z1, "cabinet", shell)
    m.box(a0, a1, b0, b0 + w, z0, z1, "cabinet", shell)
    for k in (1, 2):
        z = z0 + 0.05 + (ch - 0.05) * k / 3
        m.box(a0 + w, a1 - 0.02, b0 + w, b1 - w, z - w / 2, z + w / 2, "cabinet",
              {"*": "cab_plain", "+x": "cab_edge"})
    m.quad([(a0 + w, b1 - w, z0 + 0.05), (a0 + w, b0 + w, z0 + 0.05),
            (a0 + w, b0 + w, z1 - w), (a0 + w, b1 - w, z1 - w)], "cabinet", "cab_inside",
           None, (1, 0, 0))
    top = z1
    # Metal chair facing east: seat, four legs, back posts and back panel.
    sx, sy, sw_, sd, sh, bh = p["sx"], p["sy"], p["sw"], p["sd"], p["sh"], p["bh"]
    e0, e1, f0, f1 = sx - sw_ / 2, sx + sw_ / 2, sy - sd / 2, sy + sd / 2
    r = 0.014
    for x in (e0 + 0.02, e1 - 0.02):
        for y in (f0 + 0.02, f1 - 0.02):
            m.cylinder((x, y, top), (x, y, top + sh - 0.03), r, "chair", "metal", sides=6)
    m.box(e0, e1, f0, f1, top + sh - 0.03, top + sh, "chair",
          {"*": "metal", "+z": "seat_top", "+y": "metal", "+x": "metal"})
    for y in (f0 + 0.02, f1 - 0.02):
        m.cylinder((e0 + 0.02, y, top + sh), (e0 - 0.01, y, top + sh + bh), r, "chair",
                   "metal", sides=6)
    m.quad([(e0 + 0.005, f1 - 0.03, top + sh + bh * 0.35),
            (e0 + 0.005, f0 + 0.03, top + sh + bh * 0.35),
            (e0 - 0.01, f0 + 0.03, top + sh + bh * 0.95),
            (e0 - 0.01, f1 - 0.03, top + sh + bh * 0.95)], "chair", "chair_back", None,
           (1, 0, 0.05))
    m.quad([(e0 - 0.01, f1 - 0.03, top + sh + bh * 0.95),
            (e0 - 0.01, f0 + 0.03, top + sh + bh * 0.95),
            (e0 + 0.005, f0 + 0.03, top + sh + bh * 0.35),
            (e0 + 0.005, f1 - 0.03, top + sh + bh * 0.35)], "chair", "metal", None,
           (-1, 0, -0.05))
    # Radio and speaker on the cabinet.
    rx, _ = _derived(p)
    ry, rw, rd, rh = p["ry"], p["rw"], p["rd"], p["rh"]
    m.box(rx - rw / 2, rx + rw / 2, ry - rd / 2, ry + rd / 2, top, top + rh, "radio",
          {"*": "radio_plain", "+y": "radio_y", "+x": "radio_plain", "+z": "radio_top"})
    kx, ky, kw, kd, kh = p["kx"], p["ky"], p["kw"], p["kd"], p["kh"]
    m.box(kx - kw / 2, kx + kw / 2, ky - kd / 2, ky + kd / 2, top, top + kh, "speaker",
          {"*": "speaker_plain", "+x": "speaker_x", "+y": "speaker_y"})
    # Toilet facing +Y: pedestal, bowl, seat; cistern behind (-Y) with a standpipe.
    _, tx = _derived(p)
    ty, tr, th, kk = p["ty"], p["tr"], p["th"], p["kk"]
    base = ph
    m.cylinder((tx, ty - 0.02, base), (tx, ty - 0.02, base + th * 0.55), tr * 0.62,
               "toilet", "porcelain_shade", sides=12)
    m.cylinder((tx, ty, base + th * 0.5), (tx, ty, base + th - 0.03), tr, "toilet",
               "porcelain", sides=14)
    m.cylinder((tx, ty, base + th - 0.03), (tx, ty, base + th), tr * 1.04, "toilet",
               "porcelain", sides=14)
    back = ty - tr * 0.9
    m.box(tx - tr * 1.1, tx + tr * 1.1, back - 0.12, back, base + th * 0.55, base + kk,
          "toilet", {"*": "porcelain_shade", "+y": "porcelain", "+x": "porcelain"})
    px, py = tx, back - 0.06
    m.cylinder((px, py, base + kk), (px, py, base + kk + 0.18), 0.018, "toilet", "pipe",
               sides=8)
    m.cylinder((px - 0.07, py, base + kk + 0.15), (px + 0.07, py, base + kk + 0.15), 0.012,
               "toilet", "pipe", sides=6)
    m.cylinder((px, py, base + kk + 0.18), (px, py, base + kk + 0.22), 0.03, "toilet",
               "pipe", sides=8)
    return m


def classify(canvas):
    """1 pallet, 2 cabinet, 3 white porcelain, 4 grey, 5 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    xx, yy = _grid(canvas)
    lab = np.zeros(r.shape, int)
    lab[op & (r > 95) & (r - b > 30) & (g > 75) & (yy >= 195)] = 1
    lab[op & (lab == 0) & (r > g + 12) & (r > b + 25)] = 2
    lab[op & (lab == 0) & (mx > 165) & (mx - mn < 30) & (xx < 36)] = 3
    lab[op & (lab == 0) & (mx >= 50) & (mx - mn < 30)] = 4
    lab[op & (lab == 0)] = 5
    return lab


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    grey = (lab == 4) | (lab == 3)
    speaker = (xx >= 38) & (xx <= 62) & (yy >= 158) & (yy <= 192)
    radio = (xx >= 22) & (xx < 46) & (yy >= 136) & (yy < 175) & ~speaker
    toilet = (xx < 28) | ((xx < 36) & (yy >= 175))
    chair = (xx >= 50) & (yy <= 188) & ~speaker
    dark_cab = (lab == 5) & (yy >= 165) & (xx >= 28)
    return {
        "pallet": lab == 1,
        "cabinet": (lab == 2) | dark_cab,
        "chair": grey & chair,
        "speaker": (grey | (lab == 5)) & speaker,
        "radio": grey & radio & ~toilet,
        "toilet": (grey | (lab == 5) & (yy < 175)) & toilet & (lab != 1),
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the chair-and-radio pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_chair_radio_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, ph = p["px0"], p["px1"], p["py0"], p["py1"], p["ph"]
    wood = median(image, values, parts["pallet"] & opaque)
    pallet_y = plane("pallet_y", [(x0, y1, 0), (x1, y1, 0), (x1, y1, ph), (x0, y1, ph)],
                     parts["pallet"], (96, 12), 0.2, flat_fill(wood))
    pallet_x = plane("pallet_x", [(x1, y1, 0), (x1, y0, 0), (x1, y0, ph), (x1, y1, ph)],
                     parts["pallet"], (96, 12), 0.2, flat_fill(wood))
    images[prefix + "pallet_plain"] = weathered(images[pallet_y], 64, 12, 71)
    images[prefix + "pallet_top"] = swatch(canvas, parts["pallet"], 64, 64, 72)
    a0, a1, b0, b1, ch = _cabinet(p)
    z0, z1 = ph, ph + ch
    brown = median(image, values, parts["cabinet"] & opaque & (canvas[..., 0] > 50))
    cab_y = plane("cab_y", [(a0, b1, z0), (a1, b1, z0), (a1, b1, z1), (a0, b1, z1)],
                  parts["cabinet"], (64, 40), 0.3, flat_fill(brown))
    cab_top = plane("cab_top", [(a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)],
                    parts["cabinet"], (56, 56), 0.08, flat_fill(brown))
    cab_edge = plane("cab_edge", [(a1, b1, z0), (a1, b0, z0), (a1, b0, z1), (a1, b1, z1)],
                     parts["cabinet"], (56, 40), 0.3, flat_fill(brown))
    images[prefix + "cab_plain"] = weathered(images[cab_y], 64, 40, 73)
    top = z1
    metal = median(image, values, parts["chair"] & opaque)
    sx, sy, sw_, sd, sh, bh = p["sx"], p["sy"], p["sw"], p["sd"], p["sh"], p["bh"]
    e0, e1, f0, f1 = sx - sw_ / 2, sx + sw_ / 2, sy - sd / 2, sy + sd / 2
    seat_top = plane("seat_top", [(e0, f0, top + sh), (e1, f0, top + sh),
                                  (e1, f1, top + sh), (e0, f1, top + sh)],
                     parts["chair"], (40, 40), 0.15, flat_fill(metal))
    chair_back = plane("chair_back", [(e0, f1, top + sh + bh * 0.35),
                                      (e0, f0, top + sh + bh * 0.35),
                                      (e0, f0, top + sh + bh * 0.95),
                                      (e0, f1, top + sh + bh * 0.95)],
                       parts["chair"], (40, 28), 0.15, flat_fill(metal))
    rx, _ = _derived(p)
    ry, rw, rd, rh = p["ry"], p["rw"], p["rd"], p["rh"]
    ra0, ra1, rb1 = rx - rw / 2, rx + rw / 2, ry + rd / 2
    radio_grey = median(image, values, parts["radio"] & opaque)
    radio_y = plane("radio_y", [(ra0, rb1, top), (ra1, rb1, top), (ra1, rb1, top + rh),
                                (ra0, rb1, top + rh)], parts["radio"], (40, 28), 0.1,
                    flat_fill(radio_grey))
    images[prefix + "radio_plain"] = weathered(images[radio_y], 32, 28, 74)
    kx, ky, kw, kd, kh = p["kx"], p["ky"], p["kw"], p["kd"], p["kh"]
    k0, k1, l0, l1 = kx - kw / 2, kx + kw / 2, ky - kd / 2, ky + kd / 2
    speaker_grey = median(image, values, parts["speaker"] & opaque)
    speaker_x = plane("speaker_x", [(k1, l1, top), (k1, l0, top), (k1, l0, top + kh),
                                    (k1, l1, top + kh)], parts["speaker"], (24, 36), 0.25,
                      flat_fill(speaker_grey))
    speaker_y = plane("speaker_y", [(k0, l1, top), (k1, l1, top), (k1, l1, top + kh),
                                    (k0, l1, top + kh)], parts["speaker"], (24, 36), 0.25,
                      flat_fill(speaker_grey))
    images[prefix + "speaker_plain"] = weathered(images[speaker_y], 24, 36, 75)
    white = classify(canvas) == 3
    images[prefix + "porcelain"] = swatch(canvas, parts["toilet"] & white, 32, 32, 76)
    images[prefix + "porcelain_shade"] = images[prefix + "porcelain"].point(
        lambda c: int(c * 0.82))
    roles = {
        "pallet_x": pallet_x, "pallet_y": pallet_y, "pallet_plain": prefix + "pallet_plain",
        "pallet_top": prefix + "pallet_top",
        "cab_y": cab_y, "cab_top": cab_top, "cab_edge": cab_edge,
        "cab_plain": prefix + "cab_plain",
        "cab_inside": flat(images, prefix + "cab_inside", (24, 12, 6)),
        "metal": flat(images, prefix + "metal", metal),
        "seat_top": seat_top, "chair_back": chair_back,
        "radio_y": radio_y, "radio_plain": prefix + "radio_plain",
        "radio_top": flat(images, prefix + "radio_top", radio_grey),
        "speaker_x": speaker_x, "speaker_y": speaker_y,
        "speaker_plain": prefix + "speaker_plain",
        "porcelain": prefix + "porcelain", "porcelain_shade": prefix + "porcelain_shade",
        "pipe": flat(images, prefix + "pipe", (175, 180, 185)),
    }
    return (
        assemble(build(), roles, planes, prefix),
        "Metal chair, speaker and radio on an open-shelved cabinet on a pallet, "
        "with a toilet and standpipe beside it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
