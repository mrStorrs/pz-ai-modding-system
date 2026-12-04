"""Build source-facing Ro-Miku POW tabletop audio decks."""

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = next(
    parent
    for parent in Path(__file__).resolve().parents
    if (parent / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_decoration01_10": "E", "robin_decoration01_11": "S"}
GROUP = "Ro-Miku POW"
PREFIX = "estate_ro_miku_pow_"
SURFACE = 34
SUPPORT_Z = SURFACE / 96 * 2.4494896
K = 78.383666
RING_SEGMENTS = 24
BODY = (-0.334, 0.065, -0.240, 0.471)
PANEL = (-0.3300, 0.0610, -0.2360, 0.4670)
S_MIRROR_X = -0.03125
S_MIRROR_Y = 0.03125


def _canvas(values, image):
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing/canvas: {values}")
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def _opaque(image):
    pixels = np.asarray(image.convert("RGBA")).copy()
    alpha = pixels[:, :, 3]
    known = alpha > 0
    height, width = known.shape
    owners = np.full((height, width), -1, dtype=np.int32)
    flat = owners.ravel()
    queue = []
    for index in np.flatnonzero(known):
        flat[index] = index
        queue.append(index)
    head = 0
    while head < len(queue):
        index = queue[head]
        head += 1
        y, x = divmod(index, width)
        source = flat[index]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width:
                neighbor = ny * width + nx
                if flat[neighbor] < 0:
                    flat[neighbor] = source
                    queue.append(neighbor)
    empty = ~known
    pixels[empty, :3] = pixels.reshape((-1, 4))[owners[empty], :3]
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def _palette(source_art):
    pixels = np.concatenate(
        [
            np.asarray(image.convert("RGBA"))[
                np.asarray(image.convert("RGBA"))[:, :, 3] >= 200, :3
            ]
            for _, image in (source_art[n] for n in NAMES)
        ],
        axis=0,
    ).astype(np.int16)
    red, green, blue = pixels.T
    masks = {
        "cyan": (red < 115) & (green > 165) & (blue > 165),
        "teal": (green > red + 30) & (blue > red + 25) & (green < 190),
        "dark": (red < 62) & (green < 82) & (blue < 90),
        "purple": (red > 70) & (blue > green + 12) & (red < 190),
        "light": (red > 120) & (green > 150) & (blue > 145),
        "metal": (red > 110) & (np.abs(red - green) < 35) & (np.abs(green - blue) < 40),
    }
    result = {}
    for key, mask in masks.items():
        if not np.any(mask):
            raise ValueError(f"No source pixels for {key} finish")
        result[key] = tuple(np.median(pixels[mask], axis=0).round().astype(int))
    return result


def _material(images, key, rgb, alpha=255, size=(16, 16)):
    if key not in images:
        images[key] = Image.new("RGBA", size, tuple(map(int, rgb)) + (int(alpha),))
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _source_uv(point):
    u, v = _project(point)
    if not (-0.5 <= u <= 128.5 and -0.5 <= v <= 256.5):
        raise ValueError(f"Projected finish sample outside original canvas: {(u, v)}")
    return (u - 0.5) / 127, v / 255


def _face(mesh, points, material, source=False, reverse=False):
    points = list(points)
    if reverse:
        points.reverse()
    uv = [_source_uv(point) for point in points] if source else None
    mesh.face(points, material, uv)


def _octagon(x0, x1, y0, y1, bevel, z):
    return [
        (x0 + bevel, y0, z),
        (x1 - bevel, y0, z),
        (x1, y0 + bevel, z),
        (x1, y1 - bevel, z),
        (x1 - bevel, y1, z),
        (x0 + bevel, y1, z),
        (x0, y1 - bevel, z),
        (x0, y0 + bevel, z),
    ]


def _prism(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    bevel,
    side,
    top,
    bottom,
    top_source=False,
    side_source=False,
):
    lower = _octagon(x0, x1, y0, y1, bevel, z0)
    upper = _octagon(x0, x1, y0, y1, bevel, z1)
    _face(mesh, list(reversed(lower)), bottom)
    _face(mesh, upper, top, source=top_source)
    for i in range(8):
        j = (i + 1) % 8
        _face(mesh, (lower[i], lower[j], upper[j], upper[i]), side, source=side_source)


def _cylinder(
    mesh,
    center,
    radius,
    z0,
    z1,
    side,
    bottom,
    top,
    sides=RING_SEGMENTS,
    top_source=False,
):
    x, y = center
    lower = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    upper = [(px, py, z1) for px, py, _ in lower]
    _face(mesh, list(reversed(lower)), bottom)
    _face(mesh, upper, top, source=top_source)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, (lower[i], lower[j], upper[j], upper[i]), side)


def _annulus(mesh, center, outer, inner, z0, z1, material, source=False):
    x, y = center
    outer_ring = [
        (
            x + outer * math.cos(i * math.tau / RING_SEGMENTS),
            y + outer * math.sin(i * math.tau / RING_SEGMENTS),
        )
        for i in range(RING_SEGMENTS)
    ]
    inner_ring = [
        (
            x + inner * math.cos(i * math.tau / RING_SEGMENTS),
            y + inner * math.sin(i * math.tau / RING_SEGMENTS),
        )
        for i in range(RING_SEGMENTS)
    ]
    outer_bottom = [(px, py, z0) for px, py in outer_ring]
    outer_top = [(px, py, z1) for px, py in outer_ring]
    inner_bottom = [(px, py, z0) for px, py in inner_ring]
    inner_top = [(px, py, z1) for px, py in inner_ring]
    for i in range(RING_SEGMENTS):
        j = (i + 1) % RING_SEGMENTS
        _face(
            mesh,
            (outer_bottom[i], outer_bottom[j], inner_bottom[j], inner_bottom[i]),
            material,
            reverse=True,
        )
        _face(
            mesh,
            (outer_top[i], outer_top[j], inner_top[j], inner_top[i]),
            material,
            source=source,
        )
        _face(
            mesh,
            (outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]),
            material,
        )
        _face(
            mesh,
            (inner_bottom[j], inner_bottom[i], inner_top[i], inner_top[j]),
            material,
        )


