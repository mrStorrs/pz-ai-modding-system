"""Finite source-fitted geometry for Constown's striped wall canopy."""

from collections import deque

from PIL import Image
from model_geometry import Mesh


FAMILY = "constown_red_striped_canopy"
NAMES = ("pineville_tiles_03_10", "pineville_tiles_03_22")
TURNS = {"S": 0, "E": 270}
CAMERA_Z = 78.383666
WIDTH = 1.0
HALF_WIDTH = WIDTH / 2
FRONT_Y = 0.5
BACK_Y = -0.5
BACK_Z = 2.445
FRONT_Z = 2.24
VALANCE_BOTTOM_Z = 1.995
ROOF_THICKNESS = 0.03
BRACKET_RADIUS = 0.008
CLOTH_SOURCE_HEIGHT = 99


def _project(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_Z * z)


def _source_uv(point, values):
    px, py = _project(point)
    crop_x, crop_y, width = values[4], values[5], values[2]
    height = min(CLOTH_SOURCE_HEIGHT, values[3])
    return (
        max(0.0, min(1.0, (px - crop_x) / width)),
        max(0.0, min(1.0, (py - crop_y) / height)),
    )


def _projected_cloth(image):
    source = image.convert("RGBA").crop(
        (0, 0, image.width, min(CLOTH_SOURCE_HEIGHT, image.height))
    )
    width, height = source.size
    pixels = list(source.getdata())
    valid = [None] * len(pixels)
    queue = deque()
    for index, (r, g, b, alpha) in enumerate(pixels):
        is_red = r > g * 1.42 and r > b * 1.20
        is_ivory = min(r, g, b) > 135 and max(r, g, b) - min(r, g, b) < 75
        if alpha >= 128 and (is_red or is_ivory):
            valid[index] = (r, g, b, 255)
            queue.append(index)
    if not queue:
        raise ValueError("source canopy has no opaque red/ivory cloth samples")
    while queue:
        index = queue.popleft()
        x, y = index % width, index // width
        for neighbor in (
            (index - 1) if x else -1,
            (index + 1) if x + 1 < width else -1,
            (index - width) if y else -1,
            (index + width) if y + 1 < height else -1,
        ):
            if neighbor >= 0 and valid[neighbor] is None:
                valid[neighbor] = valid[index]
                queue.append(neighbor)
    out = Image.new("RGBA", source.size)
    out.putdata(valid)
    return out


def _palette(rgb):
    return Image.new("RGBA", (16, 16), tuple(int(v) for v in rgb) + (255,))


def _mean_rgb(samples):
    if not samples:
        raise ValueError("source support has no sampled finish pixels")
    return tuple(
        round(sum(pixel[i] for pixel in samples) / len(samples)) for i in range(3)
    )


def _source_metal(image, facing):
    source = image.convert("RGBA")
    bounds = (72, 53, 128, 100) if facing == "S" else (0, 55, 62, 99)
    colors = []
    for y in range(bounds[1], min(bounds[3], source.height)):
        for x in range(bounds[0], min(bounds[2], source.width)):
            r, g, b, alpha = source.getpixel((x, y))
            if (
                alpha >= 128
                and max(r, g, b) > 25
                and max(r, g, b) < 180
                and max(r, g, b) - min(r, g, b) < 45
            ):
                colors.append((r, g, b))
    return _mean_rgb(colors)


def _roof_profile(y):
    return BACK_Z + (FRONT_Z - BACK_Z) * ((y - BACK_Y) / (FRONT_Y - BACK_Y))


