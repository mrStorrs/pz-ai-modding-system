"""Measured closed HavenFall military wooden crate with recessed end grips."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "hf_storage02_33_"
NAMES = {f"HavenFall-Storage-02_{i}" for i in range(33, 37)}
K = 78.383666
EXPOSURE = 1.17
CAMERA = (0.6123724357, 0.6123724357, 0.5)
CANONICAL_TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}
SOURCE_OFFSETS = {
    "S": (0.046875, 0.046875),
    "E": (0.046875, 0.046875),
    "N": (0.0625, 0.09375),
    "W": (0.09375, 0.0625),
}
HALF_EXTENTS = (0.405, 0.275)
CLEAT_TOP = 0.406
SOURCE = {
    "HavenFall-Storage-02_33": (
        [0, 921, 88, 76, 25, 170, 128, 256],
        "58a49a2e1085d87056495eca7253cc482249979bf933a719748ca9a52e03c478",
        "S",
    ),
    "HavenFall-Storage-02_34": (
        [93, 889, 88, 76, 15, 170, 128, 256],
        "6605626c9dfee88d0966e48eba34b5f0fd1c9636cf9d4711c470d3395304315b",
        "E",
    ),
    "HavenFall-Storage-02_35": (
        [279, 677, 88, 76, 13, 177, 128, 256],
        "6de6dcc7fbab8d9be08cd1fdacf51ec64224b9a6cd1598a4969589018a36b3c3",
        "N",
    ),
    "HavenFall-Storage-02_36": (
        [279, 755, 88, 76, 27, 177, 128, 256],
        "403e349b3e1a6936e95129915a9d07ddbbf254723ddbd3a5c393683775087e14",
        "W",
    ),
}
PROPERTIES = {
    "BlocksPlacement": "",
    "ContainerCapacity": "100",
    "ContainerPosition": "Low",
    "CustomName": "box",
    "GroupName": "ESHF_milwooden01",
    "IsLow": "",
    "IsMoveAble": "",
    "IsStackable": "",
    "IsTable": "",
    "PickUpWeight": "20",
    "Surface": "14",
    "container": "crate",
    "solidtrans": "",
}


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        return
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _oriented_face(mesh, points, material, desired):
    a = tuple(points[1][j] - points[0][j] for j in range(3))
    b = tuple(points[2][j] - points[0][j] for j in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(normal[j] * desired[j] for j in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _end_shell(mesh, cx, cy, side, hx, hy, body_top, material):
    y0, y1 = cy - hy - 0.012, cy + hy + 0.012
    z0, z1 = 0.045, body_top
    ay0, ay1 = cy - 0.082, cy + 0.082
    az0, az1 = 0.205, 0.258
    front_x = cx + side * (hx - 0.010)
    rear_x = cx + side * (hx - 0.032)
    for x, normal_x in ((front_x, side), (rear_x, -side)):
        ys = (y0, ay0, ay1, y1)
        zs = (z0, az0, az1, z1)
        for row in range(3):
            for column in range(3):
                if row == column == 1:
                    continue
                ya, yb = ys[column], ys[column + 1]
                za, zb = zs[row], zs[row + 1]
                _oriented_face(
                    mesh,
                    [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)],
                    material,
                    (normal_x, 0, 0),
                )

    # Outer perimeter closes the end panel thickness; the inner reveals form a deep blind grip.
    for ya, yb, normal_y in ((y0, y0, -1), (y1, y1, 1)):
        for za, zb in ((z0, az0), (az0, az1), (az1, z1)):
            _oriented_face(
                mesh,
                [
                    (front_x, ya, za),
                    (front_x, ya, zb),
                    (rear_x, yb, zb),
                    (rear_x, yb, za),
                ],
                material,
                (0, normal_y, 0),
            )
    for za, normal_z in ((z0, -1), (z1, 1)):
        for ya, yb in ((y0, ay0), (ay0, ay1), (ay1, y1)):
            _oriented_face(
                mesh,
                [
                    (front_x, ya, za),
                    (rear_x, ya, za),
                    (rear_x, yb, za),
                    (front_x, yb, za),
                ],
                material,
                (0, 0, normal_z),
            )

    _oriented_face(
        mesh,
        [
            (front_x, ay0, az0),
            (front_x, ay0, az1),
            (rear_x, ay0, az1),
            (rear_x, ay0, az0),
        ],
        material,
        (0, 1, 0),
    )
    _oriented_face(
        mesh,
        [
            (front_x, ay1, az0),
            (rear_x, ay1, az0),
            (rear_x, ay1, az1),
            (front_x, ay1, az1),
        ],
        material,
        (0, -1, 0),
    )
    _oriented_face(
        mesh,
        [
            (front_x, ay0, az0),
            (rear_x, ay0, az0),
            (rear_x, ay1, az0),
            (front_x, ay1, az0),
        ],
        material,
        (0, 0, 1),
    )
    _oriented_face(
        mesh,
        [
            (front_x, ay0, az1),
            (front_x, ay1, az1),
            (rear_x, ay1, az1),
            (rear_x, ay0, az1),
        ],
        material,
        (0, 0, -1),
    )


def _wrap_band(mesh, xcenter, half_width, y0, y1, z0, z1, thickness, material):
    outer = ((y0, z0), (y1, z0), (y1, z1), (y0, z1))
    inner = (
        (y0 + thickness, z0 + thickness),
        (y1 - thickness, z0 + thickness),
        (y1 - thickness, z1 - thickness),
        (y0 + thickness, z1 - thickness),
    )
    x0, x1 = xcenter - half_width, xcenter + half_width
    center_y, center_z = (y0 + y1) / 2, (z0 + z1) / 2
    for i in range(4):
        j = (i + 1) % 4
        ya, za = outer[i]
        yb, zb = outer[j]
        desired = ((ya + yb) / 2 - center_y, (za + zb) / 2 - center_z)
        _oriented_face(
            mesh,
            [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)],
            material,
            (0, desired[0], desired[1]),
        )
        ia, iza = inner[i]
        ib, izb = inner[j]
        desired_in = (center_y - (ia + ib) / 2, center_z - (iza + izb) / 2)
        _oriented_face(
            mesh,
            [(x0, ia, iza), (x1, ia, iza), (x1, ib, izb), (x0, ib, izb)],
            material,
            (0, desired_in[0], desired_in[1]),
        )
        outer_a, outer_b = (x0, ya, za), (x0, yb, zb)
        inner_a, inner_b = (x0, ia, iza), (x0, ib, izb)
        _oriented_face(mesh, [outer_a, outer_b, inner_b, inner_a], material, (-1, 0, 0))
        _oriented_face(
            mesh,
            [(x1, ya, za), (x1, yb, zb), (x1, ib, izb), (x1, ia, iza)],
            material,
            (1, 0, 0),
        )


def _profile_materials(image, images, name):
    rgb = [p for p in image.convert("RGBA").getdata() if p[3] >= 128]
    wood = [p for p in rgb if min(p[:3]) > 95 and max(p[:3]) - min(p[:3]) < 125]
    dark = [p for p in rgb if max(p[:3]) < 105]
    if not wood or not dark:
        raise ValueError("Source did not retain crate wood and dark hardware samples")
    wood_rgb = tuple(round(sum(p[i] for p in wood) / len(wood)) for i in range(3))
    dark_rgb = tuple(round(sum(p[i] for p in dark) / len(dark)) for i in range(3))
    wood_image = Image.new("RGBA", (16, 16), wood_rgb + (255,))
    metal_image = Image.new("RGBA", (16, 16), dark_rgb + (255,))
    images[PREFIX + name + "_woodback"] = wood_image
    images[PREFIX + name + "_metalback"] = metal_image

    return wood_rgb


def _source_projections(images, source_art):
    for name, (values, image) in source_art.items():
        if name not in SOURCE:
            continue
        pixels = [p for p in image.convert("RGBA").getdata() if p[3] >= 128]
        wood = [p for p in pixels if min(p[:3]) > 95 and max(p[:3]) - min(p[:3]) < 125]
        if not wood:
            raise ValueError(f"No opaque wood backing for {name}")
        rgb = tuple(round(sum(p[i] for p in wood) / len(wood)) for i in range(3))
        paper = Image.new("RGBA", image.size, rgb + (255,))
        paper.alpha_composite(image.convert("RGBA"))
        channels = [
            channel.point(lambda value: min(255, round(value * EXPOSURE)))
            for channel in paper.split()[:3]
        ]
        paper = Image.merge("RGBA", (*channels, paper.getchannel("A")))
        images[PREFIX + name + "_source_projection"] = paper


def _build_canonical(mesh, name, images):
    cx, cy = 0.0, -0.078
    hx, hy = HALF_EXTENTS
    floor_top = 0.047
    surface_z = 14.0 / 96.0 * math.sqrt(6.0)
    body_top = surface_z
    cleat_top = CLEAT_TOP
    wood = PREFIX + name + "_woodback"
    metal = PREFIX + name + "_metalback"

    _box(mesh, (cx - hx, cx + hx, cy - hy, cy + hy, 0.0, floor_top), wood)

    panel_lo, panel_hi = 0.058, body_top - 0.027
    cuts = [
        panel_lo,
        panel_lo + (panel_hi - panel_lo) / 3,
        panel_lo + 2 * (panel_hi - panel_lo) / 3,
        panel_hi,
    ]
    board_gap = 0.003
    for yside in (-1, 1):
        y0, y1 = (
            (cy - hy - 0.012, cy - hy + 0.006)
            if yside < 0
            else (cy + hy - 0.006, cy + hy + 0.012)
        )
        for z0, z1 in zip(cuts, cuts[1:]):
            _box(
                mesh,
                (
                    cx - hx + 0.010,
                    cx + hx - 0.010,
                    y0,
                    y1,
                    z0 + board_gap / 2,
                    z1 - board_gap / 2,
                ),
                wood,
            )

    for xside in (-1, 1):
        _end_shell(mesh, cx, cy, xside, hx, hy, body_top, wood)

    # Three fitted lid boards form the observed closed top and the actual Surface=14 support plane.
    lid_y_spans = (
        (cy - hy + 0.012, cy - 0.105),
        (cy - 0.102, cy + 0.102),
        (cy + 0.105, cy + hy - 0.012),
    )
    for y0, y1 in lid_y_spans:
        _box(
            mesh,
            (cx - hx + 0.012, cx + hx - 0.012, y0, y1, body_top - 0.017, body_top),
            wood,
        )

    # Raised cross cleats match the two heavy bars visible at both ends of the lid.
    for xcenter in (cx - 0.309, cx + 0.309):
        _box(
            mesh,
            (
                xcenter - 0.034,
                xcenter + 0.034,
                cy - hy - 0.010,
                cy + hy + 0.010,
                body_top,
                cleat_top,
            ),
            wood,
        )

    # Paired metal straps wrap the full crate cross-section as closed annular bands.
    for xcenter in (cx - 0.309, cx + 0.309):
        _wrap_band(
            mesh,
            xcenter,
            0.012,
            cy - hy - 0.015,
            cy + hy + 0.015,
            0.052,
            cleat_top + 0.010,
            0.018,
            metal,
        )

    # Three small hasps on each long face join the lid to the planked carcass.
    for yside in (-1, 1):
        y0, y1 = (
            (cy - hy - 0.020, cy - hy - 0.004)
            if yside < 0
            else (cy + hy + 0.004, cy + hy + 0.020)
        )
        for xcenter in (cx - 0.205, cx, cx + 0.205):
            _box(mesh, (xcenter - 0.012, xcenter + 0.012, y0, y1, 0.286, 0.337), metal)
            _box(mesh, (xcenter - 0.018, xcenter + 0.018, y0, y1, 0.330, 0.342), metal)


def _rotate_xy(x, y, degrees):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return x * c - y * s, x * s + y * c


def _projected_finish(mesh, images, name, facing, source_art):
    current_values = SOURCE[name][0]
    current_dx, current_dy = SOURCE_OFFSETS[facing]
    current_turn = CANONICAL_TURNS[facing]
    woodback = PREFIX + name + "_woodback"
    metalback = PREFIX + name + "_metalback"
    other_views = [
        (n, values, view_facing)
        for n, (values, _hash, view_facing) in SOURCE.items()
        if n != name and n in source_art
    ]
    for i, (points, material, _uv) in enumerate(mesh.faces):
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        selected = None
        selected_points = None
        if sum(normal[j] * CAMERA[j] for j in range(3)) > 1e-10:
            selected = (name, current_values, facing)
            selected_points = points
        else:
            can_normal = _rotate_xy(normal[0], normal[1], -current_turn)
            for view_name, view_values, view_facing in other_views:
                view_normal = _rotate_xy(
                    can_normal[0], can_normal[1], CANONICAL_TURNS[view_facing]
                )
                score = (
                    view_normal[0] * CAMERA[0]
                    + view_normal[1] * CAMERA[1]
                    + normal[2] * CAMERA[2]
                )
                if score <= 1e-10:
                    continue
                if selected is None or score > selected[3]:
                    selected = (view_name, view_values, view_facing, score)
                    transformed = []
                    view_dx, view_dy = SOURCE_OFFSETS[view_facing]
                    for x, y, z in points:
                        can_x, can_y = _rotate_xy(
                            x - current_dx, y - current_dy, -current_turn
                        )
                        view_x, view_y = _rotate_xy(
                            can_x, can_y, CANONICAL_TURNS[view_facing]
                        )
                        transformed.append((view_x + view_dx, view_y + view_dy, z))
                    selected_points = transformed
        if selected is not None:
            view_name, values, _ = selected[:3]
            uvs = []
            for x, y, z in selected_points:
                px = 64 + 64 * (x - y)
                py = 224 + 32 * (x + y) - K * z
                uvs.append(
                    (
                        max(0.0, min(1.0, (px - values[4]) / (values[2] - 1))),
                        max(0.0, min(1.0, (py - values[5]) / (values[3] - 1))),
                    )
                )
            mesh.faces[i] = (points, PREFIX + view_name + "_source_projection", uvs)
        else:
            key = metalback if "metal" in material else woodback
            mesh.faces[i] = (points, key, _uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    expected_values, expected_hash, facing = SOURCE[name]
    if list(values) != expected_values or image.size != (88, 76):
        raise ValueError(f"HavenFall crate source packing changed: {name}")
    if hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest() != expected_hash:
        raise ValueError(f"HavenFall crate pixels changed: {name}")
    expected = dict(PROPERTIES, Facing=facing)
    if props != expected:
        raise ValueError(f"HavenFall crate properties changed: {name}")

    _profile_materials(image, images, name)
    _source_projections(images, source_art or {name: (values, image)})
    mesh = Mesh()
    _build_canonical(mesh, name, images)
    dx, dy = SOURCE_OFFSETS[facing]
    mesh = mesh.transformed(degrees=CANONICAL_TURNS[facing], dx=dx, dy=dy)
    _projected_finish(mesh, images, name, facing, source_art or {name: (values, image)})
    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(
            f"HavenFall military crate exceeds triangle budget: {name} {triangles}"
        )
    return (
        mesh,
        "Closed plank military crate with fitted three-board lid, raised cross-cleats, two wrap bands, six long-side hasps, and real recessed end grips",
    )
