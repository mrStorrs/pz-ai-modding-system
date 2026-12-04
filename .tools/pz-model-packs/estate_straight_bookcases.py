"""Source-textured three-tier shelving shared by Estate 39's straight bookcases."""

from collections import deque
import numpy as np
from PIL import Image
from model_geometry import Mesh

CAMERA = (0.6123724357, 0.6123724357, 0.5)
PROJECTION_K = 78.383666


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


def full_canvas(values, crop):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return canvas


def _uv_for_face(points):
    uv = []
    for x, y, z in points:
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - PROJECTION_K * z
        uv.append(
            (
                min(1.0, max(0.0, (sx - 0.5) / 127.0)),
                min(1.0, max(0.0, (sy - 0.5) / 255.0)),
            )
        )
    return uv


def _face_normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _box(mesh, bounds, source_key, wood_key, back_key, edge_key):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, wood_key)
    for index in range(start, start + 6):
        points, _material, _uv = mesh.faces[index]
        normal = _face_normal(points)
        if sum(normal[i] * CAMERA[i] for i in range(3)) > 0:
            material = source_key
            uv = _uv_for_face(points)
        else:
            if normal[0] < 0:
                material = back_key
            elif normal[1] < 0:
                material = edge_key
            else:
                material = wood_key
            axes = [
                axis
                for axis in range(3)
                if max(p[axis] for p in points) - min(p[axis] for p in points) > 1e-8
            ]
            uv = []
            for point in points:
                uv.append(
                    tuple(
                        (point[axis] - min(p[axis] for p in points))
                        / (max(p[axis] for p in points) - min(p[axis] for p in points))
                        for axis in axes
                    )
                )
        mesh.faces[index] = (points, material, uv)
    mesh.components.append((start, len(mesh.faces), bounds))


def _sample_fields(source, prefix):
    # A soft cast shadow in the sprite lies outside the solid toe kick.
    cut = source.copy()
    cut.putalpha(source.getchannel("A").point(lambda a: 255 if a >= 210 else 0))
    solid = opaque_nearest_fill(cut)
    wood = solid.transform(
        (64, 26),
        Image.Transform.QUAD,
        (8, 212, 28, 222, 86, 193, 66, 183),
        Image.Resampling.NEAREST,
    )
    panel = solid.transform(
        (64, 49),
        Image.Transform.QUAD,
        (8, 192, 8, 204, 63, 176, 63, 164),
        Image.Resampling.NEAREST,
    )
    back = Image.new("RGBA", (70, 158))
    back.paste(solid.crop((3, 101, 6, 130)).resize(back.size), (0, 0))
    back.paste(panel.resize((64, 150), Image.Resampling.NEAREST), (3, 4))
    return {
        prefix + "source": solid,
        prefix + "wood": wood,
        prefix + "back": back,
        prefix + "edge": solid.crop((3, 101, 6, 130)),
        prefix + "toe": solid.crop((34, 229, 37, 230)),
    }


def _validate_components(mesh):
    if len(mesh.components) != 5:
        raise ValueError(
            f"Expected five closed shelf solids, got {len(mesh.components)}"
        )
    for component, (start, end, _bounds) in enumerate(mesh.components):
        directed = {}
        volume = 0.0
        for points, _material, _uv in mesh.faces[start:end]:
            vertices = [tuple(round(value, 8) for value in p) for p in points]
            for a, b in zip(vertices, vertices[1:] + vertices[:1]):
                directed.setdefault(tuple(sorted((a, b))), []).append((a, b))
            for index in range(1, len(points) - 1):
                a, b, c = points[0], points[index], points[index + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if (
            any(
                len(uses) != 2 or uses[0] != uses[1][::-1] for uses in directed.values()
            )
            or volume <= 1e-10
        ):
            raise ValueError(f"Component {component} is open or inward")


def _shelves(source_key, wood_key, back_key, edge_key, toe):
    mesh = Mesh()
    mesh.components = []
    x_back, x_back_front, x_front = -0.4721, -0.3931, -0.0419
    y0, y1 = -0.4881, 0.4881
    z_top = 2.0 + 1.0 / PROJECTION_K

    _box(
        mesh,
        (x_back, x_back_front, y0, y1, 0.0, z_top),
        source_key,
        wood_key,
        back_key,
        edge_key,
    )
    for z0, z1 in ((0.055, 0.1379), (0.8111, 0.8877), (1.5239, 1.6005)):
        _box(
            mesh,
            (x_back_front, x_front, y0, y1, z0, z1),
            source_key,
            wood_key,
            back_key,
            edge_key,
        )
    _box(
        mesh,
        (x_back_front, x_front - 0.027, y0 + 0.020, y1 - 0.020, 0, 0.055),
        toe,
        toe,
        toe,
        toe,
    )
    _validate_components(mesh)
    if mesh.triangles() != 60 or mesh.triangles() > 5000:
        raise ValueError(f"Unexpected shelf triangle count: {mesh.triangles()}")
    return mesh


def build(source, images, prefix):
    images.update(_sample_fields(source, prefix))
    return _shelves(
        *(prefix + key for key in ("source", "wood", "back", "edge", "toe"))
    )
