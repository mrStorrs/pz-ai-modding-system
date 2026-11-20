"""Source-shaped two-cell high library bookshelf with individually supported books."""

from PIL import Image, ImageEnhance

from model_geometry import Mesh
from mesh_clip import partition

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(16, 22)}
PREFIX = "library_high_bookshelf_"


def _pixel_box(mesh, bounds, material, front=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    x0, x1, y0, y1, z0, z1 = bounds
    for i in range(start, len(mesh.faces)):
        points, key, _uv = mesh.faces[i]
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda j: abs(normal[j]))
        if axis == 0:
            uaxis, vaxis = 1, 2
        elif axis == 1:
            uaxis, vaxis = 0, 2
        else:
            uaxis, vaxis = 0, 1
        lows = (x0, y0, z0)
        spans = (x1 - x0, y1 - y0, z1 - z0)
        uv = [
            (
                (p[uaxis] - lows[uaxis]) / spans[uaxis],
                (p[vaxis] - lows[vaxis]) / spans[vaxis],
            )
            for p in points
        ]
        if front and axis == 1 and normal[1] > 0:
            key = front
        mesh.faces[i] = (points, key, uv)


def _opaque_surface(source, crop, key, images, size=None, gain=1.0):
    if key in images:
        return key
    piece = source.crop(crop)
    alpha = piece.getchannel("A")
    if alpha.getextrema()[0] < 240:
        raise ValueError(f"Finish crop {crop} includes transparent source pixels")
    piece = piece.convert("RGB")
    if size:
        piece = piece.resize(size, Image.Resampling.BICUBIC)
    piece = ImageEnhance.Brightness(piece).enhance(gain).convert("RGBA")
    piece.putalpha(255)
    images[key] = piece
    return key


def _materials(images, source_art):
    prefix = PREFIX
    if prefix + "wood_front" in images:
        return
    back = source_art["shisan_rpd6_18"][1]
    _opaque_surface(
        back, (28, 78, 42, 151), prefix + "wood_back", images, (48, 96), 1.25
    )
    front = source_art["shisan_rpd6_18"][1]
    _opaque_surface(
        front, (28, 78, 42, 151), prefix + "wood_front", images, (48, 96), 1.43
    )
    _opaque_surface(
        front, (28, 78, 42, 151), prefix + "wood_crown", images, (64, 32), 1.65
    )
    _opaque_surface(
        front, (28, 78, 42, 151), prefix + "cabinet_wood", images, (64, 48), 1.35
    )
    # Distinct source-pixel spine crops become the faces of separate solid books.
    row_boxes = (
        (61, 72),
        (78, 87),
        (98, 107),
        (119, 129),
        (141, 151),
        (163, 173),
    )
    source_books = (
        (
            "shisan_rpd6_16",
            (30, 33, 36, 39, 42, 45, 48, 51, 54, 57, 60),
            (38, 79, 42, 86),
        ),
        (
            "shisan_rpd6_17",
            (34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54),
            (39, 79, 43, 86),
        ),
    )
    for side, (name, x_starts, edge_crop) in enumerate(source_books):
        source = source_art[name][1]
        for row, (y0, y1) in enumerate(row_boxes):
            for book, x0 in enumerate(x_starts):
                key = prefix + f"spine_{side}_{row}_{book}"
                _opaque_surface(source, (x0, y0, x0 + 2, y1), key, images, (8, 32), 1.5)
        sample = source.crop(edge_crop).convert("RGB")
        color = tuple(
            round(sum(sample.getchannel(c).getdata()) / (sample.width * sample.height))
            for c in range(3)
        )
        edge = Image.new("RGBA", (8, 16), color + (255,))
        images[prefix + f"book_edges_{side}"] = ImageEnhance.Brightness(edge).enhance(
            1.4
        )
    images[prefix + "dark_wood"] = Image.new("RGBA", (16, 16), (42, 22, 13, 255))


def _cabinet(mesh, wood, dark, base):
    _pixel_box(mesh, (-0.46, 1.46, -0.29, 0.25, 0.075, 0.395), wood)
    _pixel_box(mesh, (-0.48, 1.48, -0.31, 0.29, 0.0, 0.10), dark)
    _pixel_box(mesh, (-0.49, 1.49, -0.32, 0.30, 0.095, 0.145), base)
    _pixel_box(mesh, (-0.45, 1.45, -0.26, 0.27, 0.142, 0.18), wood)
    # Four inset raised-panel doors are separate supported faces over the cabinet body.
    for x0, x1 in ((-0.405, -0.03), (0.03, 0.405), (0.595, 0.97), (1.03, 1.405)):
        _pixel_box(mesh, (x0, x1, 0.246, 0.266, 0.185, 0.371), base)
        _pixel_box(mesh, (x0 + 0.035, x1 - 0.035, 0.264, 0.276, 0.218, 0.342), wood)
        _pixel_box(mesh, (x0 + 0.052, x1 - 0.052, 0.274, 0.282, 0.233, 0.327), dark)
        _pixel_box(mesh, (x0 + 0.065, x1 - 0.065, 0.280, 0.289, 0.245, 0.315), wood)


def _arch(mesh, x0, x1, z, wood):
    # Short closed tube segments form the source's raised arch over each top book row.
    import math

    for i in range(10):
        t0 = i / 10
        t1 = (i + 1) / 10
        a = (x0 + (x1 - x0) * t0, 0.272, z + 0.10 * math.sin(math.pi * t0))
        b = (x0 + (x1 - x0) * t1, 0.272, z + 0.10 * math.sin(math.pi * t1))
        mesh.segment(a, b, 0.018, wood, 6)


