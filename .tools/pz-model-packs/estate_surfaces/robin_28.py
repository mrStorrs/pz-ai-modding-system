"""Finite, recessed Ro03 portrait frames for the two original wall facings."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_robin_28_"
K = 78.383666
FRAME_DEPTH = 0.015
PRINT_RECESS = 0.0025
FRAME_WIDTH_PX = 1.15
PRINT_GAIN = {"E": 1.32, "S": 1.27}
NAMES = {"robin_28", "robin_29"}
EXPECTED = {
    "robin_28": {
        "values": [736, 836, 49, 97, 10, 24, 128, 256],
        "facing": "E",
        "attachment": "attachedW",
        "hash": "c0527dbab154adb7e0fccfa7622ceed308febe46c9191c57bff8b158e1cda7f5",
        "corners": ((11.5, 48.0), (56.5, 25.5), (56.5, 93.5), (11.5, 116.0)),
    },
    "robin_29": {
        "values": [675, 908, 49, 94, 68, 24, 128, 256],
        "facing": "S",
        "attachment": "attachedN",
        "hash": "dedb5df5cc33eddae28bdf1866f6c1e5967e44aa3f2c80d93cddb12db85a3313",
        "corners": ((69.5, 25.5), (114.5, 48.0), (114.5, 115.0), (69.5, 92.5)),
    },
}


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _source_hash(values, image):
    return hashlib.sha256(_source_canvas(values, image).tobytes()).hexdigest()


def _expose(image, gain):
    result = image.copy()
    result.putdata(
        [
            (
                min(255, round(r * gain)),
                min(255, round(g * gain)),
                min(255, round(b * gain)),
                a,
            )
            for r, g, b, a in image.getdata()
        ]
    )
    return result


def _line_intersection(point_a, direction_a, point_b, direction_b):
    cross = direction_a[0] * direction_b[1] - direction_a[1] * direction_b[0]
    if abs(cross) < 1e-10:
        raise ValueError("parallel frame offset edges")
    delta = (point_b[0] - point_a[0], point_b[1] - point_a[1])
    t = (delta[0] * direction_b[1] - delta[1] * direction_b[0]) / cross
    return point_a[0] + t * direction_a[0], point_a[1] + t * direction_a[1]


def _inset_polygon(points, distance):
    area = (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )
    if area <= 0:
        raise ValueError("frame outline must be ordered clockwise in image space")
    shifted = []
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length <= 1e-9:
            raise ValueError("degenerate frame edge")
        inward = (-dy / length, dx / length)
        shifted.append(
            (
                (a[0] + distance * inward[0], a[1] + distance * inward[1]),
                (dx / length, dy / length),
            )
        )
    result = []
    for index in range(len(points)):
        prev_point, prev_dir = shifted[index - 1]
        next_point, next_dir = shifted[index]
        result.append(_line_intersection(prev_point, prev_dir, next_point, next_dir))
    return result


def _world_point(uv, facing, depth):
    u, v = uv
    offset = -0.5 + depth
    if facing == "E":
        x = offset
        y = x + 1 - u / 64
    else:
        y = offset
        x = y - 1 + u / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _rgb_median(images, predicate):
    if not isinstance(images, (tuple, list)):
        images = [images]
    colors = [
        pixel[:3]
        for image in images
        for pixel in image.getdata()
        if pixel[3] >= 128 and predicate(pixel)
    ]
    if not colors:
        raise ValueError("source has no sampled frame color")
    return tuple(sorted(channel)[len(colors) // 2] for channel in zip(*colors))


def _frame_edge_color(canvas):
    return _rgb_median([canvas], lambda p: max(p[:3]) < 50)


def _faces(name, facing, corners, art_key, frame_key, back_key):
    inner = _inset_polygon(list(corners), FRAME_WIDTH_PX)
    outer_front = [_world_point(p, facing, FRAME_DEPTH) for p in corners]
    inner_front = [_world_point(p, facing, FRAME_DEPTH) for p in inner]
    print_face = [_world_point(p, facing, FRAME_DEPTH - PRINT_RECESS) for p in inner]
    rear = [_world_point(p, facing, 0.0) for p in corners]
    mesh = Mesh()
    for index in range(4):
        following = (index + 1) % 4
        mesh.face(
            [
                outer_front[index],
                outer_front[following],
                inner_front[following],
                inner_front[index],
            ],
            frame_key,
        )
        mesh.face(
            [
                inner_front[index],
                inner_front[following],
                print_face[following],
                print_face[index],
            ],
            frame_key,
        )
        mesh.face(
            [outer_front[index], rear[index], rear[following], outer_front[following]],
            frame_key,
        )
    mesh.face(rear[::-1], back_key)
    art_uv = [(p[0] / 128, p[1] / 256) for p in inner]
    mesh.face(print_face, art_key, art_uv)
    return mesh


def _signed_volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = EXPECTED[name]
    if (
        list(values) != spec["values"]
        or props.get("Facing") != spec["facing"]
        or props.get("MoveType") != "WallObject"
        or props.get("GroupName") != "Ro03"
        or props.get("CustomName") != "Painting"
        or props.get("WallOverlay") != ""
        or props.get(spec["attachment"]) != ""
        or any(k.startswith("attached") and k != spec["attachment"] for k in props)
    ):
        raise ValueError(f"unexpected source metadata for {name}")
    if _source_hash(values, image) != spec["hash"]:
        raise ValueError(f"source canvas changed for {name}")

    canvas = _source_canvas(values, image)
    art_key = PREFIX + name + "_print"
    frame_key = PREFIX + name + "_frame"
    back_key = PREFIX + "dark_reverse"
    images.setdefault(art_key, _expose(canvas, PRINT_GAIN[spec["facing"]]))
    frame_rgb = _frame_edge_color(canvas)
    images.setdefault(frame_key, Image.new("RGBA", (8, 8), frame_rgb + (255,)))
    if source_art and all(n in source_art for n in NAMES):
        family_canvases = [_source_canvas(*source_art[n]) for n in sorted(NAMES)]
    else:
        family_canvases = [canvas]
    back_rgb = _rgb_median(family_canvases, lambda p: max(p[:3]) < 50)
    images.setdefault(back_key, Image.new("RGBA", (8, 8), back_rgb + (255,)))

    mesh = _faces(name, spec["facing"], spec["corners"], art_key, frame_key, back_key)
    if _signed_volume(mesh) < 0:
        mesh.faces = [
            (points[::-1], material, uv[::-1]) for points, material, uv in mesh.faces
        ]
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}")
    return mesh, (
        f"Opaque finite black portrait frame with a {FRAME_WIDTH_PX:.2f}px source-fitted inset print; "
        f"closed {FRAME_DEPTH:.3f}-unit board backed exactly against the {spec['attachment']} wall"
    )
