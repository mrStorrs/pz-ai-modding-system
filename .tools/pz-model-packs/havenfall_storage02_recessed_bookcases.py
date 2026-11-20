"""Built-in two-column HavenFall bookcases with closed, recessed shelving."""

from hashlib import sha256
from statistics import median

from PIL import Image

from erikas_white_shelves import _union_mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "HavenFall"
PREFIX = "havenfall_storage_bookcases_"
NAMES = {
    "HavenFall-Storage-02_104": ("E", 5, 8),
    "HavenFall-Storage-02_112": ("S", 5, 8),
    "HavenFall-Storage-02_105": ("E", 6, 7),
    "HavenFall-Storage-02_113": ("S", 6, 7),
}
SOURCE_RECORDS = {
    "HavenFall-Storage-02_104": (
        (832, 421, 67, 256, 0, 0, 128, 256),
        "d34be3e61de0cca0adb5f59654789b9b5ac9070656566f627848133c88e0e000",
    ),
    "HavenFall-Storage-02_105": (
        (641, 627, 67, 256, 0, 0, 128, 256),
        "d34be3e61de0cca0adb5f59654789b9b5ac9070656566f627848133c88e0e000",
    ),
    "HavenFall-Storage-02_112": (
        (194, 665, 87, 248, 40, 0, 128, 256),
        "817af42ddaab1f8e4e3a0488c31b6de8fd04ba6eb755cbb251793beb05f06d0e",
    ),
    "HavenFall-Storage-02_113": (
        (571, 627, 68, 226, 59, 0, 128, 256),
        "313ce11587bb5907c5cefb52b798b4945bd221bd64097d4e45c6011fd54e5e0e",
    ),
}
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "ContainerCapacity": "100",
    "CustomName": "Shelves",
    "IsMoveAble": "",
    "Material": "Wood",
    "Material2": "Screws",
    "MaterialType": "Wood",
    "PickUpWeight": "30",
    "ScrapSize": "Large",
    "container": "shelves",
}


def _shelf_boxes(width, depth, height, rows):
    half_width = width * 0.5
    back = min(depth * 0.35, 0.023)
    edge = 0.028
    board = 0.024 if rows == 8 else 0.029
    bounds = (-half_width, half_width)
    boxes = [
        (0, back, *bounds, 0, height),
        (0, depth, -half_width, -half_width + edge, 0, height),
        (0, depth, half_width - edge, half_width, 0, height),
        (0, depth, -0.014, 0.014, board, height - board),
        (0, depth, *bounds, 0, board),
        (0, depth, *bounds, height - board, height),
    ]
    for row in range(1, rows):
        h = height * row / rows
        boxes.append((0, depth, *bounds, h - board * 0.5, h + board * 0.5))
    return boxes


def _wood_finish(image):
    samples = [p[:3] for p in image.getdata() if p[3] >= 220]
    base = tuple(median(p[channel] for p in samples) for channel in range(3))
    field = Image.new("RGBA", (32, 32))
    colors = []
    for y in range(32):
        for x in range(32):
            seam = 0.83 if x in (0, 10, 21, 31) else 1
            grain = (x * 19 + y // 2 * 13 + x * y % 17) % 19
            shade = seam * (0.89 + grain * 0.013)
            colors.append(tuple(min(255, round(c * shade)) for c in base) + (255,))
    field.putdata(colors)
    return field


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing, design, rows = NAMES[name]
    properties = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if properties != {
        **SOURCE_PROPERTIES,
        "Facing": facing,
        "GroupName": f"ESHF_bookcase{design:02}",
    }:
        raise ValueError(f"Audited HavenFall shelf properties changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall shelf artwork is required: {name}")
    record, digest = SOURCE_RECORDS[name]
    for candidate, crop in ((values, image), source_art[name]):
        if (
            tuple(candidate) != record
            or crop.mode != "RGBA"
            or crop.size != record[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall shelf artwork changed: {name}")

    key = PREFIX + name + "_wood"
    if key not in images:
        images[key] = _wood_finish(image)
    if design == 5:
        width, depth = 0.99, 0.05
        x0, y0, x1, y1 = (
            image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
        )
        height = (y1 - y0 - 32 * (width + depth)) / 78.383666
        delta = ((x0 + x1) * 0.5 + values[4] - 64) / 64
        sum_xy = (y1 + values[5] - 224 - 16 * (width + depth)) / 32
        center = ((sum_xy + delta) * 0.5, (sum_xy - delta) * 0.5)
    else:
        width, depth, height = 0.97, 0.066, 2.46
        center = (-0.4670, 0.0156) if facing == "E" else (-0.0036, -0.4670)

    mesh = _union_mesh(key, _shelf_boxes(width, depth, height, rows))
    for i, (vertices, material, _) in enumerate(mesh.faces):
        span = max(p[1] for p in vertices) - min(p[1] for p in vertices)
        uv = [
            (
                min(1, max(0, y / width + 0.5 if span else x / depth)),
                min(1, max(0, 1 - z / height)),
            )
            for x, y, z in vertices
        ]
        mesh.faces[i] = vertices, material, uv
    cx, cy = center
    if facing == "E":
        mesh = mesh.transformed(dx=cx - depth * 0.5, dy=cy)
    else:
        mesh = mesh.transformed(90, dx=cx, dy=cy - depth * 0.5)
    canvas = Image.new("RGBA", record[-2:])
    canvas.alpha_composite(image, record[4:6])
    finish_source_surfaces(mesh, canvas, images, PREFIX + name + "_")
    return (
        mesh,
        f"Built-in wooden two-column shelving with {rows} rows of genuinely recessed cubbies.",
    )
