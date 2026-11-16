"""Two-cell tied plastic wrap and a raised form under a draped stained cloth."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import partition
from authored_models import project_front
from rocco_bathroom import connect
from raccoon_bedroom import planar_uv


def reference(source_art, indices, east=False):
    image = Image.new("RGBA", (512, 384))
    cells = ((0, 1), (0, 0)) if east else ((0, 0), (1, 0))
    for index, (gx, gy) in zip(indices, cells):
        values, pixels = source_art[f"shisan_furnace_{index}"]
        image.alpha_composite(
            pixels, (128 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 210 else 0)
    image.putalpha(alpha)
    return image


def photograph(mesh, source, images, key, base):
    key += "_opaque"
    left, top, right, bottom = source.getchannel("A").getbbox()
    left, top = max(0, left - 8), max(0, top - 8)
    right, bottom = min(source.width, right + 8), min(source.height, bottom + 8)
    if key not in images:
        pixels = source.crop((left, top, right, bottom))
        opaque = Image.new("RGBA", pixels.size, base + (255,))
        opaque.alpha_composite(pixels)
        images[key] = opaque
    indices = [
        i
        for i, f in enumerate(mesh.faces)
        if not f[1].endswith("raccoon_covered_body_hand")
    ]
    surface = Mesh()
    surface.faces = [mesh.faces[i] for i in indices]
    values = [0, 0, right - left, bottom - top, left - 128, top, 128, 256]
    project_front(surface, key, values, images[key])
    for i, face in zip(indices, surface.faces):
        mesh.faces[i] = face
    return mesh


def cap(mesh, points, color, reverse=False):
    center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    for i, a in enumerate(points):
        b = points[(i + 1) % len(points)]
        mesh.face([center, b, a] if reverse else [center, a, b], color)


def band(mesh, x, ry, rz, cz, color):
    rings = [
        [
            (
                xx,
                ry * math.cos(i * math.tau / 16),
                max(0.006, cz + rz * math.sin(i * math.tau / 16)),
            )
            for i in range(16)
        ]
        for xx in (x - 0.012, x + 0.012)
    ]
    connect(mesh, *rings, color)


def gathered_fan(mesh, root, edge_x, width, height, color):
    grid = []
    for row in range(4):
        u = row / 3
        points = []
        for col in range(9):
            v = col / 4 - 1
            hem = 0.025 + (height - 0.025) * max(0, 1 - v * v) ** 0.8
            fold = 0.012 * math.sin(col * math.pi / 2) * u
            points.append(
                (
                    root[0] + (edge_x - root[0]) * u + fold,
                    v * (0.015 + (width - 0.015) * u),
                    root[2] * (1 - u) + hem * u,
                )
            )
        grid.append(points)
    for a, b in zip(grid, grid[1:]):
        for i in range(8):
            points = [a[i], b[i], b[i + 1], a[i + 1]]
            for indices in ((0, 1, 2), (0, 2, 3)):
                mesh.face([points[k] for k in indices], color)
                mesh.face([points[k] for k in indices[::-1]], color)


def bag(images, source):
    mesh = Mesh()
    black = "raccoon_bodybag_fold_finish"
    if black not in images:
        patch = source.crop((248, 244, 266, 254))
        base = Image.new("RGBA", patch.size, (48, 51, 53, 255))
        base.alpha_composite(patch)
        images[black] = base.resize((64, 48), Image.Resampling.BICUBIC)
    tie = material(images, "raccoon_bodybag_ties", (34, 33, 27))
    profile = [
        (-0.55, 0.18, 0.18, 0.18),
        (-0.47, 0.16, 0.16, 0.19),
        (-0.33, 0.045, 0.045, 0.05),
        (-0.24, 0.14, 0.060, 0.065),
        (0, 0.18, 0.080, 0.085),
        (0.35, 0.19, 0.085, 0.090),
        (0.60, 0.16, 0.065, 0.070),
        (0.85, 0.255, 0.10, 0.11),
        (1.10, 0.29, 0.12, 0.13),
        (1.32, 0.24, 0.09, 0.10),
        (1.45, 0.06, 0.045, 0.05),
        (1.60, 0.14, 0.10, 0.11),
    ]
    rings = []
    for row, (x, ry, rz, cz) in enumerate(profile):
        points = []
        for i in range(16):
            angle = i * math.tau / 16
            wrinkle = (
                1
                + 0.06 * math.sin(3 * angle + row * 0.8)
                + 0.025 * math.sin(5 * angle - row)
            )
            z = cz + rz * math.sin(angle) * wrinkle
            points.append((x, ry * math.cos(angle) * wrinkle, 0 if z < 0.025 else z))
        rings.append(points)
    cap(mesh, rings[2], black, True)
    cap(mesh, rings[-2], black)
    for row, (a, b) in enumerate(zip(rings, rings[1:])):
        if row < 2 or row >= 10:
            continue
        for i in range(16):
            j = (i + 1) % 16
            points = [a[i], a[j], b[j], b[i]]
            uv = [
                ((a[i][0] + 0.55) / 2.15, i / 16),
                ((a[j][0] + 0.55) / 2.15, (i + 1) / 16),
                ((b[j][0] + 0.55) / 2.15, (i + 1) / 16),
                ((b[i][0] + 0.55) / 2.15, i / 16),
            ]
            for indices in ((0, 1, 2), (0, 2, 3)):
                mesh.face([points[k] for k in indices], black, [uv[k] for k in indices])

    gathered_fan(mesh, (-0.33, 0, 0.05), -0.53, 0.16, 0.28, black)
    gathered_fan(mesh, (1.45, 0, 0.05), 1.55, 0.08, 0.13, black)
    for x, ry, rz, cz in (
        (-0.33, 0.052, 0.052, 0.05),
        (0.60, 0.170, 0.073, 0.070),
        (1.45, 0.069, 0.052, 0.05),
    ):
        band(mesh, x, ry, rz, cz, tie)
    return mesh


def cloth(images, source):
    mesh = Mesh()
    linen = "raccoon_covered_body_linen"
    if linen not in images:
        patch = source.crop((250, 245, 276, 263))
        base = Image.new("RGBA", patch.size, (193, 185, 161, 255))
        base.alpha_composite(patch)
        images[linen] = base.resize((48, 32), Image.Resampling.BICUBIC)
    stations = [
        (-0.45, 0.16),
        (-0.32, 0.28),
        (-0.18, 0.36),
        (0.02, 0.32),
        (0.28, 0.30),
        (0.55, 0.27),
        (0.82, 0.22),
        (1.06, 0.18),
        (1.27, 0.17),
        (1.43, 0.16),
    ]
    ys = [-0.30, -0.24, -0.16, -0.08, 0, 0.08, 0.16, 0.24, 0.30]
    grid = []
    for row, (x, height) in enumerate(stations):
        points = []
        for col, y in enumerate(ys):
            dome = max(0, 1 - (abs(y) / 0.30) ** 2.4)
            fold = (
                0.016 * math.sin(row * 1.8 + col * 1.7) * (0.35 + 0.65 * abs(y) / 0.30)
            )
            z = 0.085 + (height - 0.085) * dome + fold
            points.append((x, y, z))
        grid.append(points)
    for row in range(len(grid) - 1):
        for col in range(len(ys) - 1):
            a, b, c, d = (
                grid[row][col],
                grid[row + 1][col],
                grid[row + 1][col + 1],
                grid[row][col + 1],
            )
            mesh.face([a, b, c], linen)
            mesh.face([a, c, d], linen)
    boundary = (
        grid[0][::-1]
        + [r[0] for r in grid[1:]]
        + grid[-1][1:]
        + [r[-1] for r in grid[-2:0:-1]]
    )
    # The perimeter follows the rectangular cloth rather than an oval body outline.
    lower = [
        (
            x + 0.016 * math.sin(i * 2.3),
            y + 0.016 * math.cos(i * 2.3),
            0 if i % 3 == 0 else 0.012,
        )
        for i, (x, y, z) in enumerate(boundary)
    ]
    for i, a in enumerate(boundary):
        j = (i + 1) % len(boundary)
        b = boundary[j]
        mesh.face([a, lower[i], lower[j]], linen)
        mesh.face([a, lower[j], b], linen)
    cap(mesh, lower, linen, True)
    planar_uv(mesh, linen, 0.5)
    skin = material(images, "raccoon_covered_body_hand", (127, 75, 59))
    mesh.segment((0.08, 0.31, 0.16), (0.08, 0.36, 0.075), 0.018, skin, 8)
    mesh.ellipsoid(0.08, 0.368, 0.064, 0.026, 0.014, 0.032, skin, 10, 4)
    for i in range(4):
        x = 0.063 + i * 0.011
        mesh.segment(
            (x, 0.372, 0.049),
            (x + 0.003, 0.380, 0.018 + abs(i - 1.5) * 0.004),
            0.0048,
            skin,
            6,
        )
    mesh.segment((0.056, 0.367, 0.071), (0.040, 0.377, 0.044), 0.006, skin, 6)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furnace_{i}" for i in range(56, 64)
    }:
        return None
    if source_art is None:
        raise ValueError("Covered bodies require both source assembly sections")
    plastic = int(name.rsplit("_", 1)[1]) >= 60
    source = reference(source_art, (60, 61) if plastic else (56, 57))
    mesh = bag(images, source) if plastic else cloth(images, source)
    east = props.get("Facing") == "E"
    other = reference(source_art, (62, 63) if plastic else (58, 59), True)
    key = "raccoon_bodybag" if plastic else "raccoon_covered_body"
    base = (48, 51, 53) if plastic else (193, 185, 161)
    if east:
        photograph(mesh, source, images, key + "_reference_S", base)
        mesh = mesh.transformed(90)
        photograph(mesh, other, images, key + "_reference_E", base)
    else:
        mesh = mesh.transformed(90)
        photograph(mesh, other, images, key + "_reference_E", base)
        mesh = mesh.transformed(-90)
        photograph(mesh, source, images, key + "_reference_S", base)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    mesh = partition(mesh.transformed(dx=-gx, dy=-gy), props)
    return mesh, "Raccoon reference whole " + (
        "gathered plastic body wrap with three binding ties"
        if plastic
        else "raised covered body with draped rectangular cloth and visible hand"
    )
