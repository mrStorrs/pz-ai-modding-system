"""Complete MUSE booth with source-faced sloped equipment, real jog wheels and controls."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_121", "shisan_bar_124"}
P = "dj_controller_"
OFFSETS = {"S": (0, 0), "E": (-0.035, 0.038)}
X0, X1 = -0.66, 0.715
Y0, Y1 = -0.238125, 0.2775
A = -0.15947 / (Y1 - Y0)
B = 0.93463 - A * Y0
CO = 1 / math.sqrt(1 + A * A)
SI = -A * CO
CASE_H = 0.040
PADS = [
    (-0.565 + col * 0.035, 0.040 + row * 0.032) for row in range(4) for col in range(4)
]
CASES = {
    "sampler": (-0.64, -0.35, -0.15, 0.22),
    "decks": (-0.34, 0.32, -0.15, 0.22),
    "mixer": (0.33, 0.665, -0.15, 0.22),
}


def zdeck(y):
    return A * y + B


def transform(p, f):
    x, y, z = p
    dx, dy = OFFSETS[f]
    return (x + dx, y + dy, z) if f == "S" else (y + dx, -x + dy, z)


def project(p, f):
    x, y, z = transform(p, f)
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)


def on_surface(px, py, h=CASE_H):
    b = B + h / CO
    d = (px - 64) / 64
    y = (py - 224 - 32 * d + 78.383666 * b) / (64 - 78.383666 * A)
    return (y + d, y, A * y + b)


def surface_rect(x0, x1, y0, y1, h):
    return [
        (x0, y1, zdeck(y1) + h / CO),
        (x1, y1, zdeck(y1) + h / CO),
        (x1, y0, zdeck(y0) + h / CO),
        (x0, y0, zdeck(y0) + h / CO),
    ]


def rectified(art, ps, f, size):
    v, im = art["shisan_bar_" + ("121" if f == "S" else "124")]
    q = [(x - v[4], y - v[5]) for x, y in (project(p, f) for p in ps)]
    # The crop itself is the physical footprint: no other object supplies finish seeds.
    points = [q[3], q[0], q[1], q[2]]
    tex = im.transform(
        size,
        Image.Transform.QUAD,
        tuple(c for p in points for c in p),
        Image.Resampling.BICUBIC,
    )
    tex.putalpha(255)
    return tex


def clean(tex, masks, blue=False):
    out = tex.copy()
    w, h = tex.size
    targets = set()
    for x in range(w):
        for y in range(h):
            if any(
                ((x / w - u) / ru) ** 2 + ((y / h - v) / rv) ** 2 < 1
                for u, v, ru, rv in masks
            ):
                targets.add((x, y))
    seeds = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = tex.getpixel((x, y))
            valid = (
                (b > r * 1.2 and b > g * 1.15)
                if blue
                else (
                    max(r, g, b) - min(r, g, b) < 30 and 40 < sum((r, g, b)) / 3 < 180
                )
            )
            if (x, y) not in targets and valid:
                seeds.append((x, y, (r, g, b, 255)))
    if targets and not seeds:
        raise ValueError("No own-footprint finish seeds")
    for x, y in targets:
        nearest = sorted(seeds, key=lambda p: (x - p[0]) ** 2 + (y - p[1]) ** 2)[:12]
        weights = [1 / (1 + (x - p[0]) ** 2 + (y - p[1]) ** 2) for p in nearest]
        total = sum(weights)
        out.putpixel(
            (x, y),
            tuple(
                round(sum(w * p[2][j] for w, p in zip(weights, nearest)) / total)
                for j in range(3)
            )
            + (255,),
        )
    return out


def palette(images):
    colors = {
        "black": (16, 19, 22),
        "edge": (30, 34, 39),
        "gray": (109, 114, 119),
        "silver": (208, 215, 213),
        "darkblue": (19, 28, 75),
        "blue": (30, 47, 119),
        "cyan": (20, 155, 181),
        "lime": (121, 177, 73),
        "pink": (194, 143, 185),
        "white": (215, 216, 203),
        "yellow": (192, 176, 86),
    }
    for k, c in colors.items():
        images[P + k] = Image.new("RGBA", (8, 8), c + (255,))
    return {k: P + k for k in colors}


def materials(images, art):
    expected = [P + "black", P + "pad_15"] + [
        P + k + "_" + f
        for f in ("S", "E")
        for k in ("sampler", "decks", "mixer", "tray")
    ]
    if all(k in images for k in expected):
        return {
            k: P + k
            for k in (
                "black",
                "edge",
                "gray",
                "silver",
                "darkblue",
                "blue",
                "cyan",
                "lime",
                "pink",
                "white",
                "yellow",
            )
        }
    t = palette(images)
    for f in ("S", "E"):
        for key, (x0, x1, y0, y1) in CASES.items():
            tex = rectified(
                art,
                surface_rect(x0, x1, y0, y1, CASE_H),
                f,
                (64 if key != "decks" else 96, 48),
            )

            def mask(x, y, rx, ry):
                return (
                    (x - x0) / (x1 - x0),
                    (y - y0) / (y1 - y0),
                    rx / (x1 - x0),
                    ry / (y1 - y0),
                )

            masks = []
            if key == "decks":
                masks = [
                    mask(*on_surface(px, py)[:2], 0.065, 0.065)
                    for px, py in ((42.5, 150), (68.5, 163))
                ]
                masks += [
                    mask(-0.085 + col * 0.045, -0.06 + row * 0.054, 0.012, 0.012)
                    for row in range(4)
                    for col in range(3)
                ]
                masks.append(mask(-0.09, -0.075, 0.13, 0.06))
            elif key == "sampler":
                masks = [mask(x, y, 0.014, 0.012) for x, y in PADS]
                masks.append(mask(-0.505, -0.08, 0.105, 0.05))
            else:
                masks = [
                    mask(0.375 + col * 0.073, -0.105 + row * 0.055, 0.012, 0.012)
                    for row in range(5)
                    for col in range(4)
                ]
                masks += [mask(0.37 + i * 0.055, 0.185, 0.013, 0.025) for i in range(5)]
            if key == "sampler" and f == "S":
                for i, (x, y) in enumerate(PADS):
                    rgb = tex.getpixel(
                        (
                            round((x - x0) / (x1 - x0) * (tex.width - 1)),
                            round((y - y0) / (y1 - y0) * (tex.height - 1)),
                        )
                    )[:3]
                    images[P + "pad_" + str(i)] = Image.new(
                        "RGBA",
                        (8, 8),
                        tuple(min(255, round(c / 0.95)) for c in rgb) + (255,),
                    )
            images[P + key + "_" + f] = clean(tex, masks)
        tray = rectified(art, surface_rect(X0, X1, Y0, Y1, 0), f, (112, 48))
        # Mask equipment only, retaining all visible blue tray-margin samples as seeds.
        masks = [
            (
                (0.5 * (x0 + x1) - X0) / (X1 - X0),
                (0.5 * (y0 + y1) - Y0) / (Y1 - Y0),
                (x1 - x0) / (X1 - X0) * 0.57,
                (y1 - y0) / (Y1 - Y0) * 0.58,
            )
            for x0, x1, y0, y1 in CASES.values()
        ]
        images[P + "tray_" + f] = clean(tray, masks, True)
    return t


def uv():
    return [(0, 1), (1, 1), (1, 0), (0, 0)]


def graphic(m, ps, key):
    m.face(ps, key, uv())


def prism(m, front, rear, key, frontkey=None, rearkey=None):
    m.face(front, frontkey or key, uv())
    m.face(rear[::-1], rearkey or key, uv()[::-1])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [front[j], front[i], rear[i], rear[j]],
            key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def slab(m, x0, x1, y0, y1, h0, h1, t, topkey):
    top = surface_rect(x0, x1, y0, y1, h1)
    bottom = surface_rect(x0, x1, y0, y1, h0)
    # Surface rectangles run clockwise viewed from above.
    prism(m, top[::-1], bottom[::-1], t["black"], topkey)
    index = len(m.faces) - 6
    ps, k, u = m.faces[index]
    m.faces[index] = (ps, k, uv()[::-1])


def finish_face(images, art, ps, key, f, size=None):
    if size is None:
        q = [project(p, f) for p in ps]
        size = (
            max(4, round(math.dist(q[0], q[1]))),
            max(4, round(math.dist(q[0], q[3]))),
        )
    if key not in images:
        images[key] = rectified(art, ps, f, size)
    return key


def booth(m, t, images, art, f):
    # Floor plinth is a closed original-blue printed volume.
    start = len(m.faces)
    m.box(-0.36, 0.40, -0.33, 0.23, 0, 0.065, t["darkblue"])
    for i in (1, 3, 4, 5):
        ps, k, u = m.faces[start + i]
        ff = f if i in (1, 3) else "E" if i == 4 else "S"
        key = P + "base_" + str(i) + "_" + ff
        m.faces[start + i] = (ps, finish_face(images, art, ps, key, ff), uv())
    # The load-bearing center column meets both the base and the sloped tray.
    x0, x1, y0, y1 = -0.17, 0.27, -0.20, 0.15
    bottom = [(x0, y1, 0.065), (x1, y1, 0.065), (x1, y0, 0.065), (x0, y0, 0.065)]
    top = surface_rect(x0, x1, y0, y1, -0.030)
    prism(m, top[::-1], bottom[::-1], t["darkblue"])
    for idx in range(len(m.faces) - 4, len(m.faces)):
        ps, k, u = m.faces[idx]
        if all(abs(p[0] - x1) < 1e-6 for p in ps):
            ff = "S"
        elif all(abs(p[0] - x0) < 1e-6 for p in ps):
            ff = "E"
        else:
            continue
        key = P + "column_" + ff
        m.faces[idx] = (ps, finish_face(images, art, ps, key, ff), uv())
    # Original tapered MUSE shroud, with a real finite edge and attachment at top/bottom.
    front = [
        (-0.13, 0.15, 0.095),
        (0.17, 0.15, 0.095),
        (0.54, 0.27, 0.75),
        (-0.52, 0.27, 0.75),
    ]
    rear = [(x, y - 0.035, z) for x, y, z in front]
    key = P + "muse_" + f
    # Reverse into the outward positive-Y order.
    v, im = art["shisan_bar_" + ("121" if f == "S" else "124")]
    q = [project(p, f) for p in front]
    rx = math.floor(min(x for x, y in q))
    ry = math.floor(min(y for x, y in q))
    rw = math.ceil(max(x for x, y in q)) - rx
    rh = math.ceil(max(y for x, y in q)) - ry
    if key not in images:
        images[key] = (
            im.crop((rx - v[4], ry - v[5], rx - v[4] + rw, ry - v[5] + rh))
            .convert("RGB")
            .convert("RGBA")
        )
    prism(m, front[::-1], rear[::-1], t["blue"], key)
    index = len(m.faces) - 6
    ps, k, u = m.faces[index]
    m.faces[index] = (
        ps,
        k,
        [((x - rx) / rw, (y - ry) / rh) for x, y in (project(p, f) for p in ps)],
    )
    slab(m, X0, X1, Y0, Y1, -0.035, 0, t, P + "tray_" + f)


def part_on_deck(m, part, c):
    for i, (ps, k, u) in enumerate(part.faces):
        m.face(
            [
                (c[0] + x, c[1] + CO * y + SI * z, c[2] - SI * y + CO * z)
                for x, y, z in ps
            ],
            k,
            u,
        )


def controls(m, t):
    for px, py in ((43, 151.2), (69, 164.2)):
        c = on_surface(px, py)
        p = Mesh()
        p.frustum(0, 0, 0, 0.064, 0.064, 0.009, t["black"], 24)
        p.frustum(0, 0, 0.009, 0.059, 0.055, 0.009, t["silver"], 24)
        p.frustum(0, 0, 0.018, 0.033, 0.033, 0.0015, t["gray"], 20)
        p.frustum(0, 0, 0.0195, 0.014, 0.014, 0.001, t["silver"], 16)
        part_on_deck(m, p, c)
    # The sampler's colored pads are individual raised cuboids with finite side walls.
    for i, (x, y) in enumerate(PADS):
        c = (x, y, zdeck(y) + CASE_H / CO)
        p = Mesh()
        p.box(-0.013, 0.013, -0.011, 0.011, 0, 0.006, P + "pad_" + str(i))
        part_on_deck(m, p, c)
    # Mixer knobs and channel faders keep circular sections normal to the equipment surface.
    for row in range(5):
        for col in range(4):
            x = 0.375 + col * 0.073
            y = -0.105 + row * 0.055
            c = (x, y, zdeck(y) + CASE_H / CO)
            p = Mesh()
            p.frustum(0, 0, 0, 0.009, 0.008, 0.018, t["black"], 8)
            p.frustum(0, 0, 0.018, 0.006, 0.006, 0.001, t["silver"], 8)
            part_on_deck(m, p, c)
    for i in range(5):
        x = 0.37 + i * 0.055
        y = 0.185
        c = (x, y, zdeck(y) + CASE_H / CO)
        p = Mesh()
        p.box(-0.003, 0.003, -0.022, 0.022, 0, 0.0015, t["black"])
        p.box(-0.012, 0.012, -0.004, 0.004, 0.0015, 0.008, t["gray"])
        part_on_deck(m, p, c)
    for row in range(4):
        for col in range(3):
            x = -0.085 + col * 0.045
            y = -0.06 + row * 0.054
            c = (x, y, zdeck(y) + CASE_H / CO)
            p = Mesh()
            p.frustum(0, 0, 0, 0.009, 0.008, 0.015, t["black"], 8)
            part_on_deck(m, p, c)


def screen(m, t, images, art, f, x0, x1, y0, y1, height, key):
    front = [
        (x0, y1, zdeck(y1) + CASE_H / CO + 0.01),
        (x1, y1, zdeck(y1) + CASE_H / CO + 0.01),
        (x1, y0, zdeck(y0) + CASE_H / CO + height),
        (x0, y0, zdeck(y0) + CASE_H / CO + height),
    ]
    rear = [(x, y, zdeck(y) + (CASE_H - 0.001) / CO) for x, y, z in front]
    prism(
        m,
        front[::-1],
        rear[::-1],
        t["black"],
        finish_face(images, art, front[::-1], P + key + "_" + f, f, (40, 24)),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original DJ controller facings required")
    f = props["Facing"]
    t = materials(images, source_art)
    m = Mesh()
    booth(m, t, images, source_art, f)
    for key, (x0, x1, y0, y1) in CASES.items():
        start = len(m.faces)
        slab(m, x0, x1, y0, y1, 0, CASE_H, t, P + key + "_" + f)
        for index, ff in ((start + 3, "S"), (start + 4, f), (start + 5, "E")):
            ps, k, u = m.faces[index]
            imagekey = P + key + "_edge_" + str(index - start) + "_" + ff
            m.faces[index] = (
                ps,
                finish_face(images, source_art, ps, imagekey, ff),
                uv(),
            )
    controls(m, t)
    screen(m, t, images, source_art, f, -0.22, 0.04, -0.12, -0.03, 0.04, "display")
    screen(
        m, t, images, source_art, f, -0.60, -0.41, -0.12, -0.04, 0.025, "sampler_lcd"
    )
    m.smooth({t["silver"], t["gray"], t["black"]})
    for i, (ps, k, u) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    if f == "E":
        m = m.transformed(270, dx=OFFSETS[f][0], dy=OFFSETS[f][1])
    return (
        m,
        "Complete source MUSE DJ pedestal with sloped tray, sampler, twin jog decks, raised displays and individual mixer controls",
    )
