"""Finite modeled SPA-MBT vanity arrangement for Estate 39."""

from __future__ import annotations

import math

from PIL import Image, ImageDraw

from model_geometry import Mesh

NAMES = {"robin_furniture04_40", "robin_furniture04_41"}
PREFIX = "spa_mbt_dec_"
from estate_furnishings.furniture04_42 import Z_FABRIC


def sampled(images, key, image, box, fallback, variant):
    key = PREFIX + variant + "_" + key
    if key not in images:
        crop = image.crop(box).convert("RGBA")

        def accept(p):
            r, g, b, a = p
            if a < 120:
                return False
            if key.endswith("_wood"):
                return r > g + 15 and g > b + 10 and r < 165 and g < 115 and b < 85
            if key.endswith("_towel"):
                return min(r, g, b) > 180 and max(r, g, b) - min(r, g, b) < 50
            if "flower" in key:
                if key.endswith("_flower_light"):
                    return b > r * 1.02 and b > g * 1.0 and r > 112 and r < 210
                return b > r * 1.10 and b > g * 1.03 and r < 135
            if "stem" in key:
                return g > r * 1.08 and g > b * 1.1 and g < 180
            if "towel_fold" in key:
                return (
                    115 < r < 210
                    and 110 < g < 205
                    and 100 < b < 190
                    and max(r, g, b) - min(r, g, b) < 38
                )
            if "petal" in key:
                return r > g * 1.12 and r > b * 1.05 and 90 < r < 220
            if "bottle_a" in key:
                return g > r * 1.12 and b > r * 1.05 and g < 230
            if "bottle_b" in key:
                return r > g * 1.10 and b > g * 1.08 and r < 220
            if "bottle_c" in key:
                return b > r * 1.05 and r > g * 1.12 and b < 200
            if "dark" in key:
                return max(r, g, b) < 115
            if key.endswith("_vase_inner"):
                return r < 115 and g < 75 and b < 60
            if key.endswith("_vase_rim"):
                return r > 140 and g > 95 and b < 135
            if "vase" in key:
                return r > g + 12 and g > b + 8 and 70 < r < 225 and g < 180
            return True

        pixels = [p for p in crop.getdata() if accept(p)]
        if not pixels:
            color = fallback
        else:
            color = tuple(
                sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3)
            )
        swatch = Image.new("RGBA", (8, 8), color + (255,))
        images[key] = swatch
    return key


def bottle(mesh, x, y, z, radius, height, body, cap, sides=6):
    rows = [
        (0.00, 0.90, body),
        (0.10, 1.00, body),
        (0.58, 0.94, body),
        (0.70, 0.54, body),
        (0.84, 0.61, cap),
        (1.00, 0.50, cap),
    ]
    rings = [
        [
            (
                x + radius * rf * math.cos(i * math.tau / sides),
                y + radius * rf * math.sin(i * math.tau / sides),
                z + height * h,
            )
            for i in range(sides)
        ]
        for h, rf, _ in rows
    ]
    mesh.face(list(reversed(rings[0])), body)
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        material = rows[index + 1][2]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], material)
    mesh.face(rings[-1], cap)


def flat_roll(mesh, x0, x1, y, z0, radius, material, end_material, sides=20):
    half_flat = radius * 0.56
    z_offset = math.sqrt(radius * radius - half_flat * half_flat)
    z_center = z0 + z_offset
    end_angle = math.degrees(math.asin(-z_offset / radius))
    right_angle = (360 + end_angle) % 360
    left_angle = 540 - end_angle
    angles = [
        right_angle + (left_angle - right_angle) * i / (sides - 1) for i in range(sides)
    ]
    # Traverse the upper arc from the right flat endpoint around to the left endpoint.
    arc = [
        (
            y + radius * math.cos(math.radians(a)),
            z_center + radius * math.sin(math.radians(a)),
        )
        for a in angles
    ]
    profile = [(y - half_flat, z0), (y + half_flat, z0), *arc[1:-1]]
    left = [(x0, py, pz) for py, pz in profile]
    right = [(x1, py, pz) for py, pz in profile]
    end_uv = [
        (0.5 + (py - y) / (2 * radius), 0.5 - (pz - z_center) / (2 * radius))
        for py, pz in profile
    ]
    mesh.face(list(reversed(left)), end_material, end_uv[::-1])
    mesh.face(right, end_material, end_uv)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        mesh.face([left[i], left[j], right[j], right[i]], material)


