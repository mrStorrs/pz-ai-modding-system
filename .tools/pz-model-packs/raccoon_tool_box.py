"""Source-fitted open tool chest, fitted tray and source-shaped raised hand tools."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_86", "shisan_otherfurniture_87"}
P = "tool_box_"


def proj(q):
    x, y, z = q
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def lidpoint(x, t, offset=0):
    return x, -0.17 - 0.14 * t + offset, 0.50 + 0.51 * t


def sample(c, q):
    x, y = proj(q)
    return c.getpixel((max(0, min(127, round(x))), max(0, min(255, round(y)))))


def opaque_paint(image, color):
    # Composite sprite margins over matching wood instead of cutting holes in the shell.
    out = Image.new("RGBA", image.size, color[:3] + (255,))
    out.alpha_composite(image)
    return out


def textures(images, art):
    if P + "wood" in images:
        return
    for n in (86, 87):
        v, im = art["shisan_otherfurniture_" + str(n)]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        images[P + "source" + str(n)] = c
    c = images[P + "source86"]
    for k, r in [
        ("wood", (39, 216, 44, 222)),
        ("red", (36, 177, 40, 180)),
        ("dark", (72, 160, 77, 164)),
        ("steel", (52, 186, 57, 189)),
        ("brass", (69, 140, 72, 143)),
    ]:
        vals = [v for v in c.crop(r).getdata() if v[3] >= 220]
        if not vals:
            raise ValueError("Missing opaque source " + k)
        images[P + k] = Image.new(
            "RGBA",
            (8, 8),
            tuple(round(sum(v[j] for v in vals) / len(vals)) for j in range(3))
            + (255,),
        )
    # Rectify at the source's own pixel density; the alpha mask represents metal only.
    mask = Image.new("RGBA", (32, 30))
    cells = set()
    for j in range(30):
        for i in range(32):
            x = -0.30 + (i + 0.5) * 0.60 / 32
            t = 0.16 + (j + 0.5) * 0.68 / 30
            r, g, b, a = sample(c, lidpoint(x, t))
            if a >= 220 and g > 25 and r > g * 0.95 and b < g * 0.95 and r < g * 2.15:
                cells.add((i, j))
    # Keep connected multi-pixel metal features; isolated bright cloth pixels are not tools.
    keep = set()
    seen = set()
    for cell in cells:
        if cell in seen:
            continue
        stack = [cell]
        group = set()
        while stack:
            q = stack.pop()
            if q in seen:
                continue
            seen.add(q)
            group.add(q)
            x, y = q
            stack.extend(
                t
                for t in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if t in cells and t not in seen
            )
        if len(group) >= 2:
            keep.update(group)
    for i, j in keep:
        rgba = sample(
            c, lidpoint(-0.30 + (i + 0.5) * 0.60 / 32, 0.16 + (j + 0.5) * 0.68 / 30)
        )
        mask.putpixel((i, j), rgba[:3] + (255,))
    images[P + "lid_metal_mask"] = mask
    # Retain the source cloth/red tool holders while removing the metal painted behind geometry.
    board = Image.new("RGBA", (64, 48))
    for j in range(48):
        for i in range(64):
            x = -0.43 + (i + 0.5) * 0.86 / 64
            t = 0.08 + (j + 0.5) * 0.84 / 48
            v = sample(c, lidpoint(x, t))
            mi = int((x + 0.30) / 0.60 * 32)
            mj = int((t - 0.16) / 0.68 * 30)
            near = any(
                (mi + dx, mj + dy) in keep for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            )
            if near:
                v = (20, 16, 17, 255)
            board.putpixel((i, 47 - j), v[:3] + (255,))
    images[P + "board"] = board
    tray = Image.new("RGBA", (64, 40))
    remove = Image.new("L", (64, 40))
    draw = ImageDraw.Draw(remove)
    for poly in [
        [(0.02, 0.03), (0.19, 0.03), (0.20, 0.79), (0.02, 0.79)],
        [(0.20, 0), (0.31, 0), (0.32, 0.22), (0.20, 0.22)],
        [(0.32, 0.10), (0.67, 0.10), (0.67, 0.22), (0.32, 0.22)],
        [(0.28, 0.32), (0.56, 0.32), (0.57, 0.79), (0.28, 0.79)],
        [(0.57, 0.38), (0.64, 0.38), (0.65, 0.74), (0.57, 0.74)],
        [(0.71, 0.25), (0.91, 0.25), (0.91, 0.68), (0.71, 0.68)],
    ]:
        draw.polygon([(round(x * 64), round(y * 40)) for x, y in poly], fill=255)
    for j in range(40):
        for i in range(64):
            v = sample(c, (-0.5 + (i + 0.5) / 64, -0.17 + (j + 0.5) * 0.5 / 40, 0.50))
            tray.putpixel((i, j), v[:3] + (255,))
    raw = tray.copy()
    for j in range(40):
        for i in range(64):
            if not remove.getpixel((i, j)):
                continue
            candidates = []
            for radius in range(1, 13):
                for dx, dy in (
                    (radius, 0),
                    (-radius, 0),
                    (0, radius),
                    (0, -radius),
                    (radius, radius),
                    (-radius, -radius),
                ):
                    x, y = i + dx, j + dy
                    if not (1 <= x < 63 and 1 <= y < 39):
                        continue
                    v = raw.getpixel((x, y))
                    if v[0] > v[1] * 1.7 and v[0] > v[2] * 1.55 and v[0] > 50:
                        candidates.append(v)
                if len(candidates) >= 3:
                    break
            if candidates:
                tray.putpixel(
                    (i, j),
                    tuple(
                        round(sum(v[q] for v in candidates) / len(candidates))
                        for q in range(3)
                    )
                    + (255,),
                )
    images[P + "tray"] = tray
    for number in (86, 87):
        images[P + "source" + str(number)] = opaque_paint(
            images[P + "source" + str(number)], images[P + "wood"].getpixel((0, 0))
        )


def box(m, b, key):
    start = len(m.faces)
    m.box(*b, P + key)
    for j in range(start, len(m.faces)):
        ps, k, u = m.faces[j]
        m.faces[j] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def paint(m, index, angle=0, which=86):
    ps, k, u = m.faces[index]
    uv = []
    a = math.radians(angle)
    for x, y, z in ps:
        q = (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)
        sx, sy = proj(q)
        uv.append((sx / 127, sy / 255))
    m.faces[index] = (ps, P + "source" + str(which), uv)


def prism(m, front, back, key, painted=False, source_points=None):
    # The supplied front is outward; all boundary edges get the opposite traversal.
    m.face(
        front, P + key, [(0, 1), (1, 1), (1, 0), (0, 0)] if len(front) == 4 else None
    )
    if painted:
        if source_points is None:
            paint(m, len(m.faces) - 1)
        else:
            m.faces[-1] = (
                front,
                P + "source86",
                [(proj(q)[0] / 127, proj(q)[1] / 255) for q in source_points],
            )
    m.face(back[::-1], P + key)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face(
            [front[j], front[i], back[i], back[j]],
            P + key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def lidpanel(m, x0, x1, t0, t1, offset, thick, key, painted=False):
    front = [
        lidpoint(x0, t0, offset),
        lidpoint(x0, t1, offset),
        lidpoint(x1, t1, offset),
        lidpoint(x1, t0, offset),
    ]
    back = [(x, y - thick, z) for x, y, z in front]
    prism(m, front, back, key, painted)


def raised(m, poly, z0, z1, key):
    # A source-traced convex tool piece gains real front/back/edge surfaces.
    ps = [(x - 0.5, -0.17 + 0.5 * y, z1) for x, y in poly]
    area = sum(
        ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1]
        for i in range(len(ps))
    )
    if area < 0:
        ps.reverse()
    back = [(x, y, z0) for x, y, z in ps]
    prism(m, ps, back, key, True, [(x, y, 0.50) for x, y, z in ps])


def lidtools(m, mask):
    cells = {
        (i, j)
        for j in range(mask.height)
        for i in range(mask.width)
        if mask.getpixel((i, j))[3]
    }
    for i, j in sorted(cells):
        x0 = -0.30 + i * 0.60 / 32
        x1 = x0 + 0.60 / 32
        t0 = 0.16 + j * 0.68 / 30
        t1 = t0 + 0.68 / 30
        # Exposed source-shaped metal silhouette, not a full rectangular image card.
        f = [
            lidpoint(x0, t0, 0.019),
            lidpoint(x0, t1, 0.019),
            lidpoint(x1, t1, 0.019),
            lidpoint(x1, t0, 0.019),
        ]
        b = [(x, y - 0.012, z) for x, y, z in f]
        m.face(
            f,
            P + "source86",
            [
                (proj((x, y - 0.019, z))[0] / 127, proj((x, y - 0.019, z))[1] / 255)
                for x, y, z in f
            ],
        )
        m.face(b[::-1], P + "brass")
        for e, neighbor in enumerate(((i - 1, j), (i, j + 1), (i + 1, j), (i, j - 1))):
            if neighbor not in cells:
                k = (e + 1) % 4
                m.face(
                    [f[k], f[e], b[e], b[k]],
                    P + "brass",
                    [(0, 0), (1, 0), (1, 1), (0, 1)],
                )


def crop_paint_fields(m, images):
    # Keep only sampled source regions so unused sprite margins do not enlarge the atlas.
    for number in (86, 87):
        key = P + "source" + str(number)
        indices = [i for i, (ps, k, uv) in enumerate(m.faces) if k == key]
        points = [(u * 127, v * 255) for i in indices for u, v in m.faces[i][2]]
        x0 = max(0, math.floor(min(x for x, y in points)) - 1)
        y0 = max(0, math.floor(min(y for x, y in points)) - 1)
        x1 = min(128, math.ceil(max(x for x, y in points)) + 2)
        y1 = min(256, math.ceil(max(y for x, y in points)) + 2)
        if images[key].size == (128, 256):
            images[key] = images[key].crop((x0, y0, x1, y1))
        if images[key].size != (x1 - x0, y1 - y0):
            raise ValueError("Cached chest paint crop changed")
        for i in indices:
            ps, k, uv = m.faces[i]
            m.faces[i] = (
                ps,
                k,
                [
                    ((u * 127 - x0) / (x1 - x0 - 1), (v * 255 - y0) / (y1 - y0 - 1))
                    for u, v in uv
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Both original chest facings required")
    textures(images, source_art)
    m = Mesh()
    box(m, (-0.50, 0.50, -0.34, 0.34, 0, 0.035), "wood")
    box(m, (-0.50, 0.50, 0.305, 0.34, 0.035, 0.49), "wood")
    paint(m, len(m.faces) - 3)
    box(m, (-0.50, 0.50, -0.34, -0.305, 0.035, 0.49), "wood")
    box(m, (-0.50, -0.465, -0.305, 0.305, 0.035, 0.49), "wood")
    paint(m, len(m.faces) - 2, 270, 87)
    box(m, (0.465, 0.50, -0.305, 0.305, 0.035, 0.49), "wood")
    paint(m, len(m.faces) - 1)
    # The lid hinges to an inset rear ledge observed at source pixel (43,164).
    box(m, (-0.465, 0.465, -0.305, -0.17, 0.465, 0.49), "wood")
    # Recessed red tray with a long left pocket, open center and narrow right pocket.
    box(m, (-0.465, 0.465, -0.155, 0.305, 0.442, 0.456), "dark")
    idx = len(m.faces) - 5
    ps, k, u = m.faces[idx]
    m.faces[idx] = (ps, P + "tray", [(x + 0.5, (y + 0.17) / 0.5) for x, y, z in ps])
    for b in [
        (-0.50, 0.50, 0.305, 0.35, 0.475, 0.505),
        (-0.50, 0.50, -0.19, -0.15, 0.475, 0.505),
        (-0.50, -0.46, -0.15, 0.305, 0.475, 0.505),
        (0.46, 0.50, -0.15, 0.305, 0.475, 0.505),
        (-0.30, -0.275, -0.15, 0.305, 0.456, 0.489),
        (0.205, 0.230, -0.15, 0.305, 0.456, 0.489),
    ]:
        box(m, b, "red")
        idx = len(m.faces) - 5
        ps, k, u = m.faces[idx]
        m.faces[idx] = (
            ps,
            P + "source86",
            [
                (proj((x, y, 0.50))[0] / 127, proj((x, y, 0.50))[1] / 255)
                for x, y, z in ps
            ],
        )
    # Long tan case with a separate rounded handle/part in the left pocket.
    raised(
        m,
        [(0.032, 0.075), (0.170, 0.075), (0.172, 0.51), (0.035, 0.53)],
        0.457,
        0.489,
        "wood",
    )
    raised(
        m,
        [(0.032, 0.59), (0.115, 0.57), (0.170, 0.64), (0.145, 0.73), (0.045, 0.76)],
        0.457,
        0.486,
        "wood",
    )
    # Upper gray part and screwdriver blade/wood handle, aligned exactly to source tray coordinates.
    raised(
        m,
        [
            (0.216, 0.018),
            (0.281, 0.018),
            (0.295, 0.155),
            (0.237, 0.183),
            (0.213, 0.143),
        ],
        0.457,
        0.488,
        "steel",
    )
    raised(
        m,
        [(0.337, 0.130), (0.478, 0.130), (0.478, 0.172), (0.337, 0.172)],
        0.458,
        0.478,
        "wood",
    )
    raised(
        m,
        [(0.478, 0.125), (0.647, 0.141), (0.643, 0.198), (0.470, 0.178)],
        0.458,
        0.478,
        "steel",
    )
    # Pliers are separate jaws/pivot/two oblique handles; their negative opening is real.
    for poly in [
        [(0.304, 0.40), (0.332, 0.355), (0.391, 0.43), (0.359, 0.466)],
        [(0.374, 0.369), (0.404, 0.37), (0.435, 0.431), (0.405, 0.461)],
        [(0.351, 0.431), (0.384, 0.412), (0.532, 0.595), (0.501, 0.624)],
        [(0.390, 0.438), (0.418, 0.426), (0.482, 0.632), (0.451, 0.651)],
    ]:
        raised(m, poly, 0.460, 0.485, "steel")
    # Short lower wrench and narrow black driver in the center/right pocket.
    for poly in [
        [(0.319, 0.681), (0.351, 0.656), (0.411, 0.697), (0.397, 0.726)],
        [(0.390, 0.696), (0.416, 0.680), (0.542, 0.736), (0.529, 0.765)],
        [(0.595, 0.412), (0.613, 0.415), (0.614, 0.605), (0.596, 0.609)],
        [(0.586, 0.604), (0.622, 0.604), (0.625, 0.702), (0.590, 0.707)],
    ]:
        raised(m, poly, 0.459, 0.484, "steel")
    raised(
        m,
        [
            (0.736, 0.286),
            (0.851, 0.302),
            (0.888, 0.382),
            (0.876, 0.614),
            (0.810, 0.654),
            (0.738, 0.582),
        ],
        0.456,
        0.495,
        "steel",
    )
    # Source-fitted raised lid with thick dark rails and a cloth caddy attached to the red field.
    lidpanel(m, -0.50, 0.50, 0, 1, 0, 0.035, "red")
    lidpanel(m, -0.43, 0.43, 0.08, 0.92, 0.007, 0.007, "dark")
    # First face of the most recently emitted six-face caddy prism gets rectified cloth UVs.
    idx = len(m.faces) - 6
    ps, k, u = m.faces[idx]
    m.faces[idx] = (ps, P + "board", [(0, 1), (0, 0), (1, 0), (1, 1)])
    for q in [
        (-0.50, -0.43, 0, 1),
        (0.43, 0.50, 0, 1),
        (-0.43, 0.43, 0, 0.08),
        (-0.43, 0.43, 0.92, 1),
    ]:
        lidpanel(m, *q, 0.018, 0.045, "wood", True)
    lidtools(m, images[P + "lid_metal_mask"])
    # Small low-contrast hardware follows the source-painted corner forms without thick bright proxy bars.
    for x in (-0.475, 0.475):
        for y in (-0.325, 0.325):
            m.segment((x, y, 0.025), (x, y, 0.16), 0.009, P + "brass", 6)
            m.segment((x, y, 0.15), (x, y + 0.018, 0.205), 0.010, P + "brass", 6)
    # Side handles are source-observed short horizontal brass grips, with attached mounts.
    for x in (-0.503, 0.503):
        for y in (-0.07, 0.09):
            m.segment((x, y, 0.235), (x * 1.02, y, 0.210), 0.006, P + "brass", 6)
        m.segment(
            (x * 1.02, -0.07, 0.210), (x * 1.02, 0.09, 0.210), 0.007, P + "brass", 6
        )

    # The central front grip and latch are also visible in both source facings.
    for x in (-0.075, 0.095):
        m.segment((x, 0.342, 0.165), (x, 0.357, 0.130), 0.005, P + "brass", 6)
    m.segment((-0.075, 0.357, 0.130), (0.095, 0.357, 0.130), 0.006, P + "brass", 6)
    box(m, (-0.021, 0.021, 0.340, 0.348, 0.385, 0.430), "steel")
    paint(m, len(m.faces) - 3)
    for x in (-0.475, 0.475):
        direction = -1 if x < 0 else 1
        for dy in (0.025, -0.015):
            m.segment(
                (x, 0.33, 0.16),
                (x + direction * 0.025, 0.33 + dy, 0.045),
                0.008,
                P + "brass",
                6,
            )
    # Three finite hinges attach the inset lid to the rear ledge.
    for x in (-0.35, 0, 0.35):
        m.segment(
            (x - 0.025, -0.17, 0.495), (x + 0.025, -0.17, 0.495), 0.009, P + "steel", 8
        )
    crop_paint_fields(m, images)
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Source-refined open dark wooden tool chest with recessed red fitted tray, individually traced finite pliers/drivers/parts, inset raised lid with source-shaped metal tool silhouettes and attached brass fittings",
    )
