"""Source-shaped HavenFall military tool crate and its four facings."""

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_miltool01_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
SOURCE_EXPOSURE = {
    "HavenFall-Storage-02_40": 1.10,
    "HavenFall-Storage-02_41": 1.20,
    "HavenFall-Storage-02_42": 1.10,
    "HavenFall-Storage-02_43": 1.20,
}
SPRITES = {
    "HavenFall-Storage-02_40": {
        "facing": "E",
        "width": 0.2310,
        "depth": 0.3854,
    },
    "HavenFall-Storage-02_41": {
        "facing": "S",
        "width": 0.4006,
        "depth": 0.2204,
    },
    "HavenFall-Storage-02_42": {
        "facing": "W",
        "width": 0.2190,
        "depth": 0.4006,
    },
    "HavenFall-Storage-02_43": {
        "facing": "N",
        "width": 0.4006,
        "depth": 0.2190,
    },
}


def source_uv(point, values):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0.0, min(1.0, (u - 0.5) / (values[6] - 1))),
        max(0.0, min(1.0, (v - 0.5) / (values[7] - 1))),
    )


def wood_color(image):
    pixels = [p[:3] for p in image.getdata() if p[3] >= 200 and p[0] > p[1] > p[2]]
    if not pixels:
        return (132, 96, 57)
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def metal_color(image):
    pixels = [
        p[:3]
        for p in image.getdata()
        if p[3] >= 200 and max(p[:3]) - min(p[:3]) <= 24 and 55 <= sum(p[:3]) / 3 <= 165
    ]
    if not pixels:
        return (103, 98, 88)
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def fit_source_projection(spec, values, image):
    bbox = (
        image.getchannel("A").point(lambda alpha: 255 if alpha >= 128 else 0).getbbox()
    )
    if bbox is None:
        raise ValueError("crate source image has no visible pixels")
    x0, y0, x1, y1 = bbox
    x0, x1 = x0 + values[4], x1 + values[4]
    y0, y1 = y0 + values[5], y1 + values[5]
    footprint = spec["width"] + spec["depth"]
    height = (y1 - y0 - 32 * footprint) / 78.383666
    center_x_minus_y = ((x0 + x1) / 2 - 64) / 64
    center_x_plus_y = (y1 - 224 - 16 * footprint) / 32
    center = (
        (center_x_plus_y + center_x_minus_y) / 2,
        (center_x_plus_y - center_x_minus_y) / 2,
    )
    return height, center


def add_face(mesh, points, normal, source_material, wood_material, values):
    lit = sum(normal[axis] * CAMERA[axis] for axis in range(3)) > 0.12
    material = source_material if lit else wood_material
    if lit:
        uv = [source_uv(point, values) for point in points]
    else:
        axis = 1 if abs(normal[0]) > 0.5 else 0
        other = 2 if abs(normal[2]) < 0.5 else 1
        lo = min(point[axis] for point in points)
        hi = max(point[axis] for point in points)
        bottom = min(point[other] for point in points)
        top = max(point[other] for point in points)
        uv = [
            (
                (p[axis] - lo) / max(1e-10, hi - lo),
                1 - (p[other] - bottom) / max(1e-10, top - bottom),
            )
            for p in points
        ]
    mesh.face(points, material, uv)


def add_box(mesh, bounds, source_material, wood_material, values, detail_material=None):
    x0, x1, y0, y1, z0, z1 = bounds
    faces = [
        ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], (0, 0, -1)),
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1)),
        ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], (-1, 0, 0)),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0)),
        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], (0, -1, 0)),
        ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], (0, 1, 0)),
    ]
    for points, normal in faces:
        if detail_material and sum(normal[i] * CAMERA[i] for i in range(3)) > 0.12:
            mesh.face(points, detail_material)
        else:
            add_face(mesh, points, normal, source_material, wood_material, values)


