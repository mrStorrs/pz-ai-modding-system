"""Source-fitted open wardrobe with finite shelf, fabric and top contents."""

import hashlib

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture01_42": "E", "robin_furniture01_44": "S"}
VALUES = {
    "robin_furniture01_42": (582, 382, 103, 121, 7, 122, 128, 256),
    "robin_furniture01_44": (813, 271, 103, 121, 16, 122, 128, 256),
}
HASHES = {
    "robin_furniture01_42": "fdbc7c8abd5adeb7c01bd6b09c0803e49146c7a4c42d56a790b5adcf0f4e1372",
    "robin_furniture01_44": "0a8a60cbab4e2cb1c957d854a5bdf434edd0ebf721afbacdbbc2efba8c51aea4",
}
PREFIX = "estate_wardrobe_mec_"


def _canvas(values, image):
    out = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _median(source, box, predicate, fallback):
    x0, y0, x1, y1 = box
    pixels = [
        source.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if source.getpixel((x, y))[3] >= 180 and predicate(*source.getpixel((x, y))[:3])
    ]
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _materials(source, name, images):
    cloth_box = (31, 180, 43, 233) if name.endswith("_42") else (93, 180, 105, 233)
    stripes_box = (22, 130, 78, 234)
    neutral = lambda r, g, b: max(r, g, b) - min(r, g, b) < 18
    palette = {
        "frame": _median(
            source,
            (8, 158, 120, 242),
            lambda r, g, b: g > 90 and b > 85 and r < 75,
            (28, 128, 123),
        ),
        "body": _median(
            source,
            (10, 155, 120, 241),
            lambda r, g, b: 35 < g < 100 and b < 100 and r < 80,
            (42, 70, 67),
        ),
        "inside": _median(
            source,
            (22, 152, 108, 236),
            lambda r, g, b: 50 < g < 125 and b < 120 and r < 90,
            (60, 88, 85),
        ),
        "stripe_dark": _median(
            source,
            stripes_box,
            lambda r, g, b: neutral(r, g, b) and max(r, g, b) < 72,
            (31, 31, 30),
        ),
        "stripe_light": _median(
            source,
            stripes_box,
            lambda r, g, b: neutral(r, g, b) and 70 < max(r, g, b) < 180,
            (114, 114, 110),
        ),
        "cloth": _median(
            source,
            cloth_box,
            lambda r, g, b: g > r * 1.18 and b > r * 1.12 and g < 120,
            (42, 70, 67),
        ),
        "cloth_light": _median(
            source,
            cloth_box,
            lambda r, g, b: max(r, g, b) > 130 and g > 70,
            (193, 180, 163),
        ),
        "cloth_blue": _median(
            source,
            cloth_box,
            lambda r, g, b: b > r * 1.15 and b > g * 1.02,
            (50, 88, 122),
        ),
        "cloth_pink": _median(
            source,
            cloth_box,
            lambda r, g, b: r > g * 1.35 and b > g * 1.25,
            (147, 73, 112),
        ),
        "shaft": _median(
            source,
            (18, 120, 118, 190),
            lambda r, g, b: r > 135 and g > 120 and b > 100,
            (193, 180, 163),
        ),
        "shadow": _median(
            source, stripes_box, lambda r, g, b: max(r, g, b) < 52, (22, 22, 21)
        ),
    }
    keys = {}
    for label, color in palette.items():
        key = PREFIX + name + "_" + label
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
        keys[label] = key
    print_key = PREFIX + name + "_cloth_print"
    print_image = Image.new("RGBA", source.size)
    fallback = palette["cloth"]
    source_pixels, print_pixels = source.load(), print_image.load()
    for y in range(source.height):
        for x in range(source.width):
            pixel = source_pixels[x, y]
            print_pixels[x, y] = (
                pixel[:3] + (255,) if pixel[3] >= 128 else fallback + (255,)
            )
    images[print_key] = print_image
    keys["cloth_print"] = print_key
    return keys


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _triangulate_outline(outline):
    area = sum(
        a[0] * b[1] - b[0] * a[1] for a, b in zip(outline, outline[1:] + outline[:1])
    )
    winding = 1 if area > 0 else -1

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return all(
            winding * value >= -1e-9
            for value in (cross(a, b, p), cross(b, c, p), cross(c, a, p))
        )

    remaining = list(range(len(outline)))
    triangles = []
    while len(remaining) > 3:
        for position, current in enumerate(remaining):
            previous = remaining[position - 1]
            following = remaining[(position + 1) % len(remaining)]
            a, b, c = outline[previous], outline[current], outline[following]
            if winding * cross(a, b, c) <= 1e-9:
                continue
            if any(
                inside(outline[other], a, b, c)
                for other in remaining
                if other not in (previous, current, following)
            ):
                continue
            triangles.append((previous, current, following))
            del remaining[position]
            break
        else:
            raise ValueError("Could not triangulate wardrobe cloth outline")
    triangles.append(tuple(remaining))
    return triangles


