"""Finite, source-fitted framed gas-mask paintings on their observed wall planes."""

from collections import deque

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_artworks_4", "pineville_artworks_5"}
PREFIX = "constown_gas_mask_painting_"
K = 78.383666
WALL = -0.5
FRONT = -0.48

# Pixel-edge corners of the opaque outer frame contour on each restored 128x256 canvas.
# The opposite diagonal is the projected horizontal edge of the same planar rectangle.
CORNERS = {
    "pineville_artworks_4": {
        "facing": "E",
        "upper_left": (9.5, 53.5),
        "upper_right": (63.5, 26.5),
        "lower_left": (9.5, 143.5),
        "lower_right": (63.5, 116.5),
    },
    "pineville_artworks_5": {
        "facing": "S",
        "upper_left": (65.5, 27.5),
        "upper_right": (119.5, 54.5),
        "lower_left": (65.5, 117.5),
        "lower_right": (119.5, 144.5),
    },
}


def _source_canvas(images, name, values, crop):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    todo = deque()
    for y in range(canvas.height):
        for x in range(canvas.width):
            p = pixels[x, y]
            if p[3] >= 128:
                pixels[x, y] = (*p[:3], 255)
                todo.append((x, y))
    if not todo:
        raise ValueError(f"No opaque painting pixels for {name}")
    while todo:
        x, y = todo.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 128 and 0 <= ny < 256 and pixels[nx, ny][3] < 128:
                pixels[nx, ny] = pixels[x, y]
                todo.append((nx, ny))
    images[key] = canvas
    return key


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _back_color(crop):
    pixels = []
    for y in range(crop.height):
        for x in range(crop.width):
            rgba = crop.getpixel((x, y))
            if rgba[3] >= 128 and (
                x < 4 or x >= crop.width - 4 or y < 4 or y >= crop.height - 4
            ):
                pixels.append(rgba[:3])
    if not pixels:
        pixels = [p[:3] for p in crop.getdata() if p[3] >= 128]
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def _point(facing, u, v, plane):
    if facing == "S":
        y = plane
        x = (u - 64) / 64 + y
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255)))


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _box(mesh, name, back_plane, source, back_material, facing):
    front = (
        [
            _point(facing, *CORNERS[name][key], FRONT)
            for key in ("lower_left", "upper_left", "upper_right", "lower_right")
        ]
        if facing == "S"
        else [
            _point(facing, *CORNERS[name][key], FRONT)
            for key in ("lower_right", "lower_left", "upper_left", "upper_right")
        ]
    )
    back = []
    for x, y, z in front:
        back.append((x, back_plane, z) if facing == "S" else (back_plane, y, z))
    center = tuple(sum(p[i] for p in front + back) / 8 for i in range(3))
    faces = [
        (front, source),
        (back[::-1], back_material),
    ]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(([front[i], front[j], back[j], back[i]], source))
    for points, material in faces:
        n = _normal(points)
        midpoint = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
        if sum(n[k] * (midpoint[k] - center[k]) for k in range(3)) < 0:
            points = list(reversed(points))
        uv = (
            [_projected_uv(p) for p in points]
            if material == source
            else [(0.5, 0.5)] * len(points)
        )
        mesh.face(points, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = CORNERS[name]
    if (
        props.get("Facing") != expected["facing"]
        or props.get("MoveType") != "WallObject"
    ):
        raise ValueError(f"Unexpected facing or placement type for {name}: {props}")
    if (
        props.get("CustomName") != "Painting"
        or props.get("GroupName") != "Gas mask 666"
    ):
        raise ValueError(f"Unexpected original identity for {name}: {props}")
    attachments = {
        key for key in ("attachedW", "attachedN", "attachedS") if key in props
    }
    expected_attachments = (
        {"attachedW"} if expected["facing"] == "E" else {"attachedN", "attachedS"}
    )
    if attachments != expected_attachments:
        raise ValueError(
            f"Unexpected original wall attachments for {name}: {attachments}"
        )
    if tuple(values[-2:]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(
            f"Source packing/canvas scale changed for {name}: {values}, {image.size}"
        )
    source = _source_canvas(images, name, values, image)
    back_color = _back_color(image)
    back = _flat(images, PREFIX + "back_" + name, back_color)
    mesh = Mesh()
    _box(mesh, name, WALL, source, back, expected["facing"])
    if mesh.triangles() != 12:
        raise ValueError(f"Unexpected framed-panel shell triangle count for {name}")
    return mesh, (
        f"Finite 0.04-unit wall-mounted framed gas-mask painting, {expected['facing']} facing; "
        f"source-fitted 0.844 by 1.148-unit front; original 128x256 art on the exposed face; "
        f"back plane contacts wall at {WALL}"
    )