def _rod(mesh, start, end, radius, side, cap, sides=8):
    a = np.asarray(start, dtype=float)
    b = np.asarray(end, dtype=float)
    axis = b - a
    length = float(np.linalg.norm(axis))
    if length < 1e-9:
        raise ValueError("Zero-length rod")
    axis /= length
    reference = np.asarray((0.0, 0.0, 1.0))
    if abs(float(np.dot(axis, reference))) > 0.9:
        reference = np.asarray((0.0, 1.0, 0.0))
    u = np.cross(axis, reference)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rings = []
    for center in (a, b):
        rings.append(
            [
                tuple(
                    center
                    + radius
                    * (
                        u * math.cos(i * math.tau / sides)
                        + v * math.sin(i * math.tau / sides)
                    )
                )
                for i in range(sides)
            ]
        )
    _face(mesh, list(reversed(rings[0])), cap)
    _face(mesh, rings[1], cap)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, (rings[0][i], rings[0][j], rings[1][j], rings[1][i]), side)


def _tube_path(mesh, path, radii, side, cap, sides=8):
    points = [np.asarray(point, dtype=float) for point in path]
    rings = []
    for index, (center, radius) in enumerate(zip(points, radii)):
        tangent = points[min(index + 1, len(points) - 1)] - points[max(index - 1, 0)]
        tangent /= np.linalg.norm(tangent)
        reference = np.asarray((0.0, 0.0, 1.0))
        if abs(float(np.dot(tangent, reference))) > 0.9:
            reference = np.asarray((0.0, 1.0, 0.0))
        u = np.cross(tangent, reference)
        u /= np.linalg.norm(u)
        v = np.cross(tangent, u)
        rings.append(
            [
                tuple(
                    center
                    + radius
                    * (
                        u * math.cos(i * math.tau / sides)
                        + v * math.sin(i * math.tau / sides)
                    )
                )
                for i in range(sides)
            ]
        )
    _face(mesh, list(reversed(rings[0])), cap)
    _face(mesh, rings[-1], cap)
    for first, second in zip(rings, rings[1:]):
        for index in range(sides):
            following = (index + 1) % sides
            _face(
                mesh,
                (first[index], first[following], second[following], second[index]),
                side,
            )


