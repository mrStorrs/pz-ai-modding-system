"""Source-shaped two-cell portable metal barrier sections."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
PREFIX = "constown_portable_barrier_"
PIXEL_Z = 78.383666
OUTER_POSITIVE = {
    "pineville_tiles_03_54": True,
    "pineville_tiles_03_55": False,
    "pineville_tiles_03_62": False,
    "pineville_tiles_03_63": True,
}


def _finish(images, image, name, values):
    key = PREFIX + name + "_steel"
    if key not in images:
        pixels = [p for p in image.convert("RGBA").getdata() if p[3] > 128]
        if not pixels:
            rgb = (126, 129, 127)
        else:
            channel = [sorted(p[i] for p in pixels) for i in range(3)]
            rgb = tuple(channel[i][len(channel[i]) // 2] for i in range(3))
        steel = Image.new("RGBA", (128, 256), rgb + (255,))
        steel.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        steel.putalpha(255)
        images[key] = steel
    return key


def _rod(mesh, a, b, radius, material, sides=10):
    mesh.segment(a, b, radius, material, sides)


def _make_section(outer_positive, material, length, bars):
    mesh = Mesh()
    x0, x1 = -length / 2, length / 2
    if outer_positive:
        x1 -= 0.16
    else:
        x0 += 0.16
    lower_z, upper_z = 0.09, 0.82
    rail_r = 0.024
    bar_r = 0.020
    outside = x1 if outer_positive else x0

    # Rails, upright pickets and an end hoop form one open fence panel.
    post_x = outside
    bend = 0.060
    inner = x0 - 0.025 if outer_positive else x1 + 0.025
    top_end = outside - bend if outer_positive else outside + bend
    _rod(mesh, (inner, 0, lower_z), (post_x, 0, lower_z), rail_r, material, 12)
    _rod(mesh, (inner, 0, upper_z), (top_end, 0, upper_z), rail_r, material, 12)
    _rod(
        mesh,
        (post_x, 0, lower_z - 0.015),
        (post_x, 0, upper_z - bend),
        0.030,
        material,
        10,
    )
    arc_center_x = outside - bend if outer_positive else outside + bend
    arc_center_z = upper_z - bend
    end_angle = 0 if outer_positive else math.pi
    angles = [math.pi / 2 + (end_angle - math.pi / 2) * i / 4 for i in range(5)]
    arc = [
        (
            arc_center_x + bend * math.cos(angle),
            0,
            arc_center_z + bend * math.sin(angle),
        )
        for angle in angles
    ]
    for a, b in zip(arc, arc[1:]):
        _rod(mesh, a, b, rail_r, material, 10)
    for i in range(1, bars + 1):
        x = x0 + (x1 - x0) * i / (bars + 1)
        _rod(mesh, (x, 0, lower_z + 0.015), (x, 0, upper_z - 0.015), bar_r, material, 8)

    # End feet are transverse steel runners with diagonal braces tied to the end post.
    # The neighboring half has no duplicate support at its shared seam.
    mesh.box(post_x - 0.022, post_x + 0.022, -0.25, 0.25, 0, 0.032, material)
    for side in (-1, 1):
        foot_y = side * 0.22
        _rod(mesh, (post_x, 0, 0.10), (post_x, foot_y, 0.040), 0.018, material, 8)

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in OUTER_POSITIVE:
        return None
    material = _finish(images, image, name, values)
    bar_count = 6
    mesh = _make_section(OUTER_POSITIVE[name], material, 1.0, bar_count)
    if props.get("Facing") == "W":
        mesh = mesh.transformed(degrees=90).transformed(dx=-0.731, dy=-0.191)
    else:
        mesh = mesh.transformed(dx=-0.226, dy=-0.712)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    sx, sy, sz, tx, ty, wx, wy = (
        (0.984, 0.943, 1.008, 0, 0.008, -0.01845, -0.02565)
        if props["Facing"] == "W"
        else (0.942, 0.992, 1.016, 0, 0, -0.00765, -0.0036)
    )
    px, py = (0, 0.5) if props["Facing"] == "W" else (0.5, 0)
    mesh.faces = [
        (
            [
                (
                    px + (x + gx - px) * sx + tx + z * wx - gx,
                    py + (y + gy - py) * sy + ty + z * wy - gy,
                    z * sz,
                )
                for x, y, z in points
            ],
            k,
            uv,
        )
        for points, k, uv in mesh.faces
    ]
    mesh.face_normals.clear()
    projected = Mesh()
    for index, (points, face_material, _) in enumerate(mesh.faces):
        uv = []
        for x, y, z in points:
            u = (64 + 64 * (x - y) - 0.5) / 127
            v = (224 + 32 * (x + y) - PIXEL_Z * z - 0.5) / 255
            uv.append((min(1.0, max(0.0, u)), min(1.0, max(0.0, v))))
        projected.face(points, face_material, uv, mesh.face_normals.get(index))
    mesh = projected
    return (
        mesh,
        f"open steel panel section with {bar_count} pickets, joined rails, one rounded end post and a transverse floor runner with diagonal braces",
    )
