"""Source-textured, finite barricade sections for shisan_wasteland_24..31."""

import math
from PIL import Image

from model_geometry import Mesh


PREFIX = "wasteland_discard_obstacle1_"
NAMES = {f"shisan_wasteland_{i}" for i in range(24, 32)}
CANVAS = (128, 256)


def canvas_image(values, image, base):
    result = Image.new("RGBA", CANVAS, (*base, 255))
    art = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    art.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    result.alpha_composite(art)
    return result


def sampled_patch(image, predicate, fallback, key, images):
    material = PREFIX + key
    if material in images:
        return material
    pixels = image.load()
    samples = [
        pixels[x, y][:3]
        for y in range(image.height)
        for x in range(image.width)
        if pixels[x, y][3] > 160 and predicate(x, y, pixels[x, y][:3])
    ]
    if not samples:
        samples = [fallback]
    mean = tuple(
        round(sum(color[channel] for color in samples) / len(samples))
        for channel in range(3)
    )
    if key.startswith("wire_"):
        mean = tuple(round(channel * 0.45) for channel in mean)
    patch = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            grain = ((x * 13 + y * 7 + x * y * 3) % 9) - 4
            patch.putpixel(
                (x, y), tuple(max(0, min(255, c + grain)) for c in mean) + (255,)
            )
    images[material] = patch
    return material


def transformed_point(point, degrees):
    x, y, z = point
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return x * c - y * s, x * s + y * c, z


def source_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return max(0.0, min(1.0, (px - 0.5) / 127)), max(0.0, min(1.0, (py - 0.5) / 255))


def projected_face(mesh, points, material):
    mesh.face(points, material, [source_uv(p) for p in points])


def concrete_shell(mesh, face_material, edge_material, top_profile):
    x0, x1, yback, yfront = -0.48, 0.48, 0.10, 0.24
    profile = [(x0, 0.04), *top_profile, (x1, 0.04)]
    # The front polygon faces +Y and follows the battered, chipped top edge.
    front = (
        [(x0, yfront, 0.0)] + [(x, yfront, z) for x, z in profile] + [(x1, yfront, 0.0)]
    )
    back = [(x, yback, z) for x, _, z in reversed(front)]
    projected_face(mesh, front, face_material)
    projected_face(mesh, back, edge_material)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face(
            [front[i], back[len(back) - 1 - i], back[len(back) - 1 - j], front[j]],
            edge_material,
        )


def rod(mesh, a, b, radius, material, sides=7):
    mesh.segment(a, b, radius, material, sides)


def corrugated_sheet(
    mesh,
    x0,
    x1,
    yfront,
    z0,
    z1,
    source_material,
    edge_material,
    ribs=8,
    horizontal=False,
):
    if horizontal:
        bands = max(5, int((z1 - z0) * 12))
        rows = []
        for i in range(bands + 1):
            z = z0 + (z1 - z0) * i / bands
            y = yfront + (0.018 if i % 2 else -0.018)
            rows.append(((x0, y, z), (x1, y, z)))
        backs = [tuple((x, y - 0.025, z) for x, y, z in row) for row in rows]
        for i in range(bands):
            a0, a1 = rows[i]
            b0, b1 = rows[i + 1]
            c0, c1 = backs[i]
            d0, d1 = backs[i + 1]
            front = [a0, b0, b1, a1]
            projected_face(mesh, front, source_material)
            mesh.face([c0, c1, d1, d0], edge_material)
            mesh.face([a0, c0, d0, b0], edge_material)
            mesh.face([a1, b1, d1, c1], edge_material)
        a0, a1 = rows[0]
        c0, c1 = backs[0]
        b0, b1 = rows[-1]
        d0, d1 = backs[-1]
        mesh.face([a0, a1, c1, c0], edge_material)
        mesh.face([b1, b0, d0, d1], edge_material)
        return
    xs = [x0 + (x1 - x0) * i / ribs for i in range(ribs + 1)]
    front = [
        (x, yfront + (0.018 if i % 2 else -0.018), z)
        for i, x in enumerate(xs)
        for z in (z0, z1)
    ]
    back = [(x, y - 0.025, z) for x, y, z in front]
    for i in range(ribs):
        j = i * 2
        quad = [front[j], front[j + 1], front[j + 3], front[j + 2]]
        projected_face(mesh, quad, source_material)
        mesh.face([back[j], back[j + 2], back[j + 3], back[j + 1]], edge_material)
        mesh.face([front[j], front[j + 2], back[j + 2], back[j]], edge_material)
        mesh.face([front[j + 3], front[j + 1], back[j + 1], back[j + 3]], edge_material)
    mesh.face([front[0], back[0], back[1], front[1]], edge_material)
    j = ribs * 2
    mesh.face([front[j], front[j + 1], back[j + 1], back[j]], edge_material)


