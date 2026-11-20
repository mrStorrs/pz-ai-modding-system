"""Source-shaped, open-bowl Constown low toilet with exposed flush hardware."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = tuple(f"pineville_tiles_01_{i}" for i in range(51, 55))
FACING = {"S": 0, "E": 270, "N": 180, "W": 90}
WALL_TANGENT_OFFSETS = {
    "S": (0.0, 0.0),
    "E": (0.0, -0.03),
    "W": (0.0, 0.12),
    "N": (-0.015, 0.0),
}
PREFIX = "constown_low_toilet_"
K = 78.383666
CAMERA = (0.612372436, 0.612372436, 0.5)
SIDES = 24
BOWL_CY = 0.06


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(vector):
    length = math.sqrt(_dot(vector, vector))
    if length < 1e-12:
        raise ValueError("degenerate toilet surface")
    return tuple(value / length for value in vector)


def _face(mesh, points, expected, material, uv=None):
    points = list(points)
    normal = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    if _dot(normal, expected) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
        normal = tuple(-value for value in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _ring(rx, ry, z, cy=0.0, power=0.72, count=SIDES):
    return [
        (
            rx
            * math.copysign(
                abs(math.cos(i * math.tau / count)) ** power,
                math.cos(i * math.tau / count),
            ),
            cy
            + ry
            * math.copysign(
                abs(math.sin(i * math.tau / count)) ** power,
                math.sin(i * math.tau / count),
            ),
            z,
        )
        for i in range(count)
    ]


def _loft(mesh, lower, upper, material, center=(0.0, 0.0), inward=False):
    for i, a in enumerate(lower):
        j = (i + 1) % len(lower)
        b, c, d = lower[j], upper[j], upper[i]
        mid = tuple((a[k] + b[k] + c[k] + d[k]) / 4 for k in range(3))
        radial = (mid[0] - center[0], mid[1] - center[1], 0.0)
        if inward:
            radial = tuple(-value for value in radial)
        _face(mesh, [a, b, c, d], radial, material)


def _wall_flange(mesh, x, z, material, radius=0.026, depth=0.018, segments=12):
    """Small closed round escutcheon whose back cap sits on the north wall."""
    back_y = -0.5
    front_y = back_y + depth
    back = [
        (
            x + radius * math.cos(i * math.tau / segments),
            back_y,
            z + radius * math.sin(i * math.tau / segments),
        )
        for i in range(segments)
    ]
    front = [
        (
            x + radius * math.cos(i * math.tau / segments),
            front_y,
            z + radius * math.sin(i * math.tau / segments),
        )
        for i in range(segments)
    ]
    for i in range(segments):
        j = (i + 1) % segments
        middle = (i + 0.5) * math.tau / segments
        _face(
            mesh,
            [back[i], back[j], front[j], front[i]],
            (math.cos(middle), 0, math.sin(middle)),
            material,
        )
    _face(mesh, back[::-1], (0, -1, 0), material)
    _face(mesh, front, (0, 1, 0), material)


def _solid(images, key, rgb):
    tex = Image.new("RGBA", (8, 8), tuple(int(c) for c in rgb) + (255,))
    previous = images.setdefault(key, tex)
    if previous.tobytes() != tex.tobytes():
        raise ValueError("material cache collision: " + key)
    return key


def _median(pixels, predicate, fallback):
    channels = ([], [], [])
    for r, g, b, alpha in pixels:
        if alpha >= 96 and predicate(r, g, b):
            for values, value in zip(channels, (r, g, b)):
                values.append(value)
    if not channels[0]:
        return fallback
    return tuple(round(statistics.median(values)) for values in channels)


def _restore(values, image):
    if tuple(image.size) == (128, 256):
        return image.convert("RGBA")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def _source_material(name, values, image, images, porcelain):
    key = PREFIX + name.rsplit("_", 1)[1] + "_source"
    source = _restore(values, image)
    matte = Image.new("RGBA", source.size, tuple(porcelain) + (255,))
    matte.alpha_composite(source)
    matte.putalpha(255)
    previous = images.setdefault(key, matte)
    if previous.tobytes() != matte.tobytes():
        raise ValueError("source texture cache collision: " + name)
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(point):
    u, v = _project(point)
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _canonical(images, colors):
    porcelain = colors["porcelain"]
    inner = colors["inner"]
    bright = colors["bright"]
    steel = colors["steel"]
    dark = colors["dark"]
    mesh = Mesh()
    body_key = PREFIX + "ceramic"
    basin_key = PREFIX + "basin"
    seat_key = PREFIX + "seat"
    steel_key = PREFIX + "steel"
    dark_key = PREFIX + "dark"
    _solid(images, body_key, porcelain)
    _solid(images, basin_key, inner)
    _solid(images, seat_key, bright)
    _solid(images, steel_key, steel)
    _solid(images, dark_key, dark)

    outer_specs = (
        (0.195, 0.255, 0.000, 0.00),
        (0.205, 0.270, 0.070, 0.00),
        (0.148, 0.190, 0.165, 0.01),
        (0.165, 0.220, 0.285, 0.04),
        (0.220, 0.295, 0.325, -0.09),
        (0.242, 0.332, 0.445, -0.09),
        (0.250, 0.345, 0.500, -0.09),
        (0.255, 0.350, 0.535, -0.09),
    )
    outside = [_ring(rx, ry, z, cy) for rx, ry, z, cy in outer_specs]
    for low, high in zip(outside, outside[1:]):
        _loft(mesh, low, high, body_key)
    _face(mesh, outside[0][::-1], (0, 0, -1), body_key)

    outer_top = outside[-1]
    inner_top = _ring(0.155, 0.215, 0.555, BOWL_CY - 0.15, power=0.62)
    inner_low = _ring(0.145, 0.203, 0.510, BOWL_CY - 0.15, power=0.62)
    for i in range(SIDES):
        j = (i + 1) % SIDES
        _face(
            mesh,
            [outer_top[i], outer_top[j], inner_top[j], inner_top[i]],
            (0, 0, 1),
            seat_key,
        )
        _face(
            mesh,
            [inner_top[i], inner_top[j], inner_low[j], inner_low[i]],
            (
                -math.cos((i + 0.5) * math.tau / SIDES),
                -math.sin((i + 0.5) * math.tau / SIDES),
                0,
            ),
            seat_key,
        )

    cavity_rings = [
        inner_low,
        _ring(0.137, 0.190, 0.425, BOWL_CY - 0.15, power=0.62),
        _ring(0.108, 0.158, 0.315, BOWL_CY - 0.15, power=0.64),
        _ring(0.080, 0.118, 0.255, BOWL_CY - 0.15, power=0.68),
    ]
    for low, high in zip(cavity_rings, cavity_rings[1:]):
        _loft(mesh, low, high, basin_key, center=(0.0, BOWL_CY - 0.15), inward=True)
    _face(mesh, cavity_rings[-1], (0, 0, 1), basin_key)

    # Two source-visible ceramic hinge pads physically overlap the rear rim.
    for x in (-0.102, 0.102):
        mesh.ellipsoid(x, -0.352, 0.540, 0.027, 0.045, 0.024, body_key, 12, 4)
        mesh.frustum(x, -0.368, 0.547, 0.011, 0.011, 0.009, steel_key, 10)

    # The raised ceramic bridge is part of the rear flush fitting support.
    mesh.ellipsoid(-0.005, -0.385, 0.551, 0.105, 0.065, 0.028, body_key, 20, 6)
    valve_x, valve_y = -0.005, -0.480
    mesh.segment(
        (valve_x, valve_y, 0.526), (valve_x, valve_y, 0.700), 0.019, steel_key, 12
    )
    mesh.ellipsoid(valve_x, valve_y, 0.715, 0.046, 0.030, 0.028, steel_key, 16, 6)
    mesh.segment(
        (valve_x - 0.135, valve_y, 0.695),
        (valve_x + 0.125, valve_y, 0.695),
        0.012,
        steel_key,
        10,
    )
    mesh.segment(
        (valve_x + 0.120, valve_y, 0.695),
        (valve_x + 0.160, valve_y, 0.719),
        0.013,
        steel_key,
        10,
    )
    mesh.ellipsoid(
        valve_x - 0.143, valve_y, 0.695, 0.022, 0.018, 0.018, steel_key, 10, 4
    )

    # Original attachedN is retained; this short hidden feed joins the rear valve to the wall plane.
    _wall_flange(mesh, valve_x, 0.705, steel_key)
    mesh.segment(
        (valve_x, -0.484, 0.705),
        (valve_x, valve_y + 0.028, 0.705),
        0.016,
        steel_key,
        10,
    )

    smooth_materials = {body_key, basin_key, seat_key, steel_key, dark_key}
    mesh.smooth(smooth_materials)
    return mesh, {
        "porcelain": body_key,
        "basin": basin_key,
        "seat": seat_key,
        "steel": steel_key,
        "dark": dark_key,
    }


def _map_source_finish(mesh, facing, source_key):
    out = Mesh()
    camera = CAMERA
    for index, (points, material, uvs) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        if normals is None:
            a = tuple(points[1][i] - points[0][i] for i in range(3))
            b = tuple(points[2][i] - points[0][i] for i in range(3))
            normals = [_unit(_cross(a, b))] * len(points)
        center_normal = _unit(
            tuple(sum(normal[i] for normal in normals) for i in range(3))
        )
        [_project(point) for point in points]
        mapped = [_uv(point) for point in points]
        visible = _dot(center_normal, camera) > 0.035
        in_canvas = all(
            -1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in mapped
        )
        if visible and in_canvas:
            out.face(points, source_key, mapped, normals)
        else:
            out.face(points, material, uvs, normals)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four original toilet facings are required")
    expected_facing = {NAMES[0]: "S", NAMES[1]: "E", NAMES[2]: "W", NAMES[3]: "N"}[name]
    if props.get("Facing") != expected_facing or props.get("MoveType") != "WallObject":
        raise ValueError("unexpected toilet facing/placement properties: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected original source canvas: " + name)
    if props.get("CustomName") != "Toilet" or props.get("GroupName") != "Low":
        raise ValueError("unexpected toilet source identity: " + name)

    source_images = {key: _restore(*source_art[key]) for key in NAMES}
    pixels = [p for name_key in NAMES for p in source_images[name_key].getdata()]
    porcelain = _median(
        pixels,
        lambda r, g, b: min(r, g, b) > 170 and max(r, g, b) - min(r, g, b) < 48,
        (204, 202, 189),
    )
    inner = _median(
        pixels, lambda r, g, b: r < 125 and g < 125 and b < 115, (83, 78, 65)
    )
    steel = _median(
        pixels,
        lambda r, g, b: min(r, g, b) > 105 and max(r, g, b) - min(r, g, b) < 30,
        (150, 154, 151),
    )
    dark = _median(pixels, lambda r, g, b: max(r, g, b) < 76, (48, 44, 39))
    bright = tuple(min(255, value + 8) for value in porcelain)
    colors = {
        "porcelain": porcelain,
        "inner": inner,
        "bright": bright,
        "steel": steel,
        "dark": dark,
    }

    for sprite_name in NAMES:
        sprite_values, sprite_image = source_art[sprite_name]
        _source_material(sprite_name, sprite_values, sprite_image, images, porcelain)
    canonical, materials = _canonical(images, colors)
    dx, dy = WALL_TANGENT_OFFSETS[expected_facing]
    mesh = canonical.transformed(FACING[expected_facing], dx=dx, dy=dy)
    source_key = PREFIX + name.rsplit("_", 1)[1] + "_source"
    mapped = _map_source_finish(mesh, expected_facing, source_key)
    if mapped.triangles() > 5000:
        raise ValueError("toilet model exceeds 5,000 triangles: " + name)
    return mapped, (
        "Source-mapped tankless low toilet with a closed tapered pedestal shell, "
        "raised annular rim, real recessed bowl floor, ceramic rear bridge and "
        "joined flush valve/lever/wall feed; "
        + expected_facing
        + " facing with source-derived wall-tangent anchor"
    )
