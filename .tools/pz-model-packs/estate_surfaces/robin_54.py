"""Source-faithful framed planar paintings for Ro-Bath AP03."""

from collections import deque
import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_robin_ap03"
WALL_BACK = -0.5
BOARD_FRONT = -0.468
FRAME_BACK = -0.475
FRAME_FRONT = -0.43
PROJECTION = 78.383666
SPECS = {
    "robin_54": {
        "facing": "E",
        "center_u": 34.75,
        "center_v": 83.75,
        "width": 0.751875,
        "height": 0.9,
        "inner_u": 34.75,
        "inner_v": 83.75,
        "inner_width": 0.689375,
        "inner_height": 0.85,
    },
    "robin_55": {
        "facing": "S",
        "center_u": 90.75,
        "center_v": 83.75,
        "width": 0.751875,
        "height": 0.895,
        "inner_u": 90.75,
        "inner_v": 83.75,
        "inner_width": 0.689375,
        "inner_height": 0.845,
    },
}


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    arr = np.asarray(canvas)
    valid = arr[:, :, 3] >= 128
    nearest = np.full((256, 128), -1, dtype=np.int32)
    queue = deque()
    for y, x in zip(*np.nonzero(valid)):
        nearest[y, x] = y * 128 + x
        queue.append(y * 128 + x)
    while queue:
        index = queue.popleft()
        y, x = divmod(index, 128)
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < 256 and 0 <= nx < 128 and nearest[ny, nx] < 0:
                nearest[ny, nx] = nearest[y, x]
                queue.append(ny * 128 + nx)
    rgb = arr[:, :, :3].reshape((-1, 3))[nearest.reshape(-1)].reshape((256, 128, 3))
    opaque = np.dstack((rgb, np.full((256, 128), 255, dtype=np.uint8)))
    return Image.fromarray(opaque, "RGBA"), arr[:, :, 3].copy()


def _point(facing, normal, t, z):
    if facing == "E":
        return (normal, -t, z)
    return (t, normal, z)


def _anchor(facing, normal, u, v):
    if facing == "E":
        t = (u - 64) / 64 - normal
        total = normal - t
    else:
        t = (u - 64) / 64 + normal
        total = t + normal
    z = (224 + 32 * total - v) / PROJECTION
    return t, z


