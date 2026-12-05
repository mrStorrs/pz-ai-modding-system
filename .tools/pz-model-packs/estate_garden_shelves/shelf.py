"""Estate 39 planting shelves with individually supported containers and supplies."""

from math import cos, pi, sin
from statistics import median

from PIL import Image, ImageDraw

from model_geometry import Mesh


MAP = {
    "robin_garden01_12": "flowers",
    "robin_garden01_13": "flowers",
    "robin_garden01_14": "supplies",
    "robin_garden01_15": "supplies",
    "robin_garden01_16": "canisters",
    "robin_garden01_17": "canisters",
    "robin_garden01_18": "watering",
    "robin_garden01_19": "watering",
    "robin_garden01_20": "topiary",
    "robin_garden01_21": "topiary",
    "robin_garden02_50": "roses",
    "robin_garden02_51": "roses",
}
BOARDS = {
    "flowers": (0.080, 0.503, 0.925),
    "supplies": (0.080, 0.503, 0.925),
    "canisters": (0.080, 0.502),
    "watering": (0.080, 1.025),
    "topiary": (0.080, 0.502),
    "roses": (0.073, 0.875),
}
RGB = {
    "wood": (166, 130, 79),
    "frame": (122, 115, 108),
    "soil": (56, 43, 32),
    "white": (203, 203, 188),
    "cream": (219, 196, 158),
    "dark": (69, 55, 48),
    "leaf": (59, 88, 51),
    "olive": (77, 98, 23),
    "stem": (60, 69, 43),
    "purple": (129, 78, 129),
    "blue_bloom": (63, 72, 102),
    "ivory": (204, 206, 182),
    "yellow": (218, 173, 61),
    "red": (159, 36, 54),
    "rose": (185, 78, 99),
    "blue": (111, 173, 195),
    "blue_dark": (80, 143, 158),
    "green": (101, 160, 111),
    "teal": (67, 128, 116),
    "cardboard": (149, 111, 64),
    "label": (218, 208, 173),
    "powder": (228, 196, 107),
    "white_blue": (182, 207, 215),
}