def _faces():
    """Build the six physical faces of the closed roof-and-valance shell."""
    left, right = -HALF_WIDTH, HALF_WIDTH
    a0 = (left, BACK_Y, BACK_Z)
    a1 = (right, BACK_Y, BACK_Z)
    b0 = (left, FRONT_Y, FRONT_Z)
    b1 = (right, FRONT_Y, FRONT_Z)
    c0 = (left, FRONT_Y, VALANCE_BOTTOM_Z)
    c1 = (right, FRONT_Y, VALANCE_BOTTOM_Z)
    d_y = FRONT_Y - 0.035
    d0 = (left, d_y, VALANCE_BOTTOM_Z)
    d1 = (right, d_y, VALANCE_BOTTOM_Z)
    e0 = (left, d_y, _roof_profile(d_y) - ROOF_THICKNESS)
    e1 = (right, d_y, _roof_profile(d_y) - ROOF_THICKNESS)
    f0 = (left, BACK_Y, BACK_Z - ROOF_THICKNESS)
    f1 = (right, BACK_Y, BACK_Z - ROOF_THICKNESS)
    return {
        "top": [a0, a1, b1, b0],
        "front": [b0, b1, c1, c0],
        "bottom_edge": [c0, c1, d1, d0],
        "valance_back": [d0, d1, e1, e0],
        "underside": [e0, e1, f1, f0],
        "wall_back": [f0, f1, a1, a0],
        "side_left_roof": [a0, b0, e0, f0],
        "side_left_valance": [b0, c0, d0, e0],
        "side_right_roof": [f1, e1, b1, a1],
        "side_right_valance": [e1, d1, c1, b1],
    }


def _face(mesh, points, material, values, uv_projected=False):
    uv = [_source_uv(point, values) for point in points] if uv_projected else None
    mesh.face(points, material, uv)


def _canopy(mesh, material, underside, values):
    faces = _faces()
    for key in (
        "top",
        "front",
        "bottom_edge",
        "side_left_roof",
        "side_left_valance",
        "side_right_roof",
        "side_right_valance",
    ):
        _face(mesh, faces[key], material, values, uv_projected=True)
    for key in ("valance_back", "underside", "wall_back"):
        _face(mesh, faces[key], underside, values)


def _supports(mesh, steel):
    for side in (-1, 1):
        x = side * (HALF_WIDTH - 0.045)
        for z in (2.045, 2.365):
            mesh.box(
                x - 0.025,
                x + 0.025,
                BACK_Y,
                BACK_Y + 0.035,
                z - 0.035,
                z + 0.035,
                steel,
            )
        low = (x, BACK_Y + 0.018, 2.045)
        eave = (x, 0.365, _roof_profile(0.365) - 0.017)
        high = (x, BACK_Y + 0.018, 2.365)
        for start, end in ((low, eave), (eave, high)):
            mesh.segment(start, end, BRACKET_RADIUS, steel, 6)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source_art is required for source-projected cloth")
    facing = props.get("Facing")
    attachment = (
        "attachedN" if facing == "S" else "attachedW" if facing == "E" else None
    )
    if (
        facing not in TURNS
        or props.get("MoveType") != "WallObject"
        or attachment is None
        or attachment not in props
    ):
        raise ValueError("unexpected canopy facing or wall-attachment metadata")

    key = FAMILY + "_cloth_" + name
    projected = _projected_cloth(source_art[name][1])
    if key in images and images[key].tobytes() != projected.tobytes():
        raise ValueError("source texture key collision: " + key)
    images[key] = projected
    metal_key = FAMILY + "_support_" + name
    if metal_key not in images:
        images[metal_key] = _palette(_source_metal(source_art[name][1], facing))
    underside_key = FAMILY + "_underside_" + name
    if underside_key not in images:
        reds = []
        for r, g, b, alpha in source_art[name][1].convert("RGBA").getdata():
            if alpha >= 128 and r > g * 1.42 and r > b * 1.20:
                reds.append((r, g, b))
        sampled = _mean_rgb(reds)
        images[underside_key] = _palette(tuple(round(c * 0.62) for c in sampled))

    canonical = Mesh()
    _canopy(canonical, key, underside_key, values)
    _supports(canonical, metal_key)
    placed = canonical.transformed(degrees=TURNS[facing])

    # Refit source-projected fabric UVs after rotating the object-space model.
    rotated = []
    for points, material, current_uv in placed.faces:
        projected = material == key
        uv = (
            [_source_uv(point, values) for point in points] if projected else current_uv
        )
        rotated.append((points, material, uv))
    placed.faces = rotated
    return (
        placed,
        "closed striped fabric canopy with hanging valance and paired wall-mounted triangular metal braces",
    )