def _project_uv(point):
    x, y, z = point
    # Canvas-edge coordinates put raster sample centers on matching source texels.
    return (
        max(0, min(1, (64 + 64 * (x - y)) / 128)),
        max(0, min(1, (224 + 32 * (x + y) - PROJECTION * z) / 256)),
    )


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _add_oriented(mesh, facing, coords, material, expected, uv=None):
    points = [_point(facing, *coord) for coord in coords]
    if sum(_normal(points)[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _front_normal(facing):
    return (1, 0, 0) if facing == "E" else (0, 1, 0)


def _tangent(facing):
    return (0, -1, 0) if facing == "E" else (1, 0, 0)


def _board(mesh, facing, spec, source_key, wood_key):
    n0 = WALL_BACK
    n1 = BOARD_FRONT
    tc, zc = _anchor(facing, FRAME_FRONT, spec["inner_u"], spec["inner_v"])
    width, height = spec["inner_width"] + 0.01, spec["inner_height"] + 0.01
    t0, t1 = tc - width / 2, tc + width / 2
    z0, z1 = zc - height / 2, zc + height / 2
    if facing == "E":
        mesh.box(n0, n1, -t1, -t0, z0, z1, wood_key)
        front_axis = 0
    else:
        mesh.box(t0, t1, n0, n1, z0, z1, wood_key)
        front_axis = 1
    for i, (points, material, uv) in enumerate(mesh.faces[-6:]):
        if all(abs(p[front_axis] - n1) < 1e-9 for p in points):
            mapped = [_project_uv(point) for point in points]
            mesh.faces[len(mesh.faces) - 6 + i] = (points, source_key, mapped)


def _frame(mesh, facing, spec, source_key, wood_key):
    n0, n1 = FRAME_BACK, FRAME_FRONT
    tc, zc = _anchor(facing, n1, spec["center_u"], spec["center_v"])
    ti, zi = _anchor(facing, n1, spec["inner_u"], spec["inner_v"])
    ot0, ot1 = tc - spec["width"] / 2, tc + spec["width"] / 2
    oz0, oz1 = zc - spec["height"] / 2, zc + spec["height"] / 2
    it0, it1 = ti - spec["inner_width"] / 2, ti + spec["inner_width"] / 2
    iz0, iz1 = zi - spec["inner_height"] / 2, zi + spec["inner_height"] / 2
    front = _front_normal(facing)
    tangent = _tangent(facing)
    up = (0, 0, 1)
    # Rear and front annuli surround a real central window backed by the print panel.
    for normal, expected, material in (
        (n0, tuple(-v for v in front), wood_key),
        (n1, front, source_key),
    ):
        panels = [
            [(ot0, oz1), (ot1, oz1), (it1, iz1), (it0, iz1)],
            [(ot0, oz0), (it0, iz0), (it1, iz0), (ot1, oz0)],
            [(ot0, oz0), (it0, iz0), (it0, iz1), (ot0, oz1)],
            [(it1, iz0), (ot1, oz0), (ot1, oz1), (it1, iz1)],
        ]
        for panel in panels:
            coords = [(normal, t, z) for t, z in panel]
            uv = (
                [_project_uv(_point(facing, n1, t, z)) for t, z in panel]
                if material == source_key
                else None
            )
            _add_oriented(mesh, facing, coords, material, expected, uv)

    # Outer and inner walls of the closed frame ring have finite depth and wood finish.
    side_panels = [
        (
            [(n0, ot0, oz0), (n1, ot0, oz0), (n1, ot0, oz1), (n0, ot0, oz1)],
            tuple(-v for v in tangent),
        ),
        ([(n0, ot1, oz0), (n0, ot1, oz1), (n1, ot1, oz1), (n1, ot1, oz0)], tangent),
        (
            [(n0, ot0, oz0), (n0, ot1, oz0), (n1, ot1, oz0), (n1, ot0, oz0)],
            tuple(-v for v in up),
        ),
        ([(n0, ot0, oz1), (n1, ot0, oz1), (n1, ot1, oz1), (n0, ot1, oz1)], up),
        ([(n0, it0, iz0), (n0, it0, iz1), (n1, it0, iz1), (n1, it0, iz0)], tangent),
        (
            [(n0, it1, iz0), (n1, it1, iz0), (n1, it1, iz1), (n0, it1, iz1)],
            tuple(-v for v in tangent),
        ),
        ([(n0, it0, iz0), (n1, it0, iz0), (n1, it1, iz0), (n0, it1, iz0)], up),
        (
            [(n0, it0, iz1), (n0, it1, iz1), (n1, it1, iz1), (n1, it0, iz1)],
            tuple(-v for v in up),
        ),
    ]
    for coords, expected in side_panels:
        _add_oriented(mesh, facing, coords, wood_key, expected)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in SPECS:
        return None
    source, _alpha = _source_canvas(values, image)
    source_key = f"{PREFIX}_{name}_print"
    wood_key = f"{PREFIX}_wood"
    dark_key = f"{PREFIX}_backing"
    images[source_key] = source
    if wood_key not in images:
        images[wood_key] = Image.new("RGBA", (16, 16), (77, 45, 26, 255))
        images[dark_key] = Image.new("RGBA", (16, 16), (37, 28, 24, 255))
    mesh = Mesh()
    _board(mesh, props["Facing"], SPECS[name], source_key, dark_key)
    _frame(mesh, props["Facing"], SPECS[name], source_key, wood_key)
    return (
        mesh,
        "opaque wall-contact backboard, finite dark wood portrait frame and unchanged planar cherry-blossom artwork",
    )
