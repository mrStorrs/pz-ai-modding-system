"""Build the two source-facing Ro-Miku HP-V3 headset decorations."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {
    "robin_decoration01_28": "E",
    "robin_decoration01_29": "S",
}
GROUP = "Ro-Miku HP-V3"
PREFIX = "estate_ro_miku_hp_v3_"
K = 78.383666
SURFACE = 34
SURFACE_LIFT = SURFACE / 96 * 2.4494896
RING_SEGMENTS = 24
TUBE_SEGMENTS = 10


def _canvas(values, image):
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing/canvas: {values}")
    result = Image.new("RGBA", (128, 256))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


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
                other = ny * width + nx
                if flat[other] < 0:
                    flat[other] = source
                    queue.append(other)
    empty = ~known
    pixels[empty, :3] = pixels.reshape((-1, 4))[owners[empty], :3]
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def _material(images, key, color):
    full = PREFIX + key
    if full not in images:
        images[full] = Image.new("RGBA", (8, 8), tuple(map(int, color)) + (255,))
    return full


def _palette(source_art):
    samples = []
    for name in sorted(NAMES):
        _, image = source_art[name]
        rgba = np.asarray(image.convert("RGBA"))
        samples.extend(rgba[(rgba[:, :, 3] >= 200), :3].tolist())
    pixels = np.asarray(samples, dtype=np.uint8)
    if not len(pixels):
        raise ValueError("No opaque source finish samples")
    dark = pixels[pixels.max(axis=1) < 48]
    teal = pixels[
        (pixels[:, 1].astype(int) >= pixels[:, 0].astype(int) + 12)
        & (pixels[:, 2].astype(int) >= pixels[:, 0].astype(int) + 10)
        & (pixels[:, 1] < 160)
    ]
    if not len(dark) or not len(teal):
        raise ValueError("Source palette lacks dark/teal material samples")
    return tuple(np.median(dark, axis=0).round().astype(int)), tuple(
        np.median(teal, axis=0).round().astype(int)
    )


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _source_uv(point):
    u, v = _project(point)
    if not (-0.5 <= u <= 128.5 and -0.5 <= v <= 256.5):
        raise ValueError(f"Source projection outside atlas: {(u, v)}")
    return (u / 128, v / 256)


def _facing_point(point, facing):
    x, y, z = point
    if facing == "E":
        return x, y, z
    return y - 0.024, x + 0.024, z


def _face(mesh, points, material, source=False):
    uv = [_source_uv(point) for point in points] if source else None
    mesh.face(points, material, uv)


def _circle(cx, cy, radius, z, count=RING_SEGMENTS):
    return [
        (
            cx + radius * math.cos(i * math.tau / count),
            cy + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def _ring_surface(mesh, outer, inner, material, source=False, reverse=False):
    count = len(outer)
    for i in range(count):
        j = (i + 1) % count
        points = [outer[i], outer[j], inner[j], inner[i]]
        if reverse:
            points.reverse()
        _face(mesh, points, material, source)


def _ring_wall(mesh, lower, upper, material, inner=False):
    count = len(lower)
    for i in range(count):
        j = (i + 1) % count
        points = [lower[i], lower[j], upper[j], upper[i]]
        if inner:
            points.reverse()
        _face(mesh, points, material)


def _pad_ring(
    mesh,
    cx,
    cy,
    outer_radius,
    inner_radius,
    bottom_z,
    body_z,
    crown_z,
    source_key,
    shell_key,
):
    outer_bottom = _circle(cx, cy, outer_radius * 0.88, bottom_z)
    outer_shoulder = _circle(cx, cy, outer_radius * 0.92, body_z)
    outer_top = _circle(cx, cy, outer_radius, body_z + 0.012)
    crown_outer = _circle(cx, cy, outer_radius * 0.76, crown_z)
    inner_top = _circle(cx, cy, inner_radius, body_z + 0.014)
    inner_floor = _circle(cx, cy, inner_radius * 0.92, bottom_z + 0.026)
    _face(mesh, list(reversed(outer_bottom)), shell_key)
    _ring_wall(mesh, outer_bottom, outer_shoulder, shell_key)
    _ring_wall(mesh, outer_shoulder, outer_top, shell_key)
    _ring_surface(mesh, outer_top, crown_outer, source_key)
    _ring_surface(mesh, crown_outer, inner_top, source_key)
    _ring_wall(mesh, inner_floor, inner_top, shell_key, inner=True)
    _face(mesh, inner_floor, source_key)


def _tube_path(mesh, path, half_width, half_height, source_key, shell_key):
    count = TUBE_SEGMENTS
    rings = []
    tangents = []
    centers = [np.asarray(point, dtype=float) for point in path]
    sampled = []
    for i in range(len(centers) - 1):
        p0 = centers[max(0, i - 1)]
        p1 = centers[i]
        p2 = centers[i + 1]
        p3 = centers[min(len(centers) - 1, i + 2)]
        for step in range(3):
            t = step / 3
            sampled.append(
                0.5
                * (
                    2 * p1
                    + (-p0 + p2) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t
                )
            )
    sampled.append(centers[-1])
    previous_u = None
    for i, center in enumerate(sampled):
        before = sampled[max(0, i - 1)]
        after = sampled[min(len(sampled) - 1, i + 1)]
        tangent = after - before
        length = float(np.linalg.norm(tangent))
        if length < 1e-8:
            raise ValueError("Headband path has a zero-length tangent")
        tangent /= length
        tangents.append(tangent)
        if previous_u is None:
            reference = np.array((0.0, 0.0, 1.0))
            if abs(float(np.dot(tangent, reference))) > 0.9:
                reference = np.array((0.0, 1.0, 0.0))
            u = np.cross(tangent, reference)
        else:
            u = previous_u - tangent * float(np.dot(previous_u, tangent))
        u /= np.linalg.norm(u)
        v = np.cross(tangent, u)
        v /= np.linalg.norm(v)
        previous_u = u
        c = np.asarray(center, dtype=float)
        ring = []
        for j in range(count):
            angle = j * math.tau / count
            ring.append(
                tuple(
                    c
                    + u * half_width * math.cos(angle)
                    + v * half_height * math.sin(angle)
                )
            )
        rings.append(ring)
    _face(mesh, list(reversed(rings[0])), shell_key)
    _face(mesh, rings[-1], shell_key)
    for i in range(len(rings) - 1):
        for j in range(count):
            k = (j + 1) % count
            quad = [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]]
            normal_z = np.cross(
                np.asarray(quad[1]) - quad[0], np.asarray(quad[3]) - quad[0]
            )[2]
            _face(
                mesh,
                quad,
                source_key if normal_z > 0.00001 else shell_key,
                source=normal_z > 0.00001,
            )


def _segment(mesh, a, b, radius, material, source_key):
    axis = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    length = float(np.linalg.norm(axis))
    if length < 1e-8:
        raise ValueError("Zero-length hinge")
    axis /= length
    ref = np.array((0.0, 0.0, 1.0)) if abs(axis[2]) < 0.8 else np.array((1.0, 0.0, 0.0))
    u = np.cross(axis, ref)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rows = []
    for center in (a, b):
        c = np.asarray(center, dtype=float)
        rows.append(
            [
                tuple(
                    c
                    + radius
                    * (
                        u * math.cos(i * math.tau / 10)
                        + v * math.sin(i * math.tau / 10)
                    )
                )
                for i in range(10)
            ]
        )
    _face(mesh, list(reversed(rows[0])), material)
    _face(mesh, rows[1], material)
    for i in range(10):
        j = (i + 1) % 10
        _face(mesh, [rows[0][i], rows[0][j], rows[1][j], rows[1][i]], material)


def _canonical_mesh(source_key, shell_key, dark_key):
    mesh = Mesh()
    lift = SURFACE_LIFT
    left_cup = (-0.03, 0.20)
    right_cup = (0.08, 0.18)
    _pad_ring(
        mesh,
        *left_cup,
        0.094,
        0.050,
        lift,
        lift + 0.044,
        lift + 0.074,
        source_key,
        shell_key,
    )
    _pad_ring(
        mesh,
        *right_cup,
        0.084,
        0.046,
        lift,
        lift + 0.040,
        lift + 0.068,
        source_key,
        shell_key,
    )

    headband = [
        (-0.09, 0.20, lift + 0.017),
        (-0.30, 0.26, lift + 0.017),
        (-0.29, -0.02, lift + 0.017),
        (-0.12, -0.08, lift + 0.017),
        (-0.02, -0.04, lift + 0.017),
        (0.14, 0.18, lift + 0.017),
    ]
    _tube_path(mesh, headband, 0.022, 0.017, source_key, shell_key)

    left_hinge_a = (-0.10, 0.20, lift + 0.075)
    left_hinge_b = (-0.10, 0.20, lift + 0.025)
    right_hinge_a = (0.14, 0.18, lift + 0.068)
    right_hinge_b = (0.14, 0.18, lift + 0.023)
    _segment(mesh, left_hinge_a, left_hinge_b, 0.012, dark_key, source_key)
    _segment(mesh, right_hinge_a, right_hinge_b, 0.011, dark_key, source_key)

    microphone = [
        (0.12, 0.18, lift + 0.036),
        (0.18, 0.08, lift + 0.100),
        (0.22, -0.02, lift + 0.100),
    ]
    _tube_path(mesh, microphone, 0.009, 0.009, dark_key, dark_key)
    mesh.ellipsoid(
        0.22, -0.02, lift + 0.120, 0.031, 0.025, 0.028, shell_key, sides=12, rings=6
    )
    return mesh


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
        raise ValueError(f"Unexpected headset source metadata for {name}: {props}")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("Both original headset facings are required")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected original canvas dimensions for {name}: {values}")

    source_key = PREFIX + name + "_source"
    side_key = name + "_side"
    dark_rgb, teal_rgb = _palette(source_art)
    if source_key not in images:
        images[source_key] = _opaque(_canvas(values, image))
    shell_key = _material(images, side_key, teal_rgb)
    dark_key = _material(images, PREFIX + name + "_dark", dark_rgb)
    mesh = _canonical_mesh(source_key, shell_key, dark_key).transformed(
        dx=-0.003, dy=-0.003
    )
    if facing == "S":
        transformed = Mesh()
        for index, (points, material, uv) in enumerate(mesh.faces):
            mapped = [_facing_point(point, facing) for point in points]
            if material == source_key:
                uv = [_source_uv(point) for point in mapped]
            transformed.face(list(reversed(mapped)), material, list(reversed(uv)))
        mesh = transformed
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return mesh, (
        f"{facing}-facing folded teal over-ear headset: two open padded earpad rings, "
        f"curved cushioned headband, and two joined hinge links; authored support at "
        f"Surface34 height {SURFACE_LIFT:.9f}; {mesh.triangles()} triangles"
    )