def palette(name, canvas, images):
    result = {}
    for label, target in RGB.items():
        limit = 62 if label in ("leaf", "red", "rose", "wood", "blue", "green") else 44
        closest = []
        for pixel in canvas.getdata():
            if pixel[3] < 160:
                continue
            score = sum((a - b) ** 2 for a, b in zip(pixel[:3], target))
            if score < limit**2:
                closest.append((score, pixel))
        closest.sort()
        selection = [p for _, p in closest[: max(8, len(closest) // 6)]]
        rgb = (
            target
            if len(selection) < 8
            else tuple(
                min(
                    255,
                    round(target[i] * 0.25 + median(p[i] for p in selection) * 0.84),
                )
                for i in range(3)
            )
        )
        key = f"estate_shelf_{name}_{label}"
        if label in (
            "leaf",
            "olive",
            "rose",
            "red",
            "purple",
            "blue_bloom",
            "ivory",
            "yellow",
        ):
            tex = Image.new("RGBA", (10, 10))
            tex.putdata(
                [
                    (*tuple(min(255, round(c * gain)) for c in rgb), 255)
                    for y in range(10)
                    for x in range(10)
                    for gain in (
                        (0.73, 0.92, 1.07, 1.26, 1.37)[(x * 7 + y * 11 + x * y) % 5],
                    )
                ]
            )
            images[key] = tex
        else:
            images[key] = Image.new("RGBA", (1, 1), (*rgb, 255))
        result[label] = key
    decal = Image.new("RGBA", (18, 20), (95, 152, 171, 255))
    brush = ImageDraw.Draw(decal)
    brush.rounded_rectangle(
        (0, 0, 17, 19), radius=5, outline=(202, 224, 224, 255), width=2
    )
    brush.line(
        ((4, 15), (4, 5), (9, 10), (13, 5), (13, 15)),
        fill=(207, 225, 225, 255),
        width=2,
    )
    key = f"estate_shelf_{name}_jug_mark"
    images[key] = decal
    result["jug_mark"] = key
    return result


def silhouette_texture(canvas, images, name, materials):
    key = f"estate_shelf_{name}_grain"
    fill = images[materials["wood"]].getpixel((0, 0))[:3]
    field = Image.new("RGBA", canvas.size)
    field.putdata(
        [
            (*tuple(min(255, round(c * 1.16)) for c in (r, g, b)), 255)
            if a >= 160 and r > g * 1.08 and g > b * 1.18 and r > 92
            else (
                *tuple(round(c * (0.982 if i // 128 % 5 == 0 else 1)) for c in fill),
                255,
            )
            for i, (r, g, b, a) in enumerate(canvas.getdata())
        ]
    )
    images[key] = field
    return key


def finish(mesh, mirrored, shift, wood, grain):
    out = Mesh()
    for points, material, uv in mesh.faces:
        if mirrored:
            points = [
                (y + shift / 128, x - shift / 128, z) for x, y, z in reversed(points)
            ]
            uv = list(reversed(uv))
        points = [(x - 0.077, y - 0.077, z) for x, y, z in points]
        if material == wood:
            a, b, c = points[:3]
            dx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
            dy = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
            dz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if dx + dy + 0.81 * dz > 0:
                material = grain
                uv = [
                    (
                        max(0, min(1, (63.5 + 64 * (x - y)) / 127)),
                        max(0, min(1, (223.5 + 32 * (x + y) - 78.383666 * z) / 255)),
                    )
                    for x, y, z in points
                ]
        out.face(points, material, uv)
    return out


def box(mesh, x, y, z, width, depth, height, mat):
    mesh.box(
        x - width / 2, x + width / 2, y - depth / 2, y + depth / 2, z, z + height, mat
    )


def open_pot(mesh, x, y, z, radius, height, mat, soil):
    sides = 10 if radius > 0.080 else 8
    profiles = (
        (radius * 0.78, z - 0.003, mat),
        (radius * 0.98, z + height * 0.81, mat),
        (radius * 1.03, z + height * 0.90, mat),
        (radius * 1.03, z + height, mat),
        (radius * 0.80, z + height, mat),
        (radius * 0.72, z + height - 0.032, soil),
    )
    rows = [
        [
            (x + r * cos(i * 2 * pi / sides), y + r * sin(i * 2 * pi / sides), h)
            for i in range(sides)
        ]
        for r, h, _ in profiles
    ]
    mesh.face(list(reversed(rows[0])), mat)
    for low, high, (_, _, face_material) in zip(rows, rows[1:], profiles[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], face_material)
    mesh.face(rows[-1], soil)
    return z + height - 0.032


def open_box(mesh, x, y, z, width, depth, height, mat, soil):
    box(mesh, x, y, z - 0.004, width, depth, 0.035, mat)
    for direction in (-1, 1):
        box(
            mesh,
            x + direction * (width / 2 - 0.011),
            y,
            z + 0.025,
            0.023,
            depth - 0.005,
            height - 0.025,
            mat,
        )
        box(
            mesh,
            x,
            y + direction * (depth / 2 - 0.010),
            z + 0.023,
            width - 0.019,
            0.022,
            height - 0.026,
            mat,
        )
    box(mesh, x, y, z + 0.011, width - 0.029, depth - 0.027, height - 0.040, soil)
    return z + height - 0.030


def segment_to(mesh, a, b, extra, radius, mat):
    tip = tuple(q + (q - p) * extra for p, q in zip(a, b))
    mesh.segment(a, tip, radius, mat, 4)


def shoots(mesh, x, y, z, width, height, count, leaves, bloom, mats, stem="stem"):
    for i in range(count):
        t = i * 2.399963
        a = (x + width * 0.20 * cos(t), y + width * 0.20 * sin(t), z - 0.022)
        w = width * (0.36 + 0.61 * ((i * 3) % 7) / 6)
        b = (
            x + w * cos(t),
            y + w * sin(t),
            z + height * (0.51 + 0.48 * ((i * 5) % 7) / 6),
        )
        segment_to(mesh, a, b, 0.12, 0.006, mats[stem])
        size = width * (0.39 if bloom else 0.47)
        mesh.ellipsoid(*b, size, size * 0.87, size * 0.76, mats[bloom or leaves], 5, 2)
        if i % 2 == 0:
            middle = tuple(0.58 * v + 0.42 * u for u, v in zip(a, b))
            mesh.ellipsoid(
                *middle, size * 0.93, size * 0.81, size * 0.55, mats[leaves], 4, 2
            )


def plant(
    mesh,
    x,
    y,
    z,
    width,
    height,
    mat,
    leaves,
    mats,
    bloom=None,
    box_width=None,
    crown=0.17,
    count=5,
):
    if box_width:
        base = open_box(
            mesh, x, y, z, width * 2, box_width, height, mats[mat], mats["soil"]
        )
    else:
        base = open_pot(mesh, x, y, z, width, height, mats[mat], mats["soil"])
    if count >= 4:
        mesh.ellipsoid(
            x,
            y,
            base + crown * 0.34,
            width * 0.80,
            (box_width * 0.60 if box_width else width * 0.81),
            crown * 0.50,
            mats[leaves],
            6,
            3,
        )
        for index in range(3):
            angle = index * 2 * pi / 3
            mesh.ellipsoid(
                x + width * 0.46 * cos(angle),
                y + width * 0.52 * sin(angle),
                base + crown * (0.28 + index * 0.10),
                width * 0.60,
                width * 0.58,
                min(width * 0.44, crown * 0.30),
                mats[leaves],
                5,
                2,
            )
    shoots(
        mesh,
        x,
        y,
        base,
        (box_width * 0.54 if box_width else width),
        crown,
        count + (2 if bloom else 1),
        leaves,
        bloom,
        mats,
    )


def spray(mesh, x, y, z, color, trigger, mats):
    mesh.frustum(x, y, z - 0.003, 0.045, 0.054, 0.092, mats[color], 8)
    mesh.frustum(x, y, z + 0.086, 0.054, 0.021, 0.142, mats[color], 8)
    mesh.frustum(x, y, z + 0.225, 0.019, 0.023, 0.046, mats["white"], 6)
    box(mesh, x + 0.025, y, z + 0.256, 0.099, 0.038, 0.039, mats["white"])
    mesh.segment(
        (x + 0.059, y, z + 0.271), (x + 0.075, y, z + 0.219), 0.010, mats[trigger], 5
    )


def jar(mesh, x, y, z, radius, height, lid, mats):
    mesh.frustum(x, y, z - 0.003, radius * 0.96, radius, height, mats["white_blue"], 8)
    mesh.frustum(
        x, y, z + height - 0.014, radius * 1.04, radius * 1.04, 0.037, mats[lid], 8
    )


def jug(mesh, x, y, z, color, mats):
    box(mesh, x, y, z - 0.003, 0.126, 0.160, 0.225, mats[color])
    box(mesh, x + 0.001, y, z + 0.218, 0.094, 0.135, 0.028, mats[color])
    mesh.frustum(x, y - 0.036, z + 0.245, 0.022, 0.022, 0.028, mats["white"], 6)
    handle = (
        (x, y + 0.009, z + 0.221),
        (x, y + 0.016, z + 0.274),
        (x, y + 0.054, z + 0.274),
        (x, y + 0.060, z + 0.220),
    )
    for a, b in zip(handle, handle[1:]):
        segment_to(mesh, a, b, 0.09, 0.011, mats[color])
    box(mesh, x + 0.065, y, z + 0.043, 0.0035, 0.111, 0.134, mats["white_blue"])
    if color != "white":
        corners, _, _ = mesh.faces[-1]
        mesh.faces[-1] = (corners, mats["jug_mark"], [(0, 1), (1, 1), (1, 0), (0, 0)])


def carton(mesh, x, y, z, width, depth, height, mats):
    box(mesh, x, y, z - 0.003, width, depth, height, mats["cardboard"])
    box(
        mesh,
        x,
        y,
        z + height - 0.004,
        width * 0.27,
        depth + 0.001,
        0.006,
        mats["powder"],
    )


def water_can(mesh, x, y, z, mats):
    color = mats["blue_dark"]
    profile = ((0.093,0,color),(0.110,0.208,color),(0.086,0.234,mats["blue"]),
               (0.048,0.234,mats["blue"]),(0.042,0.194,mats["dark"]))
    rings = [[(x+radius*cos(i*pi/6), y+radius*sin(i*pi/6),z+h)
              for i in range(12)] for radius,h,_ in profile]
    mesh.face(rings[0][::-1],color)
    for index,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for i in range(12):
            j = (i+1)%12
            mesh.face((lower[i],lower[j],upper[j],upper[i]),profile[index+1][2])
    mesh.face(rings[-1],mats["dark"])
    handle = ((0,0.071,0.074),(0,0.122,0.076),(0,0.158,0.122),
              (0,0.160,0.211),(0,0.129,0.249),(0,0.073,0.227))
    for a,b in zip(handle,handle[1:]):
        mesh.segment(
            (x + a[0], y + a[1], z + a[2]),
            (x + b[0], y + b[1], z + b[2]),
            0.020,
            color,
            5,
        )
    start = (x + 0.024, y - 0.086, z + 0.070)
    tip = (x + 0.045, y - 0.218, z + 0.239)
    mesh.segment(start, tip, 0.027, color, 8)
    mesh.segment(
        (tip[0] - 0.008, tip[1] + 0.012, tip[2] - 0.014),
        (tip[0] + 0.016, tip[1] - 0.014, tip[2] + 0.019),
        0.040,
        mats["blue"],
        8,
    )
    for a, b in zip(
        ((0, -0.068, 0.215), (0, -0.038, 0.309), (0, 0.029, 0.327)),
        ((0, -0.038, 0.309), (0, 0.029, 0.327), (0, 0.078, 0.218)),
    ):
        mesh.segment(
            (x + a[0], y + a[1], z + a[2]),
            (x + b[0], y + b[1], z + b[2]),
            0.013,
            mats["blue"],
            6,
        )


def shelves(mesh, family, mats):
    levels = BOARDS[family]
    y0, y1 = (-0.274, 0.438)
    w = 0.484
    cy = (y0 + y1) / 2
    cx = -0.201
    if family == "roses":
        w = 0.451
    for top in levels:
        box(
            mesh,
            cx,
            cy,
            0 if top == levels[0] else top - 0.054,
            w,
            y1 - y0,
            top if top == levels[0] else 0.054,
            mats["wood"],
        )
    for y in (y0 + 0.043, y1 - 0.043):
        for x in (cx - 0.166, cx + 0.167) if family != "roses" else (cx - 0.176,):
            box(mesh, x, y, 0.047, 0.057, 0.056, levels[-1] - 0.078, mats["frame"])


def bonsai(mesh, x, y, z, mats):
    base = open_box(mesh, x, y, z, 0.193, 0.249, 0.109, mats["dark"], mats["soil"])
    root = (x, y, base - 0.018)
    fork = (x - 0.009, y + 0.020, base + 0.111)
    mesh.segment(
        root, (x - 0.008, y + 0.020, base + 0.135), 0.018, mats["cardboard"], 5
    )
    for i, (dx, dy, dz) in enumerate(
        (
            (-0.013, -0.092, 0.14),
            (0.061, 0.051, 0.21),
            (-0.052, 0.095, 0.155),
            (0.026, -0.040, 0.24),
        )
    ):
        end = (x + dx, y + dy, base + dz)
        segment_to(mesh, fork, end, 0.14, 0.009, mats["cardboard"])
        for j in range(3):
            angle = i*2.4 + j*2.1
            tip = (end[0]+0.052*cos(angle),end[1]+0.056*sin(angle),end[2]+0.018*j)
            mesh.segment(end,tip,0.006,mats["cardboard"],3)
            mesh.ellipsoid(*tip,0.047,0.050,0.033,mats["leaf"],5,2)


def fern(mesh, x, y, z, mats):
    base = open_pot(mesh, x, y, z, 0.095, 0.239, mats["white"], mats["soil"])
    stem = mats["stem"]
    mesh.segment(
        (x, y, base - 0.023), (x + 0.028, y + 0.009, base + 0.473), 0.010, stem, 5
    )
    for i in range(6):
        h = base + 0.087 + i * 0.067
        start = (x + 0.028 * (h - base) / 0.473, y + 0.009 * (h - base) / 0.473, h)
        spread = 0.125 - 0.009 * i
        for j in range(2):
            angle = i * 1.65 + j * pi
            root = (start[0], start[1], start[2] + j * 0.0023)
            b = (
                start[0] + spread * cos(angle),
                start[1] + spread * sin(angle),
                h - 0.027,
            )
            segment_to(mesh, root, b, 0.07, 0.004, stem)
            middle = tuple(a * 0.52 + c * 0.48 for a, c in zip(start, b))
            mesh.ellipsoid(*middle, 0.053, 0.060, 0.025, mats["leaf"], 4, 2)
            mesh.ellipsoid(*b, 0.028, 0.031, 0.017, mats["leaf"], 4, 2)


def stock(mesh, family, mats):
    z = BOARDS[family][0]
    top = BOARDS[family][-1]
    cx = -0.184
    if family == "flowers":
        plant(
            mesh,
            cx,
            0.244,
            z,
            0.135,
            0.145,
            "cream",
            "leaf",
            mats,
            box_width=0.248,
            crown=0.148,
            count=4,
        )
        plant(
            mesh,
            cx,
            -0.108,
            z,
            0.079,
            0.139,
            "white",
            "leaf",
            mats,
            "yellow",
            crown=0.152,
            count=4,
        )
        plant(
            mesh,
            cx,
            0.249,
            0.503,
            0.122,
            0.155,
            "dark",
            "leaf",
            mats,
            "blue_bloom",
            0.232,
            0.130,
            4,
        )
        plant(
            mesh,
            cx,
            -0.093,
            0.503,
            0.128,
            0.148,
            "cream",
            "leaf",
            mats,
            "ivory",
            0.244,
            0.141,
            4,
        )
        bonsai(mesh, cx, 0.246, top, mats)
        plant(
            mesh,
            cx,
            -0.108,
            top,
            0.069,
            0.141,
            "white",
            "leaf",
            mats,
            "purple",
            crown=0.221,
            count=5,
        )
    elif family == "supplies":
        jar(mesh, cx, 0.275, z, 0.086, 0.276, "blue_dark", mats)
        jar(mesh, cx, 0.061, z, 0.061, 0.222, "teal", mats)
        plant(
            mesh,
            cx,
            -0.116,
            z,
            0.109,
            0.166,
            "cream",
            "leaf",
            mats,
            "ivory",
            0.190,
            0.110,
            4,
        )
        plant(
            mesh,
            cx,
            0.222,
            0.503,
            0.120,
            0.154,
            "dark",
            "leaf",
            mats,
            "blue_bloom",
            0.213,
            0.120,
            4,
        )
        plant(
            mesh,
            cx,
            -0.092,
            0.503,
            0.080,
            0.149,
            "white",
            "leaf",
            mats,
            "purple",
            crown=0.222,
            count=4,
        )
        box(mesh, cx, 0.268, top - 0.003, 0.142, 0.162, 0.076, mats["green"])
        box(mesh, cx, 0.268, top + 0.071, 0.081, 0.101, 0.006, mats["label"])
        open_pot(mesh, cx + 0.108, 0.116, top, 0.072, 0.057, mats["cardboard"], mats["soil"])
        box(mesh,cx-0.027,0.013,top,0.104,0.113,0.17,mats["green"])
        box(mesh,cx-0.027,0.013,top+0.17,0.085,0.095,0.027,mats["green"])
        mesh.frustum(
            cx - 0.027, 0.013, top + 0.194, 0.020, 0.019, 0.049, mats["dark"], 6
        )
        box(mesh, cx + 0.027, 0.012, top + 0.062, 0.008, 0.057, 0.078, mats["label"])
        spray(mesh, cx + 0.051, -0.125, top, "blue", "yellow", mats)
        spray(mesh, cx - 0.087, -0.192, top, "blue", "yellow", mats)
    elif family == "canisters":
        plant(
            mesh,
            cx,
            0.225,
            z,
            0.131,
            0.163,
            "cream",
            "leaf",
            mats,
            "purple",
            0.235,
            0.099,
            4,
        )
        plant(
            mesh,
            cx,
            -0.096,
            z,
            0.079,
            0.145,
            "white",
            "leaf",
            mats,
            crown=0.133,
            count=4,
        )
        plant(
            mesh,
            cx,
            0.213,
            top,
            0.168,
            0.122,
            "white",
            "leaf",
            mats,
            None,
            crown=0.115,
            count=8,
        )
        for y,radius,height,lid in ((-0.061,0.084,0.324,"teal"),(-0.223,0.064,0.264,"blue_dark")):
            mesh.frustum(cx,y,top,radius*0.91,radius,0.018,mats["white_blue"],12)
            mesh.frustum(cx,y,top+0.018,radius,radius,height-0.040,mats["white_blue"],12)
            mesh.frustum(cx,y,top+height-0.022,radius,radius*0.94,0.018,mats["white_blue"],12)
            mesh.frustum(cx,y,top+height-0.004,radius*1.035,radius*1.035,0.028,mats[lid],12)
    elif family == "watering":
        jug(mesh, cx + 0.052, 0.341, z, "blue_dark", mats)
        jug(mesh, cx - 0.046, 0.171, z, "blue", mats)
        plant(
            mesh,
            cx,
            0.017,
            z,
            0.087,
            0.220,
            "white",
            "leaf",
            mats,
            None,
            crown=0.358,
            count=9,
        )
        plant(
            mesh,
            cx,
            -0.158,
            z,
            0.098,
            0.227,
            "cream",
            "leaf",
            mats,
            "yellow",
            0.173,
            0.188,
            4,
        )
        spray(mesh, cx, 0.289, top, "green", "rose", mats)
        spray(mesh, cx, 0.187, top, "blue", "powder", mats)
        water_can(mesh, cx - 0.021, 0.009, top, mats)
        fern(mesh, cx, -0.180, top, mats)
    elif family == "topiary":
        carton(mesh, cx, 0.253, z, 0.201, 0.240, 0.163, mats)
        carton(mesh, cx, 0.047, z, 0.172, 0.162, 0.163, mats)
        carton(mesh, cx, 0.146, z+0.166, 0.141, 0.174, 0.118, mats)
        plant(
            mesh,
            cx,
            -0.123,
            z,
            0.068,
            0.132,
            "white",
            "leaf",
            mats,
            "yellow",
            crown=0.142,
            count=4,
        )
        plant(
            mesh,
            cx,
            0.226,
            top,
            0.160,
            0.148,
            "white",
            "olive",
            mats,
            crown=0.325,
            count=7,
        )
        base = open_pot(mesh,cx+0.044,-0.072,top,0.085,0.142,mats["white"],mats["soil"])
        fork = (cx+0.038,-0.071,base+0.165)
        mesh.segment((cx+0.044,-0.072,base-0.012),fork,0.012,mats["stem"],5)
        for i in range(3):
            angle = i*2.15
            tip = (fork[0]+0.102*cos(angle),fork[1]+0.105*sin(angle),fork[2]+0.09+0.033*i)
            mesh.segment(fork,tip,0.009,mats["stem"],4)
            for j in range(4):
                f = 0.30+j*0.22
                bud = tuple(v+(w-v)*f for v,w in zip(fork,tip))
                mesh.ellipsoid(*bud,0.018,0.022,0.031,mats["red"],5,2)
        jar(mesh, cx - 0.040, -0.220, top, 0.061, 0.219, "powder", mats)
    else:
        rose_crate(mesh, mats)
        plant(
            mesh,
            cx,
            0.241,
            top,
            0.107,
            0.222,
            "white",
            "leaf",
            mats,
            None,
            crown=0.363,
            count=9,
        )
        for i in range(9):
            angle = 2.399963*i
            root = (cx,0.241,top+0.245)
            tip = (cx+0.088*cos(angle),0.241+0.082*sin(angle),top+0.30+0.024*(i%4))
            mesh.segment(root,tip,0.004,mats["stem"],3)
            mesh.ellipsoid(*tip,0.010,0.011,0.014,mats["red"],4,2)
        jug(mesh, cx, 0.009, top, "white", mats)
        spray(mesh, cx, -0.103, top, "green", "rose", mats)
        spray(mesh, cx, -0.192, top, "blue", "yellow", mats)


def rose_crate(mesh, mats):
    cx, cy = -0.161, 0.097
    w, d = 0.392, 0.687
    low, high = 0.068, 0.585
    for side in (-1, 1):
        x = cx + side * (w / 2 - 0.023)
        y = cy + side * (d / 2 - 0.022)
        for i in range(8):
            box(
                mesh,
                x,
                cy - d * 0.435 + i * d * 0.124,
                low,
                0.043,
                0.046,
                high - low,
                mats["wood"],
            )
        for i in range(4):
            box(
                mesh,
                cx - w * 0.394 + i * w * 0.263,
                y,
                low + 0.002,
                0.057,
                0.043,
                high - low - 0.005,
                mats["wood"],
            )
        for z in (0.14, 0.436):
            box(mesh, x, cy, z, 0.058, d, 0.059, mats["wood"])
            box(mesh, cx, y, z + 0.003, w - 0.006, 0.057, 0.052, mats["wood"])
    box(mesh, cx, cy, low, w - 0.056, d - 0.057, 0.476, mats["soil"])
    for i, y in enumerate((-0.118, 0.010, 0.133, 0.249, 0.361)):
        x = cx + (0.116 if i % 2 else 0.043)
        mesh.ellipsoid(x, y, 0.582, 0.105, 0.100, 0.113, mats["leaf"], 5, 3)
        for j in range(3):
            angle = i * 2.4 + j * 2.1
            root = (x - 0.028, y, 0.527)
            tip = (
                x + 0.074 * cos(angle),
                y + 0.068 * sin(angle),
                0.649 + 0.037 * ((i + j) % 3),
            )
            segment_to(mesh, root, tip, 0.10, 0.006, mats["stem"])
            color = mats["rose" if (i + j) % 3 else "red"]
            mesh.ellipsoid(*tip,0.034,0.035,0.027,color,5,2)
            for petal in range(4):
                turn = angle + petal*pi/2
                mesh.ellipsoid(tip[0]+0.025*cos(turn),tip[1]+0.025*sin(turn),
                               tip[2]+0.008+0.006*(petal%2),0.031,0.032,0.021,color,5,2)
            mesh.ellipsoid(tip[0],tip[1],tip[2]+0.026,0.016,0.016,0.016,mats["red"],4,2)



def make(owner, name, props, values, image, images, source_art=None):
    family = MAP[name]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mats = palette(name, canvas, images)
    if family in ("flowers","supplies","canisters","watering","roses"):
        for role in ("wood","leaf","purple","cream","blue_bloom","cardboard"):
            target = RGB[role]
            pixels = [p for p in image.getdata() if p[3]==255
                      and all(abs(p[k]-target[k])<22 for k in range(3))]
            if len(pixels)>=16:
                patch = Image.new("RGBA",(4,4))
                patch.putdata([pixels[i*(len(pixels)-1)//15] for i in range(16)])
                images[mats[role]] = patch
    if family in ("flowers","roses"):
        foliage = [c for c in image.getdata() if c[3]==255 and c[1]>c[0]*1.25
                   and c[1]>c[2]*1.40 and 62<c[1]<137]
        patch = Image.new("RGBA",(4,4))
        patch.putdata([foliage[i*(len(foliage)-1)//15] for i in range(16)])
        images[mats["leaf"]] = patch
    if family == "canisters":
        top_pixels = image.crop((0,0,image.width,image.height//2)).getdata()
        greens = [p for p in top_pixels if p[3]==255 and p[1]>p[0]*1.12
                  and p[1]>p[2]*1.20 and 59<p[1]<147]
        patch = Image.new("RGBA",(8,8))
        patch.putdata([greens[i*(len(greens)-1)//63] for i in range(64)])
        images[mats["leaf"]] = patch
        cream = [c for c in image.getdata() if c[3]==255 and 202<=c[0]<=222 and 178<=c[1]<=202
                 and 145<=c[2]<=173 and 15<=c[0]-c[1]<=32]
        if cream:
            base = tuple(round(median(c[k] for c in cream)) for k in range(3))
            images[mats["cream"]] = Image.new("RGBA",(4,4),base+(255,))
    mesh = Mesh()
    shelves(mesh, family, mats)
    stock(mesh, family, mats)
    grain = silhouette_texture(canvas, images, name, mats)
    return (
        finish(
            mesh,
            props["Facing"] == "S",
            -2 if family != "watering" else 0,
            mats["wood"],
            grain,
        ),
        f"Wooden garden display with the original {family} arrangement on supported shelves",
    )
