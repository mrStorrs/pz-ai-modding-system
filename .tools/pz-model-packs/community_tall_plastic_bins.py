"""Build the two observed empty tall-plastic-bin facings."""

from hashlib import sha256
import json
from math import cos, radians, sin

from PIL import Image

from model_geometry import Mesh
from open_container_finishes import finish_open_container

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = ("trash_containers_tk_01_2", "trash_containers_tk_01_3")
PREFIX = "community_tall_plastic_bins_"
SOURCE_VALUES = {
    "trash_containers_tk_01_2": [819, 843, 62, 83, 33, 153, 128, 256],
    "trash_containers_tk_01_3": [753, 923, 62, 83, 33, 153, 128, 256],
}
SOURCE_HASHES = {
    "trash_containers_tk_01_2": "ee31a16336aa27b8d991e253d4fba3070e9dc54a406c958f4b58e30a6e4f3cc9",
    "trash_containers_tk_01_3": "a535bb58a353e487e298b78615e79522a6badb85e5c7ca61d8146c637bd5c9a0",
}
SOURCE_PROPS = {
    "trash_containers_tk_01_2": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "ContainerCapacity": "10",
        "CustomName": "Tall Plastic Bin",
        "Facing": "E",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTrashCan": "",
        "Material": "Plastic",
        "Material2": "PlasticBag",
        "PickUpWeight": "9",
        "container": "bin",
        "solidtrans": "",
    },
    "trash_containers_tk_01_3": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "ContainerCapacity": "10",
        "CustomName": "Tall Plastic Bin",
        "Facing": "S",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTrashCan": "",
        "Material": "Plastic",
        "Material2": "PlasticBag",
        "PickUpWeight": "9",
        "container": "bin",
        "solidtrans": "",
    },
}
SOURCE_SIZE = (128, 256)
SOURCE_CAMERA = (0.519615, 0.69282, 0.5)
SOURCE_UV_SIZE = SOURCE_SIZE
HEIGHT_SCALE = 0.95


def _source_hash(values, image):
    return sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _median_color(pixels, fallback):
    if not pixels:
        return tuple(fallback)
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def _sample_palette(source_art):
    opaque = []
    mouth = []
    highlights = []
    for name in NAMES:
        values, crop = source_art[name]
        rgba = crop.convert("RGBA")
        px = rgba.load()
        for y in range(rgba.height):
            for x in range(rgba.width):
                color = px[x, y]
                if color[3] >= 200:
                    opaque.append(color[:3])
                    if x < 58 and y < 35:
                        mouth.append(color[:3])
                    if max(color[:3]) >= 145:
                        highlights.append(color[:3])
    return {
        "plastic": _median_color(opaque, (128, 130, 130)),
        "mouth": _median_color(mouth, (125, 127, 128)),
        "rim": _median_color(highlights, (164, 165, 164)),
    }


def _flat(images, label, rgb):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _source_finish(images, source_art, facing, palette):
    key = PREFIX + "source_projection_" + facing
    if key in images:
        return key
    image = Image.new("RGBA", SOURCE_SIZE, palette["plastic"] + (255,))
    name = "trash_containers_tk_01_2" if facing == "E" else "trash_containers_tk_01_3"
    values, crop = source_art[name]
    crop = crop.convert("RGBA")
    src = crop.load()
    dst = image.load()
    ox, oy = values[4:6]
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = src[x, y]
            if a < 128:
                continue
            base = palette["plastic"]
            alpha = a / 255
            dst[x + ox, y + oy] = tuple(
                round(base[i] * (1 - alpha) + (r, g, b)[i] * alpha) for i in range(3)
            ) + (255,)
    images[key] = image
    return key


def _rounded_rect_ring(half_x, half_y, radius, z, steps=4):
    radius = min(radius, half_x * 0.3, half_y * 0.3)
    out = []
    corners = (
        (half_x - radius, -half_y + radius, 270),
        (half_x - radius, half_y - radius, 0),
        (-half_x + radius, half_y - radius, 90),
        (-half_x + radius, -half_y + radius, 180),
    )
    for corner, (cx, cy, start) in enumerate(corners):
        for step in range(steps):
            angle = radians(start + 90 * step / (steps - 1))
            out.append((cx + radius * cos(angle), cy + radius * sin(angle), z))
    return out


def _uv_planar(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda i: spans[i], reverse=True)[:2]
    u_axis, v_axis = axes
    u_min, v_min = min(p[u_axis] for p in points), min(p[v_axis] for p in points)
    u_span, v_span = spans[u_axis] or 1, spans[v_axis] or 1
    return [
        ((p[u_axis] - u_min) / u_span, (p[v_axis] - v_min) / v_span) for p in points
    ]


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _connect_rings(mesh, lower, upper, material, reverse=False):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        points = [lower[i], lower[j], upper[j], upper[i]]
        if reverse:
            points.reverse()
        mesh.face(points, material, _uv_planar(points))