def vase(mesh, x, y, z, body, inner, rim):
    profile = [
        (0.00, 0.078),
        (0.03, 0.105),
        (0.105, 0.122),
        (0.205, 0.108),
        (0.260, 0.068),
        (0.325, 0.063),
        (0.340, 0.070),
        (0.340, 0.050),
        (0.305, 0.046),
        (0.255, 0.053),
        (0.198, 0.087),
        (0.095, 0.101),
        (0.030, 0.083),
        (0.020, 0.0),
    ]
    sides = 8
    rings = []
    for h, r in profile:
        if r == 0:
            rings.append([(x, y, z + h)])
        else:
            rings.append(
                [
                    (
                        x + r * math.cos(i * math.tau / sides),
                        y + r * math.sin(i * math.tau / sides),
                        z + h,
                    )
                    for i in range(sides)
                ]
            )
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        material = rim if index == 6 else inner if index >= 7 else body
        if len(a) == 1:
            for i in range(sides):
                mesh.face([a[0], b[(i + 1) % sides], b[i]], material)
        elif len(b) == 1:
            for i in range(sides):
                mesh.face([a[i], a[(i + 1) % sides], b[0]], material)
        else:
            for i in range(sides):
                j = (i + 1) % sides
                mesh.face([a[i], a[j], b[j], b[i]], material)
    bottom_center = (x, y, z)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom_center, rings[0][j], rings[0][i]], body)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None

    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    material_source = canvas
    flower = PREFIX + name + "_flower"
    flower_light = sampled(
        images,
        "flower_light",
        material_source,
        (41, 106, 92, 145),
        (130, 153, 213),
        name,
    )
    petal_mat = sampled(
        images, "petal", material_source, (41, 106, 92, 145), (173, 115, 150), name
    )
    wood = PREFIX + name + "_wood"
    towel = PREFIX + name + "_towel"
    wicker = PREFIX + name + "_vase"
    stem = sampled(
        images, "stem", material_source, (42, 137, 94, 166), (86, 115, 69), name
    )
    bottle_a = PREFIX + name + "_bottle_a"
    bottle_b = PREFIX + name + "_bottle_b"
    bottle_c = sampled(
        images, "bottle_c", material_source, (65, 145, 121, 188), (101, 133, 154), name
    )
    dark = PREFIX + name + "_dark"
    inner = sampled(
        images, "vase_inner", material_source, (49, 142, 86, 169), (74, 58, 42), name
    )
    rim = sampled(
        images, "vase_rim", material_source, (49, 142, 86, 169), (173, 126, 70), name
    )

    # Keep each finish inside its own source object, away from adjacent products.
    donor = Image.new("RGBA", (128, 256))
    source_values, source_crop = source_art["robin_furniture04_41"]
    donor.alpha_composite(source_crop, tuple(source_values[4:6]))
    for material, box in (
        (wicker, (63, 147, 69, 156)),
        (wood, (103, 173, 108, 176)),
        (towel, (41, 158, 47, 165)),
        (flower, (64, 114, 69, 119)),
        (bottle_a, (92, 150, 97, 161)),
        (bottle_b, (83, 153, 87, 165)),
        (dark, (91, 168, 95, 172)),
    ):
        images[material] = donor.crop(box).convert("RGB").convert("RGBA")

    m = Mesh()
    z0 = Z_FABRIC
    tray_top = z0 + 0.05
    # Shallow rectangular wooden holder supports the upright toiletries and vase.
    m.box(-0.30, 0.30, -0.51, -0.062, z0, tray_top, wood)

    vase_x, vase_y = -0.125, -0.218
    vase(m, vase_x, vase_y, tray_top, wicker, inner, rim)
    # Stems enter the open vase mouth and support distinct clustered blue blooms.
    heads = [
        (-0.10, -0.065, 0.49),
        (0.018, -0.095, 0.535),
        (0.115, -0.045, 0.492),
        (-0.14, 0.035, 0.421),
        (-0.035, 0.045, 0.46),
        (0.079, 0.074, 0.437),
        (-0.045, -0.144, 0.412),
        (0.092, -0.128, 0.415),
        (0.012, 0.14, 0.398),
    ]
    for i, (dx, dy, rise) in enumerate(heads):
        bx, by, top = vase_x + dx, vase_y + dy, tray_top + rise
        m.segment(
            (vase_x, vase_y, tray_top + 0.28), (bx, by, top - 0.018), 0.007, stem, 5
        )
        m.ellipsoid(bx, by, top, 0.088, 0.084, 0.075, flower, 8, 3)
        for j in range(3):
            a = (j + i * 0.27) * math.tau / 3
            m.ellipsoid(
                bx + 0.053 * math.cos(a),
                by + 0.053 * math.sin(a),
                top + 0.024,
                0.044,
                0.039,
                0.043,
                flower_light if j == 1 else flower,
                6,
                2,
            )
        a = i * 2.4
        m.ellipsoid(
            bx + 0.078 * math.cos(a),
            by + 0.078 * math.sin(a),
            top - 0.022,
            0.039,
            0.027,
            0.049,
            petal_mat,
            5,
            2,
        )

    # The wrapped linen roll lies across the front edge, with its rolled end visible.
    roll_y = 0.126
    end_material = PREFIX + "roll_end"
    cloth = Image.new("RGBA", (48, 48), (230, 225, 209, 255))
    draw = ImageDraw.Draw(cloth)
    spiral = []
    for step in range(100):
        t = step / 99
        a = t * math.tau * 1.65
        spiral.append((24 + 19 * t * math.cos(a), 24 + 19 * t * math.sin(a)))
    draw.line(spiral, fill=(190, 184, 164, 255), width=3)
    images[end_material] = cloth
    flat_roll(m, -0.326, 0.494, roll_y, z0, 0.142, towel, end_material)

    for x, y, h, r, body, cap in (
        (0.002, -0.36, 0.325, 0.046, bottle_b, dark),
        (0.106, -0.40, 0.378, 0.047, bottle_a, bottle_a),
        (0.164, -0.303, 0.21, 0.033, dark, rim),
        (0.226, -0.33, 0.237, 0.033, bottle_c, rim),
        (0.098, -0.215, 0.203, 0.039, dark, dark),
    ):
        bottle(m, x, y, tray_top, r, h, body, cap, 8)
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    m = m.transformed(rotation, dy=0.176 if props.get("Facing") == "E" else 0.0)
    return (
        m,
        "Shallow wooden toiletry holder with open-neck vase, a compact blue bouquet, five labeled toiletries, and a horizontal rolled towel. Surface-height base follows the audited table-offset flags; hidden bottle backs and stem layout are inferred.",
    )
