"""Source-fitted, physically framed wall paintings for Constown's Ohne Finger set."""

from collections import deque

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_artworks_12", "pineville_artworks_13"}
PREFIX = "constown_ohne_finger_painting_"
K = 78.383666
WALL = -0.5
FRAME_FRONT = -0.49
BOARD_BACK = -0.4995
BOARD_FRONT = -0.491
JOIN = 0.002

# Outer edge and inner picture aperture, measured in source pixel-edge coordinates.
SPECS = {
    "pineville_artworks_12": {
        "facing": "E",
        "values": [397, 906, 39, 79, 13, 59, 128, 256],
        "outer": ((50.5, 119.5), (14.5, 137.5), (14.5, 77.5), (50.5, 59.5)),
        "inner": ((46.5, 117.5), (18.5, 131.5), (18.5, 79.5), (46.5, 65.5)),
        "attachments": {"attachedW"},
    },
    "pineville_artworks_13": {
        "facing": "S",
        "values": [975, 349, 39, 79, 80, 59, 128, 256],
        "outer": ((80.5, 119.5), (80.5, 59.5), (117.5, 77.5), (117.5, 137.5)),
        "inner": ((84.5, 117.5), (84.5, 65.5), (113.5, 79.5), (113.5, 131.5)),
        "attachments": {"attachedN", "attachedS"},
    },
}


def _source_canvas(images, name, values, crop):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    queue = deque()
    for y in range(256):
        for x in range(128):
            pixel = pixels[x, y]
            if pixel[3] >= 128:
                pixels[x, y] = (*pixel[:3], 255)
                queue.append((x, y))
    if not queue:
        raise ValueError(f"Empty painting artwork: {name}")
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 128 and 0 <= ny < 256 and pixels[nx, ny][3] < 128:
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))
    images[key] = canvas
    return key


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _dark_edge(crop):
    candidates = [
        p[:3]
        for y in range(crop.height)
        for x in range(crop.width)
        if (x < 4 or x >= crop.width - 4 or y < 4 or y >= crop.height - 4)
        for p in [crop.getpixel((x, y))]
        if p[3] >= 128 and max(p[:3]) < 150
    ]
    if not candidates:
        candidates = [p[:3] for p in crop.getdata() if p[3] >= 128]
    return tuple(
        sorted(p[i] for p in candidates)[len(candidates) // 2] for i in range(3)
    )


def _point(facing, uv_pixel, plane):
    u, v = uv_pixel
    if facing == "S":
        y = plane
        x = (u - 64) / 64 + y
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255)))


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _face(mesh, points, material, desired, center):
    n = _normal(points)
    if sum(n[i] * desired[i] for i in range(3)) < 0:
        points = list(reversed(points))
    uv = (
        [_uv(p) for p in points]
        if material.startswith(PREFIX + "source_")
        else [(0.5, 0.5)] * len(points)
    )
    mesh.face(points, material, uv)


def _centroid(points):
    return tuple(sum(p[i] for p in points) / len(points) for i in range(3))


def _ring(mesh, outer_front, inner_front, wall, source, back, facing):
    axis = 1 if facing == "S" else 0
    axis_sign = [0, 0, 0]
    axis_sign[axis] = 1
    axis_sign = tuple(axis_sign)
    outer_back = [
        (p[0], wall, p[2]) if facing == "S" else (wall, p[1], p[2]) for p in outer_front
    ]
    inner_back = [
        (p[0], wall, p[2]) if facing == "S" else (wall, p[1], p[2]) for p in inner_front
    ]
    center = _centroid(outer_front + outer_back)
    for i in range(4):
        j = (i + 1) % 4
        front_strip = [outer_front[i], outer_front[j], inner_front[j], inner_front[i]]
        back_strip = [outer_back[i], inner_back[i], inner_back[j], outer_back[j]]
        _face(mesh, front_strip, source, axis_sign, center)
        _face(mesh, back_strip, back, tuple(-v for v in axis_sign), center)
        outer_side = [outer_front[i], outer_back[i], outer_back[j], outer_front[j]]
        outer_mid = _centroid(outer_side)
        outer_dir = tuple(outer_mid[k] - center[k] for k in range(3))
        outer_dir = tuple(0 if k == axis else outer_dir[k] for k in range(3))
        _face(mesh, outer_side, source, outer_dir, center)
        inner_side = [inner_front[j], inner_back[j], inner_back[i], inner_front[i]]
        inner_mid = _centroid(inner_side)
        inner_dir = tuple(center[k] - inner_mid[k] for k in range(3))
        inner_dir = tuple(0 if k == axis else inner_dir[k] for k in range(3))
        _face(mesh, inner_side, source, inner_dir, center)


