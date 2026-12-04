"""Office-chair junk pile (DylansJunkstacks01_60) built from real parts.

A blue padded office chair on black sled legs with black armrests, facing east,
holding a carton with a cracked beige CRT monitor on it; newspapers, a green
crisp bag and scattered scraps lie on the floor round it. Dimensions are
world-space tile units fitted with source_fit. Floor litter lies on the floor
plane, where depth is known, so it is rectified straight from the sprite.
"""

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    holed_face,
    flat,
    flat_fill,
    make_plane,
    median,
    source_colour,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_60"
CANVAS = [491, 375, 117, 132, 3, 116, 128, 256]

P = {
    # chair seat (centre, size), seat height and cushion thickness
    "sx": -0.08, "sy": 0.045, "sw": 0.51, "sd": 0.85, "sz": 0.3525, "st": 0.1975,
    # back: height above the seat and lean
    "bh": 0.5025, "bt": 0.3, "bl": 0.09,
    # armrest height above the seat
    "ah": 0.2225,
    # sled legs: front and rear post offsets from the seat centre, side inset
    "lf": 0.24, "lb": -0.275, "li": 0.045,
    # carton on the seat and monitor on the carton
    "cx": 0.025, "cy": 0.2975, "cw": 0.37, "cd": 0.3825, "ch": 0.305,
    "mx": -0.0025, "my": 0.32, "mw": 0.43, "md": 0.4825, "mh": 0.49,
    # floor litter rectangles
    "paper_a_x0": -0.362, "paper_a_x1": 0.0735, "paper_a_y0": -0.021, "paper_a_y1": 0.367,
    "paper_b_x0": 0.057, "paper_b_x1": 0.398, "paper_b_y0": -0.401, "paper_b_y1": 0.143,
    "bag_x0": -0.094, "bag_x1": 0.1485, "bag_y0": 0.094, "bag_y1": 0.3,
}

# Screen opening on the monitor's front plane: world Y range and Z range,
# measured from the sprite's dark screen pixels on that plane.
SCREEN = (0.247, 0.495, 1.066, 1.295)

# Floor litter pieces: rectangles on the floor, fitted like any other part.
LITTER = ("paper_a", "paper_b", "bag")


def floor_point(sx, sy):
    d = (sx - 64) / 64
    s = (sy - 224) / 32
    return ((s + d) / 2, (s - d) / 2, 0.0)


def _litter(p, key, z):
    x0, x1, y0, y1 = (p[key + s] for s in ("_x0", "_x1", "_y0", "_y1"))
    return [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)]


