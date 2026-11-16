"""Whole marble-loop and draped printed dining tables, partitioned once per grid."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_bedroom import planar_uv
from rocco_bathroom import connect, superellipse
from raccoon_kitchen import wood
from authored_models import project_front


def assembly_art(source_art, indices):
    image = Image.new("RGBA", (256, 320))
    for grid, index in enumerate(indices):
        values, pixels = source_art[f"shisan_kitchen_{index}"]
        image.alpha_composite(pixels, (values[4] + grid * 64, values[5] + grid * 32))
    return image


def top_texture(images, key, source, x0, x1, y0, y1, z, base=(212, 214, 208)):
    if key in images:
        return key
    width, height = 128, 64
    dx, dy = (x1 - x0) / width, (y1 - y0) / height
    texture = source.transform(
        (width, height),
        Image.Transform.AFFINE,
        (
            64 * dx,
            -64 * dy,
            64 * (x0 - y0) + 64,
            32 * dx,
            32 * dy,
            224 + 32 * (x0 + y0) - 78.383666 * z,
        ),
        Image.Resampling.BICUBIC,
    )
    opaque = Image.new("RGBA", texture.size, base + (255,))
    opaque.alpha_composite(texture)
    images[key] = opaque
    return key


def loop_support(mesh, x, steel):
    points = [
        (-0.325, 0.78),
        (-0.30, 0.045),
        (-0.26, 0.018),
        (0.26, 0.018),
        (0.30, 0.045),
        (0.325, 0.78),
    ]
    rings = []
    for i, (y, z) in enumerate(points):
        before = points[max(0, i - 1)]
        after = points[min(len(points) - 1, i + 1)]
        ty, tz = after[0] - before[0], after[1] - before[1]
        length = math.hypot(ty, tz)
        ny, nz = -tz / length, ty / length
        rings.append(
            [
                (x - 0.018, y + ny * 0.018, z + nz * 0.018),
                (x + 0.018, y + ny * 0.018, z + nz * 0.018),
                (x + 0.018, y - ny * 0.018, z - nz * 0.018),
                (x - 0.018, y - ny * 0.018, z - nz * 0.018),
            ]
        )
    mesh.face(rings[0][::-1], steel)
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, steel)
    mesh.face(rings[-1], steel)


def marble_table(props, images, source_art):
    mesh = Mesh()
    source = assembly_art(source_art, (0, 1))
    marble = top_texture(
        images, "raccoon_kitchen_white_marble", source, -0.43, 1.43, -0.46, 0.46, 0.81
    )
    steel = material(images, "raccoon_kitchen_table_steel", (129, 132, 120))
    chamfer(mesh, -0.43, 1.43, -0.46, 0.46, 0.78, 0.81, 0.018, marble)
    planar_uv(mesh, marble, 0.5)
    for x in (-0.27, 1.27):
        loop_support(mesh, x, steel)
    return orient(mesh, props)


def cloth_reference(images, source_art):
    key = "raccoon_kitchen_printed_cloth_reference"
    source = assembly_art(source_art, (16, 17))
    if key not in images:
        for y in range(source.height):
            for x in range(source.width):
                r, g, b, a = source.getpixel((x, y))
                keep = (g > r * 1.15 and g > b * 1.05) or (
                    min(r, g, b) > 65 and max(r, g, b) - min(r, g, b) < 45
                )
                if not keep:
                    source.putpixel((x, y), (r, g, b, 0))
        opaque = Image.new("RGBA", source.size)
        for y in range(source.height):
            for x in range(source.width):
                a = (x - 64) / 64
                b = (y - 224 + 78.383666 * 0.67) / 32
                world_x = (a + b) / 2
                opaque.putpixel(
                    (x, y),
                    (212, 213, 197, 255) if world_x < 0.5 else (12, 142, 27, 255),
                )
        opaque.alpha_composite(source)
        images[key] = opaque.resize((128, 160), Image.Resampling.BOX)
        images[key + "_full"] = opaque
    else:
        opaque = images[key + "_full"]
    white = "raccoon_kitchen_cloth_white_print"
    green = "raccoon_kitchen_cloth_green_print"
    if white not in images:
        rectified = top_texture(
            images, "raccoon_kitchen_cloth_top", opaque, -0.45, 1.45, -0.43, 0.43, 0.67
        )
        images[white] = images[rectified].crop((0, 0, 64, 64))
        images[green] = images[rectified].crop((64, 0, 128, 64))
    return key, opaque, white, green


def turned_leg(mesh, x, y, timber):
    profile = [
        (0, 0.026),
        (0.035, 0.029),
        (0.13, 0.024),
        (0.18, 0.038),
        (0.21, 0.042),
        (0.235, 0.033),
        (0.28, 0.026),
        (0.49, 0.026),
        (0.52, 0.037),
        (0.55, 0.043),
        (0.58, 0.035),
        (0.65, 0.032),
    ]
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 12),
                y + r * math.sin(i * math.tau / 12),
                z,
            )
            for i in range(12)
        ]
        for z, r in profile
    ]
    mesh.face(rings[0][::-1], timber)
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, timber)
    mesh.face(rings[-1], timber)


def cloth_table(props, images, source_art):
    mesh = Mesh()
    timber = wood(images, "raccoon_kitchen_cloth_table_wood", (133, 121, 96), True)
    mesh.box(-0.36, 1.36, -0.33, 0.33, 0.625, 0.655, timber)
    for x in (-0.26, 1.26):
        for y in (-0.26, 0.26):
            turned_leg(mesh, x, y, timber)
    planar_uv(mesh, timber, 0.5)
    photo, reference, white, green = cloth_reference(images, source_art)
    hem = material(images, "raccoon_kitchen_cloth_hem", (213, 212, 194))
    cloth = Mesh()
    rings = []
    for level in range(3):
        points = []
        for i in range(32):
            angle = i * math.tau / 32
            rx, ry = ((0.95, 0.43), (0.96, 0.445), (0.975, 0.46))[level]
            z = (0.67, 0.565, 0.52 - 0.06 * abs(math.sin(2 * angle)) ** 1.4)[level]
            ripple = 0.006 * math.sin(8 * angle) * level / 2
            points.append(
                (
                    0.5
                    + (rx + ripple)
                    * math.copysign(abs(math.cos(angle)) ** 0.27, math.cos(angle)),
                    (ry + ripple)
                    * math.copysign(abs(math.sin(angle)) ** 0.27, math.sin(angle)),
                    z,
                )
            )
        rings.append(points)
    for i in range(32):
        j = (i + 1) % 32
        points = [(0.5, 0, 0.673), rings[0][i], rings[0][j]]
        cloth.face(points, white if sum(p[0] for p in points) / 3 < 0.5 else green)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(32):
            j = (i + 1) % 32
            points = [lower[i], upper[i], upper[j], lower[j]]
            mat = white if sum(p[0] for p in points) / 4 < 0.5 else green
            for a, b, c in ((0, 1, 2), (0, 2, 3)):
                tri = [points[a], points[b], points[c]]
                cloth.face(tri, mat)
                cloth.face(
                    [
                        (
                            x - (0.004 if x > 0.5 else -0.004),
                            y - (0.004 if y > 0 else -0.004),
                            z + 0.003,
                        )
                        for x, y, z in tri[::-1]
                    ],
                    mat,
                )
    for i in range(32):
        j = (i + 1) % 32
        a, b = rings[-1][i], rings[-1][j]
        points = [a, b, (b[0], b[1], b[2] + 0.018), (a[0], a[1], a[2] + 0.018)]
        for aa, bb, cc in ((0, 1, 2), (0, 2, 3)):
            cloth.face([points[aa], points[bb], points[cc]], hem)
    for index, (points, mat, uv) in enumerate(cloth.faces):
        cloth.faces[index] = (
            points,
            mat,
            [
                (max(0, min(1, (x + 0.5) / 2)), max(0, min(1, (0.7 - z) / 0.3)))
                for x, y, z in points
            ],
        )
    projected = Mesh()
    border = Mesh()
    for points, mat, uv in cloth.faces:
        (border if mat == hem else projected).face(points, mat, uv)
    project_front(projected, photo, [0, 0, 256, 320, 0, 0, 128, 256], reference)
    mesh.add(projected)
    mesh.add(border)
    return orient(mesh, props)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_kitchen_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index in (0, 1, 4, 5):
        if source_art is None:
            raise ValueError("Dining tables require matching assembly reference art")
        return (
            marble_table(props, images, source_art),
            "Raccoon reference whole white marble table with steel loop supports",
        )
    if 16 <= index <= 19:
        if source_art is None:
            raise ValueError("Draped table requires its matching printed reference")
        return (
            cloth_table(props, images, source_art),
            "Raccoon reference whole draped green-white printed table with turned legs",
        )
    return None