def _side_stripes(mesh, side, mat):
    x = 0.4442 if side > 0 else -0.4797
    for i in range(12):
        z = 0.085 + i * 0.041
        mesh.segment(
            (x, -0.402, z),
            (x, 0.118, z),
            0.0058,
            mat["stripe_light" if i % 2 == 0 else "stripe_dark"],
            6,
        )


def _fabric_shell(mesh, side, center, mat):
    sign = 1 if side > 0 else -1
    x0, x1 = (0.439, 0.461) if side > 0 else (-0.497, -0.475)
    outline = [
        (center - 0.053, 0.700),
        (center + 0.053, 0.700),
        (center + 0.078, 0.620),
        (center + 0.058, 0.430),
        (center + 0.080, 0.090),
        (center + 0.035, 0.045),
        (center - 0.028, 0.055),
        (center - 0.067, 0.390),
        (center - 0.080, 0.585),
    ]
    outline = [(center + (y - center) * 1.15, z) for y, z in outline]
    a = [(x0, y, z) for y, z in outline]
    b = [(x1, y, z) for y, z in outline]

    def face(points, outward, material=None):
        u = tuple(points[1][i] - points[0][i] for i in range(3))
        v = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        if sum(normal[i] * outward[i] for i in range(3)) < 0:
            points = list(reversed(points))
        mesh.face(points, material or mat["cloth"])

    signed_area = sum(
        p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1])
    )
    for triangle in _triangulate_outline(outline):
        face(
            [a[i] for i in triangle],
            (-1, 0, 0),
            mat["cloth_print"] if sign < 0 else None,
        )
        face(
            [b[i] for i in triangle],
            (1, 0, 0),
            mat["cloth_print"] if sign > 0 else None,
        )
    for i, (p, q) in enumerate(zip(outline, outline[1:] + outline[:1])):
        points = [a[i], (x0, q[0], q[1]), (x1, q[0], q[1]), b[i]]
        dy, dz = q[0] - p[0], q[1] - p[1]
        outward = (0, dz, -dy) if signed_area > 0 else (0, -dz, dy)
        face(points, outward)

    # Small closed colored folds sit on the cloth instead of relying on a cutout plane.
    if sign > 0:
        accent_x = (x1 - 0.001, x1 + 0.004)
    else:
        accent_x = (x0 - 0.004, x0 + 0.001)
    for y0, y1, z0, z1, label in (
        (center - 0.050, center - 0.023, 0.115, 0.620, "cloth_blue"),
        (center - 0.024, center + 0.024, 0.090, 0.683, "cloth_light"),
        (center + 0.023, center + 0.044, 0.145, 0.602, "cloth_pink"),
        (center - 0.056, center - 0.050, 0.205, 0.545, "cloth"),
    ):
        _box(mesh, (accent_x[0], accent_x[1], y0, y1, z0, z1), mat[label])

    # Hanger rail and two straps connect the finite cloth to the carcass.
    outer_x = x0 if sign < 0 else x1
    rail_x = x1 + 0.009 if sign < 0 else x0 - 0.009
    garment_x = outer_x - sign * 0.004
    mesh.segment(
        (rail_x, center - 0.09, 0.715),
        (rail_x, center + 0.09, 0.715),
        0.009,
        mat["frame"],
        8,
    )
    mesh.segment(
        (rail_x, center - 0.052, 0.715),
        (garment_x, center - 0.042, 0.667),
        0.005,
        mat["shaft"],
        6,
    )
    mesh.segment(
        (rail_x, center + 0.052, 0.715),
        (garment_x, center + 0.042, 0.667),
        0.005,
        mat["shaft"],
        6,
    )


