"""Finite wall-mounted Chinese-style wood and paper lantern."""

from __future__ import annotations

from model_geometry import Mesh
from PIL import Image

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


def lantern_shell(images, artwork):
    tile = artwork["robin_light_40"][1]
    fields = {
        "wood": ((3, 9), (13, 14), (13, 44), (3, 39)),
        "dark_wood": ((5, 15), (13, 19), (13, 20), (5, 16)),
        "upper": ((7, 20), (14, 23), (14, 35), (7, 32)),
        "lower": ((7, 34), (14, 37), (14, 47), (7, 44)),
        "roof": ((6, 14), (16, 9), (25, 14), (16, 19)),
    }
    for label, (tl, tr, br, bl) in fields.items():
        key = PREFIX + label
        if key not in images:
            donor = artwork["robin_light_42"][1] if label == "wood" else tile
            images[key] = (
                donor.transform(
                    (16, 24),
                    Image.Transform.QUAD,
                    (*tl, *bl, *br, *tr),
                    Image.Resampling.BILINEAR,
                )
                .convert("RGB")
                .convert("RGBA")
            )
    wood, darkwood = PREFIX + "wood", PREFIX + "dark_wood"
    mesh = Mesh()
    mesh.box(-0.12, 0.12, -0.50, -0.457, WALL_Z, TOP_Z + 0.086, wood)
    mesh.box(-0.1205, 0.1205, -0.50, -0.456, TOP_Z + 0.074, TOP_Z + 0.095, wood)
    for x in (-0.092, 0.092):
        for y in (-0.454, -0.267):
            mesh.box(x - 0.015, x + 0.015, y - 0.017, y + 0.017, 1.548, 2.136, darkwood)
    for z in (1.55, 1.815, 2.09):
        mesh.box(-0.104, 0.104, -0.468, -0.251, z, z + 0.037, wood)
    for low, high, label in ((1.573, 1.829, "lower"), (1.837, 2.112, "upper")):
        paper = PREFIX + label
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
    vertices, _, uv = mesh.faces[-5]
    mesh.faces[-5] = vertices, PREFIX + "roof", uv
    for index, (points, material, _) in enumerate(mesh.faces):
        axes = [axis for axis in range(3) if len({p[axis] for p in points}) > 1]
        lo, hi = ([op(p[axis] for p in points) for axis in axes] for op in (min, max))
        uv = [
            (
                (p[axes[0]] - lo[0]) / (hi[0] - lo[0]),
                (hi[1] - p[axes[1]]) / (hi[1] - lo[1]),
            )
            for p in points
        ]
        mesh.faces[index] = points, material, uv
    return mesh


def fit_to_source(mesh, source, facing):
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
    return mesh.transformed(dx=dx, dy=dy, dz=dz)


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
    mesh = lantern_shell(images, source_art)
    mesh = source_fit_shape(mesh)
    mesh = mesh.transformed(degrees=ROTATION[facing])

    # Align along the actual wall tangent; the contact-plane coordinate is fixed.
    mesh = fit_to_source(mesh, source, facing)
    return mesh, (
        "Finite Chinese-style wall lantern with four dark wood uprights, tiered "
        "wood cap and foot, paired opaque paper panes, and a backboard contacting "
        "the wall at the facing-specific attachment plane."
    )
