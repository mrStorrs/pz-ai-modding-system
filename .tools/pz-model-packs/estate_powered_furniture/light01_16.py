"""Three-cell command desk with electronics, casework and joined cabling."""

import numpy as np
from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from mesh_clip import partition
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in range(16, 22)}


def console_ramp(mesh, x0, x1, material, dark):
    y0, y1 = -0.36, 0.025
    base, high, low = 0.916, 1.443, 1.122
    bottom = [(x0, y0, base), (x1, y0, base), (x1, y1, base), (x0, y1, base)]
    top = [(x0, y0, high), (x1, y0, high), (x1, y1, low), (x0, y1, low)]
    mesh.face(bottom[::-1], dark)
    mesh.face(top, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([bottom[i], bottom[j], top[j], top[i]], dark if i == 0 else material)
    center = (x0 + x1) / 2
    mesh.box(center - 0.13, center + 0.13, y0 - 0.024, y0 + 0.002, 1.017, 1.295, dark)


def solid_screen(mesh, x, y, height, width, m):
    mesh.box(
        x - 0.054, x + 0.054, y - 0.064, y + 0.061, 1.26, height + 0.033, m["metal"]
    )
    mesh.box(
        x - width / 2,
        x + width / 2,
        y - 0.050,
        y + 0.055,
        height,
        height + 0.41,
        m["metal"],
    )
    mesh.box(
        x - width / 2 + 0.028,
        x + width / 2 - 0.030,
        y + 0.052,
        y + 0.062,
        height + 0.032,
        height + 0.374,
        m["screen"],
    )
    # The rear shell tapers down toward its mount and carries a vent panel.
    back = y - 0.05
    near = [
        (x - width / 2 + 0.025, back + 0.006, height + 0.032),
        (x + width / 2 - 0.025, back + 0.006, height + 0.032),
        (x + width / 2 - 0.025, back + 0.006, height + 0.378),
        (x - width / 2 + 0.025, back + 0.006, height + 0.378),
    ]
    far = [
        (x - width * 0.23, back - 0.134, height + 0.061),
        (x + width * 0.23, back - 0.134, height + 0.061),
        (x + width * 0.23, back - 0.134, height + 0.291),
        (x - width * 0.23, back - 0.134, height + 0.291),
    ]
    mesh.face(near[::-1], m["dark"])
    mesh.face(far, m["dark"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face((near[i], near[j], far[j], far[i]), m["dark"])
    for row in range(4):
        z = height + 0.134 + row * 0.028
        mesh.box(
            x - width * 0.16,
            x + width * 0.16,
            back - 0.137,
            back - 0.130,
            z,
            z + 0.009,
            m["vent"],
        )
    mesh.segment(
        (x, back - 0.13, height + 0.075), (x, y - 0.047, 1.322), 0.014, m["vent"], 6
    )


def antenna_dish(mesh, x, y, z, m):
    mesh.box(x - 0.12, x + 0.12, y - 0.09, y + 0.09, 1.26, 1.472, m["dark"])
    mesh.segment((x, y, 1.45), (x, y - 0.045, z), 0.026, m["metal"], 8)
    mesh.ellipsoid(x, y - 0.041, z, 0.226, 0.075, 0.284, m["metal"], 12, 5)
    mesh.segment(
        (x, y + 0.015, z), (x + 0.016, y + 0.143, z + 0.023), 0.016, m["dark"], 6
    )
    mesh.segment(
        (x - 0.12, y + 0.004, z - 0.116),
        (x + 0.016, y + 0.137, z + 0.021),
        0.008,
        m["dark"],
        6,
    )


def build(m):
    mesh = Mesh()
    for x0, x1 in ((-0.314, 0.142), (1.653, 2.229)):
        mesh.box(x0, x1, -0.385, 0.443, 0, 0.925, m["dark"])
        for row in range(5):
            z = 0.087 + row * 0.156
            mesh.box(x0 + 0.028, x1 - 0.020, 0.437, 0.464, z, z + 0.133, m["teal"])
            mesh.box(
                x0 + 0.055, x1 - 0.047, 0.459, 0.471, z + 0.016, z + 0.117, m["metal"]
            )
            center = (x0 + x1) / 2
            mesh.box(
                center - 0.065,
                center + 0.062,
                0.469,
                0.480,
                z + 0.061,
                z + 0.078,
                m["dark"],
            )
    mesh.box(0.142, 0.381, -0.374, -0.182, 0, 0.905, m["dark"])
    mesh.box(-0.352, 2.267, -0.422, 0.493, 0.860, 0.921, m["metal"])
    for x0, x1 in ((-0.315, 0.185), (0.192, 0.803), (0.815, 1.477), (1.485, 2.225)):
        console_ramp(mesh, x0, x1, m["teal"], m["dark"])
        center = (x0 + x1) / 2
        mesh.box(center - 0.147, center + 0.156, -0.180, -0.061, 1.15, 1.287, m["dark"])
        for step in range(4):
            x = center - 0.15 + 0.076 * step
            mesh.box(x, x + 0.051, -0.041, -0.004, 1.125, 1.164, m["dark"])
    solid_screen(mesh, 0.287, -0.238, 1.402, 0.59, m)
    solid_screen(mesh, 0.951, -0.227, 1.460, 0.55, m)
    antenna_dish(mesh, 1.571, -0.228, 1.746, m)
    mesh.box(0.197, 1.471, 0.028, 0.452, 0.916, 0.940, m["paper"])
    for x, y in ((-0.23, 0.205), (1.71, 0.198), (1.955, 0.36)):
        mesh.box(x - 0.125, x + 0.136, y - 0.092, y + 0.091, 0.918, 0.943, m["paper"])
        mesh.box(x - 0.108, x + 0.114, y - 0.075, y + 0.074, 0.939, 0.954, m["metal"])
    mesh.frustum(0.115, 0.230, 0.917, 0.048, 0.033, 0.111, m["teal"], 8)
    for level, z in enumerate((0.0, 0.333)):
        x0, x1 = (2.166, 2.656) if level else (2.159, 2.651)
        y0, y1 = (0.185, 0.679) if level else (0.185, 0.679)
        mesh.box(x0, x1, y0, y1, z, z + 0.343, m["olive"])
        for x in (x0 + 0.054, x1 - 0.106):
            mesh.box(
                x, x + 0.037, y0 - 0.004, y1 + 0.006, z + 0.018, z + 0.326, m["strap"]
            )
        mesh.box(
            x0 + 0.111,
            x1 - 0.098,
            y1 - 0.006,
            y1 + 0.015,
            z + 0.202,
            z + 0.240,
            m["dark"],
        )
    mesh.box(2.221, 2.567, 0.318, 0.538, 0.667, 0.695, m["metal"])
    mesh.segment((2.393, 0.425, 0.691), (2.393, 0.425, 2.361), 0.011, m["metal"], 7)
    mesh.segment((2.393, 0.425, 2.176), (2.361, 0.392, 2.281), 0.009, m["olive"], 6)
    mesh.segment((2.361, 0.392, 2.281), (2.393, 0.425, 2.346), 0.009, m["olive"], 6)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "dark": (52, 54, 51),
        "metal": (175, 175, 158),
        "olive": (111, 109, 68),
        "screen": (32, 52, 43),
        "teal": (58, 117, 110),
        "paper": (201, 194, 174),
        "strap": (167, 149, 94),
        "vent": (23, 29, 28),
    }
    mats = {name: f"estate_asd_{name}" for name in colors}
    for label, rgb in colors.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*rgb, 255))
    mesh = build(mats)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0), (2, 0))
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
        cells = ((0, 0), (0, 1), (0, 2))
    owned = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    owned = _finish(owned, props["Facing"], cells, gx, gy, source_art, images, mats)
    return (
        owned,
        "Joined command desk with source-aligned display art across tile seams, drawer stacks, control bank, mounted screens and dish, and strapped field cases.",
    )


