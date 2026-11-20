"""Finite Ro-Miku KB-M3 tabletop keyboard with source-projected finishes."""

from __future__ import annotations

import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh

NAMES = {"robin_decoration01_24", "robin_decoration01_25"}
PREFIX = "estate_decoration01_24_"
SURFACE_Z = 34 / 96 * math.sqrt(6)
BODY_LENGTH = 0.85
BODY_DEPTH = 0.40
BODY_HEIGHT = 0.139
CAMERA_K = 78.383666
SOURCE_VIEW = np.array((0.6123724357, 0.6123724357, 0.5))


def projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_K * z
    return (
        max(0.0, min(1.0, (u - 0.5) / 127)),
        max(0.0, min(1.0, (v - 0.5) / 255)),
    )


def sampled_image(images, name, source):
    key = PREFIX + name + "_source"
    if key not in images:
        texture = Image.new("RGBA", (source.width, source.height), (0, 0, 0, 255))
        texture.paste(source.convert("RGBA"))
        texture.putalpha(255)
        images[key] = texture
    return key


def sampled_color(images, name, source, role, predicate, fallback):
    key = PREFIX + name + "_" + role
    if key not in images:
        pixels = [
            p[:3]
            for p in source.convert("RGBA").getdata()
            if p[3] >= 128 and predicate(p[:3])
        ]
        if pixels:
            rgb = tuple(
                sorted(p[channel] for p in pixels)[len(pixels) // 2]
                for channel in range(3)
            )
        else:
            rgb = fallback
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def palette(images, name, source):
    return {
        "teal": sampled_color(
            images,
            name,
            source,
            "teal",
            lambda c: c[1] > c[0] * 1.25 and c[2] > c[0] * 1.15 and 50 < c[1] < 210,
            (72, 135, 128),
        ),
        "dark": sampled_color(
            images, name, source, "dark", lambda c: max(c) < 75, (43, 46, 45)
        ),
        "ivory": sampled_color(
            images,
            name,
            source,
            "ivory",
            lambda c: min(c) > 150 and max(c) - min(c) < 55,
            (190, 188, 177),
        ),
        "black": sampled_color(
            images, name, source, "black", lambda c: max(c) < 48, (31, 33, 32)
        ),
    }


def box(mesh, bounds, top_material, side_material):
    x0, x1, y0, y1, z0, z1 = bounds
    first = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, side_material)
    for index in range(first, len(mesh.faces)):
        points, _, default_uv = mesh.faces[index]
        normal = np.cross(
            np.subtract(points[1], points[0]), np.subtract(points[2], points[0])
        )
        if float(np.dot(normal, SOURCE_VIEW)) > 0.05:
            mesh.faces[index] = (
                points,
                top_material,
                [projected_uv(point) for point in points],
            )
        else:
            mesh.faces[index] = (points, side_material, default_uv)


