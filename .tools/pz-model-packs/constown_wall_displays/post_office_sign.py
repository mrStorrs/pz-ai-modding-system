"""Finite, four-cell Constown post-office sign with source-faithful paint."""

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = tuple(f"pineville_signs_03_{i}" for i in range(48, 52))
GRID = {name: (i, 0) for i, name in enumerate(NAMES)}
SOURCE_U = (81.0, 123.0, 187.0, 250.0, 301.0)
SOURCE_TOP_LEFT = (81.0, 150.0)
SOURCE_BOTTOM_LEFT = (81.0, 212.0)
K = 78.383666
FRONT_Y = -0.48
BACK_Y = -0.5
FIELD = (34, 46, 62)
EDGE = (49, 74, 100)
BACK = (25, 33, 41)


def _canvas(values, image):
    if tuple(image.size) == (128, 256):
        return image.convert("RGBA")
    result = Image.new("RGBA", tuple(values[6:8]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _opaque_source(values, image):
    source = _canvas(values, image)
    base = Image.new("RGBA", source.size, FIELD + (255,))
    base.alpha_composite(source)
    base.putalpha(255)
    return base


def _solid(images, key, color):
    image = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    old = images.setdefault(key, image)
    if old.tobytes() != image.tobytes():
        raise ValueError("material cache collision: " + key)
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(point):
    u, v = _project(point)
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _point(u, v, y):
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


TOP_Z = _point(*SOURCE_TOP_LEFT, FRONT_Y)[2]
BOTTOM_Z = _point(*SOURCE_BOTTOM_LEFT, FRONT_Y)[2]


def _face(mesh, points, expected, material, uv=None):
    points = list(points)
    if uv is None:
        uv = [_uv(point) for point in points]
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        uv.reverse()
    mesh.face(points, material, uv, [expected] * len(points))


def _build(name, values, image, images):
    gx, gy = GRID[name]
    if gy != 0:
        raise ValueError("unexpected grid row")
    left_u, right_u = SOURCE_U[gx : gx + 2]
    local_u0, local_u1 = left_u - 64 * gx, right_u - 64 * gx
    front_key = "constown_post_office_" + name.rsplit("_", 1)[1] + "_print"
    old = images.setdefault(front_key, _opaque_source(values, image))
    if old.tobytes() != _opaque_source(values, image).tobytes():
        raise ValueError("source texture cache collision: " + name)
    edge_key = _solid(images, "constown_post_office_edge", EDGE)
    back_key = _solid(images, "constown_post_office_back", BACK)

    front = [
        _point(local_u0, 150.0 + (local_u0 - 81.0) / 2, FRONT_Y),
        _point(local_u1, 150.0 + (local_u1 - 81.0) / 2, FRONT_Y),
        _point(local_u1, 212.0 + (local_u1 - 81.0) / 2, FRONT_Y),
        _point(local_u0, 212.0 + (local_u0 - 81.0) / 2, FRONT_Y),
    ]
    back = [(p[0], BACK_Y, p[2]) for p in front]
    mesh = Mesh()
    _face(mesh, front, (0, 1, 0), front_key, [_uv(p) for p in front])
    _face(mesh, back[::-1], (0, -1, 0), back_key, [_uv(p) for p in back[::-1]])
    _face(mesh, [front[0], front[1], back[1], back[0]], (0, 0, 1), edge_key)
    _face(mesh, [front[3], back[3], back[2], front[2]], (0, 0, -1), edge_key)
    if gx == 0:
        _face(mesh, [front[0], back[0], back[3], front[3]], (-1, 0, 0), edge_key)
    if gx == 3:
        _face(mesh, [front[1], front[2], back[2], back[1]], (1, 0, 0), edge_key)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    gx, gy = GRID[name]
    if props.get("Facing") != "S" or props.get("MoveType") != "WallObject":
        raise ValueError("unexpected source-facing or placement metadata: " + name)
    if props.get("SpriteGridPos") != f"{gx},{gy}":
        raise ValueError("unexpected grid ownership: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected original source canvas: " + name)
    return _build(name, values, image, images), (
        "Exclusive section of a four-cell, closed finite post-office wall plaque; "
        "front face uses the restored original sign painting and a continuous "
        "source-measured outer silhouette"
    )