def _cap(mesh, points, material, reverse=False):
    points = list(reversed(points)) if reverse else list(points)
    mesh.face(points, material, _uv_planar(points))


def _add_box(mesh, bounds, material):
    part = Mesh()
    part.box(*bounds, material)
    for index, (points, key, _) in enumerate(part.faces):
        part.faces[index] = (points, key, _uv_planar(points))
    mesh.add(part)


def _normal(points):
    return _cross(points[0], points[1], points[2])


def _build_canonical():
    outer = PREFIX + "plastic_outer"
    inner = PREFIX + "plastic_inner"
    rim = PREFIX + "plastic_rim"
    base = PREFIX + "plastic_base"
    interior = PREFIX + "plastic_floor"
    mesh = Mesh()

    bottom = _rounded_rect_ring(0.233, 0.110, 0.022, 0.0)
    low = _rounded_rect_ring(0.241, 0.118, 0.024, 0.035)
    side_low = _rounded_rect_ring(0.247, 0.126, 0.026, 0.065)
    side_high = _rounded_rect_ring(0.253, 0.187, 0.034, 0.645)
    neck = _rounded_rect_ring(0.277, 0.207, 0.036, 0.682)
    rim_top = _rounded_rect_ring(0.282, 0.213, 0.038, 0.730)
    opening_top = _rounded_rect_ring(0.250, 0.181, 0.030, 0.730)
    opening_lip = _rounded_rect_ring(0.250, 0.181, 0.030, 0.697)
    inside_bottom = _rounded_rect_ring(0.181, 0.085, 0.020, 0.105)

    _cap(mesh, bottom, base, reverse=True)
    _connect_rings(mesh, bottom, low, outer)
    _connect_rings(mesh, low, side_low, outer)
    _connect_rings(mesh, side_low, side_high, outer)
    _connect_rings(mesh, side_high, neck, outer)
    _connect_rings(mesh, neck, rim_top, rim)
    _connect_rings(mesh, rim_top, opening_top, rim)
    _connect_rings(mesh, opening_lip, inside_bottom, inner)
    _cap(mesh, inside_bottom, interior)

    # The rolled lip returns from the open top into the cavity.
    _connect_rings(mesh, opening_top, opening_lip, inner)

    for side in (-1, 1):
        y0, y1 = (side * 0.196, side * 0.217) if side > 0 else (-0.217, -0.196)
        for center_x in (-0.207, 0.207):
            _add_box(
                mesh, (center_x - 0.018, center_x + 0.018, y0, y1, 0.590, 0.676), base
            )

    mesh.faces[:] = [
        ([(x, y, z * HEIGHT_SCALE) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    original_props = {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    }
    if original_props != SOURCE_PROPS[name] or values != SOURCE_VALUES[name]:
        raise ValueError(
            f"Unexpected audited tall-bin source for {name}: {props} {values}"
        )
    if image.size != (values[2], values[3]) or values[-2:] != [128, 256]:
        raise ValueError(
            f"Unexpected packed source image for {name}: {values} / {image.size}"
        )
    if not source_art or set(NAMES) - set(source_art):
        raise ValueError("Both original tall-bin facing canvases are required")
    for sprite in NAMES:
        src_values, src_image = source_art[sprite]
        if (
            src_values != SOURCE_VALUES[sprite]
            or _source_hash(src_values, src_image) != SOURCE_HASHES[sprite]
        ):
            raise ValueError(f"Original source hash drift for {sprite}")
    palette = _sample_palette(source_art)
    for label, color in (
        ("plastic_outer", palette["plastic"]),
        ("plastic_inner", palette["mouth"]),
        ("plastic_rim", palette["rim"]),
        ("plastic_base", palette["plastic"]),
        ("plastic_floor", palette["mouth"]),
    ):
        _flat(images, label, color)
    facing = props["Facing"]
    source_key = _source_finish(images, source_art, facing, palette)
    mesh = _build_canonical()
    degrees = {"S": 0, "E": 270}[facing]
    if degrees:
        mesh = mesh.transformed(degrees)
    finish_open_container(
        mesh,
        source_key,
        PREFIX + "plastic_outer",
        PREFIX + "plastic_inner",
        values,
        images,
        texture_prefix=source_key + "_",
    )
    return (
        mesh,
        "Tall pale gray tapered open plastic bin with a rolled rim, rounded corners, true inner floor and four molded lugs.",
    )
