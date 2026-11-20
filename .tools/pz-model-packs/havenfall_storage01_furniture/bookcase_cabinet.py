"""Measured single-cell ESHF_bookcase03 shelf-and-cabinet variants."""

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_storage01_106_"
NAMES = {f"HavenFall-Storage-01_{i}" for i in (106, 107)}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
K = 78.383666
EXPOSURE = {"106": 1.15, "107": 1.15}


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _rotate(point, degrees):
    x, y, z = point
    if degrees == 90:
        return (-y, x, z)
    return (x, y, z)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _face(mesh, points, material, source_key, values, source, use_source=True):
    projected = [_project(p) for p in points]
    uv = [((x - 0.5) / 127.0, (y - 0.5) / 255.0) for x, y in projected]
    cx = round(sum(p[0] for p in projected) / len(projected))
    cy = round(sum(p[1] for p in projected) / len(projected))
    sx, sy = cx - values[4], cy - values[5]
    alpha = source.getchannel("A")
    source_visible = (
        0 <= sx < source.width
        and 0 <= sy < source.height
        and alpha.getpixel((sx, sy)) >= 128
    )
    inside = all(-1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in uv)
    normal = _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )
    if use_source and source_visible and inside and _dot(normal, CAMERA) > 1e-8:
        mesh.face(points, source_key, uv)
    else:
        mesh.face(points, material)


def _box(mesh, bounds, material, source_key, values, source, turn):
    x0, x1, y0, y1, z0, z1 = bounds
    p = {
        "a": (x0, y0, z0),
        "b": (x1, y0, z0),
        "c": (x1, y1, z0),
        "d": (x0, y1, z0),
        "e": (x0, y0, z1),
        "f": (x1, y0, z1),
        "g": (x1, y1, z1),
        "h": (x0, y1, z1),
    }
    p = {key: _rotate(value, turn) for key, value in p.items()}
    for keys in (
        ("a", "d", "c", "b"),
        ("e", "f", "g", "h"),
        ("a", "b", "f", "e"),
        ("d", "h", "g", "c"),
        ("a", "e", "h", "d"),
        ("b", "c", "g", "f"),
    ):
        _face(mesh, [p[key] for key in keys], material, source_key, values, source)
    mesh.part_bounds.append(bounds)


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), (*color, 255))
    return key


def _sample(images, key, source, values, canvas_x, canvas_y, fallback, exposure=1.0):
    if key in images:
        return key
    x = max(0, min(source.width - 1, round(canvas_x - values[4])))
    y = max(0, min(source.height - 1, round(canvas_y - values[5])))
    r, g, b, a = source.convert("RGBA").getpixel((x, y))
    if a < 128:
        r, g, b = fallback
    color = tuple(min(255, round(channel * exposure)) for channel in (r, g, b))
    return _material(images, key, color)


