"""Source-faithful arcade cabinets for HavenFall's electronic-game tiles."""

import math
from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_arcade104_"
NAMES = {f"HavenFall-decorate-01_{i}" for i in (104, 105, 106, 107, 110)}
PROJECTION = (64.0, 224.0, 64.0, 32.0, 78.383666)


def _material(images, key, rgb):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return name


def _source_canvas(name, values, image, images):
    key = PREFIX + name.rsplit("_", 1)[1] + "_source"
    if key not in images:
        canvas = Image.new("RGBA", (values[6], values[7]), (34, 36, 38, 255))
        canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
        canvas.putalpha(255)
        images[key] = canvas
    return key


def _source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return max(0.0, min(1.0, u / 127.0)), max(0.0, min(1.0, v / 255.0))


def _paint_visible_faces(mesh, start, source):
    for index in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[index]
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if normal[0] > 1e-8 or normal[1] > 1e-8 or normal[2] > 1e-8:
            mesh.faces[index] = (points, source, [_source_uv(p) for p in points])


def _photo_box(mesh, bounds, source, color):
    start = len(mesh.faces)
    mesh.box(*bounds, color)
    _paint_visible_faces(mesh, start, source)


def _mapped_box(mesh, bounds, source):
    start = len(mesh.faces)
    mesh.box(*bounds, source)
    for index in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[index]
        mesh.faces[index] = (points, source, [_source_uv(p) for p in points])


def _tapered_source_case(mesh, lower, upper, z0, z1, source):
    lx0, lx1, ly0, ly1 = lower
    ux0, ux1, uy0, uy1 = upper
    low = [(lx0, ly0, z0), (lx1, ly0, z0), (lx1, ly1, z0), (lx0, ly1, z0)]
    high = [(ux0, uy0, z1), (ux1, uy0, z1), (ux1, uy1, z1), (ux0, uy1, z1)]
    faces = [
        list(reversed(low)),
        high,
        [low[0], low[1], high[1], high[0]],
        [low[1], low[2], high[2], high[1]],
        [low[2], low[3], high[3], high[2]],
        [low[3], low[0], high[0], high[3]],
    ]
    for points in faces:
        mesh.face(points, source, [_source_uv(point) for point in points])


def _stripe(mesh, x0, x1, y0, y1, z0, z1, color):
    mesh.box(x0, x1, y0, y1, z0, z1, color)


def _wheel_ring(mesh, x, y, z, radius, tube, material, sides=16, tube_sides=6):
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        row = []
        for j in range(tube_sides):
            phi = j * math.tau / tube_sides
            ring_radius = radius + tube * math.cos(phi)
            row.append(
                (
                    x + ring_radius * math.cos(theta),
                    y + tube * math.sin(phi),
                    z + ring_radius * math.sin(theta),
                )
            )
        rows.append(row)
    for i in range(sides):
        for j in range(tube_sides):
            ni, nj = (i + 1) % sides, (j + 1) % tube_sides
            mesh.face([rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]], material)


def _swap_xy(mesh):
    reflected = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        reflected.face(
            [(point[1], point[0], point[2]) for point in reversed(points)],
            material,
            list(reversed(uv)),
            [(normal[1], normal[0], normal[2]) for normal in reversed(normals)]
            if normals is not None
            else None,
        )
    return reflected


