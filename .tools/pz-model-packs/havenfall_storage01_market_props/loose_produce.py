"""Physical, floor-supported produce piles for HavenFall's two spill sprites."""

import math
from statistics import median

from PIL import Image
from model_geometry import Mesh


PREFIX = "havenfall_storage01_56_"
PROJECTION_K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
U_AXIS = (0.7071067812, -0.7071067812, 0.0)
V_AXIS = (-0.3535533906, -0.3535533906, 0.8660254038)
DEPTH_AXIS = CAMERA


LAYOUTS = {
    "HavenFall-Storage-01_56": [
        # The red and ochre lobes form a mixed root-vegetable cluster at left.
        {"kind": "bulb", "box": (13, 197, 32, 219), "depth": 0.075, "angle": 0},
        {"kind": "bulb", "box": (5, 206, 18, 216), "depth": 0.056, "angle": 8},
        {"kind": "bulb", "box": (37, 204, 53, 219), "depth": 0.066, "angle": 0},
        {"kind": "bulb", "box": (48, 199, 68, 216), "depth": 0.071, "angle": 0},
        {"kind": "bulb", "box": (63, 198, 78, 213), "depth": 0.070, "angle": 0},
        {"kind": "bulb", "box": (49, 211, 59, 220), "depth": 0.052, "angle": 0},
        {
            "kind": "leaf",
            "box": (34, 220, 44, 230),
            "depth": 0.018,
            "angle": 24,
            "flatness": 0.8,
        },
    ],
    "HavenFall-Storage-01_57": [
        # A low fan of loose leaves, with the detached roots and leafy head beneath it.
        {
            "kind": "leaf",
            "box": (69, 190, 92, 203),
            "depth": 0.020,
            "angle": 144,
            "flatness": 0.62,
        },
        {
            "kind": "leaf",
            "box": (80, 183, 96, 202),
            "depth": 0.020,
            "angle": 86,
            "flatness": 0.62,
        },
        {
            "kind": "leaf",
            "box": (92, 187, 109, 203),
            "depth": 0.020,
            "angle": 42,
            "flatness": 0.62,
        },
        {
            "kind": "leaf",
            "box": (79, 198, 112, 210),
            "depth": 0.021,
            "angle": 6,
            "flatness": 0.62,
        },
        {"kind": "bulb", "box": (59, 216, 70, 227), "depth": 0.048, "angle": -14},
        {"kind": "bulb", "box": (65, 209, 75, 220), "depth": 0.047, "angle": 12},
        {"kind": "bulb", "box": (77, 211, 88, 221), "depth": 0.044, "angle": 0},
        {"kind": "bulb", "box": (97, 210, 115, 235), "depth": 0.060, "angle": 0},
    ],
}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _add(a, b, scale=1.0):
    return tuple(a[i] + b[i] * scale for i in range(3))


def _center_world(screen_x, screen_y, z):
    dx = (screen_x - 64.0) / 64.0
    dy = (screen_y - 224.0 + PROJECTION_K * z) / 32.0
    return ((dx + dy) * 0.5, (dy - dx) * 0.5, z)


def _sample_back(image, box):
    ox, oy, x0, y0, x1, y1 = box
    samples = []
    for y in range(max(0, y0 - oy), min(image.height, y1 - oy)):
        for x in range(max(0, x0 - ox), min(image.width, x1 - ox)):
            r, g, b, a = image.getpixel((x, y))
            if a >= 128:
                samples.append((r, g, b))
    if not samples:
        samples = [(75, 75, 72)]
    return tuple(
        int(median(pixel[channel] for pixel in samples)) for channel in range(3)
    )


def _screen_uv(point, crop_x, crop_y, width, height):
    x, y, z = point
    canvas_x = 64.0 + 64.0 * (x - y)
    canvas_y = 224.0 + 32.0 * (x + y) - PROJECTION_K * z
    local_x = canvas_x - crop_x
    local_y = canvas_y - crop_y
    u = (local_x - 0.5) / max(1, width - 1)
    v = (local_y - 0.5) / max(1, height - 1)
    return max(0.0, min(1.0, u)), max(0.0, min(1.0, v))


