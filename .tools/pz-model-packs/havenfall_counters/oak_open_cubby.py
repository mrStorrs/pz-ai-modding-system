"""Source-shaped HavenFall wood counter with a physically open damaged cupboard."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "hfcount56_"
NAMES = {"HavenFall-conuters-01_56", "HavenFall-conuters-01_58"}
K = 78.383666
TILE_SCALE = math.sqrt(6.0)
DEFAULT_SURFACE = 34

# The S source top is a .8125 square. Its measured center is slightly outside
# the tile origin; swapping XY gives the measured E-facing center.
SIDE = 0.8125
CENTER_S = (0.015625, -0.109375)
X0 = CENTER_S[0] - SIDE / 2
X1 = CENTER_S[0] + SIDE / 2
Y0 = CENTER_S[1] - SIDE / 2
Y1 = CENTER_S[1] + SIDE / 2
BODY_INSET = 0.018
BODY_X0 = X0 + BODY_INSET
BODY_X1 = X1 - BODY_INSET
BODY_Y0 = Y0 + BODY_INSET
BODY_Y1 = Y1 - BODY_INSET
BODY_BOTTOM = 0.055
BODY_TOP = 0.790
TOP_Z = DEFAULT_SURFACE / 96.0 * TILE_SCALE
TOP_THICKNESS = 0.082
FACING_ANCHORS = {
    "E": (-0.0341796875, 0.0341796875),
    "S": (0.0185546875, -0.0185546875),
}


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _face(mesh, points, material, uv=None, outward=None):
    points = [tuple(p) for p in points]
    if outward is not None and sum(a * b for a, b in zip(_normal(points), outward)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _uv_box(points, axis_u, bounds_u, bounds_z):
    u0, u1 = bounds_u
    z0, z1 = bounds_z
    return [((p[axis_u] - u0) / (u1 - u0), (z1 - p[2]) / (z1 - z0)) for p in points]


def _box(
    mesh,
    bounds,
    materials,
    top_uv_bounds=None,
    front_uv_bounds=None,
    side_uv_bounds=None,
):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ("bottom", [a, d, c, b], (0, 0, -1), [(0, 0), (0, 1), (1, 1), (1, 0)]),
        ("top", [e, f, g, h], (0, 0, 1), None),
        ("back", [a, b, f, e], (0, -1, 0), None),
        ("front", [d, h, g, c], (0, 1, 0), None),
        ("left", [a, e, h, d], (-1, 0, 0), None),
        ("right", [b, c, g, f], (1, 0, 0), None),
    ]
    for side, points, outward, uv in faces:
        material = materials.get(side)
        if material is None:
            continue
        if side == "top" and top_uv_bounds:
            ux0, ux1, uy0, uy1 = top_uv_bounds
            uv = [
                ((p[0] - ux0) / (ux1 - ux0), (p[1] - uy0) / (uy1 - uy0)) for p in points
            ]
        elif side == "front" and front_uv_bounds:
            uv = _uv_box(
                points,
                0,
                (front_uv_bounds[0], front_uv_bounds[1]),
                (front_uv_bounds[2], front_uv_bounds[3]),
            )
        elif side in ("left", "right") and side_uv_bounds:
            uv = _uv_box(
                points,
                1,
                (side_uv_bounds[0], side_uv_bounds[1]),
                (side_uv_bounds[2], side_uv_bounds[3]),
            )
        elif uv is None:
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        _face(mesh, points, material, uv, outward)


def _project(x, y, z, facing):
    u = 64 + 64 * (x - y)
    if facing == "E":
        u = 128 - u
    v = 224 + 32 * (x + y) - K * z
    return u, v


def _median_color(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def _palette(image):
    pixels = [p for p in image.convert("RGBA").getdata() if p[3] >= 128]
    fallback = _median_color(
        [p for p in pixels if 35 <= sum(p[:3]) / 3 <= 120], (80, 67, 49)
    )
    dark = _median_color([p for p in pixels if sum(p[:3]) / 3 < 52], (35, 31, 27))
    bright = _median_color(
        [p for p in pixels if 90 <= sum(p[:3]) / 3 <= 175], (127, 107, 80)
    )
    return fallback, dark, bright


def _source_field(name, image, values, facing, field, bounds, size, project, fallback):
    key = PREFIX + f"{name.rsplit('_', 1)[1]}_{field}"
    src = image.convert("RGBA")
    ox, oy = values[4], values[5]
    tex = Image.new("RGBA", size, tuple(fallback) + (255,))
    pix = tex.load()
    for j in range(size[1]):
        for i in range(size[0]):
            u = (i + 0.5) / size[0]
            v = (j + 0.5) / size[1]
            x, y, z = project(bounds, u, v)
            su, sv = _project(x, y, z, facing)
            sx = math.floor(su - ox + 0.5)
            sy = math.floor(sv - oy + 0.5)
            if 0 <= sx < src.width and 0 <= sy < src.height:
                sample = src.getpixel((sx, sy))
                if sample[3] >= 128:
                    pix[i, j] = (*sample[:3], 255)
    return key, tex


def name_field(name, project):
    return project.__name__.replace("_point_", "")


def _top_point(bounds, u, v):
    x0, x1, y0, y1, z = bounds
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, z


def _front_point(bounds, u, v):
    x0, x1, y, z0, z1 = bounds
    return x0 + (x1 - x0) * u, y, z1 - (z1 - z0) * v


def _side_point(bounds, u, v):
    x, y0, y1, z0, z1 = bounds
    return x, y0 + (y1 - y0) * u, z1 - (z1 - z0) * v


def _sampled_material(
    images, name, source, values, facing, field, bounds, size, point, fallback
):
    key, texture = _source_field(
        name, source, values, facing, field, bounds, size, point, fallback
    )
    if key not in images:
        images[key] = texture
    return key


def _solid_material(images, name, key, color):
    name = PREFIX + f"{name.rsplit('_', 1)[1]}_{key}"
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def _ring_door(
    mesh, x0, x1, yfront, z0, z1, hole, frontmat, backmat, splintermat, full_bounds
):
    thickness = 0.032
    yback = yfront - thickness
    h = list(hole)
    center_x = sum(point[0] for point in h) / len(h)
    center_z = sum(point[1] for point in h) / len(h)
    perimeter = []
    for x, z in h:
        dx, dz = x - center_x, z - center_z
        candidates = []
        if dx > 1e-9:
            candidates.append((x1 - center_x) / dx)
        elif dx < -1e-9:
            candidates.append((x0 - center_x) / dx)
        if dz > 1e-9:
            candidates.append((z1 - center_z) / dz)
        elif dz < -1e-9:
            candidates.append((z0 - center_z) / dz)
        scale = min(q for q in candidates if q > 0)
        perimeter.append((center_x + dx * scale, center_z + dz * scale))
    fx0, fx1, fz0, fz1 = full_bounds

    def uv(point):
        return ((point[0] - fx0) / (fx1 - fx0), (fz1 - point[1]) / (fz1 - fz0))

    outer_center = ((x0 + x1) / 2, (z0 + z1) / 2)
    for i in range(len(h)):
        a, b = perimeter[i], perimeter[(i + 1) % len(h)]
        hi, hj = h[i], h[(i + 1) % len(h)]
        front_region = [
            (a[0], yfront, a[1]),
            (b[0], yfront, b[1]),
            (hj[0], yfront, hj[1]),
            (hi[0], yfront, hi[1]),
        ]
        _face(mesh, front_region, frontmat, [uv(a), uv(b), uv(hj), uv(hi)], (0, 1, 0))
        back_region = [
            (a[0], yback, a[1]),
            (b[0], yback, b[1]),
            (hj[0], yback, hj[1]),
            (hi[0], yback, hi[1]),
        ]
        _face(
            mesh,
            list(reversed(back_region)),
            backmat,
            [uv(hi), uv(hj), uv(b), uv(a)],
            (0, -1, 0),
        )

        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        outward = (mid[0] - outer_center[0], 0, mid[1] - outer_center[1])
        outer_side = [
            (a[0], yfront, a[1]),
            (b[0], yfront, b[1]),
            (b[0], yback, b[1]),
            (a[0], yback, a[1]),
        ]
        _face(mesh, outer_side, backmat, [(0, 0), (1, 0), (1, 1), (0, 1)], outward)

        hole_mid = ((hi[0] + hj[0]) / 2, (hi[1] + hj[1]) / 2)
        inward = (center_x - hole_mid[0], 0, center_z - hole_mid[1])
        hole_side = [
            (hi[0], yfront, hi[1]),
            (hj[0], yfront, hj[1]),
            (hj[0], yback, hj[1]),
            (hi[0], yback, hi[1]),
        ]
        _face(mesh, hole_side, splintermat, [(0, 0), (1, 0), (1, 1), (0, 1)], inward)


def _round_knob(mesh, x, y, z, material):
    mesh.ellipsoid(x, y, z, 0.017, 0.010, 0.017, material, sides=10, rings=4)


def _orient(mesh, facing):
    if facing != "E":
        return mesh
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [(y, x, z) for x, y, z in reversed(points)], material, list(reversed(uv))
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") not in ("S", "E") or props.get("Surface") != "34":
        raise ValueError(f"Unexpected counter facing or surface metadata: {name}")

    facing = props["Facing"]
    surface_z = float(props["Surface"]) / 96.0 * TILE_SCALE
    top_bounds = (X0, X1, Y0, Y1, surface_z)
    front_bounds = (BODY_X0, BODY_X1, BODY_Y1 + 0.018, BODY_BOTTOM, BODY_TOP)
    side_bounds = (BODY_X1, BODY_Y0, BODY_Y1, BODY_BOTTOM, BODY_TOP)
    base_color, dark_color, bright_color = _palette(image)
    topmat = _sampled_material(
        images,
        name,
        image,
        values,
        facing,
        "top",
        top_bounds,
        (104, 56),
        _top_point,
        base_color,
    )
    frontmat = _sampled_material(
        images,
        name,
        image,
        values,
        facing,
        "front",
        front_bounds,
        (48, 52),
        _front_point,
        base_color,
    )
    sidemat = _sampled_material(
        images,
        name,
        image,
        values,
        facing,
        "side",
        side_bounds,
        (48, 52),
        _side_point,
        base_color,
    )
    plinth_front_bounds = (BODY_X0, BODY_X1, BODY_Y1 + 0.018, 0.0, 0.058)
    plinthmat = _sampled_material(
        images,
        name,
        image,
        values,
        facing,
        "plinth",
        plinth_front_bounds,
        (48, 8),
        _front_point,
        base_color,
    )
    edge = _solid_material(
        images, name, "edge", tuple(max(0, int(c * 0.72)) for c in base_color)
    )
    trim = _solid_material(
        images, name, "trim", tuple(max(0, int(c * 0.55)) for c in base_color)
    )
    interior = _solid_material(images, name, "interior", dark_color)
    # The missing board edge exposes dark broken wood; pale pixels belong to
    # the loose clutter at the bottom of the opening, not a continuous rim.
    splinter_color = tuple(max(0, int(c * 0.48)) for c in base_color)
    splinter = _solid_material(images, name, "splinter", splinter_color)
    hardware = _solid_material(
        images, name, "hardware", tuple(max(0, int(c * 0.60)) for c in dark_color)
    )
    clutter = _solid_material(
        images,
        name,
        "clutter",
        tuple(max(0, min(255, int(c * 0.90 + 14))) for c in bright_color),
    )

    mesh = Mesh()
    body_x0, body_x1 = BODY_X0, BODY_X1
    body_y0, body_y1 = BODY_Y0, BODY_Y1
    z0, z1 = BODY_BOTTOM, BODY_TOP
    mid = (body_x0 + body_x1) / 2

    # The continuous bottom plinth bears on the floor at local z=0.
    _box(
        mesh,
        (body_x0, body_x1, body_y0, body_y1, 0.0, 0.058),
        {
            "top": edge,
            "bottom": trim,
            "front": plinthmat,
            "back": edge,
            "left": edge,
            "right": edge,
        },
    )

    # Open carcass: closed finite side, back, floor, and underside boards leave the
    # damaged door opening connected to a real interior cavity.
    side_t = 0.035
    _box(
        mesh,
        (body_x0, body_x0 + side_t, body_y0, body_y1 - 0.002, z0, z1),
        {
            "left": sidemat,
            "right": interior,
            "front": edge,
            "back": edge,
            "top": interior,
            "bottom": interior,
        },
        side_uv_bounds=(body_y0, body_y1, z0, z1),
    )
    _box(
        mesh,
        (body_x1 - side_t, body_x1, body_y0, body_y1 - 0.002, z0, z1),
        {
            "right": sidemat,
            "left": interior,
            "front": edge,
            "back": edge,
            "top": interior,
            "bottom": interior,
        },
        side_uv_bounds=(body_y0, body_y1, z0, z1),
    )
    back_y0, back_y1 = body_y0 + 0.002, body_y0 + 0.037
    _box(
        mesh,
        (body_x0 + side_t - 0.002, body_x1 - side_t + 0.002, back_y0, back_y1, z0, z1),
        {
            "back": sidemat,
            "front": interior,
            "left": interior,
            "right": interior,
            "top": interior,
            "bottom": interior,
        },
        side_uv_bounds=(body_y0, body_y1, z0, z1),
    )
    floor_y0, floor_y1 = body_y0 + 0.02, body_y1 - 0.02
    _box(
        mesh,
        (
            body_x0 + side_t - 0.002,
            body_x1 - side_t + 0.002,
            floor_y0,
            floor_y1,
            z0 - 0.002,
            z0 + 0.045,
        ),
        {
            "top": interior,
            "bottom": interior,
            "front": edge,
            "back": edge,
            "left": interior,
            "right": interior,
        },
    )
    _box(
        mesh,
        (
            body_x0 + side_t - 0.002,
            body_x1 - side_t + 0.002,
            body_y0 + 0.02,
            body_y1 - 0.02,
            z1 - 0.045,
            z1 + 0.002,
        ),
        {
            "top": interior,
            "bottom": interior,
            "front": edge,
            "back": edge,
            "left": interior,
            "right": interior,
        },
    )

    # Front rails and stiles frame two doors while keeping the broken opening real.
    front_y = body_y1 + 0.012
    door_low, door_high = z0 + 0.065, z1 - 0.075
    panel_low, panel_high = door_low - 0.002, door_high + 0.002
    stile = 0.035
    _box(
        mesh,
        (body_x0, body_x1, body_y1 - 0.020, front_y, z1 - 0.075, z1),
        {
            "front": frontmat,
            "back": edge,
            "top": edge,
            "bottom": edge,
            "left": edge,
            "right": edge,
        },
        front_uv_bounds=(BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP),
    )
    _box(
        mesh,
        (body_x0, body_x1, body_y1 - 0.020, front_y, z0, door_low),
        {
            "front": frontmat,
            "back": edge,
            "top": edge,
            "bottom": edge,
            "left": edge,
            "right": edge,
        },
        front_uv_bounds=(BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP),
    )
    _box(
        mesh,
        (body_x0, body_x0 + stile, body_y1 - 0.020, front_y, panel_low, panel_high),
        {
            "front": frontmat,
            "back": edge,
            "left": edge,
            "right": edge,
            "top": edge,
            "bottom": edge,
        },
        front_uv_bounds=(BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP),
    )
    _box(
        mesh,
        (body_x1 - stile, body_x1, body_y1 - 0.020, front_y, panel_low, panel_high),
        {
            "front": frontmat,
            "back": edge,
            "left": edge,
            "right": edge,
            "top": edge,
            "bottom": edge,
        },
        front_uv_bounds=(BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP),
    )
    center_gap = 0.018
    _box(
        mesh,
        (
            mid - center_gap / 2,
            mid + center_gap / 2,
            body_y1 - 0.020,
            front_y,
            panel_low,
            panel_high,
        ),
        {
            "front": frontmat,
            "back": edge,
            "left": edge,
            "right": edge,
            "top": edge,
            "bottom": edge,
        },
        front_uv_bounds=(BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP),
    )

    door_yfront = front_y + 0.006
    door_yback = body_y1 - 0.028
    broken_x0, broken_x1 = body_x0 + stile - 0.002, mid - center_gap / 2 + 0.002
    intact_x0, intact_x1 = mid + center_gap / 2 - 0.002, body_x1 - stile + 0.002
    door_uv_bounds = (BODY_X0, BODY_X1, BODY_BOTTOM, BODY_TOP)

    _box(
        mesh,
        (intact_x0, intact_x1, door_yback, door_yfront, panel_low, panel_high),
        {
            "front": frontmat,
            "back": interior,
            "left": edge,
            "right": edge,
            "top": edge,
            "bottom": edge,
        },
        front_uv_bounds=door_uv_bounds,
    )

    # A ragged cut through the low-x door opens to the cabinet and shelf clutter.
    hx0, hx1 = broken_x0 + 0.038, broken_x1 - 0.006
    hz0, hz1 = 0.205, 0.485
    hole = [
        (hx0 + 0.018, hz1 - 0.020),
        (hx0 + 0.090, hz1),
        (hx1 - 0.030, hz1 - 0.045),
        (hx1, (hz0 + hz1) / 2 + 0.025),
        (hx1 - 0.025, hz0 + 0.050),
        ((hx0 + hx1) / 2 + 0.030, hz0),
        (hx0 + 0.035, hz0 + 0.018),
        (hx0, (hz0 + hz1) / 2 - 0.030),
    ]
    _ring_door(
        mesh,
        broken_x0,
        broken_x1,
        door_yfront,
        panel_low,
        panel_high,
        hole,
        frontmat,
        interior,
        splinter,
        door_uv_bounds,
    )

    # The source has one small dark round knob on the intact door.
    knob_y = door_yfront + 0.005
    knob_z = door_high - 0.115
    _round_knob(mesh, (intact_x0 + intact_x1) / 2 - 0.030, knob_y, knob_z, hardware)

    # A low interior board and three restrained pale clutter forms match the source
    # pixels visible along the lower edge of the broken opening.
    _box(
        mesh,
        (
            broken_x0 + 0.025,
            broken_x1 - 0.020,
            body_y0 + 0.11,
            body_y1 - 0.09,
            z0 + 0.045,
            z0 + 0.080,
        ),
        {
            "top": edge,
            "bottom": interior,
            "front": interior,
            "back": interior,
            "left": interior,
            "right": interior,
        },
    )
    for x, width, height, depth in (
        (hx0 + 0.015, 0.075, 0.042, 0.080),
        (hx0 + 0.090, 0.082, 0.055, 0.105),
        (hx0 + 0.171, 0.066, 0.035, 0.074),
    ):
        # The boxes rest on the interior floor; they are source-supported clutter,
        # not a claimed identifiable item type.
        _box(
            mesh,
            (
                x,
                x + width,
                body_y0 + 0.14,
                body_y0 + 0.14 + depth,
                z0 + 0.078,
                z0 + 0.078 + height,
            ),
            {
                "top": clutter,
                "bottom": interior,
                "front": clutter,
                "back": clutter,
                "left": clutter,
                "right": clutter,
            },
        )

    # Source-calibrated wood worktop with a thick fascia and a true surface at34.
    _box(
        mesh,
        (X0, X1, Y0, Y1, TOP_Z - TOP_THICKNESS, TOP_Z),
        {
            "top": topmat,
            "bottom": interior,
            "front": edge,
            "back": edge,
            "left": edge,
            "right": edge,
        },
        top_uv_bounds=(X0, X1, Y0, Y1),
    )

    mesh = _orient(mesh, facing)
    # The two source canvases place their matching physical top differently;
    # these zero-sum offsets fit their pixel anchors without lifting the floor.
    mesh = mesh.transformed(dx=FACING_ANCHORS[facing][0], dy=FACING_ANCHORS[facing][1])
    return mesh, (
        f"HavenFall counter {facing}; source-sampled plank carcass and top, two front doors, "
        "one jagged open break, real dark cupboard cavity, low clutter and one round knob"
    )
