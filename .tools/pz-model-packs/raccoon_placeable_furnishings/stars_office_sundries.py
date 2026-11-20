"""Model the observed cleaning and storage items in Stars office Sundries."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAME = "shisan_rpd5_81"
PREFIX = "stars_office_sundries_"
SOURCE_SIZE = (92, 86)
CAMERA = (0.519615, 0.69282, 0.5)
SCREEN_X_SCALE = 64.0
SCREEN_Y_SCALE = 78.383666


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))
    return key


def _source_point(px, py, z, values):
    _, _, _, _, ox, oy, _, _ = values
    xpix, ypix = px + ox, py + oy
    x_minus_y = (xpix - 64.0) / 64.0
    x_plus_y = (ypix - 224.0 + SCREEN_Y_SCALE * z) / 32.0
    return (0.5 * (x_minus_y + x_plus_y), 0.5 * (x_plus_y - x_minus_y), z)


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - SCREEN_Y_SCALE * z


def _source_uv(point, values):
    _, _, width, height, ox, oy, _, _ = values
    px, py = _project(point)
    u = (px - ox - 0.5) / max(1, width - 1)
    v = (py - oy - 0.5) / max(1, height - 1)
    return u, v


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, source_mat, solid_mat, values):
    n = _normal(points)
    facing = sum(n[i] * CAMERA[i] for i in range(3)) > 1e-10
    if facing:
        uv = [_source_uv(point, values) for point in points]
        if all(-1e-8 <= x <= 1 + 1e-8 and -1e-8 <= y <= 1 + 1e-8 for x, y in uv):
            uv = [(min(1, max(0, x)), min(1, max(0, y))) for x, y in uv]
            mesh.face(points, source_mat, uv)
            return
    mesh.face(points, solid_mat)


def _ring_xy(cx, cy, radius_x, radius_y, z, count=16, phase=0.0, wobble=0.0):
    ring = []
    for i in range(count):
        angle = phase + math.tau * i / count
        irregular = 1 + wobble * (
            0.55 * math.sin(3 * angle + 0.4) + 0.3 * math.sin(5 * angle - 0.7)
        )
        ring.append(
            (
                cx + radius_x * irregular * math.cos(angle),
                cy + radius_y * irregular * math.sin(angle),
                z,
            )
        )
    return ring


def _lathe(
    mesh,
    cx,
    cy,
    profile,
    source_mat,
    solid_mat,
    values,
    *,
    count=16,
    phase=0.0,
    wobble=0.0,
    cap_top=True,
    cap_bottom=True,
):
    rings = [
        _ring_xy(cx, cy, radius, radius, z, count, phase, wobble)
        for z, radius in profile
    ]
    for lower, upper in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            _face(
                mesh,
                [lower[i], lower[j], upper[j], upper[i]],
                source_mat,
                solid_mat,
                values,
            )
    if cap_bottom:
        _face(mesh, rings[0][::-1], source_mat, solid_mat, values)
    if cap_top:
        _face(mesh, rings[-1], source_mat, solid_mat, values)
    return rings


def _rounded_ring(points, z, fraction=0.13):
    ring = []
    for i, corner in enumerate(points):
        previous, following = points[i - 1], points[(i + 1) % len(points)]
        for neighbor in (previous, following):
            dx, dy = neighbor[0] - corner[0], neighbor[1] - corner[1]
            length = math.hypot(dx, dy)
            inset = min(fraction, 0.18) * length
            ring.append(
                (corner[0] + dx * inset / length, corner[1] + dy * inset / length, z)
            )
    return ring


def _poly_area_xy(points):
    return sum(
        points[i][0] * points[(i + 1) % len(points)][1]
        - points[(i + 1) % len(points)][0] * points[i][1]
        for i in range(len(points))
    )


def _orient_ring(points, positive=True):
    area = _poly_area_xy(points)
    return points if (area > 0) == positive else points[::-1]


def _connect_rings(mesh, lower, upper, source_mat, solid_mat, values):
    if len(lower) != len(upper):
        raise ValueError("Ring vertex counts differ")
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        _face(
            mesh,
            [lower[i], lower[j], upper[j], upper[i]],
            source_mat,
            solid_mat,
            values,
        )


def _bin(mesh, values, source_mat, solid_mat):
    # The top outline and lower foot are fitted independently to the source;
    # the tapered shell between them is a real hollow bin, not an alpha slab.
    top_screen = [(52, 36), (85, 31), (92, 36), (60, 44)]
    top = _orient_ring([_source_point(x, y, 0.48, values) for x, y in top_screen])
    center = (sum(p[0] for p in top) / len(top), sum(p[1] for p in top) / len(top))
    outer_top = _rounded_ring(top, 0.48, 0.12)
    body_top = _rounded_ring(top, 0.45, 0.12)

    # Taper the foot inward while keeping it seated on the ground plane.
    bottom_xy = [
        (
            center[0] + (p[0] - center[0]) * 0.82,
            center[1] + (p[1] - center[1]) * 0.82,
            0.0,
        )
        for p in top
    ]
    bottom_xy = _orient_ring(bottom_xy)
    outer_bottom = _rounded_ring(bottom_xy, 0.0, 0.12)
    _connect_rings(mesh, outer_bottom, body_top, source_mat, solid_mat, values)
    _face(mesh, outer_bottom[::-1], source_mat, solid_mat, values)

    # The open rim and sloping interior walls leave a genuine opening.
    inner_top_base = [
        (
            center[0] + (p[0] - center[0]) * 0.82,
            center[1] + (p[1] - center[1]) * 0.82,
            p[2],
        )
        for p in top
    ]
    inner_top_base = _orient_ring(inner_top_base)
    inner_top = _rounded_ring(inner_top_base, 0.48, 0.18)
    _connect_rings(mesh, body_top, outer_top, source_mat, solid_mat, values)
    _connect_rings(mesh, outer_top, inner_top, source_mat, solid_mat, values)

    inside_bottom = [
        (
            center[0] + (p[0] - center[0]) * 0.68,
            center[1] + (p[1] - center[1]) * 0.68,
            0.12,
        )
        for p in top
    ]
    inside_bottom = _orient_ring(inside_bottom)
    inner_bottom = _rounded_ring(inside_bottom, 0.12, 0.18)
    _connect_rings(mesh, inner_top, inner_bottom, source_mat, solid_mat, values)
    _face(mesh, inner_bottom, source_mat, solid_mat, values)


def _canister(mesh, values, source_mat, solid_mat):
    # A stepped, capped vessel with a domed lid, narrow neck and two broad bands.
    px, py, z = 39.0, 83.0, 0.0
    cx, cy, _ = _source_point(px, py, z, values)
    profile = [
        (0.000, 0.085),
        (0.025, 0.105),
        (0.135, 0.115),
        (0.205, 0.132),
        (0.255, 0.112),
        (0.325, 0.102),
        (0.405, 0.108),
        (0.455, 0.128),
        (0.490, 0.120),
        (0.515, 0.090),
    ]
    _lathe(
        mesh,
        cx,
        cy,
        profile,
        source_mat,
        solid_mat,
        values,
        count=20,
        phase=math.pi / 20,
        cap_top=False,
    )
    # Raise a rounded lid dome while retaining the visible pale top surface.
    dome = [(0.515, 0.090), (0.530, 0.071), (0.541, 0.043), (0.545, 0.008)]
    _lathe(
        mesh,
        cx,
        cy,
        dome,
        source_mat,
        solid_mat,
        values,
        count=20,
        phase=math.pi / 20,
        cap_bottom=False,
    )


def _sack(
    mesh, values, source_mat, solid_mat, *, center_px, bottom_py, height, radius, seed
):
    cx, cy, _ = _source_point(center_px, bottom_py, 0.0, values)
    profile = [
        (0.000, radius * 0.72),
        (height * 0.10, radius * 0.96),
        (height * 0.34, radius),
        (height * 0.67, radius * 0.86),
        (height * 0.83, radius * 0.63),
        (height * 0.91, radius * 0.34),
        (height * 0.96, radius * 0.27),
        (height, radius * 0.12),
    ]
    _lathe(
        mesh,
        cx,
        cy,
        profile,
        source_mat,
        solid_mat,
        values,
        count=16,
        phase=seed,
        wobble=0.10,
    )


def _brush_head(mesh, values, source_mat, solid_mat):
    # A beveled block-shaped floor brush head with an actual ground-contact face.
    outline = [
        (3, 68),
        (6, 64),
        (14, 62),
        (27, 67),
        (31, 70),
        (26, 75),
        (6, 73),
        (1, 71),
    ]
    top = _orient_ring([_source_point(x, y, 0.045, values) for x, y in outline])
    bottom = [(p[0], p[1], 0.0) for p in top]
    bottom = _orient_ring(bottom)
    _connect_rings(mesh, bottom, top, source_mat, solid_mat, values)
    _face(mesh, bottom[::-1], source_mat, solid_mat, values)
    _face(mesh, top, source_mat, solid_mat, values)
    return _source_point(15.5, 64.5, 0.045, values)


def _tube(
    mesh, start, end, radius0, radius1, source_mat, solid_mat, values, *, count=10
):
    axis = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    reference = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    u = (
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    )
    ul = math.sqrt(sum(v * v for v in u))
    u = [v / ul for v in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for point, radius in ((start, radius0), (end, radius1)):
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / count)
                        + v[k] * math.sin(i * math.tau / count)
                    )
                    for k in range(3)
                )
                for i in range(count)
            ]
        )
    lower, upper = rings
    for i in range(count):
        j = (i + 1) % count
        _face(
            mesh,
            [lower[i], lower[j], upper[j], upper[i]],
            source_mat,
            solid_mat,
            values,
        )
    _face(mesh, lower[::-1], source_mat, solid_mat, values)
    _face(mesh, upper, source_mat, solid_mat, values)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("CustomName") != "Sundries"
        or props.get("GroupName") != "Stars office"
    ):
        raise ValueError(f"Unexpected source properties for {name}")
    if tuple(values[2:4]) != SOURCE_SIZE or tuple(values[-2:]) != (128, 256):
        raise ValueError(f"Unexpected source dimensions for {name}: {values}")

    source_mat = PREFIX + "source_photo"
    if source_mat not in images:
        images[source_mat] = image.copy()
    coal = _mat(images, "coal", (28, 30, 30))
    plastic = _mat(images, "bin_back", (83, 102, 102))
    metal = _mat(images, "canister_back", (107, 91, 58))
    brush = _mat(images, "brush_back", (155, 158, 147))
    mesh = Mesh()

    # Two closed soft sacks sit behind the clearer, harder-edged items.
    _sack(
        mesh,
        values,
        source_mat,
        coal,
        center_px=14,
        bottom_py=61,
        height=0.42,
        radius=0.14,
        seed=0.18,
    )
    _sack(
        mesh,
        values,
        source_mat,
        coal,
        center_px=47,
        bottom_py=68,
        height=0.47,
        radius=0.075,
        seed=0.42,
    )

    attachment = _brush_head(mesh, values, source_mat, brush)
    _tube(
        mesh,
        (attachment[0], attachment[1], 0.025),
        _source_point(10, 3, 0.815, values),
        0.014,
        0.010,
        source_mat,
        brush,
        values,
        count=10,
    )
    # The socket overlaps the brush head and the pole at their actual junction.
    _lathe(
        mesh,
        attachment[0],
        attachment[1],
        [(0.025, 0.026), (0.085, 0.020)],
        source_mat,
        brush,
        values,
        count=10,
        cap_top=True,
        cap_bottom=True,
    )

    _canister(mesh, values, source_mat, metal)
    _bin(mesh, values, source_mat, plastic)
    return (
        mesh,
        "Open-top plastic bin, stepped metal canister, two tied sacks and a supported green-handled floor brush",
    )
