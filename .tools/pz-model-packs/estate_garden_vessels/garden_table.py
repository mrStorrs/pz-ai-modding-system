"""Estate 39 two-cell garden worktable reconstructed from its four sections."""

import random
from PIL import Image, ImageDraw

from model_geometry import Mesh


PREFIX = "egarden_"
NAMES = {
    "robin_garden01_0": ("E", 0, 1),
    "robin_garden01_2": ("E", 0, 0),
    "robin_garden01_4": ("S", 0, 0),
    "robin_garden01_6": ("S", 1, 0),
}

COLORS = {
    "wood": (141, 107, 63),
    "wood_light": (191, 156, 111),
    "wood_edge": (123, 98, 67),
    "frame": (34, 33, 32),
    "frame_light": (77, 71, 66),
    "slat": (33, 32, 31),
    "slat_edge": (121, 116, 110),
    "peg": (48, 47, 46),
}


def material_images(images):
    for key, color in COLORS.items():
        name = PREFIX + key
        if name not in images:
            rng = random.Random(sum(map(ord, name)))
            image = Image.new("RGBA", (32, 32))
            pixels = image.load()
            for y in range(32):
                for x in range(32):
                    n = rng.randrange(-3, 4)
                    pixels[x, y] = tuple(max(0, min(255, c + n)) for c in color) + (
                        255,
                    )
            if key == "peg":
                draw = ImageDraw.Draw(image)
                for x in range(3, 32, 5):
                    for y in range(3, 32, 5):
                        draw.rectangle((x, y, x + 1, y + 1), fill=(22, 21, 20, 255))
            images[name] = image
    return {key: PREFIX + key for key in COLORS}