def _draw_variant(mesh, images, name, values, source, source_key, turn):
    exposure = EXPOSURE[name[-3:]]
    wood = _sample(
        images, PREFIX + name + "_wood", source, values, 61, 89, (75, 51, 31), exposure
    )
    dark_wood = _sample(
        images,
        PREFIX + name + "_inside",
        source,
        values,
        44,
        121,
        (43, 24, 10),
        exposure,
    )
    door_wood = _sample(
        images, PREFIX + name + "_door", source, values, 82, 215, (77, 45, 22), exposure
    )
    paper = _sample(
        images,
        PREFIX + name + "_paper",
        source,
        values,
        63,
        182,
        (184, 177, 160),
        exposure,
    )
    # Collision bounds recover the tall open unit and offset lower cabinet exactly.
    ux0, ux1, uy0, uy1, uh = -0.4120, -0.0392, -0.5112, 0.4888, 1.5826
    bx0, bx1, by0, by1, bh = -0.0403, 0.4651, -0.5112, 0.4888, 0.7299
    t = 0.028
    shelf_z = 0.775

    # Upper carcass: closed rear, two gables, top/bottom boards and a real intermediate shelf.
    _box(
        mesh,
        (ux0, ux0 + t, uy0, uy1, 0.0, uh),
        dark_wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (ux0 + t - 0.002, ux1, uy0, uy0 + t, 0.0, uh),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (ux0 + t - 0.002, ux1, uy1 - t, uy1, 0.0, uh),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (ux0 + t - 0.002, ux1 + 0.002, uy0 + t - 0.002, uy1 - t + 0.002, 0.0, t),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (ux0 + t - 0.002, ux1 + 0.002, uy0 + t - 0.002, uy1 - t + 0.002, uh - t, uh),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (
            ux0 + t - 0.002,
            ux1 + 0.002,
            uy0 + t - 0.002,
            uy1 - t + 0.002,
            shelf_z,
            shelf_z + 0.036,
        ),
        wood,
        source_key,
        values,
        source,
        turn,
    )

    # Lower case: back, side walls, base and thick counter top.
    _box(
        mesh,
        (bx0, bx0 + t, by0, by1, 0.0, bh),
        dark_wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (bx0 + t - 0.002, bx1, by0, by0 + t, 0.0, bh),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (bx0 + t - 0.002, bx1, by1 - t, by1, 0.0, bh),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (bx0 + t - 0.002, bx1, by0 + t - 0.002, by1 - t + 0.002, 0.0, 0.065),
        wood,
        source_key,
        values,
        source,
        turn,
    )
    top_z = bh - 0.055
    _box(
        mesh,
        (bx0 + t - 0.002, bx1 + 0.012, by0 + t - 0.002, by1 - t + 0.002, top_z, bh),
        wood,
        source_key,
        values,
        source,
        turn,
    )

    # Two meeting front door slabs leave a real narrow center seam; no unsupported pulls are invented.
    front_x0, front_x1 = bx1 - 0.020, bx1 + 0.004
    door_y0, door_y1 = by0 + t + 0.008, by1 - t - 0.008
    middle = (door_y0 + door_y1) * 0.5
    _box(
        mesh,
        (front_x0, front_x1, door_y0, middle - 0.002, 0.075, top_z - 0.008),
        door_wood,
        source_key,
        values,
        source,
        turn,
    )
    _box(
        mesh,
        (front_x0, front_x1, middle + 0.002, door_y1, 0.075, top_z - 0.008),
        door_wood,
        source_key,
        values,
        source,
        turn,
    )

    # Concealed mounting blocks join the real door leaves to their side jambs.
    hinge_x0 = front_x0 - 0.009
    hinge_x1 = front_x0 + 0.010
    for y0, y1 in (
        (by0 + t - 0.005, door_y0 + 0.012),
        (door_y1 - 0.012, by1 - t + 0.005),
    ):
        for z in (0.20, 0.50):
            _box(
                mesh,
                (hinge_x0, hinge_x1, y0, y1, z, z + 0.028),
                door_wood,
                source_key,
                values,
                source,
                turn,
            )

    # A small flat pale object with a dark printed/inset center rests directly on the counter.
    item_x, item_y = 0.253, 0.222
    _box(
        mesh,
        (
            item_x - 0.10,
            item_x + 0.10,
            item_y - 0.0875,
            item_y + 0.0875,
            bh - 0.001,
            bh + 0.003,
        ),
        paper,
        source_key,
        values,
        source,
        turn,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    required = {
        "BlocksPlacement": "",
        "ContainerCapacity": "100",
        "CustomName": "Shelves",
        "Facing": "E" if name.endswith("_106") else "S",
        "GroupName": "ESHF_bookcase03",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Screws",
        "MaterialType": "Wood",
        "PickUpWeight": "30",
        "ScrapSize": "Large",
        "Surface": "62",
        "container": "shelves",
        "solidtrans": "",
    }
    if props != required:
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    if values[6:] != [128, 256] or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing for {name}: {values} {image.size}")

    source = image.convert("RGBA")
    source_key = PREFIX + name + "_source_projection"
    if source_key not in images:
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(source, (values[4], values[5]))
        opaque = Image.alpha_composite(
            Image.new("RGBA", canvas.size, (65, 43, 25, 255)), canvas
        )
        exposure = EXPOSURE[name[-3:]]
        opaque = Image.merge(
            "RGBA",
            tuple(
                opaque.getchannel(i).point(lambda v, e=exposure: min(255, round(v * e)))
                for i in range(3)
            )
            + (opaque.getchannel("A"),),
        )
        images[source_key] = opaque

    mesh = Mesh()
    mesh.part_bounds = []
    turn = 0 if name.endswith("_106") else 90
    _draw_variant(mesh, images, name, values, source, source_key, turn)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Tall two-bay open shelving joined beside a lower two-door cupboard/counter; source-visible pale counter item retained; 107 is the 90-degree S-facing form of 106",
    )
