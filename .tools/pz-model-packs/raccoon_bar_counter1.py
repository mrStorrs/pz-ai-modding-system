"""Four original facings of a tapered purple bar, stepped service bay and modeled drinks."""

from collections import deque
import math

import numpy as np
from PIL import Image

from model_geometry import Mesh
from source_fit import rectify, source_canvas

P = "bar_counter1_"
NAMES = {"shisan_bar_" + str(i) for i in (1, 9, 17, 25)}
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
XL = 0.515625
BODY_X = 0.515625
FRONT_TOP = 0.05
FRONT_BASE = -0.34
BACK = -0.390625
SLAB_REAR = -0.265625
SLAB_FRONT = 0.203125
SLAB_TOP_INSET = 0.006
DATA = {
    "shisan_bar_1": (0, [(66, 139), (83, 143)], (53, 136.5), (42, 121), (47, 117)),
    "shisan_bar_9": (
        270,
        [(71, 135), (79, 127)],
        (66, 141.5),
        (40, 142),
        (29.1, 144.35),
    ),
    "shisan_bar_17": (180, [(44, 129), (61, 134)], (74, 135.5), (80, 145.5), (80, 157)),
    "shisan_bar_25": (
        90,
        [(50, 147), (59, 138)],
        (64, 131.5),
        (89, 126.5),
        (99.75, 127.5),
    ),
}


def canvas(art):
    values, image = art
    out = Image.new("RGBA", (128, 256))
    out.paste(image, (values[4], values[5]))
    return out


def facing_offset(name):
    px, py = {"shisan_bar_17": (-1, 1), "shisan_bar_25": (2, 1)}.get(name, (0, 0))
    return px / 128 + py / 64, -px / 128 + py / 64


def countertop_finish(art):
    size = (128, 64)
    inset = SLAB_TOP_INSET
    corners = [
        (-XL + inset, SLAB_FRONT - inset, TOP),
        (XL - inset, SLAB_FRONT - inset, TOP),
        (XL - inset, SLAB_REAR + inset, TOP),
        (-XL + inset, SLAB_REAR + inset, TOP),
    ]
    painted = Image.new("RGBA", size)
    blank = Image.new("RGBA", (1, 1))
    # The north and west views expose the chipped service edge and cover opposite bottle shadows.
    for name in ("shisan_bar_17", "shisan_bar_25", "shisan_bar_1", "shisan_bar_9"):
        values, source = art[name]
        red, green, blue, alpha = source_canvas(values, source).transpose(2, 0, 1)
        region = (
            (alpha >= 200)
            & (red >= 120)
            & (green >= 105)
            & (red > green + 13)
            & (green > blue + 10)
            & (red < 235)
            & (red < green * 1.38)
        )
        angle = math.radians(DATA[name][0])
        c, s = round(math.cos(angle)), round(math.sin(angle))
        dx, dy = facing_offset(name)
        world = [(x * c - y * s + dx, x * s + y * c + dy, z) for x, y, z in corners]
        observed = rectify(
            source, values, world, region, *size, min_coverage=0.5, nearest=True, fill=blank
        )
        pixels = np.array(observed)
        r, g, b = pixels[..., :3].astype(int).transpose(2, 0, 1)
        accepted = (
            (g >= 156)
            & (b >= 115)
            & (r - g >= 24)
            & (r - g <= 45)
            & (g - b >= 29)
            & (g - b <= 45)
        )
        # The chips break the clean wood colors only along the observed service edge.
        accepted[:7] = r[:7] > 0
        pixels[..., 3] = accepted * 255
        painted = Image.alpha_composite(Image.fromarray(pixels), painted)

    # Continue the nearest exposed finish underneath the modeled countertop objects.
    width, height = size
    pixels = painted.load()
    queue = deque((x, y) for y in range(height) for x in range(width) if pixels[x, y][3])
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < width and 0 <= yy < height and not pixels[xx, yy][3]:
                pixels[xx, yy] = pixels[x, y]
                queue.append((xx, yy))
    return painted


