"""Physical Miku billiards tabletop from robin_decoration01_22."""

from __future__ import annotations

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_billiards_"
NAME = "robin_decoration01_22"
SURFACE_Z = (34.0 / 96.0) * 2.4494896
THICKNESS = 0.1295
SOURCE_XY_OFFSET = 0.10321225068912025
SOURCE_Z_OFFSET = 0.084272456
BALL_SOURCE_Z = 1.0588
BALL_RADIUS = 0.047

# The striped and solid rows follow the two diagonals in the isometric tile.
BALL_CENTERS = tuple(
    (
        58 + (col - row) * 7.0,
        148 + (col + row) * 3.25,
        "stripe" if row < 2 and (col, row) != (3, 0) else "solid",
    )
    for row in range(4)
    for col in range(4)
)


def _point(x, y, z):
    return (float(x), float(y), float(z))


def _restore_source(values, image):
    full = Image.new("RGBA", tuple(values[-2:]))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def _face(mesh, points, material, uv=None, normals=None):
    mesh.face(points, material, uv, normals)


def _quad(mesh, points, material, project_source=False):
    _face(mesh, points, material)


def _table_shell(mesh, materials, bounds, zbase, ztop, felt_z):
    x0, x1, y0, y1 = bounds
    inset_x, inset_y = 0.022, 0.022
    fx0, fx1 = x0 + inset_x, x1 - inset_x
    fy0, fy1 = y0 + inset_y, y1 - inset_y
    zstripe0, zstripe1 = ztop - 0.025, ztop - 0.008

    # One closed shell: full underside, four exterior walls, rail ring, well
    # walls, and a real felt floor at the bottom of the playing well.
    _quad(
        mesh,
        (
            _point(x0, y0, zbase),
            _point(x0, y1, zbase),
            _point(x1, y1, zbase),
            _point(x1, y0, zbase),
        ),
        materials["apron"],
    )
    wall_bands = (
        (zbase, zstripe0, materials["apron"]),
        (zstripe0, zstripe1, materials["teal"]),
        (zstripe1, ztop, materials["apron"]),
    )
    for za, zb, material in wall_bands:
        _quad(
            mesh,
            (
                _point(x0, y0, za),
                _point(x1, y0, za),
                _point(x1, y0, zb),
                _point(x0, y0, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x1, y0, za),
                _point(x1, y1, za),
                _point(x1, y1, zb),
                _point(x1, y0, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x1, y1, za),
                _point(x0, y1, za),
                _point(x0, y1, zb),
                _point(x1, y1, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x0, y1, za),
                _point(x0, y0, za),
                _point(x0, y0, zb),
                _point(x0, y1, zb),
            ),
            material,
        )

    # Top rail and cushion ring around a shallow, genuinely recessed playing bed.
    _quad(
        mesh,
        (
            _point(x0, y0, ztop),
            _point(x1, y0, ztop),
            _point(fx1, fy0, ztop),
            _point(fx0, fy0, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy0, ztop),
            _point(x1, y0, ztop),
            _point(x1, y1, ztop),
            _point(fx1, fy1, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy1, ztop),
            _point(fx1, fy1, ztop),
            _point(x1, y1, ztop),
            _point(x0, y1, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(x0, y0, ztop),
            _point(fx0, fy0, ztop),
            _point(fx0, fy1, ztop),
            _point(x0, y1, ztop),
        ),
        materials["rail"],
    )

    # Inner cushion faces point into the open well; the bed closes its bottom.
    _quad(
        mesh,
        (
            _point(fx0, fy0, ztop),
            _point(fx1, fy0, ztop),
            _point(fx1, fy0, felt_z),
            _point(fx0, fy0, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy0, ztop),
            _point(fx1, fy1, ztop),
            _point(fx1, fy1, felt_z),
            _point(fx1, fy0, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy1, ztop),
            _point(fx0, fy1, ztop),
            _point(fx0, fy1, felt_z),
            _point(fx1, fy1, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy1, ztop),
            _point(fx0, fy0, ztop),
            _point(fx0, fy0, felt_z),
            _point(fx0, fy1, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy0, felt_z),
            _point(fx1, fy0, felt_z),
            _point(fx1, fy1, felt_z),
            _point(fx0, fy1, felt_z),
        ),
        materials["felt"],
    )
    return (fx0, fx1, fy0, fy1)


def _sphere(
    mesh,
    center,
    radius,
    material,
    segments=8,
    rings=5,
):
    cx, cy, cz = center
    rows = []
    for row in range(1, rings):
        phi = -math.pi / 2 + row * math.pi / rings
        rows.append(
            [
                (
                    cx + radius * math.cos(phi) * math.cos(i * math.tau / segments),
                    cy + radius * math.cos(phi) * math.sin(i * math.tau / segments),
                    cz + radius * math.sin(phi),
                )
                for i in range(segments)
            ]
        )
    south, north = (cx, cy, cz - radius), (cx, cy, cz + radius)
    triangles = []
    for i in range(segments):
        j = (i + 1) % segments
        triangles.append((south, rows[0][j], rows[0][i]))
        triangles.append((rows[-1][i], rows[-1][j], north))
    for lower, upper in zip(rows, rows[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            triangles.append((lower[i], lower[j], upper[j]))
            triangles.append((lower[i], upper[j], upper[i]))

    for triangle in triangles:
        points = list(triangle)
        a = tuple(points[1][k] - points[0][k] for k in range(3))
        b = tuple(points[2][k] - points[0][k] for k in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        centroid = tuple(sum(point[k] for point in points) / 3 for k in range(3))
        if sum(normal[k] * (centroid[k] - (cx, cy, cz)[k]) for k in range(3)) < 0:
            points[1], points[2] = points[2], points[1]
            normal = tuple(-value for value in normal)
        vertex_normals = []
        for x, y, z in points:
            n = (
                (x - cx) / (radius * radius),
                (y - cy) / (radius * radius),
                (z - cz) / (radius * radius),
            )
            nlen = math.sqrt(sum(value * value for value in n))
            vertex_normals.append(tuple(value / nlen for value in n))
        uv = [
            (
                0.5 + 0.5 * (0.18 * n[0] + 0.45 * n[1] + 0.874 * n[2]),
                0.5 + 0.5 * (0.87 * n[0] + 0.32 * n[1] + 0.375 * n[2]),
            )
            for n in vertex_normals
        ]
        _face(mesh, points, material, uv, vertex_normals)


def _ball_position(px, py, source_z):
    d = (px - 64.0) / 64.0
    s = (py - 224.0 + 78.383666 * source_z) / 32.0
    x_source, y_source = (d + s) / 2, (s - d) / 2
    return (
        x_source - SOURCE_XY_OFFSET,
        y_source - SOURCE_XY_OFFSET,
        source_z - SOURCE_Z_OFFSET,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if props.get("CustomName") != "Miku Billiards" or props.get("Surface") != "34":
        raise ValueError("Unexpected Miku billiards source properties")
    full = _restore_source(values, image)
    materials = {
        role: PREFIX + role for role in ("apron", "teal", "rail", "cushion", "felt")
    }
    for role, start in {
        "apron": (44, 28),
        "teal": (14, 23),
        "rail": (40, 7),
        "cushion": (18, 9),
        "felt": (30, 3),
    }.items():
        field = Image.new("RGBA", (8, 4))
        for sx in range(8):
            for sy in range(4):
                dx = sx % 4
                dy = round(dx * (-0.5 if role == "apron" else 0.5))
                if role == "cushion":
                    dy = -round(dx * 0.5)
                pixel = image.getpixel(
                    (start[0] + dx, start[1] + dy + (sy // 2 if role == "apron" else 0))
                )
                assert pixel[3] == 255, (role, sx, sy, pixel)
                field.putpixel((sx, sy), pixel[:3] + (255,))
        images[materials[role]] = field
    x0, x1 = -0.14, 0.35961525
    y0, y1 = -0.05503725, 0.45
    zbase = SURFACE_Z
    ztop = zbase + THICKNESS
    felt_z = BALL_SOURCE_Z - SOURCE_Z_OFFSET - BALL_RADIUS
    bounds = (x0, x1, y0, y1)
    mesh = Mesh()
    field = _table_shell(mesh, materials, bounds, zbase, ztop, felt_z)

    for index, (px, py, style) in enumerate(BALL_CENTERS):
        radius = BALL_RADIUS
        source_z = felt_z + radius + SOURCE_Z_OFFSET
        x, y, _ = _ball_position(px, py, source_z)
        clearance = min(x - field[0], field[1] - x, y - field[2], field[3] - y)
        if clearance + 1e-6 < radius:
            raise ValueError(f"Ball {index} intersects an actual cushion wall")
        for other_index, (other_px, other_py, _) in enumerate(BALL_CENTERS[:index]):
            other_radius = BALL_RADIUS
            other_z = felt_z + other_radius + SOURCE_Z_OFFSET
            other_x, other_y, other_center_z = _ball_position(
                other_px, other_py, other_z
            )
            distance = math.dist(
                (x, y, felt_z + radius), (other_x, other_y, other_center_z)
            )
            if distance + 1e-6 < radius + other_radius:
                raise ValueError(f"Ball {index} intersects ball {other_index}")
        donor = [
            full.getpixel((round(px) + dx, round(py) + dy))[:3]
            for dx in range(-2, 3)
            for dy in range(-2, 3)
        ]
        pigments = [c for c in donor if not (c[1] > c[0] + 22 and c[2] > c[0] + 20)]
        color = max(pigments, key=lambda c: max(c) - min(c))
        if index == 3:
            color = max(donor, key=sum)
        elif index == 11:
            color = min(pigments, key=sum)
        ball_material = PREFIX + f"ball_{index:02d}"
        enamel = Image.new("RGBA", (32, 64))
        white = (217, 224, 225)
        for t in range(64):
            axis = abs((t + 0.5) / 32 - 1)
            mix = min(1, max(0, (axis - 0.46) / 0.12)) if style == "stripe" else 0
            for u in range(32):
                incidence = u / 31
                gain = 0.68 + 0.48 * incidence
                shine = 36 * incidence**12
                enamel.putpixel(
                    (u, t),
                    tuple(
                        min(255, round(gain * (v * (1 - mix) + w * mix) + shine))
                        for v, w in zip(color, white)
                    )
                    + (255,),
                )
        images[ball_material] = enamel
        _sphere(
            mesh,
            (x, y, felt_z + radius),
            radius,
            ball_material,
        )

    # Center the box on the felt of its actual Pub-BT table, inside the cushions.
    mesh = mesh.transformed(dx=-0.085, dy=-0.14, dz=0.832 - SURFACE_Z)
    description = (
        "Estate 39 Miku billiards: open ball storage tray, raised teal rim, "
        "source-sampled lining and casework and 16 individually "
        "supported round balls"
    )
    return mesh, description
