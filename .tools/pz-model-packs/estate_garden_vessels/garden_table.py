"""Estate 39 two-cell garden worktable reconstructed from its four sections."""

import random
from PIL import Image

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
    "peg": (26, 26, 26),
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
            images[name] = image
    return {key: PREFIX + key for key in COLORS}


def box_faces(bounds, material):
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

    # Match the differing authored end-section footprints; the first cell has
    # a narrower lower shelf, while both worktop sections meet at the grid seam.
    x0, x1, y0, y1 = -0.3767, 0.3231, -0.3498, 1.5
    add(x0, x1, y0, y1, 0.5737, 0.689, "frame")
    for i in range(9):
        plank_x = x0 + i * (x1 - x0) / 9
        next_x = x0 + (i + 1) * (x1 - x0) / 9
        add(
            plank_x + 0.001,
            next_x - 0.010,
            y0 + 0.002,
            y1 - 0.002,
            0.688,
            0.693,
            "slat",
        )
        add(
            next_x - 0.009,
            next_x - 0.001,
            y0 + 0.002,
            y1 - 0.002,
            0.688,
            0.693,
            "slat_edge",
        )
    add(-0.3364, 0.394, 0.496, 1.5, 0.1542, 0.165, "wood_edge")
    add(-0.085, 0.391, -0.2723, 0.504, 0.156, 0.164, "wood_edge")
    for x0, x1, y0, y1, lift in (
        (-0.085, 0.392, -0.2703, 0.501, 0),
        (-0.3364, 0.394, 0.498, 1.498, 0.001),
    ):
        for i in range(5):
            plank_x = x0 + i * (x1 - x0) / 5
            next_x = x0 + (i + 1) * (x1 - x0) / 5
            add(
                plank_x + 0.002,
                next_x - 0.007,
                y0,
                y1,
                0.163 + lift,
                0.2512 + lift,
                "wood_light",
            )
            add(
                next_x - 0.006,
                next_x - 0.001,
                y0,
                y1,
                0.163 + lift,
                0.2512 + lift,
                "wood_edge",
            )

    # The source sections show one long side panel, one near post and two
    # offset end supports; keep those authored placements instead of a regular
    # four-corner proxy.
    add(-0.377, -0.297, 0.5, 1.5, 0.0, 0.578, "frame")
    add(0.2504, 0.3298, -0.3412, -0.2016, 0.0, 0.578, "frame")
    add(0.2504, 0.3298, 1.3604, 1.5, 0.0, 0.578, "frame")
    add(-0.3768, -0.2974, 0.5, 1.5, 0.12, 0.54, "frame_light")

    # The perforated board stands along the source-observed back edge of the
    # first section. Its lattice uses real openings rather than a painted mask.
    px0, px1 = -0.355, -0.325
    py0, py1 = -0.34, 0.52
    pz0, pz1 = 0.689, 1.245
    add(
        px0 - 0.025,
        px1 + 0.025,
        py0 - 0.025,
        py1 + 0.025,
        pz1 - 0.035,
        pz1 + 0.015,
        "wood",
    )
    add(
        px0 - 0.025,
        px1 + 0.025,
        py0 - 0.025,
        py1 + 0.025,
        pz0 - 0.035,
        pz0 + 0.015,
        "wood_edge",
    )
    add(px0 - 0.025, px1 + 0.025, py0 - 0.025, py0 + 0.005, pz0, pz1, "wood_edge")
    add(px0 - 0.025, px1 + 0.025, py1 - 0.005, py1 + 0.025, pz0, pz1, "wood_edge")
    add(-0.3767, px0 - 0.024, py0, py1, pz0, pz0 + 0.035, "wood_edge")
    cols, rows = 6, 6
    gy0, gy1 = py0 + 0.032, py1 - 0.032
    gz0, gz1 = pz0 + 0.016, pz1 - 0.036
    span_y, span_z = gy1 - gy0, gz1 - gz0
    bar = 0.043
    for j in range(rows + 1):
        z = gz0 + j * span_z / rows
        add(px0, px1, gy0, gy1, z - bar / 2, z + bar / 2, "frame_light")
    for i in range(cols + 1):
        y = gy0 + i * span_y / cols
        add(px0, px1, y - bar / 2, y + bar / 2, gz0, gz1, "frame_light")

    # The opposite end has a shallow timber shelf and its two rising brackets.
    sy0, sy1 = 0.99, 1.39
    for x in (-0.34, -0.12, 0.10):
        add(x, x + 0.19, sy0, sy1, 1.43, 1.48, "wood_light")
    for x in (-0.355, 0.255):
        add(x, x + 0.075, 1.25, 1.34, 0.69, 1.43, "wood_edge")
    add(-0.28, 0.25, 1.30, 1.34, 1.245, 1.43, "wood")
    # A pale slatted apron is visible below this end shelf.
    for z in (0.82, 0.88, 0.94):
        add(-0.29, 0.25, 1.30, 1.34, z, z + 0.035, "wood")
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
        for face in box_faces(clipped, mats[material]):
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
                mesh.face(face, mats[material])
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