def _board(mesh, inner_front, back_axis, source, back, facing):
    if facing == "S":
        axis = 1
        coords = [(p[0], p[1], p[2]) for p in inner_front]
        xs = [p[0] for p in coords]
        zs = [p[2] for p in coords]
        x0, x1 = min(xs) - JOIN, max(xs) + JOIN
        z0, z1 = min(zs) - JOIN, max(zs) + JOIN
        front = [
            (x0, BOARD_FRONT, z0),
            (x0, BOARD_FRONT, z1),
            (x1, BOARD_FRONT, z1),
            (x1, BOARD_FRONT, z0),
        ]
        rear = [
            (x0, BOARD_BACK, z0),
            (x0, BOARD_BACK, z1),
            (x1, BOARD_BACK, z1),
            (x1, BOARD_BACK, z0),
        ]
        order = [
            rear[::-1],
            front,
            [rear[0], rear[1], front[1], front[0]],
            [rear[1], rear[2], front[2], front[1]],
            [rear[2], rear[3], front[3], front[2]],
            [rear[3], rear[0], front[0], front[3]],
        ]
    else:
        axis = 0
        ys = [p[1] for p in inner_front]
        zs = [p[2] for p in inner_front]
        y0, y1 = min(ys) - JOIN, max(ys) + JOIN
        z0, z1 = min(zs) - JOIN, max(zs) + JOIN
        front = [
            (BOARD_FRONT, y0, z0),
            (BOARD_FRONT, y1, z0),
            (BOARD_FRONT, y1, z1),
            (BOARD_FRONT, y0, z1),
        ]
        rear = [
            (BOARD_BACK, y0, z0),
            (BOARD_BACK, y1, z0),
            (BOARD_BACK, y1, z1),
            (BOARD_BACK, y0, z1),
        ]
        order = [
            rear[::-1],
            front,
            [rear[0], front[0], front[1], rear[1]],
            [rear[1], front[1], front[2], rear[2]],
            [rear[2], front[2], front[3], rear[3]],
            [rear[3], front[3], front[0], rear[0]],
        ]
    mesh_center = _centroid(front + rear)
    for i, points in enumerate(order):
        material = back if i == 0 else source
        if i == 0:
            desired = tuple(-1 if k == axis else 0 for k in range(3))
        elif i == 1:
            desired = tuple(1 if k == axis else 0 for k in range(3))
        else:
            mid = _centroid(points)
            desired = tuple(mid[k] - mesh_center[k] for k in range(3))
            desired = tuple(0 if k == axis else desired[k] for k in range(3))
        _face(mesh, points, material, desired, mesh_center)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = SPECS[name]
    facing = spec["facing"]
    expected_props = {
        "CustomName": "Painting",
        "Facing": facing,
        "GroupName": "Ohne finger",
        "IsHigh": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "30",
        "WallOverlay": "",
        **{key: "" for key in spec["attachments"]},
    }
    if props != expected_props:
        raise ValueError(f"Unexpected painting facing/type for {name}: {props}")
    if list(values) != spec["values"] or image.size != tuple(values[2:4]):
        raise ValueError(f"Source packing changed for {name}: {values}, {image.size}")
    source = _source_canvas(images, name, values, image)
    dark = _flat(images, PREFIX + "back_" + name, _dark_edge(image))
    outer_front = [_point(facing, p, FRAME_FRONT) for p in spec["outer"]]
    inner_front = [_point(facing, p, FRAME_FRONT) for p in spec["inner"]]
    mesh = Mesh()
    _ring(mesh, outer_front, inner_front, WALL, source, dark, facing)
    _board(mesh, inner_front, WALL, source, dark, facing)
    if mesh.triangles() > 5000:
        raise ValueError(f"Painting exceeds triangle budget: {name}")
    return mesh, (
        f"Source-fitted finite dark framed painting with a separate recessed printed board; {facing} facing; "
        f"outer rectangle about 0.578 x 0.766 units, frame 0.063 units, 0.01-unit proud wood rim; "
        f"wall-contact rim at {WALL}, source art preserved on inset print"
    )