def wire_coil(mesh, x0, x1, y, z, radius, material, turns=2.5, steps=64):
    points = []
    for i in range(steps + 1):
        t = turns * math.tau * i / steps
        points.append(
            (
                x0 + (x1 - x0) * i / steps,
                y + radius * math.cos(t),
                z + radius * math.sin(t),
            )
        )
    for a, b in zip(points, points[1:]):
        overhang = tuple((v - u) * 0.11 for u, v in zip(a, b))
        rod(
            mesh,
            tuple(u - d for u, d in zip(a, overhang)),
            tuple(v + d for v, d in zip(b, overhang)),
            0.010,
            material,
            5,
        )
    return points


def wire_panel(mesh, material, dark, x0=-0.31, x1=0.55):
    y = 0.245
    z0, z1 = 0.08, 0.61
    for x in (x0, x1):
        rod(mesh, (x, y, z0), (x, y, z1), 0.022, material)
    for z in (z0, z0 + 0.26, z1):
        rod(mesh, (x0, y, z), (x1, y, z), 0.018, material)
    for i in range(1, 9):
        x = x0 + (x1 - x0) * i / 9
        rod(mesh, (x, y - 0.003, z0 + 0.02), (x, y - 0.003, z1 - 0.02), 0.008, dark, 5)