def _finish(mesh, facing, cells, gx, gy, source_art, images, mats):
    key = f"estate_asd_{facing}_assembly"
    left = min(64 * (x - y) for x, y in cells)
    canvas_key = key + "_source"
    if canvas_key not in images:
        sprites = (18, 17, 16) if facing == "E" else (19, 20, 21)
        canvas = Image.new("RGBA", (256, 320))
        for index, (x, y) in zip(sprites, cells):
            values, sprite = source_art[f"robin_furniture_light01_{index}"]
            canvas.alpha_composite(
                sprite, (values[4] + 64 * (x - y) - left, values[5] + 32 * (x + y))
            )
        images[canvas_key] = canvas
    canvas = images[canvas_key]
    box = canvas.getbbox()
    art = canvas.crop(box)
    for index, (points, material, uv) in enumerate(mesh.faces):
        if material == mats["vent"]:
            continue
        a, b, c = np.asarray(points[:3])
        normal = np.cross(b - a, c - a)
        normal /= np.linalg.norm(normal)
        if normal @ (0.6124, 0.6124, 0.5) <= 0.05:
            continue
        uvs = []
        for x, y, z in points:
            sx = 64 + 64 * (x + gx - y - gy) - left - box[0]
            sy = 224 + 32 * (x + gx + y + gy) - 78.383666 * z - box[1]
            uvs.append(
                (
                    float(np.clip(sx - 0.5, 0, art.width - 1)) / (art.width - 1),
                    float(np.clip(sy - 0.5, 0, art.height - 1)) / (art.height - 1),
                )
            )
        finish = key
        if finish not in images:
            color = (61, 66, 63, 255)
            page = Image.new("RGBA", art.size, color)
            page.alpha_composite(art)
            images[finish] = page
        mesh.faces[index] = points, finish, uvs
    return mesh