def add_crate_shell(
    mesh, bounds, slot, floor_z, source_material, wood_material, values
):
    x0, x1, y0, y1, z0, z1 = bounds
    hx0, hx1, hy0, hy1 = slot
    xs, ys = (x0, hx0, hx1, x1), (y0, hy0, hy1, y1)
    for i in range(3):
        for j in range(3):
            add_face(
                mesh,
                [
                    (xs[i], ys[j], z0),
                    (xs[i], ys[j + 1], z0),
                    (xs[i + 1], ys[j + 1], z0),
                    (xs[i + 1], ys[j], z0),
                ],
                (0, 0, -1),
                source_material,
                wood_material,
                values,
            )
    for i in range(3):
        add_face(
            mesh,
            [
                (x0, ys[i], z0),
                (x0, ys[i], z1),
                (x0, ys[i + 1], z1),
                (x0, ys[i + 1], z0),
            ],
            (-1, 0, 0),
            source_material,
            wood_material,
            values,
        )
        add_face(
            mesh,
            [
                (x1, ys[i], z0),
                (x1, ys[i + 1], z0),
                (x1, ys[i + 1], z1),
                (x1, ys[i], z1),
            ],
            (1, 0, 0),
            source_material,
            wood_material,
            values,
        )
        add_face(
            mesh,
            [
                (xs[i], y0, z0),
                (xs[i + 1], y0, z0),
                (xs[i + 1], y0, z1),
                (xs[i], y0, z1),
            ],
            (0, -1, 0),
            source_material,
            wood_material,
            values,
        )
        add_face(
            mesh,
            [
                (xs[i], y1, z0),
                (xs[i], y1, z1),
                (xs[i + 1], y1, z1),
                (xs[i + 1], y1, z0),
            ],
            (0, 1, 0),
            source_material,
            wood_material,
            values,
        )
    for i in range(3):
        for j in range(3):
            if i != 1 or j != 1:
                add_face(
                    mesh,
                    [
                        (xs[i], ys[j], z1),
                        (xs[i + 1], ys[j], z1),
                        (xs[i + 1], ys[j + 1], z1),
                        (xs[i], ys[j + 1], z1),
                    ],
                    (0, 0, 1),
                    source_material,
                    wood_material,
                    values,
                )
    add_face(
        mesh,
        [(hx0, hy0, floor_z), (hx0, hy0, z1), (hx1, hy0, z1), (hx1, hy0, floor_z)],
        (0, 1, 0),
        source_material,
        wood_material,
        values,
    )
    add_face(
        mesh,
        [(hx0, hy1, floor_z), (hx1, hy1, floor_z), (hx1, hy1, z1), (hx0, hy1, z1)],
        (0, -1, 0),
        source_material,
        wood_material,
        values,
    )
    add_face(
        mesh,
        [(hx0, hy0, floor_z), (hx0, hy1, floor_z), (hx0, hy1, z1), (hx0, hy0, z1)],
        (1, 0, 0),
        source_material,
        wood_material,
        values,
    )
    add_face(
        mesh,
        [(hx1, hy0, floor_z), (hx1, hy0, z1), (hx1, hy1, z1), (hx1, hy1, floor_z)],
        (-1, 0, 0),
        source_material,
        wood_material,
        values,
    )
    mesh.face(
        [
            (hx0, hy0, floor_z),
            (hx1, hy0, floor_z),
            (hx1, hy1, floor_z),
            (hx0, hy1, floor_z),
        ],
        wood_material,
    )


def add_corner_guards(
    mesh, bounds, height, source_material, wood_material, values, metal_material
):
    x0, x1, y0, y1, _, _ = bounds
    guard = 0.015
    thickness = 0.004
    for x, side_x in ((x0, -1), (x1, 1)):
        for y, side_y in ((y0, -1), (y1, 1)):
            y_span = (y, y + guard) if side_y < 0 else (y - guard, y)
            x_span = (x, x + guard) if side_x < 0 else (x - guard, x)
            x_strip = (
                (x - 0.0005, x + thickness, *y_span)
                if side_x < 0
                else (x - thickness, x + 0.0005, *y_span)
            )
            y_strip = (
                (*x_span, y - 0.0005, y + thickness)
                if side_y < 0
                else (*x_span, y - thickness, y + 0.0005)
            )
            add_box(
                mesh,
                (*x_strip, height - 0.045, height - 0.003),
                source_material,
                wood_material,
                values,
                metal_material,
            )
            add_box(
                mesh,
                (*y_strip, height - 0.045, height - 0.003),
                source_material,
                wood_material,
                values,
                metal_material,
            )


def make(owner, name, props, values, image, images, source_art=None):
    spec = SPRITES.get(name)
    if owner != "HavenFall" or spec is None:
        return None
    if (
        props.get("Facing") != spec["facing"]
        or props.get("GroupName") != "ESHF_miltool01"
    ):
        raise ValueError("HavenFall military tool crate metadata changed")

    width, depth = spec["width"], spec["depth"]
    height, (cx, cy) = fit_source_projection(spec, values, image)
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    bounds = (x0, x1, y0, y1, 0.0, height)
    source_material = PREFIX + "source_" + name.lower()
    wood_material = PREFIX + "wood_" + name.lower()
    metal_material = PREFIX + "metal_" + name.lower()
    source_canvas = Image.new(
        "RGBA", (values[6], values[7]), wood_color(image) + (255,)
    )
    adjusted = (
        image.convert("RGB")
        .point(lambda channel: min(255, round(channel * SOURCE_EXPOSURE[name])))
        .convert("RGBA")
    )
    adjusted.putalpha(image.getchannel("A"))
    source_canvas.alpha_composite(adjusted, (values[4], values[5]))
    images.setdefault(source_material, source_canvas)
    if wood_material not in images:
        base = wood_color(image)
        wood = Image.new("RGBA", (24, 24))
        wood.putdata(
            [
                tuple(
                    min(
                        255, round(c * (0.92 + 0.018 * ((x * 7 + y * 11 + x * y) % 16)))
                    )
                    for c in base
                )
                + (255,)
                for y in range(24)
                for x in range(24)
            ]
        )
        images[wood_material] = wood
    images.setdefault(
        metal_material, Image.new("RGBA", (8, 8), metal_color(image) + (255,))
    )

    slot_length, slot_width = 0.14, 0.044
    if width >= depth:
        slot = (
            cx - slot_length / 2,
            cx + slot_length / 2,
            cy - slot_width / 2,
            cy + slot_width / 2,
        )
    else:
        slot = (
            cx - slot_width / 2,
            cx + slot_width / 2,
            cy - slot_length / 2,
            cy + slot_length / 2,
        )

    mesh = Mesh()
    add_crate_shell(
        mesh, bounds, slot, height - 0.018, source_material, wood_material, values
    )
    add_corner_guards(
        mesh, bounds, height, source_material, wood_material, values, metal_material
    )

    return (
        mesh,
        "Closed wooden military crate with a recessed carry handle, lidded seam and source-finished corner guards",
    )
