"""Raised timber strip stand with a two-step center stair for Constown42."""

from collections import deque
import hashlib
import json
import math
import statistics

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_tiles_03_8"
PREFIX = "constown_strip_stand_stairs_"
PAD = 2
K = 78.383666
SURFACE = 16
VIEWPOINT_Z = 2.4494896
HEIGHT = SURFACE * VIEWPOINT_Z / 96.0
THICKNESS = 0.035
SOURCE_VALUES = (520, 0, 128, 99, 0, 157, 128, 256)
SOURCE_SHA256 = "24b6d626a821399c93fbca0aa48f92d2d6fb546d788f7f9f5ea6a621f5ab90e9"
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "Strip stand with stairs",
    "IsLow": "",
    "IsMoveAble": "",
    "IsTable": "",
    "PickUpLevel": "4",
    "PickUpTool": "Crowbar",
    "PickUpWeight": "150",
    "Surface": "16",
    "solidtrans": "",
}
PROPERTY_SHA256 = "5d5af2f6e4205523d9c654a737f2cfea6f2ffb5175a71242b10925a5172cb29e"
DECK_TRIANGLE = ((64.5, 157.5), (127.5, 205.5), (0.5, 205.5))
STAIR_CENTERS = (40.0, 38.0)
STAIR_WIDTHS = (62.0, 34.0)
STAIR_TREADS = ((216.2, 224.2), (234.7, 244.7))
STAIR_LEVELS = (HEIGHT * (2.0 / 3.0), HEIGHT * (1.0 / 3.0))


def _world(u, v, z):
    d = (u - 64.0) / 64.0
    s = (v - 224.0 + K * z) / 32.0
    return (s + d) * 0.5, (s - d) * 0.5, z


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _source_uv(u, v, size):
    width, height = size
    return ((u + PAD - 0.5) / (width - 1), (v + PAD - 0.5) / (height - 1))


def _face(mesh, points, material, size, source_coords=None, reverse=False):
    if reverse:
        points = list(reversed(points))
        if source_coords is not None:
            source_coords = list(reversed(source_coords))
    if source_coords is None:
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))[: len(points)]
    else:
        uv = [_source_uv(u, v, size) for u, v in source_coords]
    mesh.face(points, material, uv)


