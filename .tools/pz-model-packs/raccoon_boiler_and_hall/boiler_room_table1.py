"""Build the source-matched low work table and visible tabletop contents."""

from PIL import Image

from model_geometry import Mesh


NAMES = ("shisan_rpd5_28", "shisan_rpd5_29")
ANGLES = {"S": 0, "E": 270}
SOURCES = {"S": NAMES[0], "E": NAMES[1]}


def _sample(image, bounds):
    x0, y0, x1, y1 = bounds
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 200
    ]
    if not pixels:
        raise ValueError(f"No opaque source samples in {bounds}")
    pixels.sort(key=lambda color: color[0])
    return tuple(sorted(color[i] for color in pixels)[len(pixels) // 2] for i in range(3))


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _full_source(images, facing, source_entry, wood):
    key = "boiler_table1_source_" + facing.lower()
    if key not in images:
        values, art = source_entry
        canvas = Image.new("RGBA", (values[-2], values[-1]), wood + (255,))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def _outline(hx, hy, bevel):
    return [
        (-hx + bevel, -hy),
        (hx - bevel, -hy),
        (hx, -hy + bevel),
        (hx, hy - bevel),
        (hx - bevel, hy),
        (-hx + bevel, hy),
        (-hx, hy - bevel),
        (-hx, -hy + bevel),
    ]


def _slab(mesh, hx, hy, z0, z1, bevel, material):
    outline = _outline(hx, hy, bevel)
    low = [(x, y, z0) for x, y in outline]
    high = [(x, y, z1) for x, y in outline]
    mesh.face(low[::-1], material)
    mesh.face(high, material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([low[i], low[j], high[j], high[i]], material)


def _cylinder(mesh, x, y, z0, radius, height, material, sides=10):
    import math

    low = [
        (x + radius * math.cos(i * math.tau / sides), y + radius * math.sin(i * math.tau / sides), z0)
        for i in range(sides)
    ]
    high = [(px, py, z0 + height) for px, py, _ in low]
    mesh.face(low[::-1], material)
    mesh.face(high, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], material)


def _table(images):
    wood = _material(images, "boiler_table1_wood", (117, 82, 49))
    edge = _material(images, "boiler_table1_edge", (79, 62, 42))
    leg = _material(images, "boiler_table1_leg", (94, 91, 58))
    cloth = _material(images, "boiler_table1_cloth", (207, 204, 186))
    tin = _material(images, "boiler_table1_tin", (87, 103, 75))
    tin_rim = _material(images, "boiler_table1_tin_rim", (147, 126, 86))
    tin_top = _material(images, "boiler_table1_tin_top", (113, 131, 91))
    red = _material(images, "boiler_table1_red_object", (151, 56, 32))
    dark = _material(images, "boiler_table1_dark_object", (43, 43, 39))

    m = Mesh()
    _slab(m, 0.410, 0.235, 0.455, 0.520, 0.035, wood)

    for x in (-0.345, 0.345):
        for y in (-0.170, 0.170):
            m.box(x - 0.026, x + 0.026, y - 0.026, y + 0.026, 0.0, 0.458, leg)

    for y in (-0.181, 0.181):
        m.box(-0.320, 0.320, y - 0.018, y + 0.018, 0.385, 0.460, edge)
    for x in (-0.355, 0.355):
        m.box(x - 0.018, x + 0.018, -0.145, 0.145, 0.385, 0.460, edge)
    m.box(-.018,.018,-.174,.173,.205,.250,leg)
    for y in (-.170,.170):
        m.box(-.347,.347,y-.016,y+.016,.214,.238,leg)

    _slab(m, 0.132, 0.096, 0.519, 0.535, 0.014, cloth)
    m.box(-0.332, -0.200, 0.178, 0.195, 0.518, 0.528, cloth)
    for x in (-0.295, -0.265, -0.235):
        m.box(x - 0.006, x + 0.006, -0.058, 0.058, 0.519, 0.540, cloth)

    _cylinder(m, 0.275, -0.112, 0.519, 0.043, 0.048, tin)
    _cylinder(m, 0.275, -0.112, 0.563, 0.038, 0.006, tin_rim)
    _cylinder(m, 0.275, -0.112, 0.568, 0.029, 0.003, tin_top)

    m.box(-.279,-.229,-.008,.040,0,.014,red)
    m.segment((-0.335, 0.015, 0.045), (-0.185, 0.015, 0.045), 0.043, red, sides=10)
    m.segment((-0.222, 0.015, 0.045), (-0.178, 0.015, 0.045), 0.020, dark, sides=8)

    return m


def _project_uv(point, values):
    _, _, _, _, _, _, original_width, original_height = values
    scale = 1 if (original_width, original_height) == (64, 128) else 2
    x, y, z = point
    px = 32 * scale * (x - y) + original_width / 2
    py = original_height - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z
    return (px - 0.5) / (original_width - 1), (py - 0.5) / (original_height - 1)


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ANGLES:
        raise ValueError(f"Unexpected Table1 facing for {name}: {facing}")
    if source_art is None or any(source_name not in source_art for source_name in NAMES):
        raise ValueError("Table1 source finish requires both original facings")
    if props.get("CustomName") != "Table1" or props.get("Surface") != "18":
        raise ValueError(f"Unexpected Table1 properties for {name}")

    source_samples = [
        _sample(source_art[NAMES[0]][1], (14, 18, 69, 39)),
        _sample(source_art[NAMES[1]][1], (16, 20, 69, 64)),
    ]
    source_samples.sort(key=lambda color: color[0])
    wood_color = tuple(sorted(color[i] for color in source_samples)[1] for i in range(3))
    _material(images, "boiler_table1_wood", wood_color)
    source = _full_source(images, facing, source_art[SOURCES[facing]], wood_color)
    mesh = _table(images).transformed(dx=0.015, dy=0.235).transformed(ANGLES[facing])
    view = (0.58, 0.58, 0.0)
    faces = []
    for points, material, _ in mesh.faces:
        normal = _normal(points)
        visible = normal[0] * view[0] + normal[1] * view[1] > 1e-8 or normal[2] > 1e-8
        projected = [_project_uv(point, values) for point in points]
        in_bounds = all(-1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in projected)
        if visible and in_bounds and material not in {"boiler_table1_red_object", "boiler_table1_dark_object"}:
            faces.append((points, source, projected))
        else:
            faces.append((points, material, [(0.5, 0.5)] * len(points)))
    mesh.faces = faces
    return mesh, "Low freestanding wooden table with four floor-contact legs, shallow apron, pale folded cloth, small lidded top item, and red equipment canister beneath"
