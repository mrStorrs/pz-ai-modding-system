"""Source-projected, finite Ro-Miku MGS bust assemblies."""

import math
from collections import deque

import numpy as np
from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh


PREFIX = "estate_mgs_bust"


def _rgba_sample(image, box, fallback):
    crop = np.asarray(image.crop(box).convert("RGBA"))
    pixels = crop[crop[:, :, 3] > 200, :3]
    if not len(pixels):
        return fallback
    return tuple(int(v) for v in np.median(pixels, axis=0))


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    arr = np.asarray(canvas)
    valid = arr[:, :, 3] > 0
    if not valid.any():
        raise ValueError("source bust artwork is empty")
    nearest = np.full((256, 128), -1, dtype=np.int32)
    queue = deque()
    for y, x in zip(*np.nonzero(valid)):
        index = y * 128 + x
        nearest[y, x] = index
        queue.append(index)
    while queue:
        index = queue.popleft()
        y, x = divmod(index, 128)
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < 256 and 0 <= nx < 128 and nearest[ny, nx] < 0:
                nearest[ny, nx] = nearest[y, x]
                queue.append(ny * 128 + nx)
    rgb = arr[:, :, :3].reshape((-1, 3))[nearest.reshape(-1)].reshape((256, 128, 3))
    opaque = np.dstack((rgb, np.full((256, 128), 255, dtype=np.uint8)))
    return Image.fromarray(opaque, "RGBA"), arr[:, :, 3].copy()


def _point_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return (max(0.0, min(1.0, px / 127)), max(0.0, min(1.0, py / 255)))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _ellipsoid(mesh, center, radii, material, sides=10, rings=5):
    mesh.ellipsoid(*center, *radii, material, sides=sides, rings=rings)


