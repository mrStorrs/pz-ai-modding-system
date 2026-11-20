"""Finite, soil-filled wooden farming boxes for the three authored grid cells."""

import math

from PIL import Image

from model_geometry import Mesh  # noqa: E402

SLUG = "havenfall_decorate01_47"
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
_GRID_X = 0
_SOURCE_SIZE = (256, 320)
NAMES = {
    "HavenFall-decorate-01_47": ("S", "2,0"),
    "HavenFall-decorate-01_62": ("S", "0,0"),
    "HavenFall-decorate-01_63": ("S", "1,0"),
}


def _uv(point):
    x, y, z = point
    return (
        min(1.0, max(0.0, (64 + 64 * (x + _GRID_X - y) - 0.5) / (_SOURCE_SIZE[0] - 1))),
        min(
            1.0,
            max(
                0.0,
                (224 + 32 * (x + _GRID_X + y) - K * z - 0.5) / (_SOURCE_SIZE[1] - 1),
            ),
        ),
    )


def _normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    return tuple(q / length for q in n) if length else (0, 0, 0)


def _face(mesh, points, source_key, base_key):
    points = [tuple(p) for p in points]
    normal = _normal(points)
    if sum(a * b for a, b in zip(normal, CAMERA)) > 0.035:
        mesh.face(points, source_key, [_uv(p) for p in points])
    else:
        mesh.face(points, base_key, [(0.5, 0.5)] * len(points))


def _box(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    source_key,
    base_key,
    open_left=False,
    open_right=False,
):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    for index, face in enumerate(faces):
        if (index == 4 and open_left) or (index == 5 and open_right):
            continue
        _face(mesh, face, source_key, base_key)


def _ring(
    mesh,
    source_key,
    rim_key,
    outer,
    inner_left,
    inner_right,
    inner_y,
    bottom_z,
    top_heights,
    open_left=False,
    open_right=False,
):
    outer_xy = [
        (-outer[0], -outer[1]),
        (0, -outer[1]),
        (outer[0], -outer[1]),
        (outer[0], 0),
        (outer[0], outer[1]),
        (0, outer[1]),
        (-outer[0], outer[1]),
        (-outer[0], 0),
    ]
    inner_xy = [
        (inner_left, -inner_y),
        ((inner_left + inner_right) / 2, -inner_y),
        (inner_right, -inner_y),
        (inner_right, 0),
        (inner_right, inner_y),
        ((inner_left + inner_right) / 2, inner_y),
        (inner_left, inner_y),
        (inner_left, 0),
    ]
    ob = [(x, y, bottom_z) for x, y in outer_xy]
    ib = [(x, y, bottom_z) for x, y in inner_xy]
    ot = [(x, y, z) for (x, y), z in zip(outer_xy, top_heights)]
    it = [(x, y, z) for (x, y), z in zip(inner_xy, top_heights)]
    for i in range(8):
        if open_left and i in (6, 7):
            continue
        if open_right and i in (2, 3):
            continue
        j = (i + 1) % 8
        _face(mesh, [ob[i], ob[j], ot[j], ot[i]], source_key, rim_key)
        _face(mesh, [ib[j], ib[i], it[i], it[j]], source_key, rim_key)
        _face(mesh, [ot[i], ot[j], it[j], it[i]], source_key, rim_key)
        _face(mesh, [ob[j], ob[i], ib[i], ib[j]], source_key, rim_key)


def _whole_canvas(source_art):
    canvas = Image.new("RGBA", _SOURCE_SIZE, (56, 39, 25, 255))
    assigned = ((name, data) for name, data in source_art.items() if name in NAMES)

    def painter_key(item):
        gx, gy = map(int, NAMES[item[0]][1].split(","))
        return gx + gy, gx, gy, int(item[0].rsplit("_", 1)[1])

    for name, (values, image) in sorted(assigned, key=painter_key):
        gx, gy = map(int, NAMES[name][1].split(","))
        canvas.alpha_composite(
            image.convert("RGBA"),
            (values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy)),
        )
    return canvas