def _books(mesh, bay_x0, bay_x1, shelf_levels, source_side):
    # Five groups show row-specific paper colors; each volume is a closed box resting on a shelf.
    edges = PREFIX + f"book_edges_{source_side}"
    for row, z0 in enumerate(shelf_levels[:-1]):
        base = z0 + 0.032
        top = shelf_levels[row + 1] - 0.022
        span = top - base
        count = 11 if row % 3 else 10
        gap = 0.008
        usable = bay_x1 - bay_x0 - 0.036
        step = usable / count
        height_jitter = (0.0, -0.012, 0.008, -0.005, 0.013, -0.009, 0.004)
        for i in range(count):
            width = step - gap
            x0 = bay_x0 + 0.018 + i * step + gap / 2
            x1 = x0 + width
            h = max(
                0.11,
                min(span - 0.018, span + height_jitter[(i + row) % len(height_jitter)]),
            )
            z1 = base + h
            front = PREFIX + f"spine_{source_side}_{row}_{i % 11}"
            # Each book body touches the shelf; its printed spine has its own source crop.
            _pixel_box(mesh, (x0, x1, -0.005, 0.225, base, z1), edges, front)


def build(images, source_art):
    _materials(images, source_art)
    p = PREFIX
    mesh = Mesh()
    wood = p + "wood_front"
    back = p + "wood_back"
    dark = p + "dark_wood"
    crown = p + "wood_crown"
    cabinet = p + "cabinet_wood"

    # The back is continuous and closed; joints and rails correspond to source seams.
    _pixel_box(mesh, (-0.45, 1.45, -0.281, -0.239, 0.115, 1.917), back)
    for x0, x1 in ((-0.49, -0.425), (0.425, 0.575), (1.425, 1.49)):
        _pixel_box(mesh, (x0, x1, -0.286, 0.27, 0.119, 1.917), wood)
    _pixel_box(mesh, (-0.46, 1.46, -0.27, 0.28, 1.766, 1.938), wood)
    _pixel_box(mesh, (-0.51, 1.51, -0.34, 0.32, 1.906, 1.97), dark)
    _pixel_box(mesh, (-0.53, 1.53, -0.36, 0.34, 1.967, 2.02), crown)
    _pixel_box(mesh, (-0.50, 1.50, -0.33, 0.31, 2.016, 2.045), dark)
    _pixel_box(mesh, (-0.47, 1.47, -0.30, 0.28, 2.042, 2.075), crown)

    # Six front-facing shelves span two individually framed bays.
    levels = (0.40, 0.635, 0.87, 1.105, 1.34, 1.575, 1.81)
    for row, z in enumerate(levels):
        _pixel_box(mesh, (-0.432, 0.432, -0.245, 0.245, z, z + 0.035), wood)
        _pixel_box(mesh, (0.567, 1.432, -0.245, 0.245, z, z + 0.035), wood)
        _pixel_box(mesh, (-0.425, 0.425, 0.238, 0.274, z + 0.004, z + 0.032), dark)
        _pixel_box(mesh, (0.575, 1.425, 0.238, 0.274, z + 0.004, z + 0.032), dark)
        _pixel_box(mesh, (-0.425, 0.425, 0.267, 0.294, z + 0.005, z + 0.031), wood)
        _pixel_box(mesh, (0.575, 1.425, 0.267, 0.294, z + 0.005, z + 0.031), wood)
    # The uppermost opening has the arched trim visible in both source front sections.
    _arch(mesh, -0.436, 0.435, 1.671, dark)
    _arch(mesh, 0.564, 1.434, 1.671, dark)
    for bay, (lo, hi) in enumerate(((-0.405, 0.405), (0.595, 1.405))):
        _books(mesh, lo, hi, levels, bay)

    # Source-visible backboard cross braces and panel seams are real raised wood strips.
    for z in (0.63, 1.34, 1.77):
        _pixel_box(mesh, (-0.45, 1.45, -0.304, -0.274, z, z + 0.028), dark)
        _pixel_box(mesh, (-0.45, 1.45, -0.315, -0.299, z + 0.004, z + 0.022), wood)
    for x in (-0.01, 0.99):
        _pixel_box(mesh, (x - 0.018, x + 0.018, -0.30, -0.279, 0.18, 1.89), wood)
    _cabinet(mesh, cabinet, dark, wood)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("High bookshelf requires all original facing sprites")
    mesh = build(images, source_art)
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (0, 1)) if props["Facing"] in ("E", "W") else ((0, 0), (1, 0))
    )
    # Match the observed two-cell footprint while keeping its 2.075-unit height.
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [(0.5 + (x - 0.5) * 0.8, y * 0.8, z * 1.18) for x, y, z in points],
            material,
            uv,
        )
    turn, dx, dy, anchor = {
        "E": (270, 0, 1, (0.180, -0.648)),
        "N": (180, 1, 0, (0.508, -0.179)),
        "W": (90, 0, 0, (0.828, -0.516)),
    }[props["Facing"]]
    mesh = mesh.transformed(turn, dx=dx, dy=dy)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    section = partition(mesh.transformed(dx=-gx, dy=-gy), p)
    section = section.transformed(dx=anchor[0], dy=anchor[1])
    return (
        section,
        "Two-cell dark walnut library bookcase with six supported rows of individual books, raised crown, paneled lower doors and solid finished back",
    )
