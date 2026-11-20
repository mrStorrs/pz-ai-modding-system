"""Finite wall-mounted Chinese-style wood and paper lantern."""

from __future__ import annotations


import numpy as np
from PIL import Image

from model_geometry import Mesh

NAMES = {f"robin_light_{index}" for index in range(40, 44)}
FACING = {
    "robin_light_40": "E",
    "robin_light_41": "S",
    "robin_light_42": "N",
    "robin_light_43": "W",
}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}
CAMERA_K = 78.383666
PREFIX = "estate_robin_light_40_"
WALL_Z = 1.46
TOP_Z = 2.25
FOOTPRINT_SCALE = 0.85
HEIGHT_SCALE = 0.68


def projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_K * z
    return max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255))


def source_projection(images, name, source, fallback):
    key = PREFIX + name + "_source"
    if key not in images:
        texture = Image.new("RGBA", source.size, fallback + (255,))
        texture.alpha_composite(source.convert("RGBA"))
        texture.putalpha(255)
        images[key] = texture
    return key


def sampled_material(images, name, source, label, predicate, fallback):
    key = PREFIX + name + "_" + label
    if key not in images:
        pixels = [
            p[:3]
            for p in source.convert("RGBA").getdata()
            if p[3] >= 128 and predicate(p[:3])
        ]
        if pixels:
            rgb = tuple(
                sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3)
            )
        else:
            rgb = fallback
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def lantern_shell(images, name, source):
    wood = sampled_material(
        images,
        name,
        source,
        "wood",
        lambda c: c[0] > c[2] * 1.16 and c[0] < 170 and c[1] < 110,
        (104, 62, 38),
    )
    darkwood = sampled_material(
        images,
        name,
        source,
        "dark_wood",
        lambda c: max(c) < 95 and c[0] > c[2] * 1.1,
        (56, 34, 24),
    )
    paper = sampled_material(
        images,
        name,
        source,
        "paper",
        lambda c: min(c) > 155 and max(c) - min(c) < 50,
        (208, 204, 190),
    )
    projection = source_projection(images, name, source, (96, 57, 35))
    mesh = Mesh()
    mesh.box(-0.12, 0.12, -0.50, -0.457, WALL_Z, TOP_Z - 0.031, wood)
    mesh.box(-0.078, 0.078, -0.50, -0.450, TOP_Z - 0.039, TOP_Z + 0.01, darkwood)
    for x in (-0.092, 0.092):
        for y in (-0.454, -0.267):
            mesh.box(x - 0.015, x + 0.015, y - 0.017, y + 0.017, 1.548, 2.136, darkwood)
    for z in (1.55, 1.815, 2.09):
        mesh.box(-0.104, 0.104, -0.468, -0.251, z, z + 0.037, wood)
    for low, high in ((1.573, 1.829), (1.837, 2.112)):
        for x in (-0.092, 0.092):
            mesh.box(
                x - 0.008, x + 0.008, -0.452, -0.266, low + 0.002, high - 0.002, paper
            )
        mesh.box(-0.101, 0.101, -0.279, -0.264, low, high, paper)
    for xlo, xhi, ylo, yhi, zlo, zhi in (
        (-0.12, 0.12, -0.482, -0.240, 1.49, 1.535),
        (-0.13, 0.13, -0.49, -0.23, 1.529, 1.566),
        (-0.116, 0.116, -0.488, -0.242, 2.121, 2.16),
        (-0.128, 0.128, -0.492, -0.229, 2.153, 2.196),
        (-0.107, 0.107, -0.471, -0.251, 2.188, 2.219),
    ):
        mesh.box(
            xlo, xhi, ylo, yhi, zlo, zhi, darkwood if zlo in (1.49, 2.188) else wood
        )
    return mesh, wood, projection


def fit_to_source(mesh, source, facing, projection):
    points = [p for face, _, _ in mesh.faces for p in face]
    projected = [
        (64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_K * z) for x, y, z in points
    ]
    solid_alpha = source.getchannel("A").point(lambda alpha: 255 if alpha >= 128 else 0)
    box2 = solid_alpha.getbbox()
    target_u = (box2[0] + box2[2]) / 2
    target_v = (box2[1] + box2[3]) / 2
    du = target_u - (min(p[0] for p in projected) + max(p[0] for p in projected)) / 2
    dv = target_v - (min(p[1] for p in projected) + max(p[1] for p in projected)) / 2

    # Slide along the wall and adjust height, while retaining exact wall contact.
    if facing in ("S", "N"):
        dx, dy = du / 64, 0.0
    else:
        dx, dy = 0.0, -du / 64
    dz = (32 * (dx + dy) - dv) / CAMERA_K
    out = mesh.transformed(dx=dx, dy=dy, dz=dz)
    view = np.array((0.6123724357, 0.6123724357, 0.5))
    for index, (vertices, material, uv) in enumerate(out.faces):
        normal = np.cross(
            np.subtract(vertices[1], vertices[0]), np.subtract(vertices[2], vertices[0])
        )
        length = float(np.linalg.norm(normal))
        if length > 1e-12 and float(normal @ view) > 0.04 * length:
            out.faces[index] = (
                vertices,
                projection,
                [projected_uv(p) for p in vertices],
            )
    return out


def source_fit_shape(mesh):
    out = Mesh()
    center_z = (WALL_Z + 2.215) / 2
    for points, material, uv in mesh.faces:
        fitted = [
            (
                x * FOOTPRINT_SCALE,
                -0.5 + (y + 0.5) * FOOTPRINT_SCALE,
                center_z + (z - center_z) * HEIGHT_SCALE,
            )
            for x, y, z in points
        ]
        out.face(fitted, material, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = FACING[name]
    if props.get("Facing") != facing or props.get("MoveType") != "WallObject":
        raise ValueError(f"Unexpected placement metadata for {name}")
    source = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    mesh, _, projection = lantern_shell(images, name, source)
    mesh = source_fit_shape(mesh)
    mesh = mesh.transformed(degrees=ROTATION[facing])

    # Align along the actual wall tangent; the contact-plane coordinate is fixed.
    mesh = fit_to_source(mesh, source, facing, projection)
    return mesh, (
        "Finite Chinese-style wall lantern with four dark wood uprights, tiered "
        "wood cap and foot, paired opaque paper panes, and a backboard contacting "
        "the wall at the facing-specific attachment plane."
    )
