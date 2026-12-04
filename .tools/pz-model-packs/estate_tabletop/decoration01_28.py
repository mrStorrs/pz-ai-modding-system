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
SURFACE = 34
SURFACE_LIFT = SURFACE / 96 * 2.4494896
RING_SEGMENTS = 16
TUBE_SEGMENTS = 10


def _material(images, key, color):
    full = PREFIX + key
    if full not in images:
        images[full] = Image.new("RGBA", (8, 8), tuple(map(int, color)) + (255,))
    return full


def _facing_point(point, facing):
    x, y, z = point
    if facing == "E":
        return x, y, z
    return y - 0.024, x + 0.024, z


def _circle(cx, cy, radius, z, count=RING_SEGMENTS):
    return [
        (
            cx + radius * math.cos(i * math.tau / count),
            cy + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def _ring_surface(mesh, outer, inner, material):
    count = len(outer)
    for i in range(count):
        j = (i + 1) % count
        points = [outer[i], outer[j], inner[j], inner[i]]
        mesh.face(points, material)


def _ring_wall(mesh, lower, upper, material, inner=False):
    count = len(lower)
    for i in range(count):
        j = (i + 1) % count
        points = [lower[i], lower[j], upper[j], upper[i]]
        if inner:
            points.reverse()
        mesh.face(points, material)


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
    pad_key,
):
    outer_bottom = _circle(cx, cy, outer_radius * 0.88, bottom_z)
    outer_shoulder = _circle(cx, cy, outer_radius * 0.92, body_z)
    outer_top = _circle(cx, cy, outer_radius, body_z + 0.012)
    crown_outer = _circle(cx, cy, outer_radius * 0.76, crown_z)
    inner_top = _circle(cx, cy, inner_radius, body_z + 0.014)
    inner_floor = _circle(cx, cy, inner_radius * 0.92, bottom_z + 0.026)
    mesh.face(list(reversed(outer_bottom)), shell_key)
    _ring_wall(mesh, outer_bottom, outer_shoulder, shell_key)
    _ring_wall(mesh, outer_shoulder, outer_top, shell_key)
    _ring_surface(mesh, outer_top, crown_outer, source_key)
    _ring_surface(mesh, crown_outer, inner_top, pad_key)
    _ring_wall(mesh, inner_floor, inner_top, pad_key, inner=True)
    mesh.face(inner_floor, pad_key)


def _tube_path(mesh, path, half_width, half_height, source_key, shell_key):
    count = TUBE_SEGMENTS
    rings = []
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
    mesh.face(list(reversed(rings[0])), shell_key)
    mesh.face(rings[-1], shell_key)
    for i in range(len(rings) - 1):
        for j in range(count):
            k = (j + 1) % count
            quad = [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]]
            normal_z = np.cross(
                np.asarray(quad[1]) - quad[0], np.asarray(quad[3]) - quad[0]
            )[2]
            mesh.face(quad, source_key if normal_z > 0.00001 else shell_key)


def _canonical_mesh(highlight, shell, pads, badge):
    mesh = Mesh()
    # Ear cups rest on the table and carry the raised headband.
    for x, y, radius, turn in (
        (-0.036, 0.110, 0.105, -23),
        (0.117, -0.052, 0.092, 146),
    ):
        cup = Mesh()
        _pad_ring(
            cup, 0, 0, radius, radius * 0.53, 0, 0.039, 0.057, highlight, shell, pads
        )
        # A rounded cushion closes the ear-facing back of each folded cup.
        rim = _circle(0, 0, radius * 0.88, 0)
        rounded = _circle(0, 0, radius * 0.76, -0.019)
        inner = _circle(0, 0, radius * 0.49, -0.022)
        _ring_wall(cup, rounded, rim, pads)
        _ring_surface(cup, inner, rounded, pads)
        lining = _circle(0, 0, radius * 0.44, -0.006)
        _ring_wall(cup, inner, lining, pads, inner=True)
        cup.face(list(reversed(lining)), pads)
        del cup.faces[0]
        cup.ellipsoid(
            0, 0, 0.043, radius * 0.30, radius * 0.32, 0.020, shell, sides=12, rings=4
        )
        cup.ellipsoid(
            0, 0, 0.061, radius * 0.12, radius * 0.16, 0.005, badge, sides=8, rings=3
        )
        unit = Mesh()
        for points, material, uv in cup.faces:
            unit.face([(u, w, radius - v) for u, v, w in points], material, uv)
        mesh.add(unit.transformed(turn, dx=x, dy=y))

    band = [
        (-0.118, 0.109, 0.094),
        (-0.174, 0.067, 0.174),
        (-0.105, 0.016, 0.249),
        (-0.010, -0.019, 0.266),
        (0.105, -0.063, 0.230),
        (0.165, -0.058, 0.154),
        (0.144, -0.037, 0.086),
    ]
    _tube_path(mesh, band, 0.022, 0.014, highlight, shell)
    cable = [
        (-0.051, 0.100, 0.059),
        (0.066, 0.103, 0.009),
        (0.207, 0.064, 0.009),
        (0.305, -0.064, 0.010),
        (0.356, -0.133, 0.010),
        (0.438, -0.171, 0.011),
        (0.473, -0.115, 0.015),
        (0.402, -0.072, 0.012),
        (0.355, -0.093, 0.010),
        (0.305, -0.052, 0.022),
    ]
    _tube_path(mesh, cable, 0.009, 0.008, highlight, pads)
    mesh.segment(cable[-2], cable[-1], 0.013, highlight, 8)
    axis = 2**-0.5
    result = Mesh()
    for points, material, uv in mesh.faces:
        result.face(
            [
                (0.0235 + axis * (x + y), 0.3515 + axis * (y - x), SURFACE_LIFT + z)
                for x, y, z in points
            ],
            material,
            uv,
        )
    return result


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

    source_key = PREFIX + name + "_highlight"
    shell_key = PREFIX + name + "_side"
    dark_key = PREFIX + name + "_dark"
    source = (
        image if facing == "E" else image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    )

    def swatch(material, points):
        field = Image.new("RGBA", (len(points), 1))
        for i, point in enumerate(points):
            pixel = source.getpixel(point)
            assert pixel[3] == 255, (point, pixel)
            field.putpixel((i, 0), pixel[:3] + (255,))
        images[material] = field

    swatch(source_key, [(8, 4), (10, 4), (11, 3), (10, 4), (13, 3)])
    swatch(shell_key, [(4, 9), (5, 8), (6, 9), (6, 10), (5, 14)])
    swatch(dark_key, [(14, 4), (16, 4), (18, 4), (20, 4)])
    badge_key = _material(images, name + "_badge", (192, 211, 209))
    mesh = _canonical_mesh(source_key, shell_key, dark_key, badge_key).transformed(
        dx=-0.003, dy=-0.003
    )
    if facing == "S":
        transformed = Mesh()
        for points, material, uv in mesh.faces:
            mapped = [_facing_point(point, facing) for point in points]
            transformed.face(list(reversed(mapped)), material, list(reversed(uv)))
        mesh = transformed
    min_z = min(z for points, _, _ in mesh.faces for _, _, z in points)
    if facing == "E":
        mesh = mesh.transformed(dx=-0.22, dy=-0.16, dz=94 / 78.383666 - min_z)
    else:
        mesh = mesh.transformed(dx=-0.015, dy=-0.10, dz=SURFACE_LIFT - min_z)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return mesh, (
        f"{facing}-facing folded teal over-ear headset: two grounded ear cups, "
        f"raised cushioned headband and looped cable, resting on "
        f"the placed counter or electronics desk; {mesh.triangles()} triangles"
    )
