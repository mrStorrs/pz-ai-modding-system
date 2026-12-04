"""Finite Ro-Miku KB-M3 tabletop keyboard with source-projected finishes."""

from __future__ import annotations

import math
from pathlib import Path
import sys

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
DECK_PLANES = {
    "E": ((55, 4), (12, 8), (-49, 25)),
    "S": ((28, 4), (49, 25), (-12, 8)),
}


def deck_texture(images, name, source, facing):
    key = PREFIX + name + "_deck"
    origin, axis_x, axis_y = DECK_PLANES[facing]
    texture = Image.new("RGBA", (64, 64), (42, 48, 47, 255))
    for y in range(texture.height):
        v = (y + 0.5) / texture.height
        for x in range(texture.width):
            u = (x + 0.5) / texture.width
            sx = round(origin[0] + axis_x[0] * u + axis_y[0] * v)
            sy = round(origin[1] + axis_x[1] * u + axis_y[1] * v)
            r, g, b, a = source.getpixel((sx, sy))
            if a >= 160:
                texture.putpixel((x, y), (r, g, b, 255))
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


def casing_field(images, name, source, facing, role):
    field = Image.new("RGBA", (40, 12))
    for y in range(12):
        for x in range(40):
            if role == "grille":
                sx = 33 + x
                sy = round(60.6 - sx / 2 + y * 0.18)
            else:
                sx = 10 + (x % 11 if x // 11 % 2 == 0 else 10 - x % 11) // 2
                sy = round(29 + sx / 2 + y * 0.51)
            if facing == "S":
                sx = source.width - 1 - sx
            pixel = source.getpixel((sx, sy))
            assert pixel[3] == 255
            field.putpixel((x, y), pixel)
    key = PREFIX + name + "_" + role
    images[key] = field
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


def box(mesh, bounds, side_material, top_material=None):
    mesh.box(*bounds, side_material)
    if top_material:
        points, _, _ = mesh.faces[-5]
        mesh.faces[-5] = (points, top_material, [(0, 0), (1, 0), (1, 1), (0, 1)])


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

    source = image.convert("RGBA")
    facing = props["Facing"]
    # The long axis is X when viewed from S and Y when viewed from E.
    if facing == "S":
        center = (0.08, -0.015)
    else:
        center = (-0.015, 0.08)

    colors = palette(images, name, source)
    colors["teal"] = casing_field(images, name, source, facing, "shell")
    grille_finish = casing_field(images, name, source, facing, "grille")
    mesh = Mesh()
    floor = SURFACE_Z
    top = floor + BODY_HEIGHT
    half_l, half_d = BODY_LENGTH / 2, BODY_DEPTH / 2

    # The source has a recessed charcoal grille between two teal rails.
    corners = bounds_from_local(
        facing, center, -half_l, half_l, -half_d, half_d, floor, top
    )
    x0, x1, y0, y1, z0, z1 = corners
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    mesh.face([(x, y, z0) for x, y in reversed(ring)], colors["teal"])
    mesh.face([(x, y, z1) for x, y in ring], colors["teal"])
    for i, (x, y) in enumerate(ring):
        nx, ny = ring[(i + 1) % 4]
        grille = i == (2 if facing == "S" else 1)
        levels = (
            [
                (z0, colors["teal"]),
                (z0 + 0.028, grille_finish),
                (z1 - 0.023, colors["teal"]),
                (z1, None),
            ]
            if grille
            else [(z0, colors["teal"]), (z1, None)]
        )
        for (low, material), (high, _) in zip(levels, levels[1:]):
            mesh.face(
                [(x, y, low), (nx, ny, low), (nx, ny, high), (x, y, high)],
                material,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )

    # The source has a dark control deck at the rear and a separate keybed at front.
    panel_depth = BODY_DEPTH * 0.50
    deck = bounds_from_local(
        facing,
        center,
        -half_l + 0.035,
        half_l - 0.035,
        -half_d + 0.012,
        -half_d + panel_depth,
        top,
        top + 0.006,
    )
    box(mesh, deck, colors["dark"], deck_texture(images, name, source, facing))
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
            colors["teal"],
        )

    count = 16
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
            colors["ivory"],
        )

    black_depth0 = keybed_depth0 + 0.008
    black_depth1 = keybed_depth0 + 0.105
    black_bottom, black_top = white_top, top + 0.027
    for index in (1, 2, 4, 5, 6, 8, 9, 11, 12, 13, 15):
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
            colors["black"],
        )

    for u in (-1, 1):
        end = u * half_l
        port_ends = sorted((end - u * 0.002, end + u * 0.004))
        box(
            mesh,
            bounds_from_local(
                facing,
                center,
                *port_ends,
                -0.155,
                -0.052,
                floor + 0.045,
                floor + 0.117,
            ),
            colors["black"],
        )
        contact_ends = sorted((end + u * 0.003, end + u * 0.006))
        for depth in (-0.128, -0.085):
            box(
                mesh,
                bounds_from_local(
                    facing,
                    center,
                    *contact_ends,
                    depth - 0.007,
                    depth + 0.007,
                    floor + 0.059,
                    floor + 0.102,
                ),
                colors["ivory"],
            )

        for depth in (0.075, 0.142):
            box(
                mesh,
                bounds_from_local(
                    facing,
                    center,
                    *port_ends,
                    depth - 0.012,
                    depth + 0.012,
                    floor + 0.035,
                    floor + 0.061,
                ),
                colors["dark"],
            )

    return (
        mesh,
        "Teal tabletop electronic keyboard with separate white/black keys, dark source-textured control deck, raised end cheeks, and end-panel controls. Chassis rests on the audited Surface=34 support plane.",
    )
