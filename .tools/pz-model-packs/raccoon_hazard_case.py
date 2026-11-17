"""Empty sloped wooden gun rack with drilled barrel rail and warning graphics."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "hazard_gun_case_"


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def solid(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def opaque_patch(image, points, size):
    patch = image.transform(
        size, Image.Transform.QUAD, points, Image.Resampling.BICUBIC
    )
    if patch.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Hazard case finish crosses source alpha")
    patch.putalpha(255)
    return patch


def textures(images, values, image, source_art):
    keys = [
        PREFIX + n
        for n in ("wood", "green", "front_paint", "right_paint", "left_paint")
    ]
    if keys[0] in images:
        return keys
    if (
        source_art is None
        or not {"shisan_furniture_3_92", "shisan_furniture_3_93"} <= source_art.keys()
    ):
        raise ValueError("Hazard case requires both original views")
    values, image = source_art["shisan_furniture_3_92"]
    other = source_art["shisan_furniture_3_93"][1]
    # The upper left field excludes the occluding side cheek and holder row.
    upper = opaque_patch(image, (62, 12, 62, 61, 112, 86, 112, 37), (128, 128)).crop(
        (0, 12, 64, 128)
    )
    wood = Image.new("RGBA", (64, 232))
    wood.paste(upper, (0, 0))
    wood.paste(upper, (0, 116))
    images[keys[0]] = wood
    green = image.crop((102, 106, 116, 133))
    if green.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Green paint crosses source alpha")
    green.putalpha(255)
    images[keys[1]] = green.resize((32, 64))
    front = opaque_patch(image, (2, 91, 2, 140, 58, 169, 58, 120), (128, 128))
    right = opaque_patch(image, (62, 120, 62, 169, 118, 141, 118, 92), (128, 128))
    left = opaque_patch(other, (2, 91, 2, 140, 58, 169, 58, 120), (128, 128))
    # Replace printed handles with adjacent paint before adding physical fittings.
    right.paste(right.crop((12, 10, 32, 49)).resize((37, 39)), (44, 10))
    left.paste(left.crop((12, 10, 32, 49)).resize((37, 39)), (44, 10))
    images[keys[2]] = front
    images[keys[3]] = right
    images[keys[4]] = left
    return keys


def cheek(m, x0, x1, wood, green, outside):
    ring = [(-0.47, 0.65), (0.05, 0.65), (-0.47, 1.385)]
    m.face(
        [(x0, y, z) for y, z in ring[::-1]],
        green if outside == "left" else wood,
        [(0, 1), (1, 1), (0, 0)],
    )
    m.face(
        [(x1, y, z) for y, z in ring],
        green if outside == "right" else wood,
        [(0, 1), (1, 1), (0, 0)],
    )
    for i, (y, z) in enumerate(ring):
        a, b = ring[(i + 1) % 3]
        m.face(
            [(x0, y, z), (x0, a, b), (x1, a, b), (x1, y, z)],
            wood,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def drilled_rail(m, wood, dark):
    n = 12
    lo = -0.44
    step = 0.88 / n
    cy = -0.425
    halfdepth = 0.05
    z0, z1 = 1.385, 1.455
    for k in range(n):
        cx = lo + (k + 0.5) * step
        outer = []
        inner = []
        for i in range(8):
            angle = i * math.tau / 8
            dx, dy = math.cos(angle), math.sin(angle)
            ox, oy = (
                (step / 2, 0),
                (step / 2, halfdepth),
                (0, halfdepth),
                (-step / 2, halfdepth),
                (-step / 2, 0),
                (-step / 2, -halfdepth),
                (0, -halfdepth),
                (step / 2, -halfdepth),
            )[i]
            outer.append((cx + ox, cy + oy))
            inner.append((cx + dx * 0.022, cy + dy * 0.022))
        for i in range(8):
            j = (i + 1) % 8
            a, b = outer[i], outer[j]
            c, d = inner[j], inner[i]
            m.face(
                [
                    (a[0], a[1], z1),
                    (b[0], b[1], z1),
                    (c[0], c[1], z1),
                    (d[0], d[1], z1),
                ],
                wood,
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
            m.face(
                [
                    (d[0], d[1], z0),
                    (c[0], c[1], z0),
                    (b[0], b[1], z0),
                    (a[0], a[1], z0),
                ],
                wood,
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
            m.face(
                [
                    (d[0], d[1], z1),
                    (c[0], c[1], z1),
                    (c[0], c[1], z0),
                    (d[0], d[1], z0),
                ],
                dark,
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
            # Only the actual exterior perimeter gets an edge face.
            if (
                (abs(a[1] - b[1]) < 1e-8 and abs(a[1] - cy) > halfdepth - 0.0001)
                or (k == 0 and abs(a[0] - lo) < 1e-8 and abs(b[0] - lo) < 1e-8)
                or (
                    k == n - 1
                    and abs(a[0] - (lo + 0.88)) < 1e-8
                    and abs(b[0] - (lo + 0.88)) < 1e-8
                )
            ):
                m.face(
                    [
                        (a[0], a[1], z0),
                        (b[0], b[1], z0),
                        (b[0], b[1], z1),
                        (a[0], a[1], z1),
                    ],
                    wood,
                    [(0, 1), (1, 1), (1, 0), (0, 0)],
                )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in (
        "shisan_furniture_3_92",
        "shisan_furniture_3_93",
    ):
        return None
    wood, green, front_paint, right_paint, left_paint = textures(
        images, values, image, source_art
    )
    yellow = solid(images, "yellow_rim", (201, 182, 52))
    metal = solid(images, "handle_metal", (115, 119, 103))
    dark = solid(images, "dark_holes", (38, 28, 17))
    m = Mesh()
    box(m, -0.47, 0.47, -0.47, 0.47, 0, 0.065, green)
    box(m, -0.44, 0.44, -0.44, 0.44, 0.065, 0.09, wood)
    # Thin walls provide the open storage cavity, with separate inner wood finish.
    box(m, -0.47, 0.47, 0.44, 0.47, 0.065, 0.65, green)
    box(m, -0.44, 0.44, 0.435, 0.44, 0.09, 0.65, wood)
    box(m, -0.47, -0.44, -0.47, 0.44, 0.065, 0.65, green)
    box(m, -0.44, -0.435, -0.44, 0.435, 0.09, 0.65, wood)
    box(m, 0.44, 0.47, -0.47, 0.44, 0.065, 0.65, green)
    box(m, 0.435, 0.44, -0.44, 0.435, 0.09, 0.65, wood)
    box(m, -0.44, 0.44, -0.47, -0.44, 0.065, 1.385, green)
    a, b = (-0.44, -0.44, 0.65), (0.44, -0.44, 0.65)
    c, d = (0.44, 0.05, 0.65), (-0.44, 0.05, 0.65)
    e, f = (-0.44, -0.44, 1.385), (0.44, -0.44, 1.385)
    m.face([a, d, c, b], green)
    m.face([d, e, f, c], dark)
    m.face([a, e, d], green)
    m.face([b, c, f], green)
    from raccoon_magazine_entertainment import plate

    for j in range(7):
        t0 = j / 7
        t1 = (j + 1) / 7 - 0.002
        start = (-0.44 + 0.49 * t0, 1.385 - 0.735 * t0)
        end = (-0.44 + 0.49 * t1, 1.385 - 0.735 * t1)
        plate(m, -0.44, 0.44, start, end, 0.014, wood)
    cheek(m, -0.47, -0.44, wood, green, "left")
    cheek(m, 0.44, 0.47, wood, green, "right")
    drilled_rail(m, wood, dark)
    box(m, -0.47, 0.47, 0.44, 0.475, 0.65, 0.683, yellow)
    for x in (-0.47, 0.44):
        box(m, x, x + 0.03, -0.47, 0.44, 0.65, 0.683, yellow)
    # Source paint and ink cover actual low boards; source S/E preserve both ends.
    m.face(
        [
            (-0.465, 0.4702, 0.065),
            (-0.465, 0.4702, 0.65),
            (0.465, 0.4702, 0.65),
            (0.465, 0.4702, 0.065),
        ],
        front_paint,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    for sign, key in ((1, right_paint), (-1, left_paint)):
        x = sign * 0.4702
        ps = [(x, -0.47, 0.065), (x, 0.47, 0.065), (x, 0.47, 0.65), (x, -0.47, 0.65)]
        uv = [(1, 1), (0, 1), (0, 0), (1, 0)]
        if sign < 0:
            ps = ps[::-1]
            uv = uv[::-1]
        m.face(ps, key, uv)
        handle = Mesh()
        box(handle, 0.469, 0.474, -0.14, 0.06, 0.40, 0.50, dark)
        for y in (-0.146, 0.054):
            box(handle, 0.473, 0.483, y, y + 0.012, 0.394, 0.507, metal)
        for z in (0.394, 0.495):
            box(handle, 0.473, 0.483, -0.14, 0.066, z, z + 0.012, metal)
        box(handle, 0.482, 0.497, -0.128, 0.05, 0.437, 0.451, metal)
        handle = handle.transformed(dy=0.04)
        if sign < 0:
            handle.faces = [
                ([(-x, y, z) for x, y, z in ps][::-1], k, u[::-1])
                for ps, k, u in handle.faces
            ]
        m.add(handle)
    for index, (ps, mat, uv) in enumerate(m.faces):
        if mat != wood:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(normal[j]))
        if axis == 1 or (abs(normal[1]) > 0.1 and abs(normal[2]) > 0.1):
            m.faces[index] = (
                ps,
                mat,
                [((x + 0.47) / 0.94, 1 - (z - 0.065) / 1.39) for x, y, z in ps],
            )
        elif axis == 0:
            m.faces[index] = (
                ps,
                mat,
                [((y + 0.47) / 0.94, 1 - (z - 0.065) / 1.39) for x, y, z in ps],
            )
        else:
            m.faces[index] = (
                ps,
                mat,
                [((x + 0.47) / 0.94, (y + 0.47) / 0.94) for x, y, z in ps],
            )
    m.faces = [
        (
            (ps, k, [(max(0, min(1, u)), max(0, min(1, v))) for u, v in uv])
            if k == wood
            else (ps, k, uv)
        )
        for ps, k, uv in m.faces
    ]
    return (
        m.transformed(0 if props["Facing"] == "S" else 270),
        "Empty weathered hazard gun rack with real low storage cavity, inclined slatted display back, triangular cheeks, drilled upper holder rail, original paint/warnings and paired carry handles",
    )
