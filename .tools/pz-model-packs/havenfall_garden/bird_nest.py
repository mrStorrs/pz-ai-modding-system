"""Build a finite low bird nest from its source-facing art."""

import math
from statistics import median

from PIL import Image

from model_geometry import Mesh


NAME = "HavenFall-f_wallvines-02_113"
PREFIX = "hf_nest113_"
SIDES = 48
XY_SCALE = 0.85


def _field(image, key, predicate, fallback):
    source = image.convert("RGBA")
    pixels = source.load()
    colors = [p[:3] for p in source.getdata() if p[3] > 220 and predicate(p[:3])]
    base = (
        tuple(int(median([p[channel] for p in colors])) for channel in range(3))
        if colors
        else fallback
    )
    width, height = min(32, source.width), min(32, source.height)
    best, origin = -1.0, (0, 0)
    for y in range(source.height - height + 1):
        for x in range(source.width - width + 1):
            hits = sum(
                pixels[ix, iy][3] > 220 and predicate(pixels[ix, iy][:3])
                for iy in range(y, y + height)
                for ix in range(x, x + width)
            )
            score = hits / (width * height)
            if score > best:
                best, origin = score, (x, y)
    patch = source.crop((origin[0], origin[1], origin[0] + width, origin[1] + height))
    if patch.size != (32, 32):
        patch = patch.resize((32, 32), Image.Resampling.NEAREST)
    cleaned = []
    for r, g, b, alpha in patch.getdata():
        if alpha > 220 and predicate((r, g, b)):
            cleaned.append(
                tuple(
                    max(0, min(255, min(base[c] + 35, max(base[c] - 35, value))))
                    for c, value in enumerate((r, g, b))
                )
                + (255,)
            )
        else:
            cleaned.append(base + (255,))
    patch.putdata(cleaned)
    return patch, base


def _profile(mesh, center, shell, inner):
    cx, cy = center
    profiles = [
        (0.43, 0.000, shell),
        (0.50, 0.032, shell),
        (0.47, 0.074, shell),
        (0.425, 0.102, shell),
        (0.305, 0.098, shell),
        (0.235, 0.032, inner),
        (0.155, 0.012, inner),
    ]
    rings = []
    for row, (radius, z, _) in enumerate(profiles):
        points = []
        for i in range(SIDES):
            angle = i * math.tau / SIDES
            wobble = (
                1
                + 0.024 * math.sin(3 * angle + row * 0.8)
                + 0.012 * math.sin(7 * angle - row)
            )
            base_z = z if row == 0 else z + 0.003 * math.sin(5 * angle + row)
            points.append(
                (
                    cx + radius * XY_SCALE * wobble * math.cos(angle),
                    cy + radius * XY_SCALE * wobble * math.sin(angle),
                    base_z,
                )
            )
        rings.append(points)
    for row in range(len(rings) - 1):
        material = profiles[row][2]
        for i in range(SIDES):
            j = (i + 1) % SIDES
            uv = [
                (i / SIDES, row / (len(rings) - 1)),
                ((i + 1) / SIDES, row / (len(rings) - 1)),
                ((i + 1) / SIDES, (row + 1) / (len(rings) - 1)),
                (i / SIDES, (row + 1) / (len(rings) - 1)),
            ]
            mesh.face(
                [rings[row][i], rings[row][j], rings[row + 1][j], rings[row + 1][i]],
                material,
                uv,
            )
    bottom_center = (cx, cy, 0.0)
    top_center = (cx, cy, 0.012)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        u0, u1 = i / SIDES, (i + 1) / SIDES
        mesh.face(
            [bottom_center, rings[0][j], rings[0][i]],
            shell,
            [(0.5, 0.5), (u1, 0.5), (u0, 0.5)],
        )
        mesh.face(
            [top_center, rings[-1][i], rings[-1][j]],
            inner,
            [(0.5, 0.5), (u0, 0.5), (u1, 0.5)],
        )


def _woven_loop(mesh, center, radius, z, tube, phase, material):
    cx, cy = center
    sides, rings = 32, 6
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        wobble = (
            1
            + 0.020 * math.sin(5 * theta + phase)
            + 0.010 * math.sin(9 * theta - phase)
        )
        row = []
        for j in range(rings):
            phi = j * math.tau / rings
            radial = radius * XY_SCALE * wobble + tube * XY_SCALE * math.cos(phi)
            height = (
                z
                + tube * XY_SCALE * math.sin(phi)
                + 0.002 * math.sin(7 * theta + phase)
            )
            row.append(
                (cx + radial * math.cos(theta), cy + radial * math.sin(theta), height)
            )
        rows.append(row)
    for i in range(sides):
        nxt = (i + 1) % sides
        for j in range(rings):
            next_ring = (j + 1) % rings
            uv = [
                (i / sides, j / rings),
                ((i + 1) / sides, j / rings),
                ((i + 1) / sides, (j + 1) / rings),
                (i / sides, (j + 1) / rings),
            ]
            mesh.face(
                [rows[i][j], rows[nxt][j], rows[nxt][next_ring], rows[i][next_ring]],
                material,
                uv,
            )


