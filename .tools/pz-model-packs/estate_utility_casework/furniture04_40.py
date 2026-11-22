"""Finite modeled SPA-MBT vanity arrangement for Estate 39."""

from __future__ import annotations

import math
from pathlib import Path
import sys

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh

NAMES = {"robin_furniture04_40", "robin_furniture04_41"}
PREFIX = "spa_mbt_dec_"
SURFACE_Z = 25 / 96 * math.sqrt(6)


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


def source_patch(images, name, part, source, box, fallback):
    key = PREFIX + name + "_" + part
    if key in images:
        return key
    crop = source.crop(box).convert("RGBA")
    visible = [
        (x, y, p[:3])
        for y in range(crop.height)
        for x in range(crop.width)
        if (p := crop.getpixel((x, y)))[3] >= 96
    ]
    if not visible:
        images[key] = Image.new("RGBA", (16, 16), fallback + (255,))
        return key
    for y in range(crop.height):
        for x in range(crop.width):
            p = crop.getpixel((x, y))
            if p[3] < 255:
                nearest = min(visible, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                crop.putpixel((x, y), nearest[2] + (255,))
            else:
                crop.putpixel((x, y), p[:3] + (255,))
    images[key] = crop.resize((16, 16), Image.Resampling.NEAREST)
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


def flat_roll(mesh, x0, x1, y, z0, radius, material, sides=12):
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
    mesh.face(list(reversed(left)), material)
    mesh.face(right, material)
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
    patches = {
        "robin_furniture04_40": {
            "flower": (42, 113, 56, 127),
            "vase": (55, 150, 69, 165),
            "wood": (12, 171, 31, 185),
            "towel": (63, 162, 79, 178),
            "cyan": (28, 148, 36, 166),
            "pink": (37, 150, 45, 168),
            "dark": (17, 158, 27, 176),
        },
        "robin_furniture04_41": {
            "flower": (60, 113, 74, 127),
            "vase": (68, 150, 82, 165),
            "wood": (97, 170, 116, 185),
            "towel": (43, 162, 59, 178),
            "cyan": (86, 148, 94, 166),
            "pink": (76, 150, 85, 168),
            "dark": (100, 158, 110, 176),
        },
    }[name]
    flower = source_patch(
        images, name, "flower", material_source, patches["flower"], (88, 114, 178)
    )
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
    wood = source_patch(
        images, name, "wood", material_source, patches["wood"], (132, 91, 49)
    )
    towel = source_patch(
        images, name, "towel", material_source, patches["towel"], (224, 218, 193)
    )
    towel_fold = sampled(
        images, "towel_fold", material_source, (23, 149, 98, 198), (172, 168, 157), name
    )
    wicker = source_patch(
        images, name, "vase", material_source, patches["vase"], (187, 139, 82)
    )
    stem = sampled(
        images, "stem", material_source, (42, 137, 94, 166), (86, 115, 69), name
    )
    bottle_a = source_patch(
        images, name, "bottle_a", material_source, patches["cyan"], (139, 190, 177)
    )
    bottle_b = source_patch(
        images, name, "bottle_b", material_source, patches["pink"], (169, 116, 161)
    )
    bottle_c = sampled(
        images, "bottle_c", material_source, (65, 145, 121, 188), (101, 133, 154), name
    )
    dark = source_patch(
        images, name, "dark", material_source, patches["dark"], (54, 58, 59)
    )
    inner = sampled(
        images, "vase_inner", material_source, (49, 142, 86, 169), (74, 58, 42), name
    )
    rim = sampled(
        images, "vase_rim", material_source, (49, 142, 86, 169), (173, 126, 70), name
    )

    m = Mesh()
    z0 = SURFACE_Z
    tray_top = z0 + 0.05
    # Shallow rectangular wooden holder supports the upright toiletries and vase.
    m.box(-0.30, 0.30, -0.51, -0.062, z0, tray_top, wood)

    vase_x, vase_y = -0.003, -0.143
    vase(m, vase_x, vase_y, tray_top, wicker, inner, rim)
    # Stems enter the open vase mouth and support distinct clustered blue blooms.
    heads = [
        (-0.12, -0.09, 0.43),
        (-0.055, -0.15, 0.50),
        (0.07, -0.12, 0.47),
        (0.14, -0.025, 0.40),
        (0.06, 0.08, 0.44),
        (-0.065, 0.055, 0.40),
        (0.00, -0.035, 0.49),
        (-0.14, 0.015, 0.45),
        (0.12, 0.055, 0.47),
        (0.00, -0.18, 0.55),
        (0.095, -0.18, 0.49),
        (-0.13, -0.18, 0.49),
        (0.10, -0.22, 0.56),
        (-0.06, 0.10, 0.47),
        (0.05, 0.085, 0.50),
        (0.12, 0.11, 0.43),
    ]
    for i, (dx, dy, rise) in enumerate(heads):
        bx, by = vase_x + dx * 1.14, vase_y + dy * 1.12
        top = tray_top + rise + 0.073
        m.segment(
            (vase_x + dx * 0.09, vase_y + dy * 0.09, tray_top + 0.27),
            (bx, by, top - 0.017),
            0.008,
            stem,
            5,
        )
        m.ellipsoid(
            bx, by, top, 0.065, 0.059, 0.035, flower if i % 2 else flower_light, 6, 2
        )
        for petal_index in range(3):
            a = petal_index * math.tau / 3 + (i % 3) * 0.17
            px, py = bx + 0.037 * math.cos(a), by + 0.037 * math.sin(a)
            m.ellipsoid(
                px,
                py,
                top + 0.003,
                0.034,
                0.028,
                0.020,
                (
                    petal_mat
                    if i % 3 == 0 and petal_index == 2
                    else (flower_light if i % 2 else flower)
                ),
                4,
                2,
            )

    # The wrapped linen roll lies across the front edge, with its rolled end visible.
    roll = Mesh()
    roll_y = 0.010
    flat_roll(roll, -0.46, 0.39, roll_y, z0, 0.142, towel)
    m.add(roll)
    # Concentric folded layers are finite surface rings on the visible end of the roll.
    endz = z0 + math.sqrt(0.142 * 0.142 - (0.142 * 0.56) ** 2)
    for endx, direction in ((-0.467, -1), (0.397, 1)):
        m.ellipsoid(endx, roll_y, endz, 0.009, 0.107, 0.107, towel, 10, 2)
        m.ellipsoid(
            endx + direction * 0.006, roll_y, endz, 0.011, 0.072, 0.072, towel, 10, 2
        )
        m.ellipsoid(
            endx + direction * 0.013,
            roll_y,
            endz,
            0.010,
            0.040,
            0.040,
            towel_fold,
            8,
            2,
        )

    # Five differently sized bottles remain separately modeled and supported by the board.
    bottles = [
        (-0.20, -0.36, 0.30, 0.039, bottle_a, dark),
        (0.00, -0.33, 0.38, 0.037, bottle_b, rim),
        (-0.02, -0.35, 0.34, 0.035, bottle_c, dark),
        (0.10, -0.34, 0.34, 0.036, bottle_a, dark),
        (0.19, -0.33, 0.27, 0.032, bottle_c, rim),
    ]
    for x, y, h, r, body, cap in bottles:
        bottle(m, x, y, tray_top, r, h, body, cap)
    # The visible dark containers at the front are supported in the same holder.
    bottle(m, -0.17, -0.40, tray_top, 0.029, 0.25, dark, dark, 8)
    bottle(m, -0.11, -0.39, tray_top, 0.027, 0.23, dark, rim, 8)

    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    m = m.transformed(rotation)
    # The original S/E tile anchors place the same decoration at different screen offsets.
    anchor_px = 0
    m = m.transformed(dx=anchor_px / 128, dy=-anchor_px / 128)
    return (
        m,
        "Shallow wooden toiletry holder with open-neck vase, eleven supported blue flower heads, seven finite toiletries, and a horizontal rolled towel. Surface-height base follows the audited table-offset flags; hidden bottle backs and stem layout are inferred.",
    )