def bounds_from_local(facing, center, along0, along1, depth0, depth1, z0, z1):
    cx, cy = center
    if facing == "S":
        return (cx + along0, cx + along1, cy + depth0, cy + depth1, z0, z1)
    return (cx + depth0, cx + depth1, cy + along0, cy + along1, z0, z1)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if props.get("Facing") not in {"E", "S"}:
        raise ValueError(f"unexpected keyboard facing: {props.get('Facing')}")

    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    facing = props["Facing"]
    # The long axis is X when viewed from S and Y when viewed from E.
    if facing == "S":
        center = (-0.00575, -0.107375)
    else:
        center = (-0.11915625, 0.00603125)

    material = sampled_image(images, name, canvas)
    colors = palette(images, name, canvas)
    mesh = Mesh()
    floor = SURFACE_Z
    top = floor + BODY_HEIGHT
    half_l, half_d = BODY_LENGTH / 2, BODY_DEPTH / 2

    # The closed teal casing is the actual table-supported core.
    box(
        mesh,
        bounds_from_local(facing, center, -half_l, half_l, -half_d, half_d, floor, top),
        material,
        colors["teal"],
    )

    # The source has a dark control deck at the rear and a separate keybed at front.
    panel_depth = BODY_DEPTH * 0.48
    box(
        mesh,
        bounds_from_local(
            facing,
            center,
            -half_l + 0.035,
            half_l - 0.035,
            -half_d + 0.012,
            -half_d + panel_depth,
            top,
            top + 0.006,
        ),
        material,
        colors["dark"],
    )
    keybed_depth0 = -half_d + panel_depth + 0.012
    keybed_depth1 = half_d - 0.025
    box(
        mesh,
        bounds_from_local(
            facing,
            center,
            -half_l + 0.04,
            half_l - 0.04,
            keybed_depth0,
            keybed_depth1,
            top,
            top + 0.006,
        ),
        material,
        colors["dark"],
    )

    # Raised teal end cheeks frame the key row, as on both source facings.
    cheek = 0.045
    for u0, u1 in (
        (-half_l + 0.008, -half_l + cheek),
        (half_l - cheek, half_l - 0.008),
    ):
        box(
            mesh,
            bounds_from_local(
                facing,
                center,
                u0,
                u1,
                -half_d + 0.006,
                half_d - 0.006,
                top,
                top + 0.026,
            ),
            material,
            colors["teal"],
        )

    # Twelve separate ivory keys and the five visible chromatic sharps are closed,
    # physically supported boxes rather than a painted keyboard stripe.
    count = 12
    key_start, key_end = -half_l + 0.075, half_l - 0.075
    gap = 0.004
    step = (key_end - key_start) / count
    key_width = step - gap
    white_depth0 = keybed_depth0 + 0.004
    white_depth1 = keybed_depth1 - 0.004
    white_bottom, white_top = top + 0.006, top + 0.014
    for index in range(count):
        u0 = key_start + index * step + gap / 2
        u1 = u0 + key_width
        box(
            mesh,
            bounds_from_local(
                facing,
                center,
                u0,
                u1,
                white_depth0,
                white_depth1,
                white_bottom,
                white_top,
            ),
            material,
            colors["ivory"],
        )

    black_depth0 = keybed_depth0 + 0.008
    black_depth1 = keybed_depth0 + 0.105
    black_bottom, black_top = white_top, top + 0.027
    for index in (1, 3, 6, 8, 10):
        u = key_start + index * step
        black_width = key_width * 0.58
        box(
            mesh,
            bounds_from_local(
                facing,
                center,
                u - black_width / 2,
                u + black_width / 2,
                black_depth0,
                black_depth1,
                black_bottom,
                black_top,
            ),
            material,
            colors["black"],
        )

    # One end-facing connector panel and two recessed-looking controls match the
    # source-visible end hardware; their face texture samples the exact source pixels.
    port_half_width = 0.055
    port_z0, port_z1 = floor + 0.045, floor + 0.115
    cx, cy = center
    if facing == "S":
        end = cx + half_l
        box(
            mesh,
            (
                end,
                end + 0.004,
                cy - port_half_width,
                cy + port_half_width,
                port_z0,
                port_z1,
            ),
            material,
            colors["black"],
        )
        for delta in (-0.085, 0.085):
            button = Mesh()
            button.ellipsoid(
                end - 0.008,
                cy + delta,
                floor + 0.035,
                0.009,
                0.014,
                0.009,
                colors["teal"],
                8,
                3,
            )
            mesh.add(button)
    else:
        end = cy + half_l
        box(
            mesh,
            (
                cx - port_half_width,
                cx + port_half_width,
                end,
                end + 0.004,
                port_z0,
                port_z1,
            ),
            material,
            colors["black"],
        )
        for delta in (-0.085, 0.085):
            button = Mesh()
            button.ellipsoid(
                cx + delta,
                end - 0.008,
                floor + 0.035,
                0.014,
                0.009,
                0.009,
                colors["teal"],
                8,
                3,
            )
            mesh.add(button)

    return (
        mesh,
        "Teal tabletop electronic keyboard with separate white/black keys, dark source-textured control deck, raised end cheeks, and end-panel controls. Chassis rests on the audited Surface=34 support plane.",
    )