def _source_surface(image, values):
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if image.size != (width, height) or (canvas_w, canvas_h) != (128, 256):
        raise ValueError("Strip stand source packing changed")
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    pixels = canvas.load()
    nearest = {}
    queue = deque()
    for y in range(canvas_h):
        for x in range(canvas_w):
            p = pixels[x, y]
            if p[3] >= 24:
                nearest[x, y] = p[:3]
                queue.append((x, y))
    if not queue:
        raise ValueError("Strip stand source image is empty")
    while queue:
        x, y = queue.popleft()
        color = nearest[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < canvas_w and 0 <= ny < canvas_h and (nx, ny) not in nearest:
                nearest[nx, ny] = color
                queue.append((nx, ny))
    for y in range(canvas_h):
        for x in range(canvas_w):
            p = pixels[x, y]
            pixels[x, y] = (p[:3] if p[3] else nearest[x, y]) + (255,)
    padded = Image.new("RGBA", (canvas_w + 2 * PAD, canvas_h + 2 * PAD))
    padded.paste(canvas, (PAD, PAD))
    for x in range(canvas_w):
        padded.putpixel((x + PAD, 0), canvas.getpixel((x, 0)))
        padded.putpixel(
            (x + PAD, padded.height - 1), canvas.getpixel((x, canvas_h - 1))
        )
    for y in range(canvas_h):
        padded.putpixel((0, y + PAD), canvas.getpixel((0, y)))
        padded.putpixel((padded.width - 1, y + PAD), canvas.getpixel((canvas_w - 1, y)))
    for x, y, sx, sy in (
        (0, 0, 0, 0),
        (padded.width - 1, 0, canvas_w - 1, 0),
        (0, padded.height - 1, 0, canvas_h - 1),
        (padded.width - 1, padded.height - 1, canvas_w - 1, canvas_h - 1),
    ):
        padded.putpixel((x, y), canvas.getpixel((sx, sy)))
    return padded


def _sampled_patch(image, box, classifier):
    x0, y0, x1, y1 = box
    samples = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b, a = image.getpixel((x, y))
            if a >= 128 and classifier(r, g, b):
                samples.append((r, g, b))
    if not samples:
        raise ValueError(f"No source-owned finish pixels in sample region {box}")
    color = tuple(int(statistics.median(p[k] for p in samples)) for k in range(3)) + (
        255,
    )
    return Image.new("RGBA", (8, 8), color)


def _shell(mesh, start, label):
    mesh._shells = getattr(mesh, "_shells", []) + [(start, len(mesh.faces), label)]


def _prism(
    mesh,
    outline,
    top_z,
    bottom_z,
    top_material,
    side_material,
    source_size,
    source_mapped=True,
):
    if len(outline) < 3 or top_z <= bottom_z:
        raise ValueError("Invalid strip stand prism")
    top = [_world(u, v, top_z) for u, v in outline]
    bottom = [(p[0], p[1], bottom_z) for p in top]
    start = len(mesh.faces)
    _face(mesh, top, top_material, source_size, outline if source_mapped else None)
    _face(mesh, bottom, side_material, source_size, reverse=True)
    for i in range(len(top)):
        j = (i + 1) % len(top)
        side = (bottom[i], bottom[j], top[j], top[i])
        projected = tuple(_project(point) for point in side) if source_mapped else None
        face_material = top_material if source_mapped else side_material
        _face(mesh, side, face_material, source_size, projected)
    _shell(mesh, start, "prism")


def _support_box(
    mesh, center_uv, width_u, depth_v, top_z, bottom_z, material, source_size
):
    u, v = center_uv
    outline = (
        (u - width_u / 2, v - depth_v / 2),
        (u + width_u / 2, v - depth_v / 2),
        (u + width_u / 2, v + depth_v / 2),
        (u - width_u / 2, v + depth_v / 2),
    )
    _prism(mesh, outline, top_z, bottom_z, material, material, source_size, False)


def _riser(
    mesh,
    center_u,
    edge_v,
    top_z,
    bottom_z,
    width_u,
    thickness_world,
    material,
    source_material,
    source_size,
):
    half = width_u * 0.5
    root2 = math.sqrt(0.5)
    horizontal_down = (root2, root2, 0.0)
    thickness = thickness_world * 0.5
    _world(center_u, edge_v, top_z)
    corners = []
    for su, side in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p = _world(center_u + su * half, edge_v, top_z)
        p = tuple(p[k] + side * thickness * horizontal_down[k] for k in range(3))
        corners.append(p)
    lower = [(p[0], p[1], bottom_z) for p in corners]
    start = len(mesh.faces)
    _face(mesh, corners, material, source_size)
    _face(mesh, lower, material, source_size, reverse=True)
    for i in range(4):
        j = (i + 1) % 4
        side = (lower[i], lower[j], corners[j], corners[i])
        _face(
            mesh,
            side,
            source_material,
            source_size,
            tuple(_project(point) for point in side),
        )
    _shell(mesh, start, "wood-riser")


def _validate_shells(mesh):
    for start, stop, label in mesh._shells:
        edges = {}
        volume = 0.0
        for points, _, _ in mesh.faces[start:stop]:
            for a, b in zip(points, points[1:] + points[:1]):
                qa, qb = tuple(round(v, 7) for v in a), tuple(round(v, 7) for v in b)
                key = tuple(sorted((qa, qb)))
                edges.setdefault(key, []).append((qa, qb))
            for i in range(1, len(points) - 1):
                a, b, c = points[0], points[i], points[i + 1]
                cross = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[k] * cross[k] for k in range(3)) / 6.0
        if any(len(pair) != 2 or pair[0] != pair[1][::-1] for pair in edges.values()):
            raise ValueError(f"{label} has open or inconsistently directed edges")
        if not math.isfinite(volume) or volume <= 0:
            raise ValueError(f"{label} has non-positive signed volume {volume}")
        if min(p[2] for face, _, _ in mesh.faces[start:stop] for p in face) < -1e-7:
            raise ValueError(f"{label} penetrates the floor")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != SOURCE_VALUES or props != SOURCE_PROPERTIES:
        raise ValueError("Audited strip stand packing or properties changed")
    if (
        source_art is None
        or name not in source_art
        or tuple(source_art[name][0]) != SOURCE_VALUES
    ):
        raise ValueError("Original Constown strip stand image is required")
    original = source_art[name][1]
    if hashlib.sha256(original.tobytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original strip stand source pixels changed")
    prop_hash = hashlib.sha256(
        json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if PROPERTY_SHA256 and prop_hash != PROPERTY_SHA256:
        raise ValueError("Strip stand properties hash mismatch")
    source_key = PREFIX + "source_surface"
    wood_key = PREFIX + "sampled_wood"
    support_key = PREFIX + "sampled_charcoal_support"
    if source_key not in images:
        images[source_key] = _source_surface(original, values)
        images[wood_key] = _sampled_patch(
            original, (36, 28, 65, 47), lambda r, g, b: r > g > b
        )
        images[support_key] = _sampled_patch(
            original,
            (95, 66, 124, 94),
            lambda r, g, b: abs(r - g) <= 3 and abs(g - b) <= 3 and 30 <= r <= 90,
        )
    texture_size = images[source_key].size
    mesh = Mesh()
    # The deck and its two visible stair treads are source-measured solid wood.
    _prism(
        mesh,
        DECK_TRIANGLE,
        HEIGHT,
        HEIGHT - THICKNESS,
        source_key,
        wood_key,
        texture_size,
    )
    for center_u, width, (back_v, front_v), top_z in zip(
        STAIR_CENTERS, STAIR_WIDTHS, STAIR_TREADS, STAIR_LEVELS
    ):
        u0, u1 = center_u - width / 2, center_u + width / 2
        outline = ((u0, back_v), (u1, back_v), (u1, front_v), (u0, front_v))
        _prism(
            mesh,
            outline,
            top_z,
            max(0.0, top_z - HEIGHT / 3.0),
            source_key,
            wood_key,
            texture_size,
        )
    # A full-height riser closes the visible gap below the raised landing edge.
    _riser(
        mesh,
        40.0,
        205.5,
        HEIGHT,
        STAIR_LEVELS[0],
        62.0,
        0.018,
        wood_key,
        source_key,
        texture_size,
    )
    # The source has a narrow left cheek and a broad right side wall around the stair opening.
    # Raising their tops slightly into the deck creates true overlapping joints.
    support_top = HEIGHT - THICKNESS + 0.002
    _support_box(
        mesh, (12.0, 200.0), 24.0, 15.0, support_top, 0.0, support_key, texture_size
    )
    _support_box(
        mesh, (96.0, 200.0), 64.0, 15.0, support_top, 0.0, support_key, texture_size
    )
    _validate_shells(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"Strip stand exceeds triangle budget: {mesh.triangles()}")
    description = (
        f"Triangular elevated wood deck with a {SURFACE}-unit verified tabletop support, two source-measured left-entry stair treads, "
        f"a closed landing riser, and narrow-left/broad-right charcoal floor-contact cheeks; {mesh.triangles()} triangles."
    )
    return mesh, description