def _leaf(mesh, center, angle, index, material):
    cx, cy = center
    length = (0.11 + 0.030 * (index % 3)) * XY_SCALE
    width = (0.040 + 0.008 * (index % 2)) * XY_SCALE
    radius = 0.42 * XY_SCALE + length * 0.5
    x = cx + radius * math.cos(angle)
    y = cy + radius * math.sin(angle)
    leaf = Mesh()
    leaf.ellipsoid(0, 0, 0, length * 0.5, width, 0.012, material, sides=8, rings=4)
    mesh.add(
        leaf.transformed(
            degrees=math.degrees(angle),
            dx=x,
            dy=y,
            dz=0.030 + 0.006 * math.sin(index * 1.7),
        )
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    if (
        props.get("CustomName") != "ESHF_nest"
        or props.get("Surface") != "4"
        or "IsLow" not in props
    ):
        raise ValueError(f"Unexpected nest metadata: {name}")
    shell_key = PREFIX + "woven"
    inner_key = PREFIX + "inner"
    leaf_key = PREFIX + "leaf"
    brown = (
        lambda c: c[0] > c[1] * 1.12 and c[1] > c[2] * 1.08 and c[0] > 42 and c[0] < 185
    )
    dark = lambda c: brown(c) and c[0] < 125 and c[1] < 105
    green = lambda c: c[1] > c[0] * 1.12 and c[1] > c[2] * 1.14 and c[1] > 45
    fallback_source = image
    if source_art:
        fallback_source = source_art.get(NAME, (values, image))[1]
    colors = {}
    for key, predicate, fallback in (
        (shell_key, brown, (105, 73, 52)),
        (inner_key, dark, (67, 47, 36)),
        (leaf_key, green, (112, 126, 43)),
    ):
        if key not in images:
            patch, colors[key] = _field(fallback_source, key, predicate, fallback)
            if key == shell_key:
                pixels = [
                    tuple(
                        min(255, round(value * gain))
                        for value, gain in zip(pixel[:3], (1.20, 1.20, 1.08))
                    )
                    + (pixel[3],)
                    for pixel in patch.getdata()
                ]
                patch.putdata(pixels)
            elif key == leaf_key:
                pixels = [
                    tuple(
                        min(255, round(value * gain))
                        for value, gain in zip(pixel[:3], (1.45, 1.40, 1.10))
                    )
                    + (pixel[3],)
                    for pixel in patch.getdata()
                ]
                patch.putdata(pixels)
            images[key] = patch
    center = (-0.037, -0.038)
    mesh = Mesh()
    _profile(mesh, center, shell_key, inner_key)
    for index, (radius, z, tube) in enumerate(
        (
            (0.49, 0.026, 0.014),
            (0.48, 0.048, 0.014),
            (0.45, 0.070, 0.013),
            (0.40, 0.091, 0.012),
        )
    ):
        _woven_loop(mesh, center, radius, z, tube, index * 1.71, shell_key)
    for i in range(18):
        angle = i * math.tau / 18 + 0.12 * math.sin(i * 1.9)
        start_angle, end_angle = angle - 0.22, angle + 0.19
        start_radius, end_radius = 0.32 * XY_SCALE, (0.39 + 0.008 * (i % 3)) * XY_SCALE
        a = (
            center[0] + start_radius * math.cos(start_angle),
            center[1] + start_radius * math.sin(start_angle),
            0.096,
        )
        b = (
            center[0] + end_radius * math.cos(end_angle),
            center[1] + end_radius * math.sin(end_angle),
            0.094 + 0.0015 * math.sin(i * 2.1),
        )
        mesh.segment(a, b, 0.006, shell_key, sides=6)
    for i in range(24):
        angle = i * math.tau / 24 + 0.17 * math.sin(i * 2.3)
        _leaf(mesh, center, angle, i, leaf_key)
    mesh.smooth({shell_key, inner_key})
    return (
        mesh,
        f"Low hollow woven bird nest with source-sampled twig shell, inner bowl, four coiled rim/wall strands and twenty-four rounded finite supported green leaves; Surface=4 rim height 0.102, floor-supported",
    )
