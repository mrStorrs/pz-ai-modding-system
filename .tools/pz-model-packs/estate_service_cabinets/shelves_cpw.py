"""Finite CP-W shelf assembly for the Estate 39 model pack."""

from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"))
from model_geometry import Mesh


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
    sample = np.asarray(source.convert("RGBA").crop((12, 82, 44, 114)))
    opaque = sample[sample[:, :, 3] >= 128, :3]
    color = tuple(min(255, round(c * 1.22)) for c in opaque.mean(axis=0))
    crop = Image.new("RGBA", (16, 16))
    for y in range(crop.height):
        for x in range(crop.width):
            grain = 2 if y % 5 == 0 else 0
            crop.putpixel((x, y), tuple(max(0, c - grain) for c in color) + (255,))
    images[key] = crop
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


def plane_bounds(image, values, z, rows=None):
    hull = plane_hull(image, values, z, rows)
    x, y = zip(*hull)
    return min(x), max(x), min(y), max(y)


def plane_hull(image, values, z, rows=None):
    pixels = np.asarray(image.convert("RGBA"))
    mask = pixels[:, :, 3] >= 128
    if rows is not None:
        y0, y1 = rows
        mask[:y0] = False
        mask[y1:] = False
    py, px = np.where(mask)
    if len(px) < 4:
        raise ValueError("source component has too few opaque pixels")
    u = (px + values[4] - 64) / 64
    v = (py + values[5] - 224 + 78.383666 * z) / 32
    x, y = (u + v) / 2, (v - u) / 2
    points = sorted(set(zip(np.round(x, 6), np.round(y, 6))))
    if len(points) < 3:
        raise ValueError("source component hull is degenerate")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 1e-10:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 1e-10:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    # Pixel stair-stepping is not physical; retain the major object-space corners.
    while len(hull) > 8:
        gaps = []
        for i, p in enumerate(hull):
            a, b = hull[i - 1], hull[(i + 1) % len(hull)]
            gaps.append(
                abs(cross(a, p, b)) / max(1e-8, np.linalg.norm(np.subtract(b, a)))
            )
        hull.pop(int(np.argmin(gaps)))
    return [(float(x), float(y)) for x, y in hull]


def extruded_hull(mesh, hull, z0, z1, material):
    x0, x1 = min(x for x, y in hull), max(x for x, y in hull)
    y0, y1 = min(y for x, y in hull), max(y for x, y in hull)
    uv = [
        ((x - x0) / max(1e-8, x1 - x0), (y - y0) / max(1e-8, y1 - y0)) for x, y in hull
    ]
    top = [(x, y, z1) for x, y in hull]
    bottom = [(x, y, z0) for x, y in hull]
    mesh.face(top, material, uv)
    mesh.face(bottom[::-1], material, uv[::-1])
    for i in range(len(hull)):
        j = (i + 1) % len(hull)
        mesh.face(
            [bottom[i], bottom[j], top[j], top[i]],
            material,
            [uv[i], uv[j], uv[j], uv[i]],
        )


def source_mesh(name, props, values, image, board_material, bin_material):
    mesh = Mesh()
    is_bin = name.endswith(("_28", "_32"))
    board_rows = (0, 52) if is_bin else None
    board_hull = plane_hull(image, values, 1.2155, board_rows)
    extruded_hull(mesh, board_hull, 1.1655, 1.2155, board_material)
    lo_x, hi_x = min(x for x, _ in board_hull), max(x for x, _ in board_hull)
    lo_y, hi_y = min(y for _, y in board_hull), max(y for _, y in board_hull)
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
    binmesh = Mesh()

    # Fit the open bin rim from its own source rows at the observed top height.
    tx0, tx1, ty0, ty1 = plane_bounds(image, values, 0.82, (52, 76))
    cx, cy = (tx0 + tx1) / 2, (ty0 + ty1) / 2
    width, depth = max(0.28, tx1 - tx0), max(0.28, ty1 - ty0)
    x0, x1, y0, y1 = cx - width / 2, cx + width / 2, cy - depth / 2, cy + depth / 2
    z0, z1 = 0.32, 0.82
    rail = min(0.06, width * 0.13, depth * 0.13)
    joint_overlap = 0.002
    add_box(
        binmesh,
        x0 + rail - joint_overlap,
        y0 + rail - joint_overlap,
        z0,
        width - 2 * rail + 2 * joint_overlap,
        depth - 2 * rail + 2 * joint_overlap,
        0.075 + joint_overlap,
        bin_material,
    )
    for low, high in (
        (z0 + 0.075, z0 + 0.145),
        (z0 + 0.32, z0 + 0.38),
        (z1 - rail, z1),
    ):
        rect_ring(binmesh, (x0, x1, y0, y1), rail, low, high, bin_material)
    slat_bottom = z0 + 0.145
    slat_h = z1 - rail - slat_bottom
    count = 13
    slat = max(0.016, min(0.024, width / (count * 3)))
    for i in range(count):
        x = x0 + rail + (i + 0.5) * (width - 2 * rail) / count - slat / 2
        add_box(binmesh, x, y0 + rail, slat_bottom, slat, rail, slat_h, bin_material)
        add_box(
            binmesh, x, y1 - 2 * rail, slat_bottom, slat, rail, slat_h, bin_material
        )
    end_count = 6
    for i in range(end_count):
        y = y0 + rail + (i + 0.5) * (depth - 2 * rail) / end_count - slat / 2
        add_box(binmesh, x0 + rail, y, slat_bottom, rail, slat, slat_h, bin_material)
        add_box(
            binmesh, x1 - 2 * rail, y, slat_bottom, rail, slat, slat_h, bin_material
        )
    add_box(
        binmesh,
        x0 + rail,
        cy - 0.025,
        z1 - 0.035,
        width - 2 * rail,
        0.05,
        0.035,
        bin_material,
    )
    if props.get("Facing") == "S":
        distance = y0 + 0.5
        for x in (x0 + rail, x1 - rail):
            z = z0 + 0.12
            binmesh.segment(
                (x, y0, z),
                (x - distance, -0.41, max(0.04, z - 0.818 * distance)),
                0.018,
                bin_material,
                sides=6,
            )
    else:
        distance = x0 + 0.5
        for y in (y0 + rail, y1 - rail):
            z = z0 + 0.12
            binmesh.segment(
                (x0, y, z),
                (-0.418, y - distance, max(0.04, z - 0.818 * distance)),
                0.018,
                bin_material,
                sides=6,
            )
    dx, dy = (-0.075, 0.075) if props.get("Facing") == "E" else (0.082, -0.082)
    mesh.add(binmesh.transformed(dx=dx, dy=dy, dz=-0.013))
    if props["Facing"] == "E":
        box(
            mesh,
            (-0.5, x0 + dx + rail * 1.4, cy + dy - 0.12, cy + dy + 0.12, 0.407, 0.457),
            bin_material,
        )
    else:
        box(
            mesh,
            (cx + dx - 0.12, cx + dx + 0.12, -0.5, y0 + dy + rail * 1.4, 0.407, 0.457),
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
    mesh = source_mesh(name, props, values, image, wood, binwood)
    description = "source-camera fitted solid shelf plank; tile zero also contains the open slatted bin"
    return mesh, description
