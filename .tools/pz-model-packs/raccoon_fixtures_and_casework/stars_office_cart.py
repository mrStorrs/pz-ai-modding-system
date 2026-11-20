"""Build the Stars office two-tier utility cart and its two open cartons."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd5_80"
SLUG = "stars_office_cart"


def _mat(images, key, color):
    name = SLUG + "_" + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def _source_canvas(images, values, image):
    key = SLUG + "_source"
    if key not in images:
        canvas = Image.new("RGBA", (values[-2], values[-1]), (0, 0, 0, 0))
        canvas.alpha_composite(image, (values[4], values[5]))
        images[key] = canvas
    return key


def _project(point, values):
    x, y, z = point
    width, height = values[-2:]
    scale = width / 64
    px = 32 * scale * (x - y) + width / 2
    py = height - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z
    return ((px - 0.5) / (width - 1), (py - 0.5) / (height - 1))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _carton(mesh, x0, x1, y0, y1, z0, z1, cardboard, inside):
    inset = 0.017

    def outline(xa, xb, ya, yb, z):
        return [(xa, ya, z), (xb, ya, z), (xb, yb, z), (xa, yb, z)]

    low = outline(x0, x1, y0, y1, z0)
    rim = outline(x0, x1, y0, y1, z1)
    inner = outline(x0 + inset, x1 - inset, y0 + inset, y1 - inset, z1)
    basin = outline(x0 + inset, x1 - inset, y0 + inset, y1 - inset, z0 + 0.025)
    mesh.face(low[::-1], cardboard)
    mesh.face(basin, inside)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([low[i], low[j], rim[j], rim[i]], cardboard)
        mesh.face([rim[i], rim[j], inner[j], inner[i]], cardboard)
        mesh.face([inner[i], inner[j], basin[j], basin[i]], inside)


def _wheel(mesh, x, y, tire, hub):
    mesh.segment((x - 0.028, y, 0.083), (x + 0.028, y, 0.083), 0.081, tire, 10)
    mesh.segment((x + 0.018, y, 0.083), (x + 0.036, y, 0.083), 0.037, hub, 8)
    mesh.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0, 0.023, tire)


def _build(values, images):
    m = Mesh()
    steel = _mat(images, "steel", (183, 182, 172))
    edge = _mat(images, "steel_edge", (150, 151, 143))
    cardboard = _mat(images, "cardboard", (180, 148, 83))
    interior = _mat(images, "carton_interior", (48, 39, 23))
    tire = _mat(images, "tire", (31, 30, 27))
    hub = _mat(images, "hub", (86, 82, 73))

    # Two thin, lipped tray shelves are supported at all four corners.
    for z in (0.25, 0.94):
        _box(m, (-0.38, 0.38, -0.38, 0.38, z, z + 0.035), steel)
        for x in (-0.38, 0.38):
            _box(m, (x - 0.018, x + 0.018, -0.48, 0.48, z + 0.030, z + 0.105), edge)
        for y in (-0.38, 0.38):
            _box(m, (-0.38, 0.38, y - 0.018, y + 0.018, z + 0.028, z + 0.100), edge)

    # Four continuous corner uprights and raised push rails join both shelves.
    for x in (-0.36, 0.36):
        for y in (-0.36, 0.36):
            _box(m, (x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.13, 1.045), steel)
    for y in (-0.36, 0.36):
        _box(m, (-0.36, 0.36, y - 0.025, y + 0.025, 1.00, 1.045), edge)
    # A raised loop handle at the rear of the cart.
    _box(m, (-0.45, -0.405, -0.47, 0.47, 1.20, 1.245), steel)
    for y in (-0.45, 0.45):
        _box(m, (-0.449, -0.387, y - 0.022, y + 0.022, 0.985, 1.239), steel)

    # Casters have forks, round tires and visible center hubs at floor contact.
    for x in (-0.39, 0.39):
        for y in (-0.39, 0.39):
            _box(m, (x - 0.018, x + 0.018, y - 0.035, y + 0.035, 0.035, 0.19), edge)
            _wheel(m, x, y, tire, hub)

    # Matching open cartons occupy both shelves; the lower carton is partly hidden by the upper tray.
    _carton(m, -0.34, 0.34, -0.34, 0.34, 0.281, 0.79, cardboard, interior)
    _carton(m, -0.33, 0.33, -0.33, 0.33, 0.971, 1.43, cardboard, interior)
    m.box(-0.425, -0.317, -0.326, 0.326, 1.424, 1.442, cardboard)

    # Fit the cart footprint and height to the source projection, then sample
    # the source only on surfaces facing this view.
    visible = []
    for points, material, _uv in m.faces:
        scaled = [
            (p[0] * 0.60 + 0.0390625, p[1] * 0.60 - 0.0390625, p[2] * 0.68)
            for p in points
        ]
        n = _normal(scaled)
        uv = [_project(p, values) for p in scaled]
        if material in {cardboard, steel, edge} and (
            n[0] * 0.58 + n[1] * 0.58 > 1e-8 or n[2] > 1e-8
        ):
            visible.append((scaled, SLUG + "_source", uv))
        else:
            visible.append((scaled, material, [(0.5, 0.5)] * len(points)))
    m.faces = visible
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("CustomName") != "cart" or props.get("GroupName") != "Stars office":
        raise ValueError("Unexpected source metadata for Stars office cart")
    _source_canvas(images, values, image)
    mesh = _build(values, images)
    return (
        mesh,
        "Two-tier light-metal utility cart on four casters with source-observed open cartons on both trays",
    )