def _ellipsoid(mesh, source_key, back_key, image, crop, item, index):
    x0, y0, x1, y1 = item["box"]
    ru = max(2.0, (x1 - x0) * 0.5) / 90.509668
    rv = max(2.0, (y1 - y0) * 0.5) / 90.509668
    angle = math.radians(item.get("angle", 0.0))
    axis_u = tuple(
        U_AXIS[i] * math.cos(angle) + V_AXIS[i] * math.sin(angle) for i in range(3)
    )
    axis_v = tuple(
        -U_AXIS[i] * math.sin(angle) + V_AXIS[i] * math.cos(angle) for i in range(3)
    )
    rn = item["depth"]
    sides, rings = 12, 6
    offsets = []
    for r in range(rings + 1):
        phi = -math.pi / 2 + math.pi * r / rings
        row = []
        for s in range(sides):
            theta = math.tau * s / sides
            lobes = item.get("lobes", 0)
            radial = 0.86 + 0.14 * math.sin(lobes * theta) if lobes else 1.0
            p = _add(
                (0.0, 0.0, 0.0), axis_u, ru * radial * math.cos(phi) * math.cos(theta)
            )
            p = _add(p, axis_v, rv * radial * math.cos(phi) * math.sin(theta))
            p = _add(p, DEPTH_AXIS, rn * math.sin(phi))
            row.append(p)
        offsets.append(row)
    center_z = -min(point[2] for row in offsets for point in row)
    center = _center_world((x0 + x1) * 0.5, (y0 + y1) * 0.5, center_z)
    rows = [[_add(center, point) for point in row] for row in offsets]

    def add_triangle(points):
        a, b, c = points
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        midpoint = tuple(sum(p[i] for p in points) / 3 - center[i] for i in range(3))
        if _dot(normal, midpoint) < 0:
            points = points[::-1]
            normal = tuple(-v for v in normal)
        normal_length = math.sqrt(_dot(normal, normal))
        normal = tuple(v / normal_length for v in normal)
        face_center = tuple(sum(p[i] for p in points) / 3 for i in range(3))
        if _dot(normal, CAMERA) > 0.05:
            uv = [
                _screen_uv(p, crop[0], crop[1], image.width, image.height)
                for p in points
            ]
            screen = _screen_uv(
                face_center, crop[0], crop[1], image.width, image.height
            )
            px = max(0, min(image.width - 1, int(screen[0] * (image.width - 1) + 0.5)))
            py = max(
                0, min(image.height - 1, int(screen[1] * (image.height - 1) + 0.5))
            )
            if image.getpixel((px, py))[3] >= 32:
                mesh.face(points, source_key, uv)
            else:
                mesh.face(points, back_key)
        else:
            mesh.face(points, back_key)

    for r in range(rings):
        for s in range(sides):
            t = (s + 1) % sides
            if r == 0:
                add_triangle([rows[r][s], rows[r + 1][t], rows[r + 1][s]])
            elif r == rings - 1:
                add_triangle([rows[r][s], rows[r][t], rows[r + 1][s]])
            else:
                add_triangle([rows[r][s], rows[r][t], rows[r + 1][t]])
                add_triangle([rows[r][s], rows[r + 1][t], rows[r + 1][s]])