def _map_cloth_print(mesh, material):
    mapped = Mesh()
    for points, key, uv in mesh.faces:
        if key == material:
            uv = [
                (
                    (64 + 64 * (x - y)) / 127,
                    (224 + 32 * (x + y) - 78.383666 * z) / 255,
                )
                for x, y, z in points
            ]
        mapped.face(points, key, uv)
    return mapped


def _umbrella(mesh, x, y, mat, variant):
    shaft = (x, y, 0.660)
    direction = 1 if variant else -1
    top = (x + 0.013 * direction, y, 1.041 if variant else 1.093)
    mesh.segment(shaft, top, 0.016, mat["shaft"], 8)
    handle = (top[0] + 0.025 * direction, y, top[2] + 0.027)
    mesh.segment(top, handle, 0.011, mat["cloth_light"], 6)
    mesh.segment(handle, (handle[0] + 0.023 * direction, y, handle[2] - 0.017),
                 0.011, mat["cloth_light"], 6)
    base = mat["cloth_blue"] if variant else mat["cloth"]
    middle = mat["cloth_light"] if variant else mat["cloth_blue"]
    tip = mat["cloth_pink"]
    mesh.frustum(x, y, 0.624, 0.076, 0.054, 0.079, base, 8)
    mesh.frustum(x, y, 0.700, 0.054, 0.031, 0.081, middle, 8)
    mesh.frustum(x, y, 0.778, 0.031, 0.015, 0.068, tip, 8)
    mesh.segment((x, y, 0.628), (x, y, 0.641), 0.004, mat["frame"], 6)
    for k in range(3):
        yy = y + (k - 1) * 0.011
        z = 0.652 + 0.018 * (1 - abs(k - 1))
        mesh.segment(
            (x - 0.023, yy, z),
            (x + 0.023, yy, z),
            0.0028,
            mat["cloth_light" if (k + variant) % 2 else "cloth_pink"],
            5,
        )