def finishes(images, art):
    if P + "top" in images:
        return
    s = canvas(art["shisan_bar_1"])
    n = canvas(art["shisan_bar_17"])
    east = canvas(art["shisan_bar_9"])
    patch = east.crop((42, 172, 53, 188))
    patch.putalpha(255)
    images[P + "customer_E"] = patch
    for key, source, box in [
        ("customer", s, (46, 150, 60, 174)),
        ("side", s, (115, 180, 120, 200)),
        ("purple", n, (30, 198, 45, 210)),
        ("metal", s, (50, 190, 56, 193)),
    ]:
        patch = source.crop(box)
        patch.putalpha(255)
        images[P + key] = patch
    images[P + "top"] = countertop_finish(art)
    side = s.transform(
        (64, 128),
        Image.Transform.AFFINE,
        (
            -(FRONT_TOP - BACK),
            0,
            64 + 64 * (XL - BACK),
            (FRONT_TOP - BACK) / 2,
            81 / 128,
            224 + 32 * (XL + BACK) - 81,
        ),
        Image.Resampling.BICUBIC,
    )
    for yy in range(128):
        for xx in range(64):
            r, g, b, a = side.getpixel((xx, yy))
            side.putpixel((xx, yy), (r, g, b, 255) if a > 160 else (57, 27, 73, 255))
    images[P + "side"] = side
    for key, rgb in [
        ("rim", (139, 137, 126)),
        ("inner", (40, 12, 56)),
        ("lip", (75, 28, 102)),
        ("seam", (25, 15, 28)),
        ("base", (44, 35, 31)),
        ("green", (12, 43, 6)),
        ("greenlight", (62, 131, 69)),
        ("amber", (145, 69, 9)),
        ("beer", (183, 106, 16)),
        ("glass", (199, 181, 143)),
        ("silver", (155, 162, 165)),
        ("ash", (78, 82, 80)),
        ("white", (192, 197, 200)),
    ]:
        images[P + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    for number in (1, 9):
        source = canvas(art["shisan_bar_" + str(number)])
        ps = [
            (x, y)
            for y in range(145, 205)
            for x in range(128)
            if (
                lambda q: q[3] > 25
                and q[1] > 65
                and q[0] < q[1] * 0.65
                and q[2] > q[1] * 0.85
            )(source.getpixel((x, y)))
        ]
        x0 = min(x for x, y in ps) - 1
        y0 = min(y for x, y in ps) - 1
        x1 = max(x for x, y in ps) + 2
        y1 = max(y for x, y in ps) + 2
        im = Image.new("RGBA", (x1 - x0, y1 - y0))
        for x, y in ps:
            im.putpixel((x - x0, y - y0), source.getpixel((x, y)))
        im.info["source_bbox"] = (x0, y0, x1, y1)
        images[P + "emblem_" + str(number)] = im


def lathe(mesh, profile, material, sides=12):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j, a in enumerate(rows):
        k = (j + 1) % len(rows)
        b = rows[k]
        if profile[j][0] == profile[k][0] == 0:
            continue
        for i in range(sides):
            nxt = (i + 1) % sides
            if profile[j][0] == 0:
                mesh.face([a[i], b[nxt], b[i]], material, [(0.5, 0), (1, 1), (0, 1)])
            elif profile[k][0] == 0:
                mesh.face([a[i], a[nxt], b[i]], material, [(0, 1), (1, 1), (0.5, 0)])
            else:
                mesh.face(
                    [a[i], a[nxt], b[nxt], b[i]],
                    material,
                    [
                        (i / sides, j / len(rows)),
                        ((i + 1) / sides, j / len(rows)),
                        ((i + 1) / sides, (j + 1) / len(rows)),
                        (i / sides, (j + 1) / len(rows)),
                    ],
                )


def box(mesh, x0, x1, y0, y1, z0, z1, key):
    part = Mesh()
    part.box(x0, x1, y0, y1, z0, z1, P + key)
    for ps, mat, uv in part.faces:
        mesh.face(ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def slab(mesh):
    rows = []
    for inset, z in [(0.009, UNDER - 0.001), (0, TOP - 0.012), (SLAB_TOP_INSET, TOP)]:
        rows.append(
            [
                (-XL + inset, SLAB_REAR + inset, z),
                (XL - inset, SLAB_REAR + inset, z),
                (XL - inset, SLAB_FRONT - inset, z),
                (-XL + inset, SLAB_FRONT - inset, z),
            ]
        )
    mesh.face(rows[0][::-1], P + "rim", [(0, 1), (1, 1), (1, 0), (0, 0)])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face(
                [a[i], a[j], b[j], b[i]], P + "rim", [(0, 1), (1, 1), (1, 0), (0, 0)]
            )
    mesh.face(rows[-1], P + "top", [(0, 0), (1, 0), (1, 1), (0, 1)])


def body(mesh):
    zupper, zlower = 0.985, 0.79

    def rear(z):
        return BACK + (z - SHOULDER) * (-0.265625 - BACK) / (UNDER - SHOULDER)

    profile = [
        (FRONT_BASE, 0),
        (FRONT_TOP, UNDER),
        (-0.265625, UNDER),
        (rear(1.005), 1.005),
        (rear(zupper), zupper),
        (rear(zlower), zlower),
        (rear(0.77), 0.77),
        (BACK, SHOULDER),
        (BACK, 0),
    ]
    rings = []
    for x, inside in [(-BODY_X, False), (-0.445, True), (0.445, True), (BODY_X, False)]:
        p = list(profile)
        if inside:
            p[4] = (rear(zupper) + 0.105, zupper)
            p[5] = (rear(zlower) + 0.105, zlower)
        rings.append([(x, y, z) for y, z in p])

    def end_uv(points):
        return [((y - BACK) / (FRONT_TOP - BACK), 1 - z / UNDER) for x, y, z in points]

    mesh.face(rings[0][::-1], P + "side", end_uv(rings[0][::-1]))
    mesh.face(rings[-1], P + "side", end_uv(rings[-1]))
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            key = (
                "customer"
                if i == 0
                else (
                    "inner"
                    if i == 4 and k == 1
                    else ("lip" if i in (3, 5, 6) else "purple")
                )
            )
            ps = [a[i], a[j], b[j], b[i]]
            uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
            # Recess transitions twist; explicit triangles retain each facet's outward normal.
            for ids in ((0, 1, 2), (0, 2, 3)):
                mesh.face([ps[q] for q in ids], P + key, [uv[q] for q in ids])
    # The single visible lower service panel has a real narrow raised seam and small hardware.
    box(mesh, -0.466, 0.466, BACK - 0.006, BACK + 0.003, 0.065, 0.735, "seam")
    box(mesh, -0.446, 0.446, BACK - 0.007, BACK + 0.003, 0.085, 0.715, "purple")
    for x in (-0.43, 0.43):
        for z in (0.18, 0.59):
            box(
                mesh,
                x - 0.009,
                x + 0.009,
                BACK - 0.012,
                BACK - 0.005,
                z - 0.028,
                z + 0.028,
                "seam",
            )
    for x in (-0.23, 0.23):
        box(mesh, x - 0.026, x + 0.026, BACK - 0.015, BACK - 0.005, 0.70, 0.724, "seam")
    box(mesh, -0.505, 0.505, BACK - 0.003, BACK + 0.006, 0.001, 0.066, "base")


def emblem(mesh, name, art, images):
    slope = (FRONT_TOP - FRONT_BASE) / UNDER
    number = 9 if name == "shisan_bar_9" else 1
    x0, y0, x1, y1 = images[P + "emblem_" + str(number)].info["source_bbox"]

    def point(px, py, offset):
        diff = (px - 64) / 64
        z = (
            224 + (32 * diff if number == 1 else -32 * diff) + 64 * FRONT_BASE - py
        ) / (78.383666 - 64 * slope)
        side = FRONT_BASE + slope * z
        return (
            (side + diff, side + offset, z)
            if number == 1
            else (side + offset, side - diff, z)
        )

    pixels = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]
    a = [point(x, y, 0.0015) for x, y in pixels]
    b = [point(x, y, -0.0005) for x, y in pixels]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    part = Mesh()
    key = P + "emblem_" + str(number)
    part.face(a[::-1], key, uv[::-1])
    part.face(b, key, uv)
    for i in range(4):
        j = (i + 1) % 4
        part.face([a[i], a[j], b[j], b[i]], key, [uv[i], uv[j], uv[j], uv[i]])
    mesh.add(part if number == 9 else part.transformed(DATA[name][0]))


def footstep(mesh):
    z = 20.5 / 78.383666
    box(mesh, -XL, XL, -0.203125, -0.0625, z - 0.024, z, "metal")
    for i in range(22):
        x = -XL + 0.014 + i * (2 * XL - 0.028) / 21
        box(mesh, x - 0.005, x + 0.005, -0.195, -0.068, z - 0.001, z + 0.007, "silver")
    for x in (-XL, XL):
        box(
            mesh, x - 0.006, x + 0.006, -0.203125, -0.0625, z - 0.028, z - 0.008, "base"
        )
    for x in (-0.46, 0.46):
        box(mesh, x - 0.019, x + 0.019, -0.267, -0.10, z - 0.036, z - 0.012, "base")


def xy(px, py, z):
    s = (py - 224 + 78.383666 * z) / 32
    d = (px - 64) / 64
    return ((s + d) / 2, (s - d) / 2)


def bottle_texture(images, name, index, source, base):
    key = P + name + "_bottle" + str(index)
    if key not in images:
        px, py = base
        texture = Image.new("RGBA", (12, 36), (23, 57, 8, 255))
        for y in range(36):
            for x in range(12):
                r, g, b, a = source.getpixel((round(px) - 6 + x, round(py) - 33 + y))
                green = g > r * 1.2 and g > b * 1.2 and a > 170
                label = (
                    min(r, g, b) > 70 and max(r, g, b) - min(r, g, b) < 65 and a > 170
                )
                if green or label:
                    texture.putpixel((x, y), (r, g, b, 255))
        images[key] = texture
    return key


def bottle(mesh, x, y, z, material, height=0.34, lying=False, angle=0):
    part = Mesh()
    h = height / 0.34
    profile = [
        (0, 0),
        (0.038, 0),
        (0.041, 0.018),
        (0.041, 0.07),
        (0.041, 0.14),
        (0.041, 0.19),
        (0.033, 0.23),
        (0.017, 0.26),
        (0.016, 0.32),
        (0.020, 0.325),
        (0.020, 0.34),
        (0, 0.34),
    ]
    lathe(part, [(r, q * h) for r, q in profile], material, 12)
    moved = Mesh()
    for ps, key, uv in part.faces:
        if lying:
            c, s = math.cos(angle), math.sin(angle)
            coords = [
                (x + zz * c - yy * s, y + zz * s + yy * c, z - xx) for xx, yy, zz in ps
            ]
        else:
            coords = [(x + xx, y + yy, z + zz) for xx, yy, zz in ps]
        moved.face(coords, key, uv)
    mesh.add(moved)


def contents(mesh, name, images, source):
    angle, bases, cup, lying, ashtray = DATA[name]
    for i, base in enumerate(bases):
        x, y = xy(*base, TOP)
        key = bottle_texture(images, name, i, source, base)
        start = len(mesh.faces)
        height = {
            "shisan_bar_1": (0.29, 0.29),
            "shisan_bar_9": (0.29, 0.30),
            "shisan_bar_17": (0.30, 0.31),
            "shisan_bar_25": (0.30, 0.30),
        }[name][i]
        bottle(mesh, x, y, TOP, key, height=height)
        for j in range(start, len(mesh.faces)):
            ps, mat, uv = mesh.faces[j]
            px, py = base
            uv = [
                (
                    min(1, max(0, (64 + 64 * (a - b) - (px - 6)) / 12)),
                    min(
                        1, max(0, (224 + 32 * (a + b) - 78.383666 * c - (py - 33)) / 36)
                    ),
                )
                for a, b, c in ps
            ]
            mesh.faces[j] = (ps, mat, uv)
    direction = math.radians(angle)
    centerz = TOP + 0.041
    x, y = xy(*lying, centerz)
    begin = len(mesh.faces)
    bottle(mesh, x, y, centerz, P + "green", height=0.24, lying=True, angle=direction)
    # The bright green label band follows the bottle's actual rounded casing.
    for j in range(begin, len(mesh.faces)):
        ps, mat, uv = mesh.faces[j]
        distance = sum(
            (a - x) * math.cos(direction) + (b - y) * math.sin(direction)
            for a, b, c in ps
        ) / len(ps)
        if 0.07 < distance < 0.14:
            mesh.faces[j] = (ps, P + "greenlight", uv)
    x, y = xy(*cup, TOP)
    part = Mesh()
    key = P + name + "_cup"
    if key not in images:
        px, py = cup
        tex = Image.new("RGBA", (12, 16), (122, 60, 8, 255))
        for yy in range(16):
            for xx in range(12):
                r, g, b, a = source.getpixel((round(px) - 6 + xx, round(py) - 14 + yy))
                if a > 170 and (
                    r > g
                    and g > b * 1.6
                    or yy < 5
                    and min(r, g, b) > 100
                    and max(r, g, b) - min(r, g, b) < 80
                ):
                    tex.putpixel((xx, yy), (r, g, b, 255))
        images[key] = tex
    lathe(
        part,
        [
            (0, 0),
            (0.034, 0),
            (0.038, 0.008),
            (0.039, 0.13),
            (0.033, 0.13),
            (0.032, 0.012),
            (0, 0.012),
        ],
        key,
        16,
    )
    wall = part.transformed(dx=x, dy=y, dz=TOP)
    for ps, mat, uv in wall.faces:
        px, py = cup
        uv = [
            (
                min(1, max(0, (64 + 64 * (a - b) - (px - 6)) / 12)),
                min(1, max(0, (224 + 32 * (a + b) - 78.383666 * c - (py - 14)) / 16)),
            )
            for a, b, c in ps
        ]
        mesh.face(ps, mat, uv)
    part = Mesh()
    lathe(
        part, [(0, 0.014), (0.031, 0.014), (0.032, 0.111), (0, 0.111)], P + "beer", 16
    )
    part.torus(0, 0, 0.13, 0.036, 0.0028, P + "glass", 16, 4)
    mesh.add(part.transformed(dx=x, dy=y, dz=TOP))
    x, y = xy(*ashtray, TOP + 0.012)
    part = Mesh()
    lathe(
        part,
        [
            (0, 0),
            (0.071, 0),
            (0.078, 0.008),
            (0.071, 0.027),
            (0.056, 0.027),
            (0.048, 0.010),
            (0, 0.010),
        ],
        P + "ash",
        16,
    )
    part.torus(0, 0, 0.021, 0.066, 0.005, P + "silver", 16, 4)
    for dx, dy in [
        (-0.022, 0),
        (0.015, 0.018),
        (0.012, -0.021),
        (-0.012, -0.018),
        (0, 0.004),
    ]:
        part.ellipsoid(dx, dy, 0.016, 0.018, 0.014, 0.007, P + "white", 6, 4)
    mesh.add(part.transformed(dx=x, dy=y, dz=TOP))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    if not NAMES.issubset(art):
        raise ValueError(
            "Bar Counter1 requires all four original facings in source_art"
        )
    finishes(images, art)
    m = Mesh()
    slab(m)
    body(m)
    footstep(m)
    if name == "shisan_bar_9":
        m.faces = [
            (ps, P + "customer_E" if key == P + "customer" else key, uv)
            for ps, key, uv in m.faces
        ]
    angle = DATA[name][0]
    m = m.transformed(angle)
    emblem(m, name, art, images)
    # Reverse artwork carries small source anchor differences while retaining floor Z0.
    dx, dy = facing_offset(name)
    if dx or dy:
        m = m.transformed(dx=dx, dy=dy)
    contents(m, name, images, canvas(art[name]))
    m.smooth(
        {key for key in images if "_bottle" in key or key.endswith("_cup")}
        | {P + k for k in ("green", "amber", "beer", "glass", "ash", "silver", "white")}
    )
    return (
        m,
        "Source-shaped purple tapered bar with beige beveled counter, recessed service bay/lower panel, cyan original emblem, ridged footstep, two upright bottles, lying bottle, amber tumbler and ashtray",
    )
