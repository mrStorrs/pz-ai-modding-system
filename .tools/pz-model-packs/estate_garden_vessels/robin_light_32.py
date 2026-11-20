"""Build the four source-mapped sections of the RMSGT wall graphic."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = tuple(f"robin_light_{index}" for index in range(32, 36))
PREFIX = "estate_robin_light_32_"
WALL = -0.5
SURFACE = -0.495
CAMERA_K = 78.383666


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _padded_art(image):
    image = image.convert("RGBA")
    padded = Image.new("RGBA", (image.width + 2, image.height + 2))
    padded.paste(image, (1, 1))
    for x in range(image.width):
        padded.putpixel((x + 1, 0), image.getpixel((x, 0)))
        padded.putpixel(
            (x + 1, image.height + 1), image.getpixel((x, image.height - 1))
        )
    for y in range(image.height):
        padded.putpixel((0, y + 1), image.getpixel((0, y)))
        padded.putpixel((image.width + 1, y + 1), image.getpixel((image.width - 1, y)))
    for x, sx in ((0, 0), (image.width + 1, image.width - 1)):
        for y, sy in ((0, 0), (image.height + 1, image.height - 1)):
            padded.putpixel((x, y), image.getpixel((sx, sy)))
    return padded


def _point(u, v):
    y = SURFACE
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / CAMERA_K
    return x, y, z


def _uv(px, py, width, height):
    return (px + 0.5) / (width + 1), (py + 0.5) / (height + 1)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") != "S" or props.get("attachedN") is None:
        raise ValueError(f"Unexpected facing or attachment for {name}: {props}")
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if tuple((canvas_w, canvas_h)) != (128, 256) or image.size != (width, height):
        raise ValueError(f"Unexpected packed source dimensions for {name}: {values}")

    pixels = image.convert("RGBA")
    visible = [pixel[:3] for pixel in pixels.getdata() if pixel[3] > 0]
    if not visible:
        raise ValueError(f"Source art is empty for {name}")
    edge_color = tuple(sorted(channel)[len(visible) // 2] for channel in zip(*visible))
    art_key = PREFIX + name + "_art"
    edge_key = PREFIX + name + "_edge"
    images.setdefault(art_key, _padded_art(pixels))
    _material(images, edge_key, edge_color)

    # The transparent print has no visible frame or backing in the source.
    # Its rear edge contacts the native north-wall plane at y=-0.5.
    x0, y0 = 0.0, 0.0
    x1, y1 = float(width), float(height)
    uv = [
        _uv(x0, y0, width, height),
        _uv(x1, y0, width, height),
        _uv(x1, y1, width, height),
        _uv(x0, y1, width, height),
    ]
    front = [
        _point(ox + x0, oy + y0),
        _point(ox + x1, oy + y0),
        _point(ox + x1, oy + y1),
        _point(ox + x0, oy + y1),
    ]
    back = [(x, WALL, z) for x, _, z in front]
    mesh = Mesh()
    # This ordering faces +Y, toward the room; the rear face closes the sheet.
    mesh.face(front, art_key, uv)
    mesh.face(list(reversed(back)), art_key, list(reversed(uv)))
    for index in range(4):
        nxt = (index + 1) % 4
        mesh.face(
            [front[index], back[index], back[nxt], front[nxt]],
            edge_key,
            [_uv(0, 0, 1, 1), _uv(0, 0, 1, 1), _uv(1, 1, 1, 1), _uv(1, 1, 1, 1)],
        )

    wall_contact = min(point[1] for point in back)
    if abs(wall_contact - WALL) > 1e-9:
        raise ValueError(f"{name} misses its wall support plane: {wall_contact}")
    return (
        mesh,
        "thin transparent source-printed wall sign section contacting attachedN wall plane",
    )
