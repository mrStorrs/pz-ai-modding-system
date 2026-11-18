"""Four-corner flat paper sheets for Cathaya's Poster13 facing pair."""

import hashlib

from PIL import Image
from model_geometry import Mesh


OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_poster13_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.002
PAD = 1
SPRITES = {
    "cathaya_furniture_02_36": {
        "facing": "E",
        "attachment": "attachedW",
        "values": (1951, 1700, 39, 100, 16, 65, 128, 256),
        "sha256": "da7a197b01f0fc0d52adf1ff26e7ee7315d8d8ee61d532ff3d17a9e65531cb5b",
        "corners": ((0, 16.7394), (39, -0.7498), (39, 82.4764), (0, 100.6792)),
    },
    "cathaya_furniture_02_37": {
        "facing": "S",
        "attachment": "attachedN",
        "values": (1994, 1597, 41, 100, 71, 65, 128, 256),
        "sha256": "40ff2c46b4c1e7797e35e5690968e654c36777942c81806187b12e52244bdbf5",
        "corners": ((0, -0.8114), (41, 16.7857), (41, 100.6615), (0, 82.2325)),
    },
}


def _canvas(values, art):
    _, _, width, height, ox, oy, original_width, original_height = values
    if art.size != (width, height) or (original_width, original_height) != (128, 256):
        raise ValueError("Poster source dimensions or audited canvas changed")
    canvas = Image.new("RGBA", (original_width, original_height), (0, 0, 0, 0))
    canvas.paste(art, (ox, oy))
    return canvas


def _median_color(samples):
    if not samples:
        raise ValueError(
            "Poster source lacks color samples for a physical sheet finish"
        )
    return tuple(
        sorted(pixel[channel] for pixel in samples)[len(samples) // 2]
        for channel in range(3)
    )


def _sample_finish(art):
    pixels = art.load()
    alpha = art.getchannel("A")
    edge, warm = [], []
    for y in range(art.height):
        for x in range(art.width):
            pixel = pixels[x, y]
            if pixel[3] < 200:
                continue
            if any(
                not (0 <= nx < art.width and 0 <= ny < art.height)
                or alpha.getpixel((nx, ny)) < 200
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                edge.append(pixel[:3])
            mean = sum(pixel[:3]) / 3
            if (
                pixel[0] > pixel[1] * 1.15
                and pixel[1] > pixel[2] * 1.15
                and 45 < mean < 180
            ):
                warm.append(pixel[:3])
    return _median_color(edge), _median_color(warm)


def _tile(color):
    return Image.new("RGBA", (4, 4), tuple(color) + (255,))


def _world(screen, facing, axis_position):
    u, v = screen
    if facing == "E":
        x = axis_position
        y = x - (u - 64.0) / 64.0
    else:
        y = axis_position
        x = y + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return x, y, z


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _offset_polygon(points, distance):
    lines = []
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = (dx * dx + dy * dy) ** 0.5
        if length < 1e-9:
            raise ValueError("Poster has a zero-length corner edge")
        offset = (distance * dy / length, -distance * dx / length)
        lines.append(((a[0] + offset[0], a[1] + offset[1]), (dx, dy)))
    result = []
    for previous, current in zip(lines[-1:] + lines[:-1], lines):
        (px, py), (adx, ady) = previous
        (qx, qy), (bdx, bdy) = current
        determinant = adx * bdy - ady * bdx
        if abs(determinant) < 1e-9:
            raise ValueError("Poster corner edges are parallel")
        t = ((qx - px) * bdy - (qy - py) * bdx) / determinant
        result.append((px + t * adx, py + t * ady))
    return result


def _source_uv(point, size):
    x, y = point
    width, height = size
    return ((x + PAD - 0.5) / (width - 1), (y + PAD - 0.5) / (height - 1))


def _build(name, values, art, images):
    spec = SPRITES[name]
    canvas = _canvas(values, art)
    front_key = PREFIX + name + "_printed_front"
    padded = Image.new(
        "RGBA", (canvas.width + 2 * PAD, canvas.height + 2 * PAD), (0, 0, 0, 0)
    )
    padded.paste(canvas, (PAD, PAD))
    images.setdefault(front_key, padded)

    edge_rgb, back_rgb = _sample_finish(art)
    edge_key, back_key = PREFIX + name + "_paper_edge", PREFIX + name + "_paper_back"
    images.setdefault(edge_key, _tile(edge_rgb))
    images.setdefault(back_key, _tile(back_rgb))

    trim_x, trim_y = values[4], values[5]
    fitted_corners = [(trim_x + x, trim_y + y) for x, y in spec["corners"]]
    source_corners = _offset_polygon(fitted_corners, 0.5)
    front_axis = WALL + THICKNESS
    front = [_world(point, spec["facing"], front_axis) for point in source_corners]
    back = [_world(point, spec["facing"], WALL) for point in source_corners]
    uv = [_source_uv(point, padded.size) for point in source_corners]
    axis = 0 if spec["facing"] == "E" else 1
    mesh = Mesh()

    for tri in ((0, 1, 2), (0, 2, 3)):
        points = [front[i] for i in tri]
        texcoords = [uv[i] for i in tri]
        if _normal(*points)[axis] < 0:
            points.reverse()
            texcoords.reverse()
        mesh.face(points, front_key, texcoords)

        points = [back[i] for i in reversed(tri)]
        if _normal(*points)[axis] > 0:
            points.reverse()
        mesh.face(points, back_key)

    center = tuple(sum(p[i] for p in front) / len(front) for i in range(3))
    for i in range(4):
        j = (i + 1) % 4
        points = [front[i], front[j], back[j], back[i]]
        n = _normal(points[0], points[1], points[2])
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outward = tuple(0.0 if k == axis else midpoint[k] - center[k] for k in range(3))
        if sum(n[k] * outward[k] for k in range(3)) < 0:
            points.reverse()
        mesh.face(points, edge_key)

    if mesh.triangles() != 12:
        raise ValueError(
            f"Expected a 12-triangle four-corner sheet, got {mesh.triangles()}"
        )
    if any(abs(point[axis] - WALL) > 1e-8 for point in back):
        raise ValueError("Poster backing does not contact its renderer wall plane")
    return mesh, (
        f"Flat four-corner printed paper sheet; fitted source corners={spec['corners']} with 0.5px alpha-fringe allowance; no frame or curvature; "
        f"{THICKNESS:.3f} m thickness; original source canvas on front, source-sampled/inferred rear and paper edge; "
        f"exact {spec['facing']} wall backing at {WALL}."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    spec = SPRITES[name]
    expected = {
        "CustomName": "Poster13",
        "Facing": spec["facing"],
        "ForceSingleItem": "",
        "GroupName": "Cathaya",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        spec["attachment"]: "",
    }
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != expected or tuple(values) != spec["values"]:
        raise ValueError(
            f"Audited poster metadata or source packing changed for {name}"
        )
    if hashlib.sha256(image.tobytes()).hexdigest() != spec["sha256"]:
        raise ValueError(f"Poster source pixels changed for {name}")
    if source_art is None or not SPRITES.keys() <= source_art.keys():
        raise ValueError("Both audited poster facings are required")
    return _build(name, values, image, images)