def _cabinet(name, props, values, image, images):
    mesh = Mesh()
    index = int(name.rsplit("_", 1)[1])
    source = _source_canvas(name, values, image, images)
    black = _material(images, "rubber_black", (18, 20, 21))
    dark = _material(images, "recess", (31, 34, 34))
    metal = _material(images, "steel", (104, 111, 109))
    white = _material(images, "ivory", (198, 198, 185))
    cyan = _material(images, "cyan_trim", (38, 174, 207))

    # Each source cell owns one complete cabinet section; the runtime adds the
    # SpriteGridPos translation to join the paired racing cabinets.
    centers = {
        104: (0.057, -0.043),
        105: (0.060, 0.052),
        106: (0.052, 0.060),
        107: (-0.065, 0.029),
        110: (0.023, 0.086),
    }
    cx, cy = centers[index]
    half_x = 0.477 if index == 110 else (0.34 if index in (105, 106) else 0.39)
    half_y = 0.383 if index == 110 else (0.453 if index in (105, 106) else 0.39)
    x0, x1 = cx - half_x, cx + half_x
    y0, y1 = cy - half_y, cy + half_y
    if index == 110:
        red = _material(images, "red_enamel", (149, 32, 27))
        maroon = _material(images, "maroon", (82, 24, 27))
        # The fighting cabinet's broad screen is on its +X face; its narrow
        # side and stretched footprint follow the recovered source perspective.
        # The cabinet side narrows below the display toward its floor supports;
        # a tapered solid keeps the broad screen housing separate from the
        # slimmer control/seat junction shown by the source silhouette.
        _tapered_source_case(
            mesh,
            (x0 + 0.23, x1 - 0.27, y0 + 0.40, y1 + 0.01),
            (x0, x1, max(y0, 0.08), y1),
            0.0,
            1.88,
            source,
        )
        front = x1
        screen_y0 = max(y0 + 0.075, 0.08)
        screen_y1 = y1 - 0.055
        mesh.box(
            front - 0.035,
            front + 0.02,
            screen_y0 - 0.02,
            screen_y1 + 0.02,
            0.73,
            1.70,
            red,
        )
        mesh.box(
            front - 0.02,
            front + 0.023,
            screen_y0 + 0.035,
            screen_y1 - 0.035,
            0.80,
            1.60,
            maroon,
        )
        _mapped_box(
            mesh,
            (
                front + 0.019,
                front + 0.029,
                screen_y0 + 0.055,
                screen_y1 - 0.055,
                0.85,
                1.55,
            ),
            source,
        )
        marquee_y0, marquee_y1 = screen_y0 + 0.03, screen_y1 - 0.03
        mesh.box(
            front - 0.035, front + 0.025, marquee_y0, marquee_y1, 1.93, 2.26, black
        )
        _mapped_box(
            mesh,
            (
                front + 0.02,
                front + 0.03,
                marquee_y0 + 0.02,
                marquee_y1 - 0.02,
                1.97,
                2.22,
            ),
            source,
        )
        for start_y, end_y, top_z in (
            (marquee_y0 + 0.04, marquee_y0 + 0.14, 2.57),
            (marquee_y0 + 0.15, marquee_y0 + 0.25, 2.72),
            (marquee_y0 + 0.26, marquee_y0 + 0.36, 2.61),
        ):
            _mapped_box(
                mesh,
                (front + 0.02, front + 0.03, start_y, end_y, 2.22, top_z),
                source,
            )
        for support_y in (marquee_y0 + 0.09, marquee_y0 + 0.20, marquee_y0 + 0.31):
            mesh.box(
                front - 0.05,
                front + 0.01,
                support_y - 0.035,
                support_y + 0.035,
                1.86,
                1.98,
                red,
            )
        # The neighboring grid section owns the control/seat assembly. This
        # display section keeps only four short grounded carcass feet.
        foot_x0, foot_x1 = x0 + 0.25, x1 - 0.32
        foot_y0, foot_y1 = y0 + 0.43, y1 - 0.08
        for x in (foot_x0 + 0.01, foot_x1 - 0.05):
            for y in (foot_y0 + 0.02, foot_y1 - 0.06):
                mesh.box(x, x + 0.04, y, y + 0.04, 0.0, 0.10, metal)
        return (
            mesh,
            "Red upright fighting-game display section with a recessed screen, peaked marquee, tapered housing and grounded feet; the adjacent grid cell owns the control and seat assembly",
        )

    blue = _material(images, "arcade_blue", (27, 77, 153))
    white_blue = _material(images, "blue_white", (62, 142, 205))
    # Broad, floor-bearing lower housing and raised black monitor hood.
    roof = 1.636 if index in (104, 107) else 1.43
    if index in (105, 106):
        # The facing side references expose the printed side panel and top,
        # while the adjacent front is a deep open bay. Build those surfaces as
        # separate finite carcass walls instead of filling the observed void.
        _photo_box(mesh, (x0, x1, y0, y1, roof - 0.13, roof - 0.07), source, blue)
        _photo_box(mesh, (x1 - 0.055, x1, y0, y1, 0.0, roof - 0.08), source, blue)
    else:
        _photo_box(mesh, (x0, x1, y0, y1, 0.0, roof - 0.08), source, blue)
    if index not in (105, 106):
        mesh.box(x0 + 0.035, x1 - 0.035, y0 - 0.035, y1 + 0.025, 0.0, 0.085, black)
    if index in (104, 107):
        front = y0
        # Rounded hood silhouette is approximated by overlapping closed profile
        # volumes rather than a camera-facing image slab.
        mesh.box(
            x0 + 0.045,
            x1 - 0.045,
            y0 + 0.01,
            y1 - 0.015,
            roof - 0.08,
            roof + 0.02,
            black,
        )
        mesh.box(
            x0 + 0.025,
            x1 - 0.025,
            front - 0.005,
            front + 0.065,
            0.74,
            roof - 0.31,
            black,
        )
        mesh.box(
            x0 + 0.015,
            x0 + 0.065,
            front - 0.018,
            front + 0.075,
            0.70,
            roof - 0.31,
            white,
        )
        mesh.box(
            x1 - 0.065,
            x1 - 0.015,
            front - 0.018,
            front + 0.075,
            0.70,
            roof - 0.31,
            white,
        )
        # Dual steering controls are individually mounted to the inset front.
        for x in (cx - 0.16, cx + 0.16):
            mesh.segment(
                (x, front + 0.035, 0.63), (x, front - 0.075, 0.63), 0.018, metal, 8
            )
            _wheel_ring(mesh, x, front - 0.082, 0.64, 0.075, 0.012, black)
            mesh.ellipsoid(x, front - 0.082, 0.64, 0.020, 0.018, 0.018, metal, 8, 4)
            for angle in (0, 2.0943951, 4.1887902):
                mesh.segment(
                    (
                        x + 0.016 * math.cos(angle),
                        front - 0.082,
                        0.64 + 0.016 * math.sin(angle),
                    ),
                    (
                        x + 0.075 * math.cos(angle),
                        front - 0.082,
                        0.64 + 0.075 * math.sin(angle),
                    ),
                    0.005,
                    metal,
                    6,
                )
        mesh.box(
            x0 + 0.10, x1 - 0.10, front - 0.12, front - 0.065, 0.25, roof - 1.01, dark
        )
    else:
        # Linked side cabinet: black top, open-looking service recess and trim.
        mesh.box(
            x0 + 0.025,
            x1 - 0.025,
            y0 + 0.015,
            y1 - 0.015,
            roof - 0.08,
            roof + 0.02,
            black,
        )
        for z in (0.16, 0.75, roof - 0.10):
            _stripe(
                mesh, x0 + 0.03, x1 - 0.03, y0 - 0.025, y0 + 0.005, z, z + 0.02, white
            )
        # The racing figures and diagonal stripes are printed on the broad
        # side sheet; keep them on that physical side rather than camera-smearing
        # the detail across the rear and top surfaces.
        art_key = PREFIX + str(index) + "_side_print"
        if art_key not in images:
            bounds = (49, 98, 117, 252) if index == 105 else (11, 98, 79, 252)
            art = images[source].crop(bounds)
            art.putalpha(255)
            images[art_key] = art
        print_mat = art_key
        start = len(mesh.faces)
        mesh.box(
            x1 - 0.002, x1 + 0.003, y0 + 0.015, y1 - 0.015, 0.08, roof - 0.03, blue
        )
        # Mesh.box's final face is its outward +X panel.
        points = mesh.faces[start + 5][0]
        mesh.faces[start + 5] = (
            points,
            print_mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    # A concealed structural tongue bridges the real single-cell seam. It is
    # assigned once, to the leading section, so no cell receives duplicate mesh.
    if index == 105:
        mesh.box(x1 - 0.045, x1 - 0.005, y1 - 0.005, y1 + 0.070, 0.0, 0.070, dark)
    elif index == 106:
        mesh.box(x1 - 0.045, x1 - 0.005, y1 - 0.005, y1 + 0.070, 0.0, 0.070, dark)
    # Edge guards belong at the sides of the printed wall. A full-height
    # sheet at x1 would cover the source-mapped panel when viewed from +X.
    if index in (105, 106):
        for edge_y in (y0 - 0.015, y1 - 0.005):
            mesh.box(
                x1 - 0.004, x1 + 0.012, edge_y, edge_y + 0.020, 0.06, roof - 0.02, cyan
            )
    else:
        for x in (x0 - 0.005, x1 - 0.015):
            mesh.box(x, x + 0.020, y0 - 0.015, y0 + 0.015, 0.06, 1.40, cyan)
        for z in (0.10, 0.14, 0.71):
            mesh.box(x0, x1, y0 - 0.015, y0 + 0.015, z, z + 0.012, white_blue)
    if index == 106:
        mesh = _swap_xy(mesh)
    return (
        mesh,
        "Two-cell racing arcade cabinet section with an open front bay, source-painted side housing, black upper hood, physical bezel and supported twin steering controls",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if source_art is None:
        source_art = {name: (values, image)}
    mesh, description = _cabinet(name, props, values, image, images)
    return mesh, "HavenFall arcade: " + description
