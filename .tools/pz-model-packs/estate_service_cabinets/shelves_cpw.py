"""Finite CP-W shelf assembly for the Estate 39 model pack."""

from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"))
from model_geometry import Mesh
from nearest_pixels import nearest_pixels


NAMES = {
    "robin_furniture02_24": ("E", 2),
    "robin_furniture02_26": ("E", 1),
    "robin_furniture02_28": ("E", 0),
    "robin_furniture02_32": ("S", 0),
    "robin_furniture02_34": ("S", 1),
    "robin_furniture02_36": ("S", 2),
}
CELLS = {
    "E": ((0, 0), (0, 1), (0, 2)),
    "S": ((0, 0), (1, 0), (2, 0)),
}


def wood_image(images, source_art):
    key = "cpw_shelf_source_wood"
    if key in images:
        return key
    _, source = source_art["robin_furniture02_26"]
    image = source.convert("RGBA")
    # This interior crop stays on the broad upper wood face, away from its lit edge.
    crop = image.crop((12, 15, 50, 39)).resize((32, 32), Image.Resampling.NEAREST)
    px = crop.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = px[x, y]
            if not a:
                r, g, b = (96, 66, 32)
            px[x, y] = (
                min(255, round(r * 0.91)),
                min(255, round(g * 0.91)),
                min(255, round(b * 0.91)),
                255,
            )
    images[key] = crop
    return key


def bin_wood_image(images, source_art):
    key = "cpw_slat_source_wood"
    if key in images:
        return key
    _, source = source_art["robin_furniture02_28"]
    # Rectify a slat from the front wall of the source bin.
    images[key] = (
        source.transform(
            (5, 16),
            Image.Transform.QUAD,
            (54, 85, 54, 96, 58, 94, 58, 83),
            Image.Resampling.NEAREST,
        )
        .convert("RGB")
        .convert("RGBA")
    )
    return key