def _whole(mat, garment_side, garment_center):
    mesh = Mesh()
    x0, x1, y0, y1 = -0.4767, 0.4412, -0.4431, 0.1569
    ztop = 0.616
    # Closed floor and roof slabs with a continuous rear and two structural sides.
    _box(mesh, (x0, x1, y0, y1, 0, 0.080), mat["body"])
    _box(mesh, (x0, x1, y0, y1, 0.585, ztop), mat["body"])
    _box(mesh, (x0 + 0.035, x1 - 0.035, y0, y0 + 0.039, 0.076, 0.589), mat["body"])
    _box(mesh, (x0, x0 + 0.039, y0, y1, 0.076, 0.589), mat["body"])
    _box(mesh, (x1 - 0.039, x1, y0, y1, 0.076, 0.589), mat["body"])

    # The source shows a three-level open cubby face with two real shelf boards.
    shelf_x0, shelf_x1 = x0 + 0.050, x0 + 0.650
    _box(
        mesh,
        (shelf_x0 + 0.025, shelf_x1 - 0.025, y0 + 0.035, y0 + 0.052, 0.080, 0.585),
        mat["inside"],
    )
    _box(
        mesh,
        (shelf_x0, shelf_x0 + 0.038, y1 - 0.045, y1 + 0.012, 0.076, 0.589),
        mat["frame"],
    )
    _box(
        mesh,
        (shelf_x1 - 0.038, shelf_x1, y1 - 0.045, y1 + 0.012, 0.076, 0.589),
        mat["frame"],
    )
    _box(
        mesh,
        (shelf_x0 - 0.003, shelf_x1 + 0.003, y1 - 0.045, y1 + 0.012, 0.076, 0.117),
        mat["frame"],
    )
    _box(
        mesh,
        (shelf_x0 - 0.003, shelf_x1 + 0.003, y1 - 0.045, y1 + 0.012, 0.548, 0.589),
        mat["frame"],
    )
    for z in (0.255, 0.414):
        _box(
            mesh,
            (
                shelf_x0 + 0.032,
                shelf_x1 - 0.032,
                y0 + 0.045,
                y1 - 0.032,
                z - 0.014,
                z + 0.014,
            ),
            mat["frame"],
        )
        _box(
            mesh,
            (
                shelf_x0 + 0.040,
                shelf_x1 - 0.040,
                y0 + 0.048,
                y0 + 0.061,
                z + 0.014,
                z + 0.019,
            ),
            mat["stripe_light"],
        )

    # Solid patterned panels and raised louvers on both exposed cabinet flanks.
    for side in (-1, 1):
        if side == garment_side:
            xa, xb = (x0 - 0.002, x0 + 0.001) if side < 0 else (x1 - 0.001, x1 + 0.002)
            _box(mesh, (xa, xb, y0 + 0.03, y1 - 0.03, 0.10, 0.58), mat["inside"])
            _fabric_shell(mesh, side, garment_center, mat)
        else:
            xa, xb = (x0, x0 + 0.028) if side < 0 else (x1 - 0.028, x1)
            _box(mesh, (xa, xb, y0 + 0.03, y1 - 0.03, 0.10, 0.58), mat["stripe_dark"])
            _side_stripes(mesh, side, mat)

    # Turquoise painted edge rails outline the source's low cabinet and cubby frame.
    for side_x in (x0 + 0.025, x1 - 0.025):
        _box(
            mesh,
            (side_x - 0.012, side_x + 0.012, y1 - 0.018, y1 + 0.022, 0.08, 0.60),
            mat["frame"],
        )
    for z in (0.08, 0.585):
        _box(
            mesh,
            (x0 + 0.025, x1 - 0.025, y1 - 0.020, y1 + 0.024, z - 0.012, z + 0.012),
            mat["frame"],
        )

    # Seven separate narrow rails reproduce the striped top surface as geometry.
    for i in range(7):
        x = x0 + 0.105 + i * ((x1 - x0 - 0.210) / 6)
        _box(
            mesh,
            (x - 0.006, x + 0.006, y0 + 0.055, y1 - 0.035, ztop - 0.002, ztop + 0.010),
            mat["stripe_light" if i % 2 == 0 else "stripe_dark"],
        )

    # Shallow open holder supports the two source-visible folded umbrellas.
    holder_x, holder_y = 0.055, -0.475
    _box(
        mesh,
        (
            holder_x - 0.115,
            holder_x + 0.115,
            holder_y - 0.125,
            holder_y + 0.125,
            ztop,
            ztop + 0.024,
        ),
        mat["frame"],
    )
    _box(
        mesh,
        (
            holder_x - 0.101,
            holder_x + 0.101,
            holder_y - 0.111,
            holder_y + 0.111,
            ztop + 0.024,
            ztop + 0.028,
        ),
        mat["shadow"],
    )
    _umbrella(mesh, holder_x - 0.060, holder_y - 0.012, mat, 0)
    _umbrella(mesh, holder_x + 0.060, holder_y + 0.020, mat, 1)
    return mesh


def _source_fit_xy(mesh):
    center_x, center_y = -0.01775, -0.14310
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        transformed = [
            (
                center_x + 0.94 * (x - center_x),
                center_y + 0.94 * (y - center_y) + 1 / 64,
                z * 1.18,
            )
            for x, y, z in points
        ]
        fitted.face(transformed, material, uv)
    return fitted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        tuple(values) != VALUES[name]
        or props.get("Facing") != NAMES[name]
        or props.get("CustomName") != "Wardrobe"
        or props.get("GroupName") != "Ro-Miku MEC"
    ):
        raise ValueError(f"Unexpected wardrobe metadata for {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source artwork hash changed for {name}")
    mat = _materials(source, name, images)
    garment_side, garment_center = (-1, -0.04) if props["Facing"] == "E" else (1, -0.11)
    mesh = _source_fit_xy(_whole(mat, garment_side, garment_center))
    mesh = orient(mesh, props)
    mesh = _map_cloth_print(mesh, mat["cloth_print"])
    if mesh.triangles() > 5000:
        raise ValueError(f"Wardrobe exceeds triangle budget: {name} {mesh.triangles()}")
    return (
        mesh,
        "Low open wardrobe with two-level side cubbies, striped flanks, hanging textile and stored umbrellas",
    )