def _loft(mesh, rows, material, sides=12):
    rings = []
    for z, rx, ry, cx, cy in rows:
        rings.append(
            [
                (
                    cx + rx * math.cos(math.tau * i / sides),
                    cy + ry * math.sin(math.tau * i / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _prism(mesh, polygon, depth, material):
    start = len(mesh.faces)
    back = [(x, y + depth, z) for x, y, z in polygon]
    mesh.face(polygon, material)
    mesh.face(back[::-1], material)
    for i in range(len(polygon)):
        j = (i + 1) % len(polygon)
        mesh.face([polygon[i], back[i], back[j], polygon[j]], material)
    volume = 0.0
    for points, _, _ in mesh.faces[start:]:
        p0 = points[0]
        for j in range(1, len(points) - 1):
            p1, p2 = points[j : j + 2]
            cross = (
                p1[1] * p2[2] - p1[2] * p2[1],
                p1[2] * p2[0] - p1[0] * p2[2],
                p1[0] * p2[1] - p1[1] * p2[0],
            )
            volume += (p0[0] * cross[0] + p0[1] * cross[1] + p0[2] * cross[2]) / 6
    if volume < 0:
        for i in range(start, len(mesh.faces)):
            points, face_material, uv = mesh.faces[i]
            mesh.faces[i] = (points[::-1], face_material, uv[::-1])


def _build_form(images, source, facing):
    mesh = Mesh()
    images[f"{PREFIX}_print_{facing}"] = source

    # A single masonry plinth carries the bust; narrow color bands are real trim.
    mesh.box(-0.234, 0.234, -0.234, 0.234, 0.0, 1.20, f"{PREFIX}_stone")
    mesh.box(-0.25, 0.25, -0.25, 0.25, 0.035, 0.095, f"{PREFIX}_ivory")
    mesh.box(-0.243, 0.243, -0.243, 0.243, 0.12, 0.25, f"{PREFIX}_teal")
    mesh.box(-0.25, 0.25, -0.25, 0.25, 1.155, 1.205, f"{PREFIX}_ivory")
    # A small inset label plate is physically attached to the forward plinth face.
    mesh.box(-0.105, 0.105, 0.233, 0.248, 0.54, 0.64, f"{PREFIX}_plate_edge")
    mesh.box(-0.09, 0.09, 0.248, 0.253, 0.55, 0.63, f"{PREFIX}_plate")

    # The shoulder/chest form is an open-bottom bust, rooted into the top cap.
    _loft(
        mesh,
        [
            (1.16, 0.20, 0.17, 0.0, 0.01),
            (1.25, 0.30, 0.22, 0.0, 0.00),
            (1.34, 0.37, 0.23, 0.0, 0.00),
            (1.43, 0.31, 0.21, 0.0, 0.00),
            (1.52, 0.20, 0.16, 0.0, 0.01),
        ],
        f"{PREFIX}_blouse",
    )
    _loft(
        mesh,
        [
            (1.45, 0.13, 0.12, 0.0, -0.005),
            (1.55, 0.12, 0.12, 0.0, -0.005),
            (1.63, 0.085, 0.09, 0.0, -0.005),
        ],
        f"{PREFIX}_skin",
        10,
    )

    # Head, overhanging swept hair, paired side buns and visible curled ridges.
    head_start = len(mesh.faces)
    _ellipsoid(mesh, (0.0, 0.0, 1.77), (0.22, 0.19, 0.255), f"{PREFIX}_skin", 12, 6)
    _ellipsoid(mesh, (0.0, 0.015, 1.875), (0.245, 0.205, 0.18), f"{PREFIX}_hair", 12, 6)
    _ellipsoid(mesh, (0.0, 0.055, 1.89), (0.24, 0.18, 0.12), f"{PREFIX}_hair", 12, 5)
    _ellipsoid(mesh, (0.0, -0.111, 1.818), (0.211, 0.125, 0.174), f"{PREFIX}_hair", 12, 6)
    for x in (-0.131, -0.048, 0.048, 0.131):
        _ellipsoid(mesh, (x, -0.172, 1.747), (0.059, 0.053, 0.118), f"{PREFIX}_hair", 8, 4)
    # Long bangs are individual tapered locks over the face, not a flat alpha sheet.
    for x, y, z, rx, ry, rz in (
        (-0.15, 0.205, 1.82, 0.075, 0.065, 0.20),
        (-0.055, 0.218, 1.80, 0.072, 0.06, 0.23),
        (0.045, 0.213, 1.81, 0.072, 0.062, 0.22),
        (0.145, 0.19, 1.83, 0.075, 0.065, 0.19),
    ):
        part = Mesh()
        _ellipsoid(part, (x, y, z), (rx, ry, rz), f"{PREFIX}_hair", 8, 4)
        mesh.add(part.transformed(dz=0, degrees=0))
    # Side locks blend the hair mass into the cheek and shoulder silhouette.
    for sign in (-1, 1):
        _ellipsoid(
            mesh,
            (sign * 0.245, -0.015, 1.79),
            (0.075, 0.105, 0.15),
            f"{PREFIX}_hair",
            8,
            4,
        )
    bun_side = -1 if facing == "E" else 1
    _ellipsoid(
        mesh,
        (bun_side * 0.33, 0.015, 1.89),
        (0.083, 0.08, 0.09),
        f"{PREFIX}_hair",
        12,
        6,
    )
    mesh.torus(bun_side * 0.33, -0.006, 1.89, 0.055, 0.018, f"{PREFIX}_hair", 12, 5)
    _ellipsoid(
        mesh,
        (bun_side * 0.27, -0.025, 1.93),
        (0.022, 0.10, 0.03),
        f"{PREFIX}_hair_light",
        8,
        4,
    )
    # The opposite visible tuft is a raised ribbon rather than a second bun.
    tie_side = -bun_side
    _ellipsoid(
        mesh,
        (tie_side * 0.15, 0.02, 1.96),
        (0.065, 0.043, 0.019),
        f"{PREFIX}_hair_light",
        10,
        4,
    )
    mesh.box(
        tie_side * 0.22 - 0.011,
        tie_side * 0.22 + 0.011,
        -0.035,
        0.035,
        1.945,
        1.96,
        f"{PREFIX}_dark",
    )

    # Keep the head top aligned to the shorter painted crown while preserving
    # its seated neck joint and the measured face position.
    for i in range(head_start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        mesh.faces[i] = (
            [(x, y, 1.50 + (z - 1.50) * 0.83) for x, y, z in points],
            material,
            uv,
        )

    # Raised lapels, aqua neck ribbon, small gold clasp and dark buttons.
    for sign in (-1, 1):
        a = [
            (sign * 0.045, 0.165, 1.50),
            (sign * 0.19, 0.15, 1.40),
            (sign * 0.105, 0.215, 1.31),
            (sign * 0.025, 0.18, 1.45),
        ]
        _prism(mesh, a, 0.035, f"{PREFIX}_teal")
    mesh.box(-0.045, 0.045, 0.175, 0.205, 1.34, 1.49, f"{PREFIX}_teal")
    mesh.box(-0.035, 0.035, 0.205, 0.224, 1.445, 1.468, f"{PREFIX}_gold")
    _ellipsoid(
        mesh, (0.168, 0.211, 1.30), (0.025, 0.025, 0.025), f"{PREFIX}_dark", 8, 4
    )

    # Carry each section's original finish on the camera-facing facets only.
    # Pixel UVs are derived from projected world vertices after facing rotation.
    mesh.smooth(
        {f"{PREFIX}_skin", f"{PREFIX}_hair", f"{PREFIX}_hair_light", f"{PREFIX}_blouse"}
    )
    return orient(mesh, {"Facing": facing, "SpriteGridPos": "0,0"})


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        "robin_furniture01_46",
        "robin_furniture01_47",
    }:
        return None
    facing = props.get("Facing", "S")
    facing_art, source_alpha = _canvas(values, image)
    tex = np.asarray(facing_art).copy()
    tex[:, :, :3] = np.minimum(
        255, np.rint(tex[:, :, :3].astype(np.float32) * 1.22)
    ).astype(np.uint8)
    facing_art = Image.fromarray(tex, "RGBA")
    canonical = source_art.get("robin_furniture01_47") if source_art else None
    if canonical:
        palette_source = canonical[1]
        stone = _rgba_sample(palette_source, (8, 92, 38, 125), (176, 162, 149))
        ivory = _rgba_sample(palette_source, (8, 4, 55, 38), (183, 168, 155))
        hair = _rgba_sample(palette_source, (12, 8, 54, 35), (182, 167, 154))
        skin = _rgba_sample(palette_source, (25, 40, 45, 65), (121, 124, 111))
    else:
        stone, ivory, hair, skin = (
            (176, 162, 149),
            (183, 168, 155),
            (182, 167, 154),
            (121, 124, 111),
        )
    palette = {
        "stone": stone,
        "ivory": ivory,
        "teal": (112, 179, 167),
        "blouse": (224, 216, 203),
        "skin": skin,
        "hair": hair,
        "hair_light": (239, 234, 220),
        "gold": (210, 181, 79),
        "dark": (42, 41, 42),
        "plate_edge": (58, 58, 52),
        "plate": (164, 220, 211),
    }
    for key, rgb in palette.items():
        material = f"{PREFIX}_{key}"
        if material not in images:
            images[material] = Image.new("RGBA", (16, 16), rgb + (255,))
    mesh = _build_form(images, facing_art, facing)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for i, (points, material, uv) in enumerate(mesh.faces):
        normal = _normal(points)
        if sum(normal[j] * camera[j] for j in range(3)) > 0.05:
            projected = []
            for point in points:
                uv = _point_uv(point)
                px, py = int(round(uv[0] * 127)), int(round(uv[1] * 255))
                projected.append((px, py))
            center_x = int(round(sum(px for px, _ in projected) / len(projected)))
            center_y = int(round(sum(py for _, py in projected) / len(projected)))
            face_is_observed = source_alpha[center_y, center_x] > 0
            hair_on_far_side = material.endswith(("_hair", "_hair_light")) and sum(
                normal[j] * camera[j] for j in range(3)
            ) < 0.29
            if face_is_observed and not hair_on_far_side:
                mesh.faces[i] = (
                    points,
                    f"{PREFIX}_print_{facing}",
                    [_point_uv(p) for p in points],
                )
    return (
        mesh,
        "finite Ro-Miku anime bust: closed stone display plinth, cropped blouse torso, modeled head and separate sculpted hair locks/buns; original facing paint projectively sampled on visible surfaces",
    )