def box(mesh, bounds, material, uvscale=(1.0, 1.0)):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    face_uv = (
        ((0, 0), (0, 1), (1, 1), (1, 0)),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
        ((0, 0), (0, 1), (1, 1), (1, 0)),
        ((0, 0), (0, 1), (1, 1), (1, 0)),
        ((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    for points, uv in zip(faces, face_uv):
        mesh.face(points, material, [(u * uvscale[0], v * uvscale[1]) for u, v in uv])


def add_box(mesh, x, y, z, sx, sy, sz, material):
    box(mesh, (x, x + sx, y, y + sy, z, z + sz), material)


def rect_ring(mesh, bounds, thickness, z0, z1, material):
    x0, x1, y0, y1 = bounds
    outer = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
    inner = (
        (x0 + thickness, y0 + thickness),
        (x1 - thickness, y0 + thickness),
        (x1 - thickness, y1 - thickness),
        (x0 + thickness, y1 - thickness),
    )
    for i in range(4):
        j = (i + 1) % 4
        bottom = [
            (outer[i][0], outer[i][1], z0),
            (outer[j][0], outer[j][1], z0),
            (inner[j][0], inner[j][1], z0),
            (inner[i][0], inner[i][1], z0),
        ]
        top = [
            (outer[i][0], outer[i][1], z1),
            (outer[j][0], outer[j][1], z1),
            (inner[j][0], inner[j][1], z1),
            (inner[i][0], inner[i][1], z1),
        ]
        mesh.face(bottom[::-1], material)
        mesh.face(top, material)
        mesh.face(
            [(*outer[i], z0), (*outer[j], z0), (*outer[j], z1), (*outer[i], z1)],
            material,
        )
        mesh.face(
            [(*inner[j], z0), (*inner[i], z0), (*inner[i], z1), (*inner[j], z1)],
            material,
        )


def source_mesh(name, props, board_material, bin_material, band_material):
    mesh = Mesh()
    is_bin = name.endswith(("_28", "_32"))
    facing, section = NAMES[name]
    low, high = ((0, 0.5), (-0.5, 0.5), (-0.5, 0))[section]
    depth = (-0.5, -0.145)
    along = (low, high)
    lo_x, hi_x = depth if facing == "E" else along
    lo_y, hi_y = along if facing == "E" else depth
    box(mesh, (lo_x, hi_x, lo_y, hi_y, 1.1655, 1.2155), board_material)
    if props["Facing"] == "E":
        middle = (lo_y + hi_y) / 2
        box(
            mesh,
            (-0.5, (lo_x + hi_x) / 2, middle - 0.08, middle + 0.08, 1.147, 1.189),
            board_material,
        )
    else:
        middle = (lo_x + hi_x) / 2
        box(
            mesh,
            (middle - 0.08, middle + 0.08, -0.5, (lo_y + hi_y) / 2, 1.147, 1.189),
            board_material,
        )
    if not is_bin:
        return mesh
    east = props["Facing"] == "E"
    u = 51.4 if east else 76.6
    sum_xy, diff_xy = (213.4 - 224) / 32, (u - 64) / 64
    cx, cy = (sum_xy + diff_xy) / 2, (sum_xy - diff_xy) / 2
    width, depth = (0.36, 0.82) if east else (0.82, 0.36)
    x0, x1, y0, y1 = cx - width / 2, cx + width / 2, cy - depth / 2, cy + depth / 2
    rail = 0.028
    bounds = (x0, x1, y0, y1)
    add_box(
        mesh,
        x0 + 0.012,
        y0 + 0.012,
        0.0,
        width - 0.024,
        depth - 0.024,
        0.043,
        bin_material,
    )
    for low, high in ((0.016, 0.072), (0.087, 0.135), (0.189, 0.239)):
        rect_ring(mesh, bounds, rail, low, high, band_material)

    # Staves line the four inner walls and extend above the woven bands.
    for axis, (start, span, low, high) in enumerate(
        ((x0, width, y0, y1), (y0, depth, x0, x1))
    ):
        count = 12 if span > 0.5 else 5
        for i in range(count):
            along = start + (i + 0.47) * span / count
            height = 0.388 + (0.011 if i % 3 == 1 else 0)
            for across in (low + 0.008, high - 0.028):
                if axis == 0:
                    add_box(
                        mesh,
                        along - 0.023,
                        across,
                        0.029,
                        0.046,
                        0.022,
                        height - 0.029,
                        bin_material,
                    )
                else:
                    add_box(
                        mesh,
                        across,
                        along - 0.023,
                        0.029,
                        0.022,
                        0.046,
                        height - 0.029,
                        bin_material,
                    )
    for x in (x0 + rail, x1 - rail - 0.027):
        for y in (y0 + rail, y1 - rail - 0.027):
            add_box(mesh, x, y, 0.033, 0.027, 0.027, 0.331, bin_material)
    rect_ring(
        mesh,
        (x0 + 0.013, x1 - 0.013, y0 + 0.013, y1 - 0.013),
        0.018,
        0.292,
        0.313,
        bin_material,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or "robin_furniture02_26" not in source_art:
        raise ValueError(
            "the family source atlas is required to sample its wood finish"
        )
    facing, _section = NAMES[name]
    if props.get("Facing") != facing:
        raise ValueError(f"facing mismatch for {name}")
    cell = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if cell not in CELLS[facing]:
        raise ValueError(f"unexpected grid cell for {name}: {cell}")
    wood = wood_image(images, source_art)
    binwood = bin_wood_image(images, source_art)
    band = "cpw_bin_rail"
    if band not in images:
        art = source_art["robin_furniture02_28"][1]
        images[band] = (
            art.transform(
                (32, 5),
                Image.Transform.QUAD,
                (39, 105, 39, 110, 77, 91, 77, 86),
                Image.Resampling.NEAREST,
            )
            .convert("RGB")
            .convert("RGBA")
        )
    mesh = source_mesh(name, props, wood, binwood, band)
    # Source tiles divide the artwork at screen-space seams; reassemble it before sampling.
    canvas = Image.new("RGBA", (512, 380))
    for tile, (direction, index) in NAMES.items():
        if direction != facing:
            continue
        packed, art = source_art[tile]
        art = art.crop((0, 0, art.width, 52)) if index == 0 else art
        canvas.alpha_composite(
            art,
            (
                160 + packed[4] + 64 * index * (1 if facing == "S" else -1),
                packed[5] + 32 * index,
            ),
        )
    pixels = np.asarray(canvas)
    visible = (pixels[:, :, 3] > 128) & (pixels[:, :, 0] > 40)
    for i in (1, 2, 3, 4, 5):
        points, _, _ = mesh.faces[i]
        face = Image.new("RGBA", (72, 24 if i == 1 else 6))
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))
        data = []
        valid = []
        for t in range(face.height):
            for u in range(face.width):
                h = (u + 0.5) / face.width
                v = (t + 0.5) / face.height
                xyz = [
                    (1 - v) * ((1 - h) * points[0][k] + h * points[1][k])
                    + v * ((1 - h) * points[3][k] + h * points[2][k])
                    for k in range(3)
                ]
                x, y, z = xyz
                if facing == "S":
                    x += _section
                else:
                    y += _section
                px, py = (
                    round(224 + 64 * (x - y)),
                    round(224 + 32 * (x + y) - 78.383666 * z),
                )
                if visible[py, px]:
                    valid.append((u, t))
                data.append(tuple(pixels[py, px, :3]) + (255,))
        if valid:
            nearest = nearest_pixels(valid, face.width, face.height)
            face.putdata([data[v * face.width + u] for u, v in nearest])
            key = f"cpw_{name}_plank_{i}"
            images[key] = face
            mesh.faces[i] = (points, key, uv)
    bottom, _, _ = mesh.faces[0]
    _, grain, _ = mesh.faces[1]
    mesh.faces[0] = (bottom, grain, [(0, 0), (0, 1), (1, 1), (1, 0)])
    description = "Continuous three-section wood mantel with source grain on both broad faces and a freestanding slatted basket at one end"
    return mesh, description