def build(p=P):
    m = Model()
    sx, sy, sw, sd, sz, st = p["sx"], p["sy"], p["sw"], p["sd"], p["sz"], p["st"]
    x0, x1, y0, y1 = sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2
    # Sled legs: on each side a front post, a rear post and a floor runner.
    r = 0.016
    lf, lb, li = p["lf"], p["lb"], p["li"]
    st = p["st"]
    for y in (y0 + li, y1 - li):
        # The front post carries on up to the armrest: one bent sled frame.
        m.cylinder((sx + lf, y, 0.015), (sx + lf, y, sz), r, "legs", "black", sides=6)
        m.cylinder((sx + lf, y, sz), (sx + lf, y, sz + p["st"] + p["ah"] - 0.03), r,
                   "arms", "black", sides=6)
        m.cylinder((sx + lb, y, 0.015), (sx + lb, y, sz), r, "legs", "black", sides=6)
        m.cylinder((sx + lb - 0.03, y, 0.015), (sx + lf + 0.03, y, 0.015), r, "legs",
                   "black", sides=6)
    m.box(x0 + 0.04, x1 - 0.04, y0 + 0.02, y1 - 0.02, sz - 0.03, sz, "legs", {"*": "black"})
    # Padded seat and back.
    m.box(x0, x1, y0, y1, sz, sz + st, "chair",
          {"*": "blue_plain", "+y": "seat_y", "+z": "seat_top", "+x": "seat_x"})
    bl, bt, bh = p["bl"], p["bt"], p["bh"]
    lean = [(x0 - bl * 0.0, sz + st), (x0 - bl, sz + st + bh)]
    b0 = (x0, x0 + bt)
    m.quad([(b0[1], y1, sz + st), (b0[1], y0, sz + st), (b0[1] - bl, y0, sz + st + bh),
            (b0[1] - bl, y1, sz + st + bh)], "chair", "back_front", None, (1, 0, 0.1))
    m.quad([(b0[0], y0, sz + st), (b0[0], y1, sz + st), (b0[0] - bl, y1, sz + st + bh),
            (b0[0] - bl, y0, sz + st + bh)], "chair", "blue_plain", None, (-1, 0, -0.1))
    for y, nrm, role in ((y1, (0, 1, 0), "back_y"), (y0, (0, -1, 0), "blue_plain")):
        m.quad([(b0[0], y, sz + st), (b0[1], y, sz + st), (b0[1] - bl, y, sz + st + bh),
                (b0[0] - bl, y, sz + st + bh)], "chair", role, None, nrm)
    m.quad([(b0[0] - bl, y1, sz + st + bh), (b0[1] - bl, y1, sz + st + bh),
            (b0[1] - bl, y0, sz + st + bh), (b0[0] - bl, y0, sz + st + bh)],
           "chair", "blue_plain", None, (0, 0, 1))
    # Armrests: a padded blue side panel under a black rest on each side.
    ah = p["ah"]
    li = p["li"]
    for ya, yb in ((y1 - li - 0.025, y1 - li + 0.025), (y0 + li - 0.025, y0 + li + 0.025)):
        m.box(x0 + bt, x1 - 0.06, ya, yb, sz + st, sz + st + ah - 0.03, "chair",
              {"*": "blue_plain", "+y": "seat_y"})
        m.box(x0 + bt - 0.02, max(x1 - 0.02, sx + lf + 0.03), ya - 0.008, yb + 0.008,
              sz + st + ah - 0.03, sz + st + ah, "arms", {"*": "black"})
    # Carton on the seat and the CRT monitor on it.
    top = sz + st
    cx, cy, cw, cd, ch = p["cx"], p["cy"], p["cw"], p["cd"], p["ch"]
    m.box(cx - cw / 2, cx + cw / 2, cy - cd / 2, cy + cd / 2, top, top + ch, "carton",
          {"*": "carton_plain", "+y": "carton_y", "+x": "carton_x", "+z": "carton_top"})
    mx, my, mw, md, mh = p["mx"], p["my"], p["mw"], p["md"], p["mh"]
    z0 = top + ch
    # The screen faces east, like the chair: a bezel box with the tube behind.
    # md is depth along X, mw width along Y.
    front = mx + md / 2
    start = len(m.faces)
    m.box(front - md * 0.45, front, my - mw / 2, my + mw / 2, z0, z0 + mh,
          "monitor", {"*": "crt_plain", "+x": None, "+y": "crt_side",
                      "+z": "crt_top"})
    m.faces[start:] = [f for f in m.faces[start:] if f[2] is not None]
    # Bezel round a screen set into it; the screen rectangle is measured on
    # the front plane (SCREEN, world Y and Z).
    holed_face(m, lambda y, z, d: (front - d, y, z), (my + mw / 2, my - mw / 2),
               (z0, z0 + mh), (SCREEN[1], SCREEN[0], SCREEN[2], SCREEN[3]),
               "monitor", "bezel", "crt_plain", "screen", (1, 0, 0), 0.015)
    m.box(mx - md / 2, front - md * 0.45, my - mw * 0.36, my + mw * 0.36,
          z0 + mh * 0.08, z0 + mh * 0.84, "monitor",
          {"*": "crt_plain", "+y": "crt_side", "+z": "crt_top"})
    # Floor litter, rectified from the sprite.
    for i, key in enumerate(LITTER):
        m.quad(_litter(p, key, 0.004 + 0.003 * i), "litter", key, None, (0, 0, 1))
    return m