def _canonical_mesh(images, name, values, image, palette, finish_art):
    source_key = PREFIX + name + "_source"
    images.setdefault(source_key, _opaque(_canvas(values, image)))
    glass_key = _material(images, PREFIX + "cover_glass", (86, 170, 167), 62, (4, 4))
    source = source_key
    body = _material(images, PREFIX + "body", palette["teal"])
    body_dark = _material(images, PREFIX + "body_dark", (29, 74, 72))
    lid_edge = _material(images, PREFIX + "cover_edge", palette["teal"])
    record_edge = _material(images, PREFIX + "record_edge", (19, 42, 46))
    vinyl = _material(images, PREFIX + "vinyl", (32, 33, 32))
    label = _material(images, PREFIX + "label", palette["light"])
    metal = _material(images, PREFIX + "tonearm", palette["metal"])
    purple = _material(images, PREFIX + "controls", palette["purple"])

    colors = np.asarray(finish_art.convert("RGBA")).astype(float)
    for material in (
        body,
        body_dark,
        lid_edge,
        record_edge,
        vinyl,
        label,
        metal,
        purple,
    ):
        if images[material].size == (3, 3):
            continue
        target = np.array(images[material].getpixel((0, 0))[:3])
        patches = np.lib.stride_tricks.sliding_window_view(colors, (3, 3), axis=(0, 1))
        distances = np.abs(patches[:, :, :3] - target[:, None, None]).mean(
            axis=(2, 3, 4)
        )
        distances[patches[:, :, 3].min(axis=(2, 3)) < 200] = np.inf
        y, x = np.unravel_index(distances.argmin(), distances.shape)
        images[material] = (
            finish_art.crop((x, y, x + 3, y + 3)).convert("RGB").convert("RGBA")
        )

    mesh = Mesh()
    x0, x1, y0, y1 = BODY
    deck = 1.020
    _prism(
        mesh,
        x0,
        x1,
        y0,
        y1,
        SUPPORT_Z,
        deck,
        0.012,
        body,
        body,
        body_dark,
    )
    # Rectify the two source fascia planes so their lettering stays on the case.
    face_art = (
        image
        if NAMES[name] == "E"
        else image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    )
    face_art = _opaque(face_art)
    for i, (points, material, uv) in enumerate(mesh.faces):
        if all(p[0] == x1 for p in points):
            corners = ((27, 46), (27, 55), (70, 34), (70, 25))
            horizontal = [(y1 - p[1]) / (y1 - y0) for p in points]
            key = PREFIX + name + "_pow_fascia"
        elif all(p[1] == y1 for p in points):
            corners = ((1, 34), (1, 43), (25, 55), (25, 46))
            horizontal = [(p[0] - x0) / (x1 - x0) for p in points]
            key = PREFIX + name + "_end_fascia"
        else:
            continue
        quad = tuple(value for point in corners for value in point)
        images[key] = face_art.transform(
            (48, 8), Image.Transform.QUAD, quad, Image.Resampling.NEAREST
        )
        mesh.faces[i] = (
            points,
            key,
            [
                (u, (deck - p[2]) / (deck - SUPPORT_Z))
                for u, p in zip(horizontal, points)
            ],
        )

    px0, px1, py0, py1 = PANEL
    panel_bottom = 1.145
    panel_top = 1.160
    _prism(
        mesh,
        px0,
        px1,
        py0,
        py1,
        panel_bottom,
        panel_top,
        0.006,
        lid_edge,
        glass_key,
        glass_key,
    )
    side_glass = PREFIX + name + "_side_glass"
    images[side_glass] = Image.new("RGBA", (1, 1), (54, 149, 146, 78))
    for side in (px0 + 0.005, px1 - 0.005):
        mesh.box(
            side - 0.005,
            side + 0.005,
            py0 + 0.008,
            py1 - 0.008,
            deck - 0.004,
            panel_bottom + 0.006,
            side_glass,
        )
    for side in (py0 + 0.005, py1 - 0.005):
        mesh.box(
            px0 + 0.007,
            px1 - 0.007,
            side - 0.004,
            side + 0.004,
            deck - 0.006,
            panel_bottom + 0.004,
            side_glass,
        )
    panel_rim = _octagon(px0, px1, py0, py1, 0.006, panel_top - 0.001)
    for index, start in enumerate(panel_rim):
        end = panel_rim[(index + 1) % len(panel_rim)]
        _rod(mesh, start, end, 0.0028, lid_edge, lid_edge, sides=6)

    hinge_y = py1 - 0.052
    for hinge_x in (px0 + 0.065, px1 - 0.065):
        _cylinder(
            mesh,
            (hinge_x, hinge_y),
            0.008,
            deck - 0.006,
            panel_bottom + 0.003,
            lid_edge,
            lid_edge,
            lid_edge,
            sides=12,
        )

    platter = (-0.132, 0.205)
    _cylinder(
        mesh,
        platter,
        0.188,
        deck - 0.002,
        deck + 0.020,
        body_dark,
        body_dark,
        record_edge,
    )
    _cylinder(
        mesh,
        platter,
        0.174,
        deck + 0.019,
        deck + 0.026,
        record_edge,
        record_edge,
        vinyl,
    )
    _annulus(mesh, platter, 0.169, 0.163, deck + 0.026, deck + 0.028, body_dark)
    _annulus(mesh, platter, 0.141, 0.139, deck + 0.024, deck + 0.029, record_edge)
    _cylinder(
        mesh,
        platter,
        0.061,
        deck + 0.027,
        deck + 0.031,
        label,
        vinyl,
        source,
        top_source=True,
    )
    _cylinder(
        mesh, platter, 0.010, deck + 0.031, deck + 0.040, metal, metal, metal, sides=12
    )

    pivot = (-0.225, -0.150)
    arm_path = (
        (pivot[0], pivot[1], deck + 0.022),
        (-0.200, -0.070, deck + 0.052),
        (-0.150, 0.050, deck + 0.050),
        (-0.095, 0.200, deck + 0.045),
    )
    _cylinder(mesh, pivot, 0.022, deck, deck + 0.030, metal, body_dark, metal, sides=12)
    _tube_path(mesh, arm_path, (0.009, 0.0075, 0.006, 0.0055), metal, metal, sides=8)
    _prism(
        mesh,
        -0.108,
        -0.082,
        0.184,
        0.216,
        deck + 0.035,
        deck + 0.048,
        0.004,
        metal,
        metal,
        metal,
    )
    _rod(
        mesh,
        (-0.095, 0.200, deck + 0.038),
        (-0.095, 0.200, deck + 0.012),
        0.0035,
        metal,
        metal,
        sides=6,
    )

    controls = (
        (-0.125, -0.100, 0.016),
        (-0.098, -0.116, 0.011),
        (-0.077, -0.133, 0.009),
    )
    for x, y, radius in controls:
        _cylinder(
            mesh, (x, y), radius, deck, deck + 0.009, purple, purple, purple, sides=10
        )

    mesh.smooth((body_dark, lid_edge, record_edge, vinyl, label, metal))
    return mesh


