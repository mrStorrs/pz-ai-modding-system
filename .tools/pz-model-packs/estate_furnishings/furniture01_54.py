"""Three-tier Ro-PZ RF-BS02 shelf with a supported backboard and floor posts."""

from PIL import Image

from model_geometry import Mesh

PREFIX = "estate_rfbs02_shelves_"
NAME = "robin_furniture01_54"
X0, X1 = -0.500, 0.500
Y0, Y1 = -0.200, 0.200
HEIGHT = 2.10
SHELF_TOPS = (0.16, 0.91, 1.63)
SAMPLES = {
    "panel": ((88, 70, 104, 82), (158, 111, 52), 1.16, (32, 32)),
    "shelf_top": ((70, 86, 94, 98), (125, 72, 34), 1.08, (32, 16)),
    "shelf_edge": ((58, 124, 59, 125), (75, 38, 17), 1.12, (16, 16)),
    "frame": ((60, 78, 65, 98), (76, 39, 18), 1.08, (16, 32)),
}


def _full(values, crop):
    image = Image.new("RGBA", (values[6], values[7]))
    image.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return image


def _material(images, source_art, key):
    material = PREFIX + key
    if material in images:
        return material
    rect, fallback, exposure, size = SAMPLES[key]
    values, crop = source_art[NAME]
    patch = _full(values, crop).crop(rect).resize(size, Image.Resampling.NEAREST)
    result = Image.new("RGBA", patch.size)
    src, dst = patch.load(), result.load()
    for y in range(patch.height):
        for x in range(patch.width):
            sample = src[x, y]
            rgb = sample[:3] if sample[3] >= 128 else fallback
            if key == "panel" and not (
                rgb[0] > 120 and rgb[1] > 80 and rgb[0] > rgb[1] * 1.2
            ):
                rgb = fallback
            if key == "shelf_top" and not (
                rgb[0] > rgb[1] * 1.25 and rgb[1] > rgb[2] * 1.25
            ):
                rgb = fallback
            dst[x, y] = tuple(
                min(254, round(channel * exposure)) for channel in rgb
            ) + (255,)
    images[material] = result
    return material


def _uv2(x, y, bounds):
    x0, x1, y0, y1 = bounds
    return ((x - x0) / (x1 - x0), (y - y0) / (y1 - y0))


def _box(mesh, bounds, z0, z1, materials):
    x0, x1, y0, y1 = bounds
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        raise ValueError("Degenerate shelf part")
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        ((a, d, c, b), materials["bottom"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        (
            (e, f, g, h),
            materials["top"],
            tuple(_uv2(x, y, bounds) for x, y, _ in (e, f, g, h)),
        ),
        ((a, b, f, e), materials["front"], ((0, 0), (1, 0), (1, 1), (0, 1))),
        ((d, h, g, c), materials["back"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        ((a, e, h, d), materials["left"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        ((b, c, g, f), materials["right"], ((0, 0), (0, 1), (1, 1), (1, 0))),
    )
    for points, material, uv in faces:
        mesh.face(points, material, list(uv))


def _parts(materials):
    mesh = Mesh()
    panel = {
        side: materials["frame"]
        for side in ("bottom", "top", "front", "back", "left", "right")
    }
    panel["back"] = materials["panel"]
    _box(mesh, (X0, X1, Y0, Y0 + 0.030), 0.0, HEIGHT, panel)

    # End posts overlap the backing and each shelf so every level has real support.
    post_width = 0.038
    post_bounds = (
        (X0 - 0.006, X0 + post_width, Y0 - 0.012, Y0 + 0.058),
        (X1 - post_width, X1 + 0.006, Y0 - 0.012, Y0 + 0.058),
    )
    all_frame = {
        side: materials["frame"]
        for side in ("bottom", "top", "front", "back", "left", "right")
    }
    for bounds in post_bounds:
        _box(mesh, bounds, 0.0, HEIGHT, all_frame)

    shelves = {
        "bottom": materials["shelf_edge"],
        "top": materials["shelf_top"],
        "front": materials["shelf_edge"],
        "back": materials["shelf_edge"],
        "left": materials["shelf_edge"],
        "right": materials["shelf_edge"],
    }
    shelf_bounds = (X0 - 0.010, X1 + 0.010, Y0 + 0.020, Y1)
    thickness = 0.080
    for top in SHELF_TOPS:
        _box(mesh, shelf_bounds, top - thickness, top, shelves)

    # Narrow rails finish the top and the floor edge of the plywood back.
    rail_bounds = (X0 - 0.010, X1 + 0.010, Y0 - 0.012, Y0 + 0.058)
    _box(mesh, rail_bounds, HEIGHT - 0.070, HEIGHT, all_frame)
    _box(mesh, rail_bounds, 0.0, 0.045, all_frame)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if props.get("Facing") != "S" or props.get("ItemHeight") != "60":
        raise ValueError("Unexpected RF-BS02 facing or item height")
    if tuple(values[-2:]) != (128, 256) or source_art is None or NAME not in source_art:
        raise ValueError("Exact restored RF-BS02 source art is required")
    mats = {key: _material(images, source_art, key) for key in SAMPLES}
    raw = _parts(mats)
    result = Mesh()
    for points, material, uv in raw.faces:
        result.face([(x + 0.114, y - 0.114, z) for x, y, z in points], material, uv)
    return (
        result,
        "Three full-width wood shelves joined to a framed plywood back and grounded end posts",
    )
