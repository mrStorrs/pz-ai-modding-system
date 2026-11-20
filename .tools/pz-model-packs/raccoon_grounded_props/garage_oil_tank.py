"""Offline geometry for the single horizontal garage oil tank."""

import math
from collections import deque

from PIL import Image
from model_geometry import Mesh


SPRITE = "shisan_rpd7_101"
PREFIX = "garage_oil_tank_"
AXIS = (1 / math.sqrt(2), -1 / math.sqrt(2), 0.0)
RADIAL = (1 / math.sqrt(2), 1 / math.sqrt(2), 0.0)
CAMERA = (0.519615, 0.69282, 0.5)


def _finish(image):
    """Use only opaque vessel paint; transparent trim and cast shadow stay out."""
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    # The low-alpha tail under this object is its painted floor shadow.
    pixels = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (r, g, b, 255)

    # Fill transparent corners from their nearest opaque source pixel so clear
    # atlas RGB cannot become dark paint at the fitted silhouette boundary.
    known = bytearray(
        1 if alpha.getpixel((x, y)) >= 96 else 0
        for y in range(rgba.height)
        for x in range(rgba.width)
    )
    owner = list(range(rgba.width * rgba.height))
    queue = deque(i for i, value in enumerate(known) if value)
    while queue:
        index = queue.popleft()
        x, y = index % rgba.width, index // rgba.width
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < rgba.width and 0 <= ny < rgba.height:
                other = ny * rgba.width + nx
                if not known[other]:
                    known[other] = 1
                    owner[other] = owner[index]
                    queue.append(other)
    for index, a in enumerate(alpha.getdata()):
        if a < 96:
            source = owner[index]
            pixels[index % rgba.width, index // rgba.width] = pixels[
                source % rgba.width, source // rgba.width
            ]
    out = Image.new("RGBA", (image.width * 3, image.height), (0, 0, 0, 255))
    out.paste(rgba, (0, 0))
    # The unobserved rear has a restrained, label-free steel finish sampled
    # from the source's broad blue-grey body field.
    body = [
        rgba.getpixel((x, y))[:3]
        for y in range(14, 52)
        for x in range(20, 65)
        if alpha.getpixel((x, y)) >= 180
    ]
    body.sort(key=lambda c: c[0] + c[1] + c[2])
    base = body[len(body) // 3] if body else (62, 70, 71)
    rear = Image.new("RGBA", image.size, (*base, 255))
    out.paste(rear, (image.width, 0))
    out.paste(rear, (image.width * 2, 0))
    return out


def _project(point, values):
    x, y, z = point
    canvas_x = 64 + 64 * (x - y)
    canvas_y = 224 + 32 * (x + y) - 78.383666 * z
    return canvas_x - values[4], canvas_y - values[5]


def _edge_finish(image, side):
    width, height = image.size
    edge_width = max(1, width // 20)
    x0, x1 = (0, edge_width) if side == "left" else (width - edge_width, width)
    samples = [
        image.getpixel((x, y))[:3]
        for y in range(6, max(7, height - 10))
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] >= 180
    ]
    if not samples:
        return Image.new("RGBA", (8, 8), (72, 75, 72, 255))
    channels = sorted(zip(*samples))
    rgb = tuple(channel[len(channel) // 2] for channel in channels)
    return Image.new("RGBA", (8, 8), (*rgb, 255))


def _uv(point, values, width, height, rear=False):
    px, py = _project(point, values)
    if rear:
        return (2 / 3 + 1 / 6, 0.5)
    # Atlas.uv maps local endpoints to pixel centers, so retain the sampler's
    # source pixel-center convention here.
    return (
        max(0.0, min(1.0, px / max(width - 1, 1))) / 3,
        max(0.0, min(1.0, py / max(height - 1, 1))),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != SPRITE:
        return None
    material = PREFIX + "shell"
    end_materials = (PREFIX + "end_left", PREFIX + "end_right")
    images.setdefault(material, _finish(image))
    images.setdefault(end_materials[0], _edge_finish(image, "left"))
    images.setdefault(end_materials[1], _edge_finish(image, "right"))

    # The opaque vessel silhouette, separated from its low-alpha cast shadow,
    # measures 79 x 53 px. Solve its full projected extent and source anchor
    # under the verified 2x isometric projection instead of fitting thumbnails.
    alpha = image.getchannel("A")
    body_bbox = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
    if body_bbox is None:
        raise ValueError("Tank source has no visible body silhouette")
    x0, y0, x1, y1 = body_bbox
    source_width, source_height = x1 - x0, y1 - y0
    length = source_width / (64 * math.sqrt(2))
    max_radius = source_height / (2 * 64 * math.sqrt(2))
    radius = max_radius
    source_center_x = values[4] + (x0 + x1) / 2
    source_center_y = values[5] + (y0 + y1) / 2
    axis_offset = (source_center_x - 64) / (64 * math.sqrt(2))
    depth = (source_center_y - 224 + 78.383666 * max_radius) / (32 * math.sqrt(2))
    center = tuple(RADIAL[i] * depth + AXIS[i] * axis_offset for i in range(3))
    center = (center[0], center[1], max_radius)
    half = length / 2
    end = 0.12 * length
    profile = [
        (-half, radius * 0.06),
        (-half + 0.02 * length, radius * 0.36),
        (-half + 0.055 * length, radius * 0.74),
        (-half + 0.09 * length, radius * 0.94),
        (-half + end, radius),
        (half - end, radius),
        (half - 0.09 * length, radius * 0.94),
        (half - 0.055 * length, radius * 0.74),
        (half - 0.02 * length, radius * 0.36),
        (half, radius * 0.06),
    ]
    sides = 24
    mesh = Mesh()
    points_by_ring = []
    for axial, r in profile:
        ring = []
        for j in range(sides):
            theta = math.tau * j / sides
            c, s = math.cos(theta), math.sin(theta)
            ring.append(
                (
                    center[0] + AXIS[0] * axial + RADIAL[0] * r * c,
                    center[1] + AXIS[1] * axial + RADIAL[1] * r * c,
                    center[2] + r * s,
                )
            )
        points_by_ring.append(ring)

    for k, (a, b) in enumerate(zip(points_by_ring, points_by_ring[1:])):
        for j in range(sides):
            nxt = (j + 1) % sides
            quad = [a[j], a[nxt], b[nxt], b[j]]
            mid_angle = math.tau * (j + 0.5) / sides
            radial_x = RADIAL[0] * math.cos(mid_angle)
            radial_y = RADIAL[1] * math.cos(mid_angle)
            is_front = (
                radial_x * CAMERA[0]
                + radial_y * CAMERA[1]
                + math.sin(mid_angle) * CAMERA[2]
                > 0
            )
            rear = not is_front
            mesh.face(
                quad,
                material,
                [_uv(p, values, image.width, image.height, rear) for p in quad],
            )

    # Small closed disks cap the rounded ends; no opening or fitting is modeled
    # where the source gives no evidence for one.
    for ring_index, end_index, reverse in (
        (0, 0, True),
        (len(points_by_ring) - 1, 1, False),
    ):
        tip = (
            center[0] + AXIS[0] * profile[ring_index][0],
            center[1] + AXIS[1] * profile[ring_index][0],
            center[2],
        )
        ring = points_by_ring[ring_index]
        for j in range(sides):
            nxt = (j + 1) % sides
            tri = [tip, ring[nxt], ring[j]] if reverse else [tip, ring[j], ring[nxt]]
            mesh.face(
                tri,
                end_materials[end_index],
                [(0.5, 0.5)] * 3,
            )

    for t in (-0.27, 0.27):
        x = center[0] + AXIS[0] * t * length
        y = center[1] + AXIS[1] * t * length
        mesh.box(x - 0.059, x + 0.059, y - 0.058, y + 0.058, 0, 0.046, end_materials[0])
    mesh.smooth({material})
    return (
        mesh,
        "Garage oil tank: horizontal closed steel cylinder with source-matched projected paint, rounded closed ends, and two fitted support saddles; source seams remain flush painted details",
    )