def _leaf(mesh, source_key, back_key, image, crop, item, flat_faces):
    x0, y0, x1, y1 = item["box"]
    ru = max(x1 - x0, y1 - y0) * 0.5 / 90.509668
    rv = min(x1 - x0, y1 - y0) * 0.5 * item.get("flatness", 1.0) / 90.509668
    rn = item["depth"]
    angle = math.radians(item.get("angle", 0.0))
    axis_u = tuple(
        U_AXIS[i] * math.cos(angle) + V_AXIS[i] * math.sin(angle) for i in range(3)
    )
    axis_v = tuple(
        -U_AXIS[i] * math.sin(angle) + V_AXIS[i] * math.cos(angle) for i in range(3)
    )
    sides = 8
    rings = []
    for t, profile in ((-0.65, 0.72), (0.0, 1.0), (0.65, 0.72)):
        ring = []
        for s in range(sides):
            theta = math.tau * s / sides
            p = _add((0.0, 0.0, 0.0), axis_u, ru * t)
            p = _add(p, axis_v, rv * profile * math.cos(theta))
            p = _add(p, DEPTH_AXIS, rn * profile * math.sin(theta))
            ring.append(p)
        rings.append(ring)
    tips = [_add((0.0, 0.0, 0.0), axis_u, -ru), _add((0.0, 0.0, 0.0), axis_u, ru)]
    offsets = [*tips, *(point for ring in rings for point in ring)]
    center_z = -min(p[2] for p in offsets)
    center = _center_world((x0 + x1) * 0.5, (y0 + y1) * 0.5, center_z)
    rings = [[_add(center, point) for point in ring] for ring in rings]
    tip_a, tip_b = (_add(center, p) for p in tips)

    def add_triangle(points):
        a, b, c = points
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        midpoint = tuple(sum(p[i] for p in points) / 3 - center[i] for i in range(3))
        if _dot(normal, midpoint) < 0:
            points = points[::-1]
            normal = tuple(-v for v in normal)
        length = math.sqrt(_dot(normal, normal))
        if length <= 1e-12:
            raise ValueError("Degenerate leaf triangle")
        normal = tuple(v / length for v in normal)
        if _dot(normal, CAMERA) > 0.05:
            uv = [
                _screen_uv(p, crop[0], crop[1], image.width, image.height)
                for p in points
            ]
            center_uv = _screen_uv(
                tuple(sum(p[i] for p in points) / 3 for i in range(3)),
                crop[0],
                crop[1],
                image.width,
                image.height,
            )
            px = max(
                0, min(image.width - 1, int(center_uv[0] * (image.width - 1) + 0.5))
            )
            py = max(
                0, min(image.height - 1, int(center_uv[1] * (image.height - 1) + 0.5))
            )
            if image.getpixel((px, py))[3] >= 32:
                material, uv = source_key, uv
            else:
                material, uv = back_key, None
        else:
            material, uv = back_key, None
        flat_faces.append(len(mesh.faces))
        mesh.face(points, material, uv)

    for s in range(sides):
        n = (s + 1) % sides
        add_triangle([tip_a, rings[0][s], rings[0][n]])
        for j in range(2):
            add_triangle([rings[j][s], rings[j + 1][s], rings[j + 1][n]])
            add_triangle([rings[j][s], rings[j + 1][n], rings[j][n]])
        add_triangle([rings[-1][s], tip_b, rings[-1][n]])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in LAYOUTS:
        return None
    if props.get("IsLow") is None or props.get("PickUpWeight") != "10":
        raise ValueError(
            f"Unexpected HavenFall placement properties for {name}: {props}"
        )
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if (canvas_w, canvas_h) != (128, 256) or image.size != (width, height):
        raise ValueError(f"Unexpected source crop for {name}: {values} {image.size}")
    rgba = image.convert("RGBA")
    source_key = PREFIX + name + "_source_front"
    images[source_key] = rgba
    mesh = Mesh()
    flat_leaf_faces = []
    for index, item in enumerate(LAYOUTS[name]):
        back_key = f"{PREFIX}{name}_part_{index}_back"
        back = _sample_back(rgba, (ox, oy, *item["box"]))
        images[back_key] = Image.new("RGBA", (2, 2), back + (255,))
        first_face = len(mesh.faces)
        if item["kind"] == "leaf":
            _leaf(mesh, source_key, back_key, rgba, (ox, oy), item, flat_leaf_faces)
        else:
            _ellipsoid(mesh, source_key, back_key, rgba, (ox, oy), item, index)
        x, y, z = min(
            (p for face, _, _ in mesh.faces[first_face:] for p in face),
            key=lambda p: p[2],
        )
        # Real small weight-bearing facet beneath fruit or curled leaf.
        if abs(z) < 0.006:
            mesh.box(
                x - 0.008,
                x + 0.008,
                y - 0.008,
                y + 0.008,
                0,
                max(0.006, z + 0.0045),
                back_key,
            )
    mesh.smooth({material for _, material, _ in mesh.faces})
    for face_index in flat_leaf_faces:
        points = mesh.faces[face_index][0]
        a, b, c = points[:3]
        ab = tuple(b[j] - a[j] for j in range(3))
        ac = tuple(c[j] - a[j] for j in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(_dot(normal, normal))
        normal = tuple(value / length for value in normal)
        mesh.face_normals[face_index] = [normal] * len(points)
    return (
        mesh,
        "Separate overlapping fruit and leaf volumes; source-projected visible faces and floor-supported closed shells",
    )