def box_faces(bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    return [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]


def canonical_boxes():
    """Return source-measured continuous boards and finite supporting details."""
    boxes = []

    def add(x0, x1, y0, y1, z0, z1, mat):
        boxes.append(((x0, x1, y0, y1, z0, z1), mat))

    x0, x1, y0, y1 = -0.3767, 0.3700, -0.3498, 1.445
    add(x0, x1, y0, y1, 0.598, 0.682, "frame")
    for i in range(9):
        plank_x = x0 + i * (x1 - x0) / 9
        next_x = x0 + (i + 1) * (x1 - x0) / 9
        add(
            plank_x + 0.001,
            next_x - 0.007,
            y0 + 0.061,
            y1 - 0.061,
            0.679,
            0.708,
            "slat",
        )
        add(
            next_x - 0.030,
            next_x - 0.009,
            y0 + 0.061,
            y1 - 0.061,
            0.707,
            0.710,
            "slat_edge",
        )
    add(x0 + 0.019, x1 - 0.019, y0 + 0.022, y1 - 0.022, 0.138, 0.176, "wood_edge")
    for i in range(6):
        x = x0 + 0.022 + 0.116 * i
        add(x, x + 0.11, y0 + 0.024, y1 - 0.024, 0.174, 0.224, "wood_light")
    for y in (y0, y1 - 0.065):
        add(x0 - 0.004, x1 + 0.004, y, y + 0.065, 0.671, 0.714, "wood")
        for x in (x0, x1 - 0.081):
            add(x, x + 0.081, y, y + 0.073, 0, 0.604, "frame")

    # The two backs meet directly below a continuous timber cap.
    px0, px1 = -0.355, -0.325
    py0, py1 = -0.34, 0.52
    pz0, pz1 = 0.686, 1.245
    add(px0 - 0.025, px1 + 0.025, py0 - 0.025, y1, pz1 - 0.035, pz1 + 0.015, "wood")
    add(
        px0 - 0.025,
        px1 + 0.025,
        py0 - 0.025,
        py1 + 0.025,
        pz0 - 0.021,
        pz0 + 0.015,
        "wood_edge",
    )
    for y in (py0 - 0.013, py1 - 0.012, y1 - 0.024):
        add(px0 - 0.025, px1 + 0.025, y, y + 0.026, pz0, pz1, "wood_edge")
    add(px0, px1, py0 + 0.003, py1 - 0.003, pz0 + 0.013, pz1 - 0.025, "peg")
    add(px0, px1, py1 - 0.005, y1, 0.701, pz1 - 0.025, "wood_light")

    for x in (-0.34, -0.147):
        add(x, x + 0.19, 0.518, 1.427, 1.139, 1.191, "wood_light")
    for y in (0.545, 1.357):
        add(-0.22, -0.165, y, y + 0.058, 0.706, 1.141, "frame_light")
    add(-0.345, -0.071, 0.518, 1.427, 1.112, 1.141, "wood")
    return boxes


def rotate_e_to_s(point):
    x, y, z = point
    return (y, x, z)


def build_section(facing, gx, gy, mats):
    cx0, cx1, cy0, cy1 = gx - 0.5, gx + 0.5, gy - 0.5, gy + 0.5
    mesh = Mesh()
    for bounds, material in canonical_boxes():
        x0, x1, y0, y1, z0, z1 = bounds
        corners = [
            (x0, y0, z0),
            (x1, y0, z0),
            (x0, y1, z0),
            (x1, y1, z0),
            (x0, y0, z1),
            (x1, y0, z1),
            (x0, y1, z1),
            (x1, y1, z1),
        ]
        if facing == "S":
            corners = [rotate_e_to_s(point) for point in corners]
        xs, ys = [p[0] for p in corners], [p[1] for p in corners]
        bx0, bx1 = max(min(xs), cx0), min(max(xs), cx1)
        by0, by1 = max(min(ys), cy0), min(max(ys), cy1)
        if bx1 - bx0 < 1e-6 or by1 - by0 < 1e-6:
            continue
        clipped = (bx0 - gx, bx1 - gx, by0 - gy, by1 - gy, z0, z1)
        # Cross-cell boards are split at cell planes; the assembled neighboring
        # section owns the complementary boundary, avoiding duplicated caps.
        for face in box_faces(clipped):
            xyz = list(zip(*face))
            constant_x = max(xyz[0]) - min(xyz[0]) < 1e-8
            constant_y = max(xyz[1]) - min(xyz[1]) < 1e-8
            omit = False
            if constant_x:
                local_x = xyz[0][0]
                at_section_edge = abs(abs(local_x) - 0.5) < 1e-7
                if (
                    at_section_edge
                    and min(xs) < gx + local_x - 1e-7
                    and max(xs) > gx + local_x + 1e-7
                ):
                    omit = True
            if constant_y:
                local_y = xyz[1][0]
                at_section_edge = abs(abs(local_y) - 0.5) < 1e-7
                if (
                    at_section_edge
                    and min(ys) < gy + local_y - 1e-7
                    and max(ys) > gy + local_y + 1e-7
                ):
                    omit = True
            if not omit:
                uv = None
                if material == "peg" and (
                    (facing == "E" and constant_x) or (facing == "S" and constant_y)
                ):
                    uv = [
                        ((along - y0) / (y1 - y0), (z1 - z) / (z1 - z0))
                        for a, b, z in face
                        for along in ((b + gy) if facing == "E" else (a + gx),)
                    ]
                mesh.face(face, mats[material], uv)
    return mesh


def world_face_key(face, gx, gy):
    return tuple(
        sorted((round(p[0] + gx, 7), round(p[1] + gy, 7), round(p[2], 7)) for p in face)
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, gx, gy = NAMES[name]
    mats = material_images(images)
    mesh = build_section(facing, gx, gy, mats)
    neighbor = {
        "robin_garden01_0": "robin_garden01_2",
        "robin_garden01_2": "robin_garden01_0",
        "robin_garden01_4": "robin_garden01_6",
        "robin_garden01_6": "robin_garden01_4",
    }[name]
    neighbor_facing, ngx, ngy = NAMES[neighbor]
    other = build_section(neighbor_facing, ngx, ngy, mats)
    shared = {world_face_key(face, ngx, ngy) for face, _, _ in other.faces}
    mesh.faces = [
        item for item in mesh.faces if world_face_key(item[0], gx, gy) not in shared
    ]
    return (
        mesh,
        "two-cell slatted garden worktable with lower shelf, supported end ledge and perforated board",
    )
