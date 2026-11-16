"""Thin wall screens, a tilted bar mount and a wood-cased CRT with rear lobes."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv
from raccoon_kitchen_tables import top_texture
from raccoon_seafood import plane


def palette(images):
    return {
        key: material(images, "raccoon_tv_" + key, color)
        for key, color in {
            "black": (20, 21, 19),
            "screen": (13, 13, 11),
            "frame": (55, 57, 53),
            "silver": (165, 169, 159),
            "back": (71, 75, 76),
            "crt_back": (37, 41, 42),
            "rib": (34, 40, 44),
            "chrome": (194, 197, 185),
            "white": (210, 211, 195),
            "red": (145, 34, 23),
            "vent": (11, 13, 13),
        }.items()
    }


def reference(source_art, index):
    values, pixels = source_art[f"shisan_tv_{index}"]
    image = Image.new("RGBA", (128, 256))
    image.alpha_composite(pixels, (values[4], values[5]))
    return image


def rear_lobe(mesh, x0, x1, z0, z1, back_y, color):
    front = [(x0, -0.258, z0), (x0, -0.258, z1), (x1, -0.258, z1), (x1, -0.258, z0)]
    back = [
        (x0 + 0.055, back_y, z0 + 0.025),
        (x0 + 0.055, back_y, z1 - 0.115),
        (x1 - 0.055, back_y, z1 - 0.115),
        (x1 - 0.055, back_y, z0 + 0.025),
    ]
    mesh.face(front, color)
    mesh.face(back[::-1], color)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[i], back[i], back[j], front[j]], color)


def crt(props, images, source_art, c):
    mesh = Mesh()
    source = reference(source_art, 4)
    wood = "raccoon_crt_woodgrain"
    if wood not in images:
        top_texture(
            images, wood, source, -0.508, 0.461, -0.258, 0.039, 0.625, (119, 77, 40)
        )
        images[wood] = (
            images[wood]
            .crop((12, 12, 116, 52))
            .resize((96, 48), Image.Resampling.BICUBIC)
        )
    mesh.box(-0.508, 0.461, -0.258, 0.039, 0, 0.625, wood)
    planar_uv(mesh, wood, 0)
    rear_lobe(mesh, -0.45, 0, 0.025, 0.555, -0.54, c["crt_back"])
    rear_lobe(mesh, 0.025, 0.435, 0.025, 0.555, -0.47, c["crt_back"])
    for x in (-0.509, 0.462):
        sign = 1 if x > 0 else -1
        p = [(x, -0.225, 0.42), (x, -0.225, 0.49), (x, -0.065, 0.49), (x, -0.065, 0.42)]
        if sign > 0:
            p.reverse()
        mesh.face(p, c["frame"])
        p = [
            (x + sign * 0.001, -0.215, 0.431),
            (x + sign * 0.001, -0.215, 0.479),
            (x + sign * 0.001, -0.075, 0.479),
            (x + sign * 0.001, -0.075, 0.431),
        ]
        if sign > 0:
            p.reverse()
        mesh.face(p, c["black"])
    mesh.box(-0.488, 0.441, 0.0395, 0.048, 0.018, 0.607, c["chrome"])
    mesh.box(-0.476, 0.216, 0.048, 0.052, 0.032, 0.59, c["black"])
    screen = Mesh()
    key = "raccoon_crt_front_reference"
    if key not in images:
        opaque = Image.new("RGBA", source.size, (27, 25, 16, 255))
        opaque.alpha_composite(source)
        images[key] = opaque
    for row in range(6):
        for col in range(8):
            points = []
            uv = []
            for a, b in (
                (col, row),
                (col, row + 1),
                (col + 1, row + 1),
                (col + 1, row),
            ):
                u = a / 8
                v = b / 6
                x = -0.455 + u * 0.65
                z = 0.055 + v * 0.515
                y = (
                    0.053
                    + 0.036 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.7
                )
                points.append((x, y, z))
                uv.append(
                    (
                        (64 * (x - y) + 64) / 128,
                        (224 + 32 * (x + y) - 78.383666 * z) / 256,
                    )
                )
            screen.face(points, key, uv)
    mesh.add(screen)
    plane(
        mesh,
        [
            (0.23, 0.050, 0.035),
            (0.23, 0.050, 0.59),
            (0.429, 0.050, 0.59),
            (0.429, 0.050, 0.035),
        ],
        source,
        images,
        "raccoon_crt_controls",
        base=(170, 174, 163),
    )
    for z in (0.49, 0.39):
        mesh.segment((0.326, 0.050, z), (0.326, 0.066, z), 0.029, c["white"], 12)
        mesh.segment((0.326, 0.066, z), (0.326, 0.069, z), 0.015, c["silver"], 10)
    for z in (0.09, 0.145, 0.20):
        mesh.box(0.34, 0.405, 0.052, 0.059, z, z + 0.015, c["white"])
    result = orient(mesh, props)
    if props.get("Facing") == "E":
        result = result.transformed(dx=0.0625, dy=-0.0625)
    return result


def luxury(props, images, c):
    mesh = Mesh()
    mesh.box(-1.31, 0.49, -0.49, -0.45, 0.83, 1.79, c["frame"])
    mesh.box(-1.278, 0.458, -0.450, -0.447, 0.864, 1.755, c["screen"])
    mesh.box(-0.44, -0.38, -0.446, -0.444, 0.842, 0.850, c["white"])
    mesh.box(-0.76, -0.06, -0.507, -0.491, 1.08, 1.55, c["back"])
    for i in range(12):
        x = -0.70 + i * 0.05
        mesh.face(
            [
                (x, -0.508, 1.18),
                (x + 0.025, -0.508, 1.18),
                (x + 0.025, -0.508, 1.43),
                (x, -0.508, 1.43),
            ],
            c["vent"],
        )
    result = orient(mesh, props)
    if props.get("Facing") == "E":
        result = result.transformed(dy=-0.77)
    return result


def panel_outline(width, height, y, corner=0.04):
    w, h = width / 2, height / 2
    return [
        (x, y, z)
        for x, z in (
            (-w + corner, -h),
            (-w, -h + corner),
            (-w, h - corner),
            (-w + corner, h),
            (w - corner, h),
            (w, h - corner),
            (w, -h + corner),
            (w - corner, -h),
        )
    ]


def panel_shell(mesh, c, images, source_art):
    rings = [
        panel_outline(w, h, y)
        for w, h, y in ((1.58, 0.54, 0.055), (1.62, 0.58, 0), (1.58, 0.54, -0.075))
    ]
    mesh.face(rings[0], c["frame"])
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([a[i], b[i], b[j], a[j]], c["back"])
    key = "raccoon_bar_tv_back_reference"
    if key not in images:
        pixels = reference(source_art, 72)
        base = Image.new("RGBA", pixels.size, (71, 75, 76, 255))
        base.alpha_composite(pixels)
        ImageDraw.Draw(base).rectangle((32, 66, 71, 98), fill=(71, 75, 76, 255))
        images[key] = base
    points = rings[-1][::-1]
    uv = []
    angle = math.radians(-24)
    for x, y, z in points:
        xx = -x * 0.94 - 0.18
        yy = -(0.20 + y * math.cos(angle) - z * math.sin(angle))
        zz = 1.78 + y * math.sin(angle) + z * math.cos(angle)
        uv.append(
            ((64 * (xx - yy) + 64) / 128, (224 + 32 * (xx + yy) - 78.383666 * zz) / 256)
        )
    mesh.face(points, key, uv)
    mesh.face(panel_outline(1.50, 0.48, 0.068, 0.028), c["screen"])


def bar(props, images, source_art, c):
    panel = Mesh()
    panel_shell(panel, c, images, source_art)
    for x in (-0.75, 0.75):
        for z in (-0.23, 0.23):
            panel.segment((x, -0.074, z), (x, -0.090, z + 0.002), 0.018, c["silver"], 8)
    for side in (-1, 1):
        points = [
            (side * 0.78, -0.086, 0.25),
            (side * 0.60, -0.087, -0.12),
            (side * 0.12, -0.087, -0.13),
            (side * 0.05, -0.087, -0.25),
        ]
        for a, b in zip(points, points[1:]):
            panel.segment(a, b, 0.010, c["rib"], 6)
        panel.segment(
            (side * 0.78, -0.087, -0.25),
            (side * 0.25, -0.087, -0.02),
            0.012,
            c["rib"],
            6,
        )
    panel.box(-0.14, 0.14, -0.112, -0.077, -0.10, 0.12, c["back"])
    angle = math.radians(-24)
    mesh = Mesh()
    facing = props.get("Facing", "S")
    cx = {"S": -0.18, "E": 0.16, "N": 0.18, "W": -0.25}[facing]
    cy = 0.20 if facing in ("N", "W") else -0.20
    for points, mat, uv in panel.faces:
        mesh.face(
            [
                (
                    x * 0.94 + cx,
                    cy + y * math.cos(angle) - z * math.sin(angle),
                    1.80 + y * math.sin(angle) + z * math.cos(angle),
                )
                for x, y, z in points
            ],
            mat,
            uv,
        )
    mesh.box(
        -0.34, 0.31 if facing == "S" else 0.26, -0.495, -0.475, 1.10, 1.85, c["back"]
    )
    pivot = {"S": -0.04, "E": 0.11, "N": -0.22, "W": 0.22}[facing]
    mesh.segment((pivot, -0.47, 2.04), (cx, cy - 0.08, 1.92), 0.035, c["back"], 10)
    mesh.ellipsoid(pivot, -0.47, 2.04, 0.045, 0.045, 0.060, c["back"], 12, 4)
    mesh.segment((pivot, -0.47, 1.73), (pivot, -0.47, 2.08), 0.036, c["back"], 10)
    mesh.segment(
        (pivot - 0.06, -0.47, 2.04), (pivot + 0.06, -0.47, 2.04), 0.023, c["silver"], 8
    )
    for x in (-0.29, 0.21):
        for z in (1.17, 1.79):
            mesh.segment((x, -0.474, z), (x, -0.470, z), 0.012, c["black"], 6)
    for j in range(12):
        a = j * math.pi / 12
        b = (j + 1) * math.pi / 12
        mesh.segment(
            (-0.11 + 0.08 * math.cos(a), -0.46, 1.42 - 0.20 * math.sin(a)),
            (-0.11 + 0.08 * math.cos(b), -0.46, 1.42 - 0.20 * math.sin(b)),
            0.009,
            c["red"],
            6,
        )
    result = orient(mesh, props)
    if facing == "E":
        result = result.transformed(dy=-0.03)
    if facing == "N":
        result = result.transformed(dz=-0.02)
    if facing == "W":
        result = result.transformed(dy=0.06)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_tv_{i}" for i in (0, 1, 2, 3, 4, 5, 6, 7, 72, 73)
    }:
        return None
    if source_art is None:
        raise ValueError("TV models require the source variants")
    index = int(name.rsplit("_", 1)[1])
    c = palette(images)
    if 4 <= index <= 7:
        return (
            crt(props, images, source_art, c),
            "Raccoon reference wood CRT with curved screen controls handles and separate rear lobes",
        )
    if index in (0, 1):
        return (
            luxury(props, images, c),
            "Raccoon reference thin luxury wall screen with rear housing",
        )
    return (
        bar(props, images, source_art, c),
        "Raccoon reference tilted bar TV with reinforced back pivot bracket and cable loop",
    )
