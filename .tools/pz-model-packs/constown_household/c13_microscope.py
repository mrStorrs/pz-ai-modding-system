"""Source-shaped, finite C13 microscope geometry for Constown42."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces


PREFIX = "c13_microscope_"
SURFACE_Z = 0.87
ANCHOR_XY = (0.0, 0.0)


def _swatch(image, region, alpha_min=128):
    values = [
        (r, g, b)
        for r, g, b, a in image.crop(region).convert("RGBA").getdata()
        if a >= alpha_min
    ]
    if not values:
        values = [p[:3] for p in image.convert("RGB").getdata()]
    rgb = tuple(int(statistics.median(p[i] for p in values)) for i in range(3))
    tile = Image.new("RGBA", (8, 8))
    px = tile.load()
    for y in range(8):
        for x in range(8):
            delta = ((x * 3 + y * 5) % 5) - 2
            px[x, y] = tuple(max(0, min(255, c + delta)) for c in rgb) + (255,)
    return tile


def _materials(image, images, name):
    specs = {
        "enamel": (16, 14, 22, 24),
        "optic": (0, 24, 8, 30),
        "stage": (9, 23, 15, 29),
        "base": (13, 39, 19, 43),
        "highlight": (8, 5, 11, 9),
    }
    result = {}
    for key, region in specs.items():
        material = PREFIX + key
        images[material] = _swatch(image, region)
        result[key] = material
    return result


def _ring(mesh, center, outer, inner, z0, z1, material, sides=16):
    x, y = center
    outer0, outer1, inner0, inner1 = [], [], [], []
    for i in range(sides):
        a = i * math.tau / sides
        c, s = math.cos(a), math.sin(a)
        outer0.append((x + outer[0] * c, y + outer[1] * s, z0))
        outer1.append((x + outer[0] * c, y + outer[1] * s, z1))
        inner0.append((x + inner[0] * c, y + inner[1] * s, z0))
        inner1.append((x + inner[0] * c, y + inner[1] * s, z1))
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], inner0[j], inner0[i]], material)
        mesh.face([outer1[i], inner1[i], inner1[j], outer1[j]], material)
        mesh.face([outer0[i], outer1[i], outer1[j], outer0[j]], material)
        mesh.face([inner0[i], inner0[j], inner1[j], inner1[i]], material)


def _plate_with_opening(mesh, center, hx, hy, hole_x, hole_y, z0, z1, material):
    x, y = center
    outer = [(x - hx, y - hy), (x + hx, y - hy), (x + hx, y + hy), (x - hx, y + hy)]
    inner = [
        (x - hole_x, y - hole_y),
        (x + hole_x, y - hole_y),
        (x + hole_x, y + hole_y),
        (x - hole_x, y + hole_y),
    ]
    outer0 = [(a, b, z0) for a, b in outer]
    outer1 = [(a, b, z1) for a, b in outer]
    inner0 = [(a, b, z0) for a, b in inner]
    inner1 = [(a, b, z1) for a, b in inner]
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], material)
        mesh.face([outer0[i], inner0[i], inner0[j], outer0[j]], material)
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], material)
        mesh.face([inner0[i], inner1[i], inner1[j], inner0[j]], material)


def _flat_elliptic_foot(material, center, radii, z0, height, sides=14):
    x, y = center
    rx, ry = radii
    layers = (
        (z0, 0.78),
        (z0 + height * 0.35, 1.0),
        (z0 + height * 0.75, 0.96),
        (z0 + height, 0.78),
    )
    rows = [
        [
            (
                x + rx * f * math.cos(i * math.tau / sides),
                y + ry * f * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, f in layers
    ]
    m = Mesh()
    m.face(list(reversed(rows[0])), material)
    m.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([lower[i], lower[j], upper[j], upper[i]], material)
    return m


def _swept_c_arm(material, center, depth, radius, sides=12):
    x, z = center
    curves = [
        (
            (x + 0.045, z + 0.075),
            (x + 0.100, z + 0.115),
            (x + 0.132, z + 0.205),
            (x + 0.125, z + 0.300),
        ),
        (
            (x + 0.125, z + 0.300),
            (x + 0.137, z + 0.425),
            (x + 0.107, z + 0.550),
            (x + 0.040, z + 0.620),
        ),
        (
            (x + 0.040, z + 0.620),
            (x + 0.010, z + 0.655),
            (x - 0.031, z + 0.670),
            (x - 0.047, z + 0.625),
        ),
    ]
    path = []
    for p0, p1, p2, p3 in curves:
        for i in range(8):
            t = i / 8
            s = 1 - t
            path.append(
                (
                    s**3 * p0[0]
                    + 3 * s * s * t * p1[0]
                    + 3 * s * t * t * p2[0]
                    + t**3 * p3[0],
                    s**3 * p0[1]
                    + 3 * s * s * t * p1[1]
                    + 3 * s * t * t * p2[1]
                    + t**3 * p3[1],
                )
            )
    path.append(curves[-1][-1])
    rows = []
    for i, (px, pz) in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        dx, dz = after[0] - before[0], after[1] - before[1]
        length = math.hypot(dx, dz)
        nx, nz = -dz / length, dx / length
        rows.append(
            [
                (
                    px + radius * math.cos(j * math.tau / sides) * nx,
                    depth + radius * math.sin(j * math.tau / sides),
                    pz + radius * math.cos(j * math.tau / sides) * nz,
                )
                for j in range(sides)
            ]
        )
    m = Mesh()
    m.face(list(reversed(rows[0])), material)
    m.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            m.face([lower[j], lower[k], upper[k]], material)
            m.face([lower[j], upper[k], upper[j]], material)
    return m


def _z_prism(material, center, half_width, half_depth, z0, z1, sides=8):
    x, y = center
    outline = []
    for i in range(sides):
        a = math.tau * (i + 0.5) / sides
        outline.append((x + half_width * math.cos(a), y + half_depth * math.sin(a)))
    low = [(px, py, z0) for px, py in outline]
    high = [(px, py, z1) for px, py in outline]
    m = Mesh()
    m.face(list(reversed(low)), material)
    m.face(high, material)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([low[i], low[j], high[j], high[i]], material)
    return m


def _beam(mesh, a, b, half_width, half_depth, material):
    """Closed rectangular beam in the source-visible XZ plane."""
    ax, ay, az = a
    bx, by, bz = b
    dx, dz = bx - ax, bz - az
    length = math.hypot(dx, dz)
    nx, nz = -dz / length * half_width, dx / length * half_width
    y0, y1 = min(ay, by) - half_depth, max(ay, by) + half_depth
    p = [
        (ax + nx, y0, az + nz),
        (ax - nx, y0, az - nz),
        (bx - nx, y0, bz - nz),
        (bx + nx, y0, bz + nz),
        (ax + nx, y1, az + nz),
        (ax - nx, y1, az - nz),
        (bx - nx, y1, bz - nz),
        (bx + nx, y1, bz + nz),
    ]
    faces = [
        (0, 3, 2, 1),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]
    for ids in faces:
        mesh.face([p[i] for i in ids], material)


def _orient_component(mesh):
    volume6 = 0.0
    for pts, _, _ in mesh.faces:
        for i in range(1, len(pts) - 1):
            a, b, c = pts[0], pts[i], pts[i + 1]
            volume6 += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            )
    if abs(volume6) < 1e-10:
        raise ValueError("zero-volume closed component")
    if volume6 < 0:
        mesh.faces = [(pts[::-1], mat, uv[::-1]) for pts, mat, uv in mesh.faces]


def _validate_shell(mesh):
    directed = {}
    canonical_faces = set()
    for points, _, _ in mesh.faces:
        keys = [tuple(round(v, 7) for v in p) for p in points]
        canonical = tuple(sorted(keys))
        if canonical in canonical_faces:
            raise ValueError("duplicate shell face")
        canonical_faces.add(canonical)
        for a, b in zip(keys, keys[1:] + keys[:1]):
            directed[a, b] = directed.get((a, b), 0) + 1
    for a, b in directed:
        if directed[a, b] != 1 or directed.get((b, a), 0) != 1:
            raise ValueError(f"shell edge is not paired oppositely: {a} -> {b}")


def _point_inside(mesh, point):
    direction = (0.537, 0.719, 0.439)
    hits = []
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            e1 = tuple(b[j] - a[j] for j in range(3))
            e2 = tuple(c[j] - a[j] for j in range(3))
            h = (
                direction[1] * e2[2] - direction[2] * e2[1],
                direction[2] * e2[0] - direction[0] * e2[2],
                direction[0] * e2[1] - direction[1] * e2[0],
            )
            det = sum(e1[j] * h[j] for j in range(3))
            if abs(det) < 1e-11:
                continue
            inv = 1 / det
            s = tuple(point[j] - a[j] for j in range(3))
            u = inv * sum(s[j] * h[j] for j in range(3))
            if u < 1e-8 or u > 1 - 1e-8:
                continue
            q = (
                s[1] * e1[2] - s[2] * e1[1],
                s[2] * e1[0] - s[0] * e1[2],
                s[0] * e1[1] - s[1] * e1[0],
            )
            v = inv * sum(direction[j] * q[j] for j in range(3))
            if v < 1e-8 or u + v > 1 - 1e-8:
                continue
            t = inv * sum(e2[j] * q[j] for j in range(3))
            if t > 1e-8:
                hits.append(t)
    unique = []
    for t in sorted(hits):
        if not unique or abs(t - unique[-1]) > 1e-6:
            unique.append(t)
    return len(unique) % 2 == 1


def _add_part(out, part, contact=None):
    _orient_component(part)
    _validate_shell(part)
    if contact is not None:
        if not _point_inside(part, contact):
            raise ValueError(f"joint probe is outside new component: {contact}")
        if not any(_point_inside(old, contact) for old in out.parts):
            raise ValueError(
                f"joint probe does not intersect an existing component: {contact}"
            )
    out.add(part)
    out.parts = getattr(out, "parts", []) + [part]
    if contact is not None:
        out.joint_proofs = getattr(out, "joint_proofs", []) + [tuple(contact)]


def _ellipsoid_part(material, center, radii, sides=10, rings=3):
    m = Mesh()
    m.ellipsoid(*center, *radii, material, sides=sides, rings=rings)
    return m


def _segment_part(material, a, b, radius, sides=12):
    m = Mesh()
    m.segment(a, b, radius, material, sides=sides)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name != "pineville_table_tiles_01_0":
        return None
    if props.get("CustomName") != "Microscope C13" or props.get("Facing") != "N":
        raise ValueError("unexpected microscope metadata")
    mats = _materials(image, images, name)
    x, y = ANCHOR_XY
    z = SURFACE_Z
    mesh = Mesh()
    mesh.parts = []
    mesh.joint_proofs = []

    # Broad low oval foot and the column cast into it.
    _add_part(mesh, _flat_elliptic_foot(mats["base"], (x, y), (0.110, 0.075), z, 0.052))
    _add_part(
        mesh,
        _ellipsoid_part(
            mats["enamel"], (x - 0.080, y, z + 0.062), (0.052, 0.046, 0.044)
        ),
        (x - 0.080, y, z + 0.050),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["enamel"], (x - 0.080, y, z + 0.07), (x - 0.080, y, z + 0.42), 0.023
        ),
        (x - 0.080, y, z + 0.10),
    )
    _add_part(
        mesh,
        _ellipsoid_part(
            mats["enamel"], (x + 0.070, y, z + 0.065), (0.049, 0.047, 0.042)
        ),
        (x + 0.070, y, z + 0.050),
    )

    # The uninterrupted cast arm curls around the open stage-to-objective gap.
    _add_part(
        mesh,
        _swept_c_arm(mats["enamel"], (x, z), y, 0.031, sides=8),
        (x + 0.050, y, z + 0.090),
    )

    # Compact optical housing, upright eyepiece and downward objective.
    _add_part(
        mesh,
        _z_prism(mats["optic"], (x - 0.005, y), 0.050, 0.050, z + 0.590, z + 0.670),
        (x - 0.040, y, z + 0.640),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["enamel"], (x - 0.012, y, z + 0.665), (x - 0.020, y, z + 0.780), 0.026
        ),
        (x - 0.013, y, z + 0.668),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["optic"], (x - 0.020, y, z + 0.765), (x - 0.020, y, z + 0.790), 0.025
        ),
        (x - 0.020, y, z + 0.775),
    )
    _add_part(
        mesh,
        _ellipsoid_part(
            mats["highlight"], (x - 0.020, y, z + 0.797), (0.022, 0.022, 0.012)
        ),
        (x - 0.020, y, z + 0.788),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["optic"], (x - 0.018, y, z + 0.620), (x - 0.018, y, z + 0.470), 0.027
        ),
        (x - 0.018, y, z + 0.610),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["highlight"],
            (x - 0.018, y, z + 0.505),
            (x - 0.018, y, z + 0.475),
            0.020,
        ),
        (x - 0.018, y, z + 0.500),
    )

    # Annular stage is genuinely open through its thickness; the column supports it.
    stage_center = (x - 0.018, y, z + 0.407)
    _add_part(
        mesh,
        _segment_part(
            mats["optic"], (x - 0.080, y, z + 0.31), (x - 0.080, y, z + 0.405), 0.030
        ),
        (x - 0.080, y, z + 0.380),
    )
    ring = Mesh()
    _plate_with_opening(
        ring,
        stage_center[:2],
        0.105,
        0.052,
        0.025,
        0.020,
        stage_center[2] - 0.022,
        stage_center[2] + 0.022,
        mats["stage"],
    )
    _add_part(mesh, ring, (x - 0.080, y, z + 0.407))
    for side in (-1, 1):
        clip_y = y - 0.047
        clip_z = stage_center[2] + 0.015
        clip_probe = (stage_center[0] + side * 0.066, clip_y, clip_z)
        _add_part(
            mesh,
            _segment_part(
                mats["highlight"],
                (stage_center[0] + side * 0.055, clip_y, clip_z),
                (stage_center[0] + side * 0.078, clip_y, clip_z),
                0.006,
                sides=8,
            ),
            clip_probe,
        )

    # The focus control is mounted toward the camera so it remains a visible side knob.
    knob_z = z + 0.330
    knob_x, knob_y = x - 0.050, y + 0.070
    _add_part(
        mesh,
        _segment_part(
            mats["optic"],
            (x - 0.080, y - 0.015, knob_z),
            (knob_x, y + 0.045, knob_z),
            0.018,
        ),
        (x - 0.080, y, knob_z),
    )
    _add_part(
        mesh,
        _segment_part(
            mats["optic"],
            (knob_x, y + 0.030, knob_z),
            (knob_x, knob_y, knob_z),
            0.035,
            sides=16,
        ),
        (knob_x, y + 0.035, knob_z),
    )
    _add_part(
        mesh,
        _ellipsoid_part(
            mats["optic"],
            (knob_x, knob_y + 0.004, knob_z),
            (0.035, 0.010, 0.035),
            sides=10,
            rings=3,
        ),
        (knob_x, y + 0.068, knob_z),
    )

    # Source proportions occupy about 49 of 50 pixels; this scale keeps base
    # support fixed while fitting the observed vertical extent.
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [(px * 0.877, py * 1.222, z + (pz - z) * 0.539) for px, py, pz in points],
            material,
            uv,
        )
    if mesh.triangles() > 5000:
        raise ValueError("triangle budget exceeded")
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "Source-shaped upright C13 microscope: rounded oval foot, cast upright and swept open C-arm, optical head/eyepiece/objective, perforated supported stage, coaxial focus shafts and large side knob; grayscale finishes sampled from the original.",
    )