def warning_sign(mesh, source_material, rim, stem, index, facing):
    # A small post-braced disk; its face samples the original sign pixels by projection.
    x, y, z, r = (
        (0.125, 0.36, 0.89, 0.20) if facing == "S" else (-0.125, 0.36, 1.00, 0.20)
    )
    rod(mesh, (x, y - 0.10, 0), (x, y - 0.10, 1.55), 0.018, stem)
    rod(mesh, (x, y - 0.10, z - 0.09), (x - 0.102, y - 0.020, z - 0.09), 0.012, stem, 6)
    rod(mesh, (x, y - 0.10, z + 0.09), (x + 0.102, y - 0.020, z + 0.09), 0.012, stem, 6)
    # The disk is a closed, shallow cylinder aligned with the visible front plane.
    count = 20
    front, back = [], []
    for i in range(count):
        angle = math.tau * i / count
        front.append((x + r * math.cos(angle), y, z + r * math.sin(angle)))
        back.append((x + r * math.cos(angle), y - 0.035, z + r * math.sin(angle)))
    projected_face(mesh, front[::-1], source_material)
    mesh.face(back, rim)
    for i in range(count):
        j = (i + 1) % count
        mesh.face([front[j], back[j], back[i], front[i]], rim)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    idx = (int(name.rsplit("_", 1)[1]) - 24) % 4
    source = canvas_image(values, image, (142, 137, 119))
    source_material = PREFIX + name + "_projected_source"
    images.setdefault(source_material, source)
    concrete = sampled_patch(
        image,
        lambda x, y, c: y > image.height * 0.48
        and min(c) > 72
        and max(c) - min(c) < 65,
        (145, 139, 121),
        "concrete_side_" + name,
        images,
    )
    rust = sampled_patch(
        image,
        lambda x, y, c: c[0] > c[1] * 1.18
        and c[0] > c[2] * 1.28
        and y < image.height * 0.80,
        (93, 54, 39),
        "rust_" + name,
        images,
    )
    steel = sampled_patch(
        image,
        lambda x, y, c: y < image.height * 0.72
        and min(c) > 68
        and max(c) - min(c) < 72,
        (119, 119, 111),
        "steel_" + name,
        images,
    )
    dark = sampled_patch(
        image,
        lambda x, y, c: max(c) < 90,
        (35, 36, 34),
        "wire_" + name,
        images,
    )
    green = sampled_patch(
        image,
        lambda x, y, c: c[1] > c[0] * 1.08
        and c[1] > c[2] * 1.08
        and y < image.height * 0.8,
        (63, 82, 65),
        "green_sheet_" + name,
        images,
    )
    tan = sampled_patch(
        image,
        lambda x, y, c: y > image.height * 0.62 and c[0] > c[2] * 1.18,
        (157, 127, 84),
        "debris_" + name,
        images,
    )
    m = Mesh()
    top_heights = (0.78, 0.95, 0.91, 0.71)
    h = top_heights[idx]
    # Uneven fractured caps, with the source image projected only onto the actual concrete face.
    profile = [
        (-0.43, h + 0.045),
        (-0.22, h - 0.025),
        (0.0, h + 0.018),
        (0.22, h - 0.035),
        (0.43, h + 0.02),
    ]
    concrete_shell(m, source_material, concrete, profile)

    if facing == "S":
        sheet_layout = {
            0: [("green", 0.10, 0.50, 0.80, 1.66)],
            1: [
                ("green", -0.44, -0.18, 0.88, 1.58),
                ("steel", -0.10, 0.45, 0.90, 1.47),
            ],
            2: [("steel", -0.45, -0.04, 0.89, 1.50), ("rust", 0.02, 0.43, 0.86, 1.61)],
            3: [],
        }[idx]
    else:
        sheet_layout = {
            0: [("green", 0.10, 0.48, 0.83, 1.65), ("steel", -0.03, 0.43, 0.88, 1.48)],
            1: [("steel", -0.45, 0.04, 0.91, 1.48), ("rust", 0.12, 0.47, 0.88, 1.60)],
            2: [("rust", -0.34, 0.18, 0.82, 1.58)],
            3: [],
        }[idx]
    for material_name, x0, x1, z0, z1 in sheet_layout:
        corrugated_sheet(
            m,
            x0,
            x1,
            0.205,
            z0,
            z1,
            source_material,
            green
            if material_name == "green"
            else rust
            if material_name == "rust"
            else steel,
            ribs=max(5, int((x1 - x0) * 22)),
            horizontal=material_name == "steel",
        )
        # Rusted vertical battens pin each sheet into the concrete barrier.
        for x in (x0 + 0.018, x1 - 0.018):
            rod(m, (x, 0.205, min(z0, h) - 0.055), (x, 0.205, z1), 0.028, rust, 6)

    # Uprights anchor the supported concertina coil into the concrete, one per cell.
    post_y = 0.116
    rod(m, (0.0, post_y, h - 0.13), (0.0, post_y, 2.07), 0.021, rust, 7)
    rod(m, (0.0, post_y, 1.77), (-0.18, post_y, 2.20), 0.014, rust, 6)
    rod(m, (0.0, post_y, 1.82), (0.22, post_y, 2.15), 0.014, rust, 6)
    if idx < 3:
        wire_start, wire_end = (
            (-0.70, 0.50) if facing == "E" and idx == 0 else (-0.49, 0.49)
        )
        if facing == "S" and idx == 0:
            wire_start, wire_end = -0.22, 0.25
        coil = wire_coil(
            m, wire_start, wire_end, -0.14, 1.79, 0.22, dark, turns=2.4, steps=64
        )
        nearest = min(coil, key=lambda p: abs(p[0]))
        rod(m, (0, post_y, nearest[2]), nearest, 0.022, rust, 7)
        rod(m, (0.0, post_y, 1.79), (0.0, -0.14, 1.79), 0.012, dark, 5)
        rod(m, (wire_start, -0.14, 1.79), (wire_end, -0.14, 1.79), 0.009, dark, 5)
        rod(m, (wire_start, -0.14, 1.59), (wire_end, -0.14, 1.59), 0.009, dark, 5)
        for anchor in (coil[14], coil[35], coil[51]):
            x, y, z = anchor
            rod(m, anchor, (x - 0.05, y - 0.035, z + 0.049), 0.007, dark, 5)
        rod(m, (0, post_y, 1.59), (0, -0.14, 1.59), 0.014, rust, 6)

    if idx == 0:
        wire_panel(m, rust, dark)
    elif idx == 1:
        wire_panel(m, rust, dark, -0.38, 0.09)
    if idx == 3:
        warning_sign(m, source_material, rust, rust, idx, facing)
        # A weathered block of dropped masonry at the sign footing.
        m.box(-0.08, 0.12, 0.27, 0.49, 0, 0.16, tan)
        m.frustum(-0.30, -0.10, 0, 0.073, 0.11, 0.14, concrete, 7)
    elif idx == 2:
        m.frustum(0.34, 0.11, 0, 0.056, 0.084, 0.11, concrete, 7)

    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(facing, 0)
    if degrees:
        m = m.transformed(degrees)
    if facing == "E":
        m = m.transformed(dy=0.65)
    # Source art is sampled in the actual output facing's local pixel coordinates.
    m.faces = [
        (
            points,
            material,
            [source_uv(point) for point in points]
            if material == source_material
            else uv,
        )
        for points, material, uv in m.faces
    ]
    m.smooth({dark})
    description = (
        f"Discard barricade {facing} cell {idx}: fractured source-textured concrete footing, "
        "corrugated scrap panels, anchored rusted posts and concertina wire"
        + (", low welded mesh" if idx == 0 else "")
        + (", red-ring warning sign and dropped masonry" if idx == 3 else "")
    )
    return m, description
