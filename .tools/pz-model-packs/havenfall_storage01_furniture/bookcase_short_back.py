"""Source-fit solid model for the HavenFall two-bay timber bookcase."""

import math

from PIL import Image, ImageEnhance
from model_geometry import Mesh

NAMES = {
    "HavenFall-Storage-01_110": "E",
    "HavenFall-Storage-01_111": "S",
    "HavenFall-Storage-01_122": "W",
    "HavenFall-Storage-01_123": "N",
}
PREFIX = "havenfall_storage01_110_"
K = 78.383666
CANVAS = (128, 256)
SOURCE_FIT_SCALE = 0.9825


def transform_point(point, facing):
    x, y, z = point
    if facing == "E":
        return x, y, z
    if facing == "S":
        return -y + 0.0239, x - 0.0124, z
    if facing == "W":
        return -x - 0.4208, -y + 0.0086, z
    if facing == "N":
        return y + 0.0153, -x - 0.4332, z
    raise ValueError(f"Unsupported facing {facing}")


def to_canonical(point, facing):
    x, y, z = point
    if facing == "E":
        return x, y, z
    if facing == "S":
        return y + 0.0124, 0.0239 - x, z
    if facing == "W":
        return -x - 0.4208, -y + 0.0086, z
    if facing == "N":
        return -y - 0.4332, x - 0.0153, z
    raise ValueError(f"Unsupported facing {facing}")


def rotate_vector(vector, facing):
    x, y, z = vector
    if facing == "E":
        return x, y, z
    if facing == "S":
        return -y, x, z
    if facing == "W":
        return -x, -y, z
    if facing == "N":
        return y, -x, z
    raise ValueError(f"Unsupported facing {facing}")


def source_facing_for_normal(normal, current_facing):
    canonical = rotate_vector(
        normal, {"E": "E", "S": "N", "W": "W", "N": "S"}[current_facing]
    )
    camera = (0.6123724357, 0.6123724357, 0.5)
    scores = {
        facing: sum(a * b for a, b in zip(rotate_vector(canonical, facing), camera))
        for facing in NAMES.values()
    }
    best = max(scores.values())
    if scores[current_facing] >= best - 1e-8:
        return current_facing
    return min(
        (f for f, score in scores.items() if score >= best - 1e-8), key="ESWN".index
    )


def projection_uv(point, current_facing, source_facing):
    canonical = to_canonical(point, current_facing)
    x, y, z = transform_point(canonical, source_facing)
    u = (64.0 + 64.0 * (x - y) - 0.5) / (CANVAS[0] - 1)
    v = (224.0 + 32.0 * (x + y) - K * z - 0.5) / (CANVAS[1] - 1)
    if not (-1e-7 <= u <= 1 + 1e-7 and -1e-7 <= v <= 1 + 1e-7):
        raise ValueError(f"Projected UV escaped source canvas: {point} -> {(u, v)}")
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def source_canvas(source_facing, source_art, images):
    key = PREFIX + "source_" + source_facing
    if key in images:
        return key
    name = next(n for n, f in NAMES.items() if f == source_facing)
    values, art = source_art[name]
    if tuple(values[6:8]) != CANVAS or art.size != tuple(values[2:4]):
        raise ValueError(
            f"Unexpected source canvas/packing for {name}: {values}, {art.size}"
        )
    base = Image.new("RGBA", CANVAS, (78, 49, 29, 255))
    base.alpha_composite(art, (values[4], values[5]))
    base = ImageEnhance.Brightness(base).enhance(1.20)
    base.putalpha(255)
    images[key] = base
    return key


def add_box(mesh, bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, "unused")


def apply_textures(mesh, current_facing, source_art, images):
    for index, (points, _, _) in enumerate(mesh.faces):
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        source_facing = source_facing_for_normal(normal, current_facing)
        material = source_canvas(source_facing, source_art, images)
        uv = [projection_uv(point, current_facing, source_facing) for point in points]
        mesh.faces[index] = (points, material, uv)


def canonical_mesh():
    mesh = Mesh()
    # Four corner stiles land on the floor and carry the boards between them.
    x0, x1 = -0.3969699, -0.0238301
    y0, y1 = -0.4873644, 0.4959644
    t = 0.035
    for z0, z1 in ((0.025, 0.060), (0.375, 0.410), (0.7206, 0.7556)):
        if z0 == 0.375:
            add_box(
                mesh,
                (x0 + 0.0249, x1 - 0.0349, y0 + 0.0249, y1 - 0.0249, z0, z1),
            )
        else:
            add_box(mesh, (x0, x1, y0, y1, z0, z1))
    for xa, xb in ((x0, x0 + t), (x1 - t, x1)):
        for ya, yb in ((y0, y0 + t), (y1 - t, y1)):
            add_box(mesh, (xa, xb, ya, yb, 0.0, 0.7207))
    # Back is a continuous opaque panel; the front remains a real open cavity.
    add_box(mesh, (x0, x0 + 0.025, y0 + 0.0001, y1 - 0.0001, 0.0, 0.7207))
    # Full-height side cheeks preserve the deep, rectangular shelf profile.
    add_box(mesh, (x0 + 0.0001, x1 - 0.0001, y0 + 0.0002, y0 + 0.0252, 0.0, 0.7207))
    add_box(mesh, (x0 + 0.0001, x1 - 0.0001, y1 - 0.0252, y1 - 0.0002, 0.0, 0.7207))
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Bookcase requires all four exact original source facings")
    facing = NAMES[name]
    if props.get("Facing") != facing or tuple(values[6:8]) != CANVAS:
        raise ValueError(f"Source metadata mismatch for {name}")
    mesh = canonical_mesh()
    center_x, center_y = (-0.2104, 0.0043)
    mesh.faces = [
        (
            [
                (
                    center_x + SOURCE_FIT_SCALE * (x - center_x),
                    center_y + SOURCE_FIT_SCALE * (y - center_y),
                    SOURCE_FIT_SCALE * z,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    mesh = mesh.transformed(
        0 if facing == "E" else {"S": 90, "W": 180, "N": 270}[facing],
        dx={"E": 0.0, "S": 0.0239, "W": -0.4208, "N": 0.0153}[facing],
        dy={"E": 0.0, "S": -0.0124, "W": 0.0086, "N": -0.4332}[facing],
    )
    apply_textures(mesh, facing, source_art, images)
    return mesh, (
        "HavenFall two-bay bookshelf: floor-bearing corner stiles, top/base, "
        "one source-fitted intermediate shelf, continuous back, two side cheeks; "
        "wood finish projected from all four exact source facings"
    )
