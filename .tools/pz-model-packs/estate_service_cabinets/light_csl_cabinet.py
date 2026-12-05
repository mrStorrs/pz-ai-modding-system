"""Finite source-fitted medical display cabinet for Estate 39 Miku CSL."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_furniture_light01_36", "robin_furniture_light01_37"}
CANONICAL = "robin_furniture_light01_37"
PREFIX = "estate_miku_cabinet_"
K = 78.383666


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _screen_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _field(canvas, key, fallback, predicate=None):
    out = Image.new("RGBA", canvas.size, (*fallback, 255))
    src, dst = canvas.load(), out.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = src[x, y]
            if a >= 32 and (predicate is None or predicate(x, y, r, g, b, a)):
                inv = 255 - a
                dst[x, y] = (
                    (r * a + fallback[0] * inv + 127) // 255,
                    (g * a + fallback[1] * inv + 127) // 255,
                    (b * a + fallback[2] * inv + 127) // 255,
                    255,
                )
    return out


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _mapped_materials(mesh, projected):
    faces = []
    for points, material, uv in mesh.faces:
        if material in projected:
            uv = [_screen_uv(p) for p in points]
        faces.append((points, material, uv))
    mesh.faces = faces


def _fit_projected_bounds(mesh):
    z_scale = 0.991
    mesh.faces = [
        (
            [(x - 0.015625, y - 0.015625, z * z_scale) for x, y, z in points],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    for face_index, normals in mesh.face_normals.items():
        scaled = [(x, y, z / z_scale) for x, y, z in normals]
        lengths = [math.sqrt(x * x + y * y + z * z) for x, y, z in scaled]
        mesh.face_normals[face_index] = [
            (x / n, y / n, z / n) for (x, y, z), n in zip(scaled, lengths)
        ]


def _front_point(u, v, y):
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _shell(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    xa,
    xb,
    za,
    zb,
    case,
    plain,
    marked,
    trim,
    door,
    interior,
):
    yb = y0 + 0.052
    # Outer carcass, front ring, and recessed aperture walls form one closed shell.
    for xa0, xb0 in ((x0, xa), (xa, xb), (xb, x1)):
        for za0, zb0 in ((z0, za), (za, zb), (zb, z1)):
            mesh.face(
                [(xa0, y0, za0), (xb0, y0, za0), (xb0, y0, zb0), (xa0, y0, zb0)], plain
            )
    for za0, zb0 in ((z0, za), (za, zb), (zb, z1)):
        mesh.face([(x0, y0, za0), (x0, y0, zb0), (x0, y1, zb0), (x0, y1, za0)], plain)
        mesh.face([(x1, y0, za0), (x1, y1, za0), (x1, y1, zb0), (x1, y0, zb0)], marked)
    for xa0, xb0 in ((x0, xa), (xa, xb), (xb, x1)):
        mesh.face([(xa0, y0, z1), (xb0, y0, z1), (xb0, y1, z1), (xa0, y1, z1)], plain)
        mesh.face([(xa0, y0, z0), (xa0, y1, z0), (xb0, y1, z0), (xb0, y0, z0)], plain)
    for za0, zb0 in ((z0, za), (za, zb), (zb, z1)):
        mesh.face([(x0, y1, za0), (x0, y1, zb0), (xa, y1, zb0), (xa, y1, za0)], trim)
        mesh.face([(xb, y1, za0), (xb, y1, zb0), (x1, y1, zb0), (x1, y1, za0)], trim)
    mesh.face([(xa, y1, z0), (xa, y1, za), (xb, y1, za), (xb, y1, z0)], door)
    mesh.face([(xa, y1, zb), (xa, y1, z1), (xb, y1, z1), (xb, y1, zb)], case)
    mesh.face([(xa, yb, za), (xa, yb, zb), (xb, yb, zb), (xb, yb, za)], interior)
    mesh.face([(xa, yb, za), (xa, y1, za), (xa, y1, zb), (xa, yb, zb)], interior)
    mesh.face([(xb, yb, za), (xb, yb, zb), (xb, y1, zb), (xb, y1, za)], interior)
    mesh.face([(xa, yb, zb), (xa, y1, zb), (xb, y1, zb), (xb, yb, zb)], interior)
    mesh.face([(xa, yb, za), (xb, yb, za), (xb, y1, za), (xa, y1, za)], interior)


def _bottle(mesh, center, rx, ry, height, material, cap):
    x, y, z = center
    base = z - height / 2
    levels = (
        (base, rx),
        (base + height * 0.72, rx * 0.92),
        (base + height * 0.83, rx * 0.55),
        (base + height, rx * 0.55),
    )
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 8),
                y + ry * (r / rx) * math.sin(i * math.tau / 8),
                z0,
            )
            for i in range(8)
        ]
        for z0, r in levels
    ]
    mesh.face(list(reversed(rings[0])), material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(rings[-1], cap)


def _build_s(name, canvas, images):
    mesh = Mesh()
    case = f"{PREFIX}{name}_case"
    plain = f"{PREFIX}{name}_plain"
    marked = f"{PREFIX}{name}_marked"
    trim = f"{PREFIX}{name}_trim"
    contents = f"{PREFIX}{name}_contents"
    door = f"{PREFIX}{name}_door"
    interior = f"{PREFIX}{name}_interior"
    glass = f"{PREFIX}{name}_glass"
    cap = f"{PREFIX}{name}_caps"
    shelf = f"{PREFIX}{name}_shelves"
    warning = f"{PREFIX}{name}_warning"
    case_pixels = lambda x, y, r, g, b, a: (
        (min(r, g, b) > 138 and max(r, g, b) - min(r, g, b) < 52)
        or (y > 205 and max(r, g, b) < 75)
    )
    mark_pixels = lambda x, y, r, g, b, a: (
        case_pixels(x, y, r, g, b, a) or (g >= r + 15 and b >= r + 10 and y < 160)
    )
    images[case] = _field(canvas, case, (224, 224, 218), case_pixels)
    samples = [
        (r, g, b)
        for r, g, b, a in canvas.getdata()
        if a >= 128 and min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 50
    ]
    base = (
        tuple(sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3))
        if samples
        else (224, 224, 218)
    )
    # Sample the lower side panel in isometric coordinates to carry its worn paint around the case.
    panel = Image.new("RGBA", (20, 26), (*base, 255))
    for v in range(panel.height):
        for u in range(panel.width):
            x = 96 + u if name == CANONICAL else 31 - u
            y = 157 + v - u // 2
            pixel = canvas.getpixel((x, y))
            if pixel[3] == 255 and min(pixel[:3]) > 80 and max(pixel[:3]) - min(pixel[:3]) < 45:
                panel.putpixel((u, v), pixel)
    images[plain] = panel
    images[marked] = _field(canvas, marked, (224, 224, 218), mark_pixels)
    images[trim] = _field(
        canvas,
        trim,
        (44, 145, 144),
        lambda x, y, r, g, b, a: g > b * 1.06 and g > r * 0.84 and y < 220,
    )
    images[contents] = Image.new("RGBA", (4, 4), (154, 194, 197, 255))
    images[door] = _field(
        canvas,
        door,
        (26, 29, 29),
        lambda x, y, r, g, b, a: 18 <= x <= 94 and 167 <= y <= 224,
    )
    images[interior] = Image.new("RGBA", (4, 4), (66, 99, 101, 255))
    images[cap] = Image.new("RGBA", (4, 4), (174, 206, 205, 255))
    images[shelf] = Image.new("RGBA", (4, 4), (154, 189, 192, 255))
    images[glass] = Image.new("RGBA", (4, 4), (115, 179, 185, 36))
    images[warning] = _field(canvas, warning, (238, 177, 12))

    cx, cy = -0.01, -0.15
    width, depth, height = 0.95, 0.60, 1.80
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    fx0, fx1 = x0 + 0.065, x1 - 0.065
    front = y1
    back = y0 + 0.052
    zlo, zhi = 0.70, 1.70
    _shell(
        mesh,
        x0,
        x1,
        y0,
        y1,
        0,
        height,
        fx0,
        fx1,
        zlo,
        zhi,
        case,
        plain,
        marked,
        trim,
        door,
        interior,
    )

    service = f"{PREFIX}{name}_service"
    images[service] = Image.new("RGBA", (4, 4), (152, 157, 155, 255))
    _box(mesh, (x0 + 0.095, x1 - 0.095, y0 - 0.009, y0 + 0.001, 0.15, 0.54), service)
    for z in (0.235, 0.261, 0.287, 0.313):
        _box(mesh, (x0 + 0.17, x1 - 0.17, y0 - 0.014, y0 - 0.008, z, z + 0.009), plain)

    # Recessed display cavity and its real horizontal shelves.
    for z in (1.32, 0.89):
        _box(mesh, (fx0 + 0.015, fx1 - 0.015, back, front - 0.025, z - 0.023, z), shelf)
    # Thin pane sits in the opening; opaque contents and shelves remain behind it.
    _box(
        mesh,
        (
            fx0 - 0.003,
            fx1 + 0.003,
            front - 0.002,
            front + 0.005,
            zlo - 0.003,
            zhi + 0.003,
        ),
        glass,
    )
    # The amber hazard sticker is printed on the outside of the pane.
    panel_x0, panel_x1 = -0.355, -0.125
    panel_y = front + 0.006
    mesh.face(
        [
            (panel_x0, panel_y, 0.925),
            (panel_x0, panel_y, 1.125),
            (panel_x1, panel_y, 1.125),
            (panel_x1, panel_y, 0.925),
        ],
        warning,
    )

    # Actual source-visible cartons, jars, and vials sit on their shelf surfaces.
    for i, u in enumerate((35, 40)):
        pos = _front_point(u, 105, 0.075)
        h = 0.18 + 0.012 * (i % 2)
        x, y, z = pos
        _box(
            mesh, (x - 0.021, x + 0.021, y - 0.032, y + 0.032, 1.32, 1.32 + h - 0.018), contents
        )
        _box(
            mesh,
            (x - 0.024, x + 0.024, y - 0.035, y + 0.035, 1.32 + h - 0.018, 1.32 + h),
            cap,
        )
    for u in (48, 54, 60, 66, 72, 78):
        x, y, z = _front_point(u, 105, 0.075)
        _bottle(mesh, (x, y, 1.32 + 0.19 / 2), 0.024, 0.028, 0.19, contents, cap)
    for i, u in enumerate((36, 44, 54, 64, 74)):
        x, y, z = _front_point(u, 128, 0.075)
        _bottle(mesh, (x, y, 0.89 + 0.22 / 2), 0.039, 0.043, 0.22, contents, cap)
    for i, u in enumerate((35, 40, 45, 50, 55, 60, 65, 70, 75, 80)):
        x, y, z = _front_point(u, 158, 0.075)
        _bottle(mesh, (x, y, zlo + 0.10 / 2), 0.025, 0.030, 0.10, contents, cap)

    # Pull and hinge hardware are closed pieces on the solid lower door panel.
    door_x0, door_x1 = x0 + 0.06, x1 - 0.06
    hx = door_x1 - 0.11
    hz = 0.53
    _box(
        mesh,
        (hx - 0.055, hx + 0.055, front - 0.003, front + 0.045, hz - 0.018, hz + 0.018),
        cap,
    )
    _box(
        mesh,
        (hx - 0.045, hx + 0.045, front + 0.043, front + 0.051, hz - 0.010, hz + 0.010),
        trim,
    )
    for z in (0.44, 0.56, 0.62):
        _box(
            mesh,
            (
                door_x0 - 0.008,
                door_x0 + 0.012,
                front - 0.002,
                front + 0.032,
                z - 0.022,
                z + 0.022,
            ),
            cap,
        )
    return mesh, (case, marked, trim, door, warning)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    required = ("Miku CSL", "Cabinet")
    if (props.get("GroupName"), props.get("CustomName")) != required or props.get(
        "Facing"
    ) not in ("S", "E"):
        raise ValueError(f"Unexpected CSL cabinet metadata: {props}")
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source canvas/packing: {values} / {image.size}")
    if source_art is None or CANONICAL not in source_art:
        raise ValueError("Canonical S-facing cabinet source is required")
    s_values, s_image = source_art[CANONICAL]
    s_canvas = _source_canvas(s_values, s_image)
    canvas = _source_canvas(values, image)
    build_canvas = canvas if props["Facing"] == "E" else s_canvas
    mesh, projected = _build_s(name, build_canvas, images)
    if props["Facing"] == "E":
        # The E source mirrors the visible cabinet side as well as the door face.
        mesh.faces = [
            ([(y, x, z) for x, y, z in reversed(points)], material, uv[::-1])
            for points, material, uv in mesh.faces
        ]
        mesh.face_normals = {
            i: [(ny, nx, nz) for nx, ny, nz in reversed(normals)]
            for i, normals in mesh.face_normals.items()
        }
    _fit_projected_bounds(mesh)
    _mapped_materials(mesh, projected)
    description = "Floor-standing medicine cabinet with a glazed stocked display, two supported shelves, lower door, printed side emblem, rear service hatch, and vented base"
    return mesh, description
