"""Source-fitted Ro-PZ RF-BE01 shelving for Estate 39."""

from collections import deque

import numpy as np
from PIL import Image

from model_geometry import Mesh


NAME = "robin_furniture01_48"
MATERIAL = "estate_rfpz_be01_source_finish"
WOOD_MATERIAL = "estate_rfpz_be01_hidden_wood"
PANEL_MATERIAL = "estate_rfpz_be01_hidden_panel"
EDGE_MATERIAL = "estate_rfpz_be01_hidden_edges"
EXPOSURE = np.asarray((1.20, 1.215, 1.22), dtype=np.float32)
PROJECTION_K = 78.383666

# Dimensions and heights are the authored collision boxes in tileGeometry.txt,
# converted from millimeters into the model's Z-up tile-space.
X_LEFT = -0.4838
X_PANEL_RIGHT = -0.3970
X_SHELF_RIGHT = -0.0301
Y_BACK = -0.5
Y_FRONT = 0.5
Z_TOP = 2.0254
SHELF_Z = ((0.0, 0.1379), (0.8111, 0.8877), (1.5239, 1.6005))
FIT_XY = 0.98
FIT_Z = 0.98
FIT_CENTER_X = (X_LEFT + X_SHELF_RIGHT) / 2


def restore_canvas(values, image):
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas size: {values[6:8]}")
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def opaque_nearest_fill(image):
    pixels = np.asarray(image.convert("RGBA")).copy()
    known = pixels[:, :, 3] > 0
    height, width = known.shape
    owner = np.full((height, width), -1, dtype=np.int32)
    flat = owner.ravel()
    queue = deque()
    for index in np.flatnonzero(known):
        flat[index] = index
        queue.append(index)
    while queue:
        index = queue.popleft()
        y, x = divmod(index, width)
        source = flat[index]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width:
                neighbour = ny * width + nx
                if flat[neighbour] < 0:
                    flat[neighbour] = source
                    queue.append(neighbour)
    empty = ~known
    pixels[empty, :3] = pixels.reshape((-1, 4))[owner[empty], :3]
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - PROJECTION_K * z


def source_uv(point):
    u, v = project(point)
    return min(1.0, max(0.0, u / 128.0)), min(1.0, max(0.0, v / 256.0))


def fit_point(point):
    x, y, z = point
    return (
        FIT_CENTER_X + (x - FIT_CENTER_X) * FIT_XY,
        y * FIT_XY,
        z * FIT_Z,
    )


def cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangulate_ccw(polygon):
    remaining = list(range(len(polygon)))
    triangles = []
    while len(remaining) > 3:
        ear = None
        for i, current in enumerate(remaining):
            previous = remaining[i - 1]
            following = remaining[(i + 1) % len(remaining)]
            a, b, c = polygon[previous], polygon[current], polygon[following]
            if cross2(a, b, c) <= 1e-10:
                continue
            if any(
                point_in_triangle(polygon[candidate], a, b, c)
                for candidate in remaining
                if candidate not in (previous, current, following)
            ):
                continue
            ear = i
            triangles.append((previous, current, following))
            break
        if ear is None:
            raise ValueError(
                "Shelf outline could not be triangulated without degeneracy"
            )
        remaining.pop(ear)
    triangles.append(tuple(remaining))
    return triangles


def point_in_triangle(point, a, b, c):
    return (
        cross2(a, b, point) >= -1e-10
        and cross2(b, c, point) >= -1e-10
        and cross2(c, a, point) >= -1e-10
    )


def outline():
    lower, middle, upper = SHELF_Z
    return [
        (X_LEFT, 0.0),
        (X_SHELF_RIGHT, 0.0),
        (X_SHELF_RIGHT, lower[1]),
        (X_PANEL_RIGHT, lower[1]),
        (X_PANEL_RIGHT, middle[0]),
        (X_SHELF_RIGHT, middle[0]),
        (X_SHELF_RIGHT, middle[1]),
        (X_PANEL_RIGHT, middle[1]),
        (X_PANEL_RIGHT, upper[0]),
        (X_SHELF_RIGHT, upper[0]),
        (X_SHELF_RIGHT, upper[1]),
        (X_PANEL_RIGHT, upper[1]),
        (X_PANEL_RIGHT, Z_TOP),
        (X_LEFT, Z_TOP),
    ]


def face_normal(points):
    a = [points[1][axis] - points[0][axis] for axis in range(3)]
    b = [points[2][axis] - points[0][axis] for axis in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sampled_finish(source, bounds):
    x0, y0, x1, y1 = bounds
    patch = np.asarray(source)[y0:y1, x0:x1]
    opaque = patch[patch[:, :, 3] > 0, :3]
    color = np.clip(np.rint(np.median(opaque, axis=0) * EXPOSURE), 0, 255).astype(
        np.uint8
    )
    return Image.new("RGBA", (1, 1), tuple(int(channel) for channel in color) + (255,))


def add_face(mesh, points, source_key):
    points = [fit_point(point) for point in points]
    normal = face_normal(points)
    visible_from_source = normal[0] + normal[1] + 0.816 * normal[2] > 1e-8
    if visible_from_source:
        material = source_key
        uv = [source_uv(point) for point in points]
    elif normal[0] < -0.5:
        material = PANEL_MATERIAL
        uv = [(0.5, 0.5)] * len(points)
    elif normal[2] < -0.5 or normal[1] < -0.5:
        material = EDGE_MATERIAL
        uv = [(0.5, 0.5)] * len(points)
    else:
        material = WOOD_MATERIAL
        uv = [(0.5, 0.5)] * len(points)
    mesh.face(points, material, uv)


def add_shelf_prism(mesh, image_key):
    profile = outline()
    for index, first in enumerate(profile):
        second = profile[(index + 1) % len(profile)]
        a = (first[0], Y_BACK, first[1])
        b = (second[0], Y_BACK, second[1])
        c = (second[0], Y_FRONT, second[1])
        d = (first[0], Y_FRONT, first[1])
        add_face(mesh, (a, d, c, b), image_key)

    for tri in triangulate_ccw(profile):
        back = [(profile[index][0], Y_BACK, profile[index][1]) for index in tri]
        front = [
            (profile[index][0], Y_FRONT, profile[index][1]) for index in reversed(tri)
        ]
        add_face(mesh, back, image_key)
        add_face(mesh, front, image_key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if props.get("Facing") != "E":
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(
            f"Unexpected source canvas dimensions for {name}: {values[6:8]}"
        )
    if source_art is None or name not in source_art:
        raise ValueError("The assigned full source art is required")
    source = restore_canvas(values, image)
    if MATERIAL not in images:
        painted = np.asarray(opaque_nearest_fill(source)).copy()
        painted[:, :, :3] = np.clip(
            np.rint(painted[:, :, :3].astype(np.float32) * EXPOSURE), 0, 255
        ).astype(np.uint8)
        images[MATERIAL] = Image.fromarray(painted, "RGBA")
        images[WOOD_MATERIAL] = sampled_finish(source, (46, 82, 68, 90))
        images[PANEL_MATERIAL] = sampled_finish(source, (24, 74, 48, 88))
        images[EDGE_MATERIAL] = sampled_finish(source, (48, 96, 68, 102))
    mesh = Mesh()
    add_shelf_prism(mesh, MATERIAL)
    return (
        mesh,
        "single-sided three-tier Ro-PZ RF-BE01 shelf prism with source-fitted boards and upright side panel",
    )