def _facing_point(point):
    x, y, z = point
    return y + S_MIRROR_X, x + S_MIRROR_Y, z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if (
        props.get("Facing") != facing
        or props.get("GroupName") != GROUP
        or props.get("CustomName") != "Dec"
        or props.get("Surface") != str(SURFACE)
        or "IsSurfaceOffset" not in props
        or "IsTableTop" not in props
    ):
        raise ValueError(f"Unexpected source metadata for {name}: {props}")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("Both original source facings are required")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas for {name}: {values}")
    palette = _palette(source_art)
    mesh = _canonical_mesh(
        images, name, values, image, palette, source_art["robin_decoration01_10"][1]
    )
    if facing == "S":
        transformed = Mesh()
        for face_index, (points, material, uv) in enumerate(mesh.faces):
            mapped = [_facing_point(point) for point in reversed(points)]
            if material == PREFIX + name + "_source":
                uv = [_source_uv(point) for point in mapped]
            else:
                uv = list(reversed(uv))
            normals = mesh.face_normals.get(face_index)
            if normals is not None:
                normals = [
                    (normal[1], normal[0], normal[2]) for normal in reversed(normals)
                ]
            transformed.face(mapped, material, uv, normals)
        mesh = transformed
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    mesh = mesh.transformed(dz=0.909 - SUPPORT_Z)
    return mesh, (
        f"{facing}-facing compact turntable: chamfered teal case and translucent raised cover, "
        f"dark vinyl platter with pale label, continuous tonearm, spindle and source-positioned controls; "
        f"RR-CM locker slat contact at Z=0.909; {mesh.triangles()} triangles"
    )
