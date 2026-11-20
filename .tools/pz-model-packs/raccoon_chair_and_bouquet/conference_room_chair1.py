"""Build the upholstered wood-and-metal Conference Room Chair1."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAME = "shisan_rpd6_51"
PREFIX = "conference_room_chair1_"
CAMERA = (0.519615, 0.69282, 0.5)
SCREEN_Y_SCALE = 78.383666


def _source_point(px, py, z, values):
    _, _, _, _, ox, oy, _, _ = values
    px, py = px + ox, py + oy
    xm = (px - 64) / 64
    xp = (py - 224 + SCREEN_Y_SCALE * z) / 32
    return ((xm + xp) * 0.5, (xp - xm) * 0.5, z)


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - SCREEN_Y_SCALE * z


def _uv(p, values):
    _, _, w, h, ox, oy, _, _ = values
    px, py = _project(p)
    return (
        min(1, max(0, (px - ox - 0.5) / max(1, w - 1))),
        min(1, max(0, (py - oy - 0.5) / max(1, h - 1))),
    )


def _mat(images, label, color):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return key


def _face(mesh, points, key, source_key, values):
    n = (
        (points[1][1] - points[0][1]) * (points[2][2] - points[0][2])
        - (points[1][2] - points[0][2]) * (points[2][1] - points[0][1]),
        (points[1][2] - points[0][2]) * (points[2][0] - points[0][0])
        - (points[1][0] - points[0][0]) * (points[2][2] - points[0][2]),
        (points[1][0] - points[0][0]) * (points[2][1] - points[0][1])
        - (points[1][1] - points[0][1]) * (points[2][0] - points[0][0]),
    )
    if sum(a * b for a, b in zip(n, CAMERA)) > 0:
        mesh.face(points, source_key, [_uv(p, values) for p in points])
    else:
        mesh.face(points, key)


def _box(mesh, bounds, key, source_key, values, source_top=False):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for ps in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        if source_top and ps == (e, f, g, h):
            mesh.face(ps, source_key, [_uv(p, values) for p in ps])
        else:
            _face(mesh, list(ps), key, source_key, values)


def _rod(mesh, a, b, radius, key, sides=8):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(c * c for c in axis))
    axis = [c / length for c in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(c * c for c in u))
    u = [c / ul for c in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = [
        [
            tuple(
                p[k]
                + radius
                * (
                    u[k] * math.cos(i * math.tau / sides)
                    + v[k] * math.sin(i * math.tau / sides)
                )
                for k in range(3)
            )
            for i in range(sides)
        ]
        for p in (a, b)
    ]
    lo, hi = rows
    mesh.face(lo[::-1], key)
    mesh.face(hi, key)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lo[i], lo[j], hi[j], hi[i]], key)


def _pad(mesh, center, radii, key, source_key, values):
    cx, cy, cz = center
    rx, ry, rz = radii
    sides = 20
    rows = []
    for j in range(1, 7):
        phi = -math.pi / 2 + math.pi * j / 7
        rows.append(
            [
                (
                    cx + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    cy + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    cz + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    bottom, top = (cx, cy, cz - rz), (cx, cy, cz + rz)
    for i in range(sides):
        k = (i + 1) % sides
        _face(mesh, [bottom, rows[0][k], rows[0][i]], key, source_key, values)
        _face(mesh, [rows[-1][i], rows[-1][k], top], key, source_key, values)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            k = (i + 1) % sides
            _face(
                mesh, [lower[i], lower[k], upper[k], upper[i]], key, source_key, values
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Facing") != "E" or props.get("GroupName") != "Conference Room":
        raise ValueError(f"Unexpected chair properties: {props}")
    source_key = PREFIX + "source_photo"
    images.setdefault(source_key, image.copy())
    green = _mat(images, "olive_upholstery", (85, 86, 27))
    wood = _mat(images, "wood_back", (100, 62, 38))
    wood_surface = PREFIX + "sampled_wood_surface"
    if wood_surface not in images:
        wood_sample = image.crop((10, 39, 35, 49)).convert("RGBA")
        if wood_sample.getchannel("A").getextrema()[0] < 250:
            raise ValueError("Armrest finish sample crossed the source silhouette")
        images[wood_surface] = wood_sample.resize((32, 32), Image.Resampling.BILINEAR)
    darkwood = _mat(images, "frame_dark", (43, 32, 24))
    steel = _mat(images, "feet", (43, 42, 34))
    mesh = Mesh()

    # Chair faces +X. Cushions are separate closed solids; their overlap with
    # the frame and armrest brackets makes the load path explicit.
    _pad(mesh, (-0.315, 0, 0.753), (0.038, 0.177, 0.171), green, source_key, values)
    _pad(mesh, (0.035, 0, 0.48), (0.219, 0.249, 0.049), green, source_key, values)

    mesh.box(-0.218, 0.282, -0.226, 0.226, 0.433, 0.489, darkwood)
    # Four slightly splayed legs support the seat; lower rails form the visible
    # square footrest and join each side of the frame.
    for sy in (-1, 1):
        y = sy * 0.205
        rear_foot = (-0.28, y * 0.94)
        front_foot = (0.32, y * 0.93)
        _rod(mesh, (*rear_foot, 0.027), (-0.17, y, 0.49), 0.018, darkwood, 8)
        _rod(mesh, (*front_foot, 0.028), (0.25, y, 0.49), 0.019, darkwood, 8)
        for fx, fy in (rear_foot, front_foot):
            mesh.box(fx - 0.022, fx + 0.022, fy - 0.022, fy + 0.022, 0.0, 0.035, steel)
        _rod(
            mesh, (-0.25, y * 0.964, 0.20), (0.299, y * 0.964, 0.20), 0.012, darkwood, 8
        )
        _rod(
            mesh,
            (-0.253, y * 0.96, 0.201),
            (-0.243, -y * 0.96, 0.197),
            0.012,
            darkwood,
            8,
        )
        _rod(
            mesh,
            (0.298, y * 0.956, 0.202),
            (0.285, -y * 0.956, 0.202),
            0.012,
            darkwood,
            8,
        )
    # The original is a tablet-arm chair with one wide writing pad in front.
    _rod(mesh, (0.20, 0.196, 0.448), (0.20, 0.246, 0.625), 0.022, wood, 8)
    _rod(mesh, (0.20, 0.24, 0.61), (0.20, -0.122, 0.617), 0.018, wood, 8)
    tablet = Mesh()
    _pad(
        tablet,
        (0.181, 0.055, 0.63),
        (0.123, 0.206, 0.025),
        wood_surface,
        source_key,
        values,
    )
    for index, (points, _, uv) in enumerate(tablet.faces):
        tablet.faces[index] = points, wood_surface, uv
    mesh.add(tablet)

    # Two transverse braces close the lower frame and keep the footrest stable.
    _rod(mesh, (-0.247, -0.198, 0.211), (-0.247, 0.198, 0.211), 0.012, darkwood, 8)
    _rod(mesh, (0.291, -0.198, 0.215), (0.291, 0.198, 0.215), 0.012, darkwood, 8)

    # Back uprights pass through the rear cushion into the base. Their visible
    # tops/bottoms terminate inside the padded shells and lower seat frame.
    for sy in (-1, 1):
        _rod(
            mesh, (-0.17, sy * 0.19, 0.49), (-0.37, sy * 0.13, 0.86), 0.018, darkwood, 8
        )
    # Fit the physical chair to the original sprite's narrower frame footprint;
    # refresh source-projected UVs after the scale/anchor adjustment.
    adjusted = []
    for points, material, uv in mesh.faces:
        points = [(x * 0.79 + 0.03, y * 0.79 + 0.045, z) for x, y, z in points]
        if material == source_key:
            uv = [_uv(p, values) for p in points]
        adjusted.append((points, material, uv))
    mesh.faces = adjusted
    return (
        mesh,
        "Upholstered high-back conference chair with a wooden writing tablet and joined lower frame",
    )
