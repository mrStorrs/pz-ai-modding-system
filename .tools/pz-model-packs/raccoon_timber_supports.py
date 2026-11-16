"""Rope-lashed timber supports around two stacked tires and a leaning third tire."""

import math
from PIL import Image, ImageDraw, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient


def basis(a, b):
    length = math.dist(a, b)
    axis = tuple((b[i] - a[i]) / length for i in range(3))
    ref = (0, 0, 1) if abs(axis[2]) < 0.8 else (1, 0, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    length = math.sqrt(sum(v * v for v in u))
    u = tuple(v / length for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    return axis, u, v


def timber(mesh, a, b, bark, end, ground=False):
    axis, u, v = basis(a, b)
    rings = []
    for row in range(5):
        t = row / 4
        center = tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
        radius = 0.067 * (1 - 0.05 * t)
        points = []
        for i in range(8):
            angle = i * math.tau / 8
            r = radius * (1 + 0.015 * math.sin(i * 2 + row))
            if ground:
                points.append(
                    (
                        center[0] + r * math.cos(angle),
                        center[1] + r * math.sin(angle),
                        center[2],
                    )
                )
            else:
                points.append(
                    tuple(
                        center[j]
                        + r * (u[j] * math.cos(angle) + v[j] * math.sin(angle))
                        for j in range(3)
                    )
                )
        rings.append(points)
    mesh.face(rings[0][::-1], end)
    mesh.face(rings[-1], end)
    for row in range(4):
        for i in range(8):
            j = (i + 1) % 8
            p = [rings[row][i], rings[row][j], rings[row + 1][j], rings[row + 1][i]]
            uv = [
                (i / 8, row / 4),
                ((i + 1) / 8, row / 4),
                ((i + 1) / 8, (row + 1) / 4),
                (i / 8, (row + 1) / 4),
            ]
            mesh.face(p[:3], bark, uv[:3])
            mesh.face([p[0], p[2], p[3]], bark, [uv[0], uv[2], uv[3]])


def lashing(mesh, a, b, t, color):
    axis, u, v = basis(a, b)
    center = tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    rings = []
    for z, r in (
        (-0.030, 0.060),
        (-0.020, 0.075),
        (-0.010, 0.060),
        (0, 0.075),
        (0.010, 0.060),
        (0.020, 0.075),
        (0.030, 0.060),
    ):
        rings.append(
            [
                tuple(
                    center[j]
                    + r
                    * (
                        u[j] * math.cos(i * math.tau / 8)
                        + v[j] * math.sin(i * math.tau / 8)
                    )
                    + axis[j] * z
                    for j in range(3)
                )
                for i in range(8)
            ]
        )
    # Buried valleys terminate inside the timber; only exposed rope ridges need faces.
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([a[i], a[j], b[j], b[i]], color)


def tire(mesh, colors):
    profile = [
        (0.17, -0.070),
        (0.19, -0.095),
        (0.29, -0.115),
        (0.345, -0.072),
        (0.350, -0.030),
        (0.348, -0.012),
        (0.348, 0.012),
        (0.350, 0.030),
        (0.345, 0.072),
        (0.29, 0.115),
        (0.19, 0.095),
        (0.17, 0.070),
    ]
    rings = [
        [
            (r * math.cos(i * math.tau / 20), r * math.sin(i * math.tau / 20), z)
            for r, z in profile
        ]
        for i in range(20)
    ]
    for i in range(20):
        k = (i + 1) % 20
        for j in range(len(profile)):
            n = (j + 1) % len(profile)
            mat = (
                colors["tread"]
                if j == 5
                else colors["bead"] if j in (0, 10, 11) else colors["rubber"]
            )
            mesh.face([rings[i][j], rings[k][j], rings[k][n], rings[i][n]], mat)


def materials(images, source_art):
    bark = "raccoon_support_bark"
    if bark not in images:
        patch = source_art["shisan_furnace_80"][1].crop((8, 70, 15, 115))
        texture = Image.new("RGBA", (14, 45))
        texture.paste(patch, (0, 0))
        texture.paste(patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (7, 0))
        images[bark] = ImageEnhance.Brightness(
            texture.resize((32, 128), Image.Resampling.BICUBIC)
        ).enhance(1.25)
    end = "raccoon_support_endgrain"
    if end not in images:
        image = Image.new("RGBA", (16, 16), (208, 190, 148, 255))
        draw = ImageDraw.Draw(image)
        for r in (2, 4, 6):
            draw.ellipse((8 - r, 8 - r, 8 + r, 8 + r), outline=(177, 153, 109, 255))
        images[end] = image
    colors = {
        key: material(images, "raccoon_support_" + key, c)
        for key, c in {
            "rope": (94, 80, 53),
            "rubber": (42, 47, 48),
            "tread": (24, 28, 29),
            "bead": (54, 59, 60),
        }.items()
    }
    return bark, end, colors


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furnace_{i}" for i in range(80, 88)
    }:
        return None
    if source_art is None:
        raise ValueError("Timber supports require the source bark artwork")
    corner = int(name.rsplit("_", 1)[1]) >= 84
    bark, end, c = materials(images, source_art)
    mesh = Mesh()
    if corner:
        posts = [
            ((-0.40, 0.35, 0), (-0.40, 0.35, 1.50)),
            ((0.65, 0.05, 0), (0.50, 0.35, 1.48)),
            ((-0.65, -0.50, 0), (-0.40, -0.50, 1.48)),
        ]
        rails = [((-0.47, 0.35, z), (0.62, 0.35, z)) for z in (0.94, 1.48)]
        rails += [((-0.40, 0.43, z), (-0.40, -0.65, z)) for z in (0.94, 1.48)]
    else:
        posts = [((x, 0.35, 0), (x, 0.26, 1.40)) for x in (-0.48, 0.38)]
        posts += [((x, -0.27, 0), (x, 0.26, 1.40)) for x in (-0.48, 0.38)]
        rails = [
            ((-0.60, y, z), (0.50, y, z))
            for y, z in ((0.26, 1.43), (0.29, 0.94), (-0.12, 0.40))
        ]
    for a, b in posts:
        timber(mesh, a, b, bark, end, True)
        for t in (0.12, 0.61, 0.88):
            lashing(mesh, a, b, t, c["rope"])
    for a, b in rails:
        timber(mesh, a, b, bark, end)
        for t in (0.10, 0.90):
            lashing(mesh, a, b, t, c["rope"])
    wheel = Mesh()
    tire(wheel, c)
    for z in (0.115, 0.345):
        mesh.add(wheel.transformed(dx=-0.05, dy=0.02, dz=z))
    tilted = Mesh()
    angle = math.pi / 4
    for points, mat, uv in wheel.faces:
        tilted.face(
            [
                (
                    x,
                    y * math.cos(angle) - z * math.sin(angle),
                    y * math.sin(angle) + z * math.cos(angle),
                )
                for x, y, z in points
            ],
            mat,
            uv,
        )
    if corner:
        tilted = tilted.transformed(45)
    bottom = min(p[2] for ps, m, u in tilted.faces for p in ps)
    mesh.add(tilted.transformed(dx=-0.05, dy=0.02, dz=0.46 - bottom))
    facing = props.get("Facing", "S")
    result = orient(mesh, props)
    scale = 0.90 if corner else 0.92
    offsets = (
        {
            "S": (0.045, 0.075),
            "E": (0.045, -0.045),
            "N": (-0.005, -0.035),
            "W": (-0.075, 0.015),
        }
        if corner
        else {
            "S": (-0.01, 0.06),
            "E": (0.10, -0.11),
            "N": (0, -0.13),
            "W": (-0.15, 0.06),
        }
    )
    dx, dy = offsets[facing]
    result.faces = [
        ([(x * scale + dx, y * scale + dy, z) for x, y, z in ps], mat, uv)
        for ps, mat, uv in result.faces
    ]
    return (
        result,
        "Raccoon reference rope-lashed "
        + ("corner" if corner else "straight")
        + " timber support with three hollow tires",
    )
