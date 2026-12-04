"""Source-shaped wall bath shelf, product bottles and paired hanging towels."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_furniture02_14", "robin_furniture02_15")
PREFIX = "estate_bath_wall_shelves_"
K = 78.383666
EXPECTED = {
    "robin_furniture02_14": (
        "66fb43c9e3263121606f3b9fd30d8f680deaac128b08d750634ac34b216a33f1",
        (386, 0, 121, 142, 5, 83, 128, 256),
        "E",
    ),
    "robin_furniture02_15": (
        "8c0f293cccc30852a7e8a75effc1245c180f0458d602f562e3445b69f913e35c",
        (258, 130, 121, 142, 0, 83, 128, 256),
        "S",
    ),
}
PROPERTIES = {
    "robin_furniture02_14": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "High",
        "CustomName": "Shelves",
        "Facing": "E",
        "GroupName": "Ro-Miku MB-WS",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "20",
        "attachedW": "",
        "container": "shelves",
    },
    "robin_furniture02_15": {
        "BlocksPlacement": "",
        "ContainerCapacity": "20",
        "ContainerPosition": "High",
        "CustomName": "Shelves",
        "Facing": "S",
        "GroupName": "Ro-Miku MB-WS",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "20",
        "attachedS": "",
        "container": "shelves",
    },
}

RGB = {
    "wood": (185, 150, 106),
    "wood_lit": (191, 156, 111),
    "wood_dark": (87, 55, 28),
    "cream": (185, 177, 171),
    "cream_light": (236, 226, 216),
    "cream_shadow": (159, 153, 147),
    "towel_blue": (151, 177, 183),
    "towel_blue_light": (197, 236, 245),
    "towel_blue_shadow": (131, 152, 157),
    "bottle_ice": (197, 236, 245),
    "bottle_ice_shadow": (151, 177, 183),
    "green_bottle": (142, 200, 116),
    "aqua": (115, 199, 200),
    "aqua_light": (174, 211, 210),
    "purple": (135, 51, 108),
    "pink": (200, 115, 135),
    "pink_light": (207, 149, 163),
    "dark": (37, 29, 41),
    "gold": (188, 153, 108),
    "label_pale": (222, 211, 201),
    "label_lavender": (149, 132, 187),
    "label_teal": (48, 155, 124),
    "label_yellow": (185, 157, 52),
    "ice_print": (204, 201, 215),
    "turquoise_print": (202, 226, 211),
    "plum_print": (209, 181, 117),
    "cap": (41, 62, 63),
}
MATNAMES = tuple(RGB)


def materials_for(name, source_art, images):
    digest, values, facing = EXPECTED[name]
    actual, crop = source_art[name]
    if tuple(actual) != values:
        raise ValueError("Approved atlas values changed: " + name)
    if (
        hashlib.sha256(
            json.dumps(list(values[2:])).encode() + crop.convert("RGBa").tobytes()
        ).hexdigest()
        != digest
    ):
        raise ValueError("Approved source hash changed: " + name)
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    for material, rgb in RGB.items():
        key = PREFIX + name.rsplit("_", 1)[1] + "_" + material
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    # Use the south-facing artwork as the common donor; east shows the mirrored layout.
    values, crop = source_art[NAMES[1]]
    donor = Image.new("RGBA", (128, 256))
    donor.alpha_composite(crop, tuple(values[4:6]))
    keys = {
        material: PREFIX + name.rsplit("_", 1)[1] + "_" + material
        for material in MATNAMES
    }
    for material, box in {
        "ice_print": (61, 96, 66, 104),
        "turquoise_print": (91, 106, 95, 121),
        "plum_print": (101, 111, 104, 124),
        "wood": (114, 126, 118, 128),
        "wood_lit": (106, 130, 110, 132),
    }.items():
        images[keys[material]] = donor.crop(box).convert("RGB").convert("RGBA")
    for material in ("wood", "wood_lit"):
        field = images[keys[material]]
        accepted = [
            color
            for color in field.getdata()
            if color[0] > color[1] + 12 and color[1] > color[2] + 12
        ]
        if not accepted:
            accepted = [donor.getpixel((54, 106)), donor.getpixel((56, 107))]
        for y in range(field.height):
            for x in range(field.width):
                color = field.getpixel((x, y))
                if color not in accepted:
                    field.putpixel((x, y), accepted[(x + y) % len(accepted)])
    for material, quad in (
        ("cream", (56, 128, 56, 155, 70, 163, 70, 135)),
        ("towel_blue", (77, 138, 77, 166, 98, 177, 98, 148)),
    ):
        images[keys[material]] = (
            donor.transform(
                (32, 48), Image.Transform.QUAD, quad, Image.Resampling.BILINEAR
            )
            .convert("RGB")
            .convert("RGBA")
        )
    return {
        material: PREFIX + name.rsplit("_", 1)[1] + "_" + material
        for material in MATNAMES
    }


def add_box(mesh, x0, x1, y0, y1, z0, z1, material, top=None, front=None, back=None):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, key in [
        ([a, d, c, b], material),
        ([e, f, g, h], top or material),
        ([a, b, f, e], back or material),
        ([d, h, g, c], front or material),
        ([a, e, h, d], material),
        ([b, c, g, f], material),
    ]:
        mesh.face(points, key)


def cylinder_x(mesh, x0, x1, y, z, radius, material, sides=8):
    a = [
        (
            x0,
            y + radius * math.cos(i * math.tau / sides),
            z + radius * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    b = [(x1, p[1], p[2]) for p in a]
    mesh.face(list(reversed(a)), material)
    mesh.face(b, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([a[i], a[j], b[j], b[i]], material)


def roundrect(x, y, z, width, depth, corner):
    hx = width / 2
    hy = depth / 2
    c = min(corner, hx * 0.46, hy * 0.46)
    return [
        (x - hx + c, y - hy, z),
        (x + hx - c, y - hy, z),
        (x + hx, y - hy + c, z),
        (x + hx, y + hy - c, z),
        (x + hx - c, y + hy, z),
        (x - hx + c, y + hy, z),
        (x - hx, y + hy - c, z),
        (x - hx, y - hy + c, z),
    ]


def bottle(
    mesh,
    x,
    y,
    zbase,
    width,
    depth,
    height,
    body,
    cap="cap",
    label=None,
):
    """Closed square-shouldered bottle with an actual front label and closure."""
    shoulder = min(0.10, height * 0.22)
    neckw = width * 0.43
    neckd = depth * 0.5
    cap_height = min(0.055, height * 0.15) if cap else 0
    top = zbase + height
    neck_z = top - cap_height
    rings = [
        (zbase, width * 0.90, depth * 0.88),
        (zbase + 0.025, width, depth),
        (neck_z - shoulder, width, depth),
        (neck_z - shoulder * 0.35, width * 0.72, depth * 0.70),
        (neck_z, neckw, neckd),
    ]
    mesh.face(
        list(
            reversed(
                roundrect(x, y, rings[0][0], rings[0][1], rings[0][2], width * 0.12)
            )
        ),
        body,
    )
    ring_points = [roundrect(x, y, z, w, d, width * 0.12) for z, w, d in rings]
    for level, (ra, rb) in enumerate(zip(ring_points, ring_points[1:])):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([ra[i], ra[j], rb[j], rb[i]], body)
    if cap:
        cap_top = roundrect(x, y, top, neckw * 1.12, neckd * 1.12, width * 0.07)
        for i in range(8):
            j = (i + 1) % 8
            mesh.face(
                [ring_points[-1][i], ring_points[-1][j], cap_top[j], cap_top[i]], cap
            )
        mesh.face(cap_top, cap)
    else:
        mesh.face(ring_points[-1], body)
    if label:
        label_h = height * (0.33 if label == "ice_print" else 0.56)
        label_w = width * 0.78
        label_z = zbase + height * 0.39
        front_y = y + depth * 0.50
        panel = [
            (x - label_w / 2, front_y + 0.001, label_z - label_h / 2),
            (x - label_w / 2, front_y + 0.001, label_z + label_h / 2),
            (x + label_w / 2, front_y + 0.001, label_z + label_h / 2),
            (x + label_w / 2, front_y + 0.001, label_z - label_h / 2),
        ]
        mesh.face(panel, label, [(0, 1), (0, 0), (1, 0), (1, 1)])


def package(mesh, x, y, zbase, width, depth, height):
    add_box(
        mesh,
        x - width / 2,
        x + width / 2,
        y - depth / 2,
        y + depth / 2,
        zbase,
        zbase + height,
        "dark",
        top="dark",
        front="dark",
    )
    fy = y + depth / 2
    # Gold printed border, corner marks and a central label stay on the physical box face.
    add_box(
        mesh,
        x - width * 0.40,
        x - width * 0.33,
        fy,
        fy + 0.003,
        zbase + height * 0.18,
        zbase + height * 0.78,
        "gold",
    )
    add_box(
        mesh,
        x + width * 0.33,
        x + width * 0.40,
        fy,
        fy + 0.003,
        zbase + height * 0.18,
        zbase + height * 0.78,
        "gold",
    )
    add_box(
        mesh,
        x - width * 0.32,
        x + width * 0.32,
        fy,
        fy + 0.003,
        zbase + height * 0.70,
        zbase + height * 0.77,
        "gold",
    )
    add_box(
        mesh,
        x - width * 0.25,
        x + width * 0.25,
        fy,
        fy + 0.003,
        zbase + height * 0.25,
        zbase + height * 0.33,
        "gold",
    )


def towel(
    mesh, x0, x1, yfront, yback, ztop, zbottom, base, light, shadow, fold_phase=0
):
    """Closed, pleated cloth sheet with front/back skins and a folded hem."""
    nx, nz = 9, 7
    center = (x0 + x1) / 2
    width = x1 - x0
    front = []
    back = []
    for j in range(nz + 1):
        t = j / nz
        rowf = []
        rowb = []
        for i in range(nx + 1):
            u = i / nx
            fold = math.cos((i * 0.85 + fold_phase) * math.pi * 2)
            taper = 1 - 0.055 * t + 0.012 * math.sin(i * 1.7 + fold_phase) * t
            x = center + (u - 0.5) * width * taper
            z = ztop * (1 - t) + zbottom * t
            wav = 0.014 * fold * (0.27 + 0.73 * t) + 0.004 * math.sin(
                t * math.pi * 2 + fold_phase
            )
            opening = min(1, t * 7.5)
            front_edge = yback + (yfront - yback) * opening
            lower = z - 0.018 * math.sin(math.pi * u * 1.52) * t
            rowf.append((x, front_edge + wav, lower))
            rowb.append(
                (x, front_edge - 0.024 - 0.022 * (1 - opening) + wav * 0.61, lower)
            )
        front.append(rowf)
        back.append(rowb)
    for j in range(nz):
        for i in range(nx):
            u0, u1 = i / nx, (i + 1) / nx
            v0, v1 = j / nz, (j + 1) / nz
            mesh.face(
                [front[j][i], front[j][i + 1], front[j + 1][i + 1], front[j + 1][i]],
                base,
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
            )
            mesh.face(
                [back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1]],
                base,
                [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
            )
    # Sewn perimeter and a double-thickness hem.
    for i in range(nx):
        mesh.face([front[0][i], back[0][i], back[0][i + 1], front[0][i + 1]], light)
        hem = shadow if i in (0, nx - 1) or i % 3 == 0 else light
        mesh.face([front[-1][i], front[-1][i + 1], back[-1][i + 1], back[-1][i]], hem)
    for j in range(nz):
        mesh.face([front[j][0], front[j + 1][0], back[j + 1][0], back[j][0]], shadow)
        mesh.face(
            [front[j][-1], back[j][-1], back[j + 1][-1], front[j + 1][-1]], shadow
        )


def build_south():
    mesh = Mesh()
    x0, x1 = -0.514, 0.37
    ywall = -0.5
    yfront = -0.31
    ztop = 0.95
    zbottom = 0.91
    # One thick timber shelf; shaded face groups preserve the pixel-art edge bands.
    add_box(
        mesh,
        x0,
        x1,
        ywall,
        yfront,
        zbottom,
        ztop,
        "wood_dark",
        top="wood",
        front="wood_lit",
        back="wood_dark",
    )
    # Flush wall plates, end uprights and the supported towel rail.
    for x in (x0 + 0.035, x1 - 0.035):
        add_box(
            mesh,
            x - 0.018,
            x + 0.018,
            ywall,
            ywall + 0.024,
            0.83,
            0.92,
            "wood_dark",
            front="wood",
        )
        add_box(
            mesh,
            x - 0.015,
            x + 0.015,
            ywall,
            -0.37,
            0.845,
            0.865,
            "wood_dark",
            front="wood_lit",
        )
    cylinder_x(mesh, x0 + 0.035, x1 - 0.035, -0.37, 0.85, 0.012, "wood", 10)
    # Source-visible folded towels: white on the viewer-left and pale blue on right.
    towel(
        mesh,
        -0.375,
        -0.105,
        -0.265,
        -0.352,
        0.872,
        0.53,
        "cream",
        "cream_light",
        "cream_shadow",
        0.22,
    )
    towel(
        mesh,
        -0.085,
        0.255,
        -0.265,
        -0.352,
        0.872,
        0.59,
        "towel_blue",
        "towel_blue_light",
        "towel_blue_shadow",
        0.67,
    )
    # Three tall bath containers on the left.
    bottle(
        mesh,
        -0.375,
        -0.420,
        0.95,
        0.105,
        0.085,
        0.50,
        "bottle_ice",
        label="ice_print",
    )
    bottle(
        mesh,
        -0.265,
        -0.424,
        0.95,
        0.105,
        0.085,
        0.48,
        "bottle_ice",
        label="ice_print",
    )
    bottle(mesh, -0.165, -0.432, 0.95, 0.085, 0.075, 0.42, "green_bottle", label=None)
    # Dark gold-trim product, teal pump, plum bottle and small pink tube.
    package(mesh, -0.035, -0.425, 0.95, 0.13, 0.095, 0.40)
    bottle(
        mesh,
        0.090,
        -0.420,
        0.95,
        0.098,
        0.088,
        0.44,
        "aqua",
        "cap",
        label="turquoise_print",
    )
    # A real pump stem and forward nozzle rise from the aqua bottle neck.
    cylinder_x(mesh, 0.071, 0.118, -0.420, 1.396, 0.011, "aqua", 8)
    add_box(mesh, 0.105, 0.145, -0.428, -0.408, 1.400, 1.426, "aqua")
    bottle(
        mesh,
        0.220,
        -0.416,
        0.95,
        0.105,
        0.09,
        0.43,
        "purple",
        "cap",
        label="plum_print",
    )
    bottle(
        mesh, 0.335, -0.414, 0.95, 0.070, 0.067, 0.23, "pink", "pink_light", label=None
    )
    return mesh


def orient_east(mesh):
    """Turn the shelf onto its west wall and reverse the source-facing layout."""
    result = Mesh()
    for points, mat, uv in mesh.faces:
        mapped = [(y, x + 0.047, z) for x, y, z in points]
        # (x,y)->(y,x) is a reflection; reverse winding to retain outward faces.
        result.face(list(reversed(mapped)), mat, list(reversed(uv)))
    return result


def materialize(mesh, mats):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(points, mats[material], uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both original facings are required")
    if props != PROPERTIES[name]:
        raise ValueError("Source properties changed: " + name)
    if tuple(values) != EXPECTED[name][1]:
        raise ValueError("Approved atlas values changed: " + name)
    mats = materials_for(name, source_art, images)
    mesh = build_south()

    def height(z):
        if z > 0.95:
            return 1.14 + (z - 0.95) * 0.64
        if z >= 0.85:
            return 0.952 + (z - 0.85) * 1.88
        return 0.952 + (z - 0.85) * 1.46

    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = ([(x, y, height(z)) for x, y, z in points], material, uv)

    if EXPECTED[name][2] == "E":
        mesh = orient_east(mesh)
    mesh = materialize(mesh, mats)
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded: " + str(mesh.triangles()))
    description = "Wall-contact bath shelf with actual folded white/blue towels, seven source-colored bottle/carton forms and front labels; source facing reverses the shelf layout"
    return mesh, description
