"""Build a finite three-tier RF-BE02 shelf from its original packed art."""

import hashlib

from PIL import Image

from model_geometry import Mesh
from estate_furnishings.furniture01_48 import opaque_nearest_fill


OWNER = "Estate 39"
NAME = "robin_furniture01_50"
VALUES = (611, 507, 93, 203, 0, 36, 128, 256)
SOURCE_SHA256 = "7ec4cdeed44f7dc7892eedf0e0b33a1e5bf3ee9886d7c8d5791fe6b8981abea0"
PREFIX = "estate_furniture01_50_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
PROJECTION_K = 78.383666


def _full_canvas(values, crop):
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


def _sample_fields(source):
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
        PREFIX + "source": solid,
        PREFIX + "wood": wood,
        PREFIX + "back": back,
        PREFIX + "edge": solid.crop((3, 101, 6, 130)),
        PREFIX + "toe": solid.crop((34, 229, 37, 230)),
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


def _shelves(source_key, wood_key, back_key, edge_key):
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
    toe = PREFIX + "toe"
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


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES:
        raise ValueError("Shelf packing values changed")
    if (
        props.get("Facing") != "E"
        or props.get("CustomName") != "Shelves"
        or props.get("GroupName") != "Ro-PZ RF-BE02"
        or props.get("container") != "shelves"
    ):
        raise ValueError("Unexpected shelf source identity or properties")
    source = _full_canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original full-canvas source image changed")
    for key, texture in _sample_fields(source).items():
        if key not in images:
            images[key] = texture
    mesh = _shelves(
        PREFIX + "source", PREFIX + "wood", PREFIX + "back", PREFIX + "edge"
    )
    return (
        mesh,
        "Three source-projected wood shelves with a closed backboard and three open bays",
    )