def classify(canvas):
    """1 blue, 2 dark, 3 beige CRT, 5 carton, 6 paper, 7 green bag, 8 other."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 200
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 30) & (b > g + 15)] = 1
    lab[op & (lab == 0) & (r > 150) & (g > 140) & (r - b < 70) & (r >= b + 12)] = 3
    lab[op & (lab == 0) & (g > r + 10) & (g > b + 10)] = 7
    lab[op & (lab == 0) & (r > 90) & (r > b + 40) & (g > b + 18)] = 5
    lab[op & (lab == 0) & (mx > 80) & (mx - mn < 30)] = 6
    lab[op & (lab == 0) & (mx < 60)] = 2
    lab[op & (lab == 0)] = 8
    return lab


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    floor = yy >= 222
    crt_box = (xx >= 18) & (xx <= 74) & (yy >= 112) & (yy <= 180)
    return {
        "chair": lab == 1,
        "legs": (lab == 2) & (yy >= 180),
        "arms": (lab == 2) & (yy < 180) & ~crt_box,
        "monitor": ((lab == 3) | (lab == 2) | (lab == 6)) & crt_box & (yy < 172),
        "carton": (lab == 5) & ~floor,
        "litter": ((lab == 6) | (lab == 7) | (lab == 8) | (lab == 5)) & floor,
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the office-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 200
    p = P
    prefix = "salvage_office_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    model = build()
    sx, sy, sw, sd, sz, st = p["sx"], p["sy"], p["sw"], p["sd"], p["sz"], p["st"]
    x0, x1, y0, y1 = sx - sw / 2, sx + sw / 2, sy - sd / 2, sy + sd / 2
    blue = median(image, values, (lab == 1) & opaque)
    blue_fill = flat_fill(blue)
    top = sz + st
    seat_y = plane("seat_y", [(x0, y1, sz), (x1, y1, sz), (x1, y1, top + p["ah"]),
                              (x0, y1, top + p["ah"])], lab == 1, (64, 40), 0.15, blue_fill)
    seat_x = plane("seat_x", [(x1, y1, sz), (x1, y0, sz), (x1, y0, top), (x1, y1, top)],
                   lab == 1, (48, 16), 0.1, blue_fill)
    seat_top = plane("seat_top", [(x0, y0, top), (x1, y0, top), (x1, y1, top), (x0, y1, top)],
                     lab == 1, (48, 48), 0.05, blue_fill)
    bl, bt, bh = p["bl"], p["bt"], p["bh"]
    back_front = plane("back_front", [(x0 + bt, y1, top), (x0 + bt, y0, top),
                                      (x0 + bt - bl, y0, top + bh), (x0 + bt - bl, y1, top + bh)],
                       lab == 1, (48, 56), 0.1, blue_fill)
    back_y = plane("back_y", [(x0, y1, top), (x0 + bt, y1, top), (x0 + bt - bl, y1, top + bh),
                              (x0 - bl, y1, top + bh)], lab == 1, (16, 56), 0.1, blue_fill)
    images[prefix + "blue_plain"] = weathered(images[back_front], 48, 56, 41)
    cx, cy, cw, cd, ch = p["cx"], p["cy"], p["cw"], p["cd"], p["ch"]
    a0, a1, b0, b1 = cx - cw / 2, cx + cw / 2, cy - cd / 2, cy + cd / 2
    tan = median(image, values, (lab == 5) & opaque)
    carton_y = plane("carton_y", [(a0, b1, top), (a1, b1, top), (a1, b1, top + ch),
                                  (a0, b1, top + ch)], lab == 5, (40, 28), 0.2, flat_fill(tan))
    carton_x = plane("carton_x", [(a1, b1, top), (a1, b0, top), (a1, b0, top + ch),
                                  (a1, b1, top + ch)], lab == 5, (36, 28), 0.1, flat_fill(tan))
    mx, my, mw, md, mh = p["mx"], p["my"], p["mw"], p["md"], p["mh"]
    z0 = top + ch
    f1, back = mx + md / 2, mx - md / 2
    w0, w1 = my - mw / 2, my + mw / 2
    crt_region = masks(canvas)["monitor"]
    beige = median(image, values, (lab == 3) & opaque)
    sy0, sy1, sz0, sz1 = SCREEN
    xx, yy = _grid(canvas)
    screen_mask = (lab == 2) & (xx >= 34) & (xx <= 74) & (yy >= 118) & (yy <= 172)
    dark = median(image, values, screen_mask & opaque)
    screen = plane("screen", [(f1 - 0.015, sy1, sz0), (f1 - 0.015, sy0, sz0),
                              (f1 - 0.015, sy0, sz1), (f1 - 0.015, sy1, sz1)],
                   screen_mask, (40, 32), 0.4, flat_fill(dark))
    crt_side = plane("crt_side", [(back, w1, z0), (f1, w1, z0), (f1, w1, z0 + mh),
                                  (back, w1, z0 + mh)], lab == 3, (40, 44), 0.05,
                     flat_fill(beige))
    crt_top = plane("crt_top", [(back, w0, z0 + mh), (f1, w0, z0 + mh),
                                (f1, w1, z0 + mh), (back, w1, z0 + mh)], lab == 3,
                    (40, 40), 0.05, flat_fill(beige))
    images[prefix + "crt_plain"] = weathered(images[crt_side], 40, 44, 42)
    litter_region = opaque & (np.arange(256)[:, None] >= 220)
    roles = {
        "seat_y": seat_y, "seat_x": seat_x, "seat_top": seat_top,
        "back_front": back_front, "back_y": back_y, "blue_plain": prefix + "blue_plain",
        "black": flat(images, prefix + "black", median(image, values, (lab == 2) & opaque)),
        "carton_y": carton_y, "carton_x": carton_x,
        "carton_top": flat(images, prefix + "carton_top", tuple(min(255, int(c * 1.1)) for c in tan)),
        "carton_plain": flat(images, prefix + "carton_plain", tuple(int(c * 0.85) for c in tan)),
        "screen": screen, "crt_side": crt_side, "crt_top": crt_top,
        "bezel": flat(images, prefix + "bezel", beige),
        "crt_plain": prefix + "crt_plain",
    }
    for i, key in enumerate(LITTER):
        pts = _litter(p, key, 0.004 + 0.003 * i)
        roles[key] = plane(key, pts, litter_region, (32, 24), 0.2,
                           flat_fill(source_colour(image, values, pts)))
    return (
        assemble(model, roles, planes, prefix),
        "Padded office chair on sled legs holding a carton and a cracked CRT monitor, "
        "with newspapers and a crisp bag on the floor",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