def _opaque_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (56, 39, 25, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _source_colors(canvas):
    wood, soil, rim = [], [], []
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = canvas.getpixel((x, y))
            if a < 128:
                continue
            if y >= 210 and 8 <= x <= 120 and r >= g and g >= b and r < 130:
                wood.append((r, g, b))
            if 170 <= y <= 224 and 15 <= x <= 110 and r >= g >= b and r < 110:
                soil.append((r, g, b))
            if 150 <= y <= 210 and r > g * 1.12 and g > b * 1.04 and r < 200:
                rim.append((r, g, b))

    def median_color(pixels, fallback):
        if not pixels:
            return fallback
        return tuple(sorted(c[i] for c in pixels)[len(pixels) // 2] for i in range(3))

    return {
        "wood": median_color(wood, (62, 42, 26)),
        "soil": median_color(soil, (57, 41, 27)),
        "rim": median_color(rim, (136, 105, 69)),
        "underside": (39, 29, 20),
    }


def _materials(images, name, values, image, source_art):
    source_key = f"{SLUG}_whole_source"
    if source_key not in images:
        canvas = _whole_canvas(source_art)
        images[source_key] = canvas
    colors_key = f"{SLUG}_{name}_colors"
    if colors_key not in images:
        colors = _source_colors(_opaque_canvas(values, image))
        for key, color in colors.items():
            material = f"{SLUG}_{name}_{key}"
            if material not in images:
                images[material] = Image.new("RGBA", (4, 4), color + (255,))
        images[colors_key] = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    return source_key, {
        key: f"{SLUG}_{name}_{key}" for key in ("wood", "soil", "rim", "underside")
    }


def _planter(source_key, materials, grid):
    mesh = Mesh()
    hx, hy = 0.5, 0.37
    wall = 0.058
    base_z, wall_top = 0.055, 0.38
    gx, _ = map(int, grid.split(","))
    global _GRID_X
    _GRID_X = gx
    open_left, open_right = gx != 0, gx != 2
    soil_z = 0.36

    # Grid cuts remain open so the joined three-cell bed has no duplicated divider walls.
    _box(
        mesh,
        -hx,
        hx,
        -hy,
        hy,
        0.0,
        base_z,
        source_key,
        materials["underside"],
        open_left,
        open_right,
    )
    _box(
        mesh,
        -hx,
        hx,
        -hy,
        -hy + wall,
        base_z * 0.82,
        wall_top,
        source_key,
        materials["wood"],
        open_left,
        open_right,
    )
    _box(
        mesh,
        -hx,
        hx,
        hy - wall,
        hy,
        base_z * 0.82,
        wall_top,
        source_key,
        materials["wood"],
        open_left,
        open_right,
    )
    if not open_left:
        _box(
            mesh,
            -hx,
            -hx + wall,
            -hy + wall - 0.001,
            hy - wall + 0.001,
            base_z * 0.82,
            wall_top,
            materials["wood"],
            materials["wood"],
        )
    if not open_right:
        _box(
            mesh,
            hx - wall,
            hx,
            -hy + wall - 0.001,
            hy - wall + 0.001,
            base_z * 0.82,
            wall_top,
            materials["wood"],
            materials["wood"],
        )

    _box(
        mesh,
        -hx,
        hx,
        -hy + wall * 0.82,
        hy - wall * 0.82,
        base_z * 0.9,
        soil_z,
        source_key,
        materials["soil"],
        open_left,
        open_right,
    )

    # A thick, uneven earth/mulch rim surrounds the filled opening.
    left = 0.50 - 0.01 * gx
    right = left - 0.01
    middle = (left + right) / 2
    crest = (0.055, 0.07, 0.055)[gx]
    heights = [
        left - 0.01,
        middle - 0.01 + crest,
        right - 0.01,
        right,
        right + 0.005,
        middle + 0.005 + crest,
        left + 0.005,
        left,
    ]
    _ring(
        mesh,
        source_key,
        materials["rim"],
        (0.5, 0.385),
        (-0.422 if not open_left else -0.5),
        (0.422 if not open_right else 0.5),
        0.297,
        wall_top - 0.035,
        heights,
        open_left,
        open_right,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("GroupName") != "ESHF_farming box06"
        or props.get("CustomName") != "case"
    ):
        raise ValueError(f"Unexpected farming-box metadata for {name}")
    facing, grid = NAMES[name]
    if (props.get("Facing"), props.get("SpriteGridPos")) != (facing, grid):
        raise ValueError(f"Unexpected facing/grid metadata for {name}")
    if "IsLow" not in props or props.get("PickUpWeight") != "20":
        raise ValueError(f"Unexpected placement/weight metadata for {name}")
    source_key, materials = _materials(
        images, name, values, image, source_art or {name: (values, image)}
    )
    mesh = _planter(source_key, materials, grid)
    description = "Closed soil-filled wooden planter cell with four joined plank walls, floor board, textured soil surface, and raised irregular perimeter rim"
    return mesh, description
