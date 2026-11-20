"""Two-cell library bookcase with source-specific open front and wood back."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(22, 28)}
PREFIX = "library_short_bookshelf_"
FACING_CELLS = {
    "S": ((0, 0), (1, 0)),
    "N": ((0, 0), (1, 0)),
    "E": ((0, 0), (0, 1)),
    "W": ((0, 0), (0, 1)),
}


def sample(images, source_art, name, box):
    key = PREFIX + name
    if key not in images:
        source_index = 22 if name == "back" else (25 if name == "book_red" else 24)
        art = source_art[f"shisan_rpd6_{source_index}"][1]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        values = source_art[f"shisan_rpd6_{source_index}"][0]
        canvas.alpha_composite(art, (values[4], values[5]))
        patch = canvas.crop(box).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 220:
            raise ValueError(f"Source sample is not fully opaque: {name}")
        patch.putalpha(255)
        if name.startswith("book_"):
            patch = patch.resize((1, 1), Image.Resampling.BOX)
        images[key] = patch
    return key


def planar(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda i: spans[i], reverse=True)[:2]
    lo = [min(p[i] for p in points) for i in axes]
    hi = [max(p[i] for p in points) for i in axes]
    return [
        tuple(
            (p[a] - low) / (high - low) if high > low else 0.5
            for a, low, high in zip(axes, lo, hi)
        )
        for p in points
    ]


def add_box(mesh, bounds, key, material_by_axis=None):
    start = len(mesh.faces)
    mesh.box(*bounds, key)
    for i in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[i]
        axis = next(
            j
            for j in range(3)
            if max(p[j] for p in points) - min(p[j] for p in points) < 1e-9
        )
        side = (
            "max"
            if points[0][axis] > (bounds[2 * axis] + bounds[2 * axis + 1]) / 2
            else "min"
        )
        mapping = material_by_axis or {}
        face_key = mapping.get((axis, side), mapping.get(axis, key))
        mesh.faces[i] = (points, face_key, planar(points))


def whole(images, source_art, facing):
    wood_front = sample(images, source_art, "front_wood", (68, 82, 77, 108))
    wood_edge = sample(images, source_art, "edge_wood", (72, 60, 83, 68))
    wood_back = sample(images, source_art, "back", (26, 130, 40, 153))
    book_patches = [
        sample(images, source_art, "book_green", (65, 145, 77, 158)),
        sample(images, source_art, "book_cream", (65, 164, 77, 172)),
        sample(images, source_art, "book_red", (62, 144, 73, 157)),
        sample(images, source_art, "book_brown", (60, 155, 71, 164)),
        sample(images, source_art, "book_blue", (58, 145, 68, 158)),
    ]
    dark = sample(images, source_art, "shadow", (65, 98, 78, 106))
    brass = sample(images, source_art, "ornament", (60, 99, 74, 110))
    m = Mesh()
    # Two-cell-wide, finite carcass. The closed back remains visible from N.
    add_box(
        m,
        (0.03, 1.97, -0.25, -0.19, 0.08, 1.66),
        wood_back,
        {
            (0, "min"): wood_edge,
            (0, "max"): wood_edge,
            (1, "min"): wood_back,
            (1, "max"): wood_front,
            (2, "min"): wood_edge,
            (2, "max"): wood_front,
        },
    )
    # Side stiles are deep structural posts with recessed inner surfaces.
    for x in (0.035, 1.905):
        add_box(
            m,
            (x, x + 0.06, -0.22, 0.31, 0.05, 1.73),
            wood_front,
            {
                (0, "min"): wood_edge,
                (0, "max"): wood_edge,
                (1, "min"): wood_back,
                (1, "max"): wood_front,
                (2, "min"): wood_edge,
                (2, "max"): wood_front,
            },
        )
    # Closed toe cabinet and grounded plinth.
    add_box(m, (0.045, 1.955, -0.26, 0.32, 0.05, 0.39), wood_front)
    add_box(m, (0.0, 2.0, -0.29, 0.35, 0.0, 0.095), wood_edge)
    add_box(
        m,
        (0.0, 2.0, -0.30, 0.36, 1.66, 1.75),
        wood_front,
        {(1, "min"): wood_back, (1, "max"): wood_front, (2, "max"): wood_edge},
    )
    add_box(m, (0.025, 1.975, -0.28, 0.34, 1.557, 1.665), wood_front)
    # Open book bays with three continuous shelves and dark recessed backs.
    for z0, z1 in ((0.43, 0.78), (0.81, 1.16), (1.19, 1.55)):
        add_box(m, (0.105, 1.895, -0.194, -0.176, z0, z1), dark)
    for z in (0.40, 0.78, 1.16, 1.56):
        add_box(
            m,
            (0.092, 1.908, -0.197, 0.236, z, z + 0.035),
            wood_edge,
            {
                0: wood_edge,
                1: wood_edge,
                2: wood_front,
                3: wood_front,
                4: wood_front,
                5: wood_front,
            },
        )
        add_box(m, (0.101, 1.903, 0.229, 0.28, z - 0.015, z + 0.030), wood_front)
    # Four book rows are independent closed spines, varied to match the observed
    # green, cream and red runs while remaining real, supported geometry.
    rows = ((0.435, 0.775, 0), (0.815, 1.155, 1), (1.195, 1.555, 2))
    for row_index, (z0, z1, palette_offset) in enumerate(rows):
        x = 0.14
        spine = 0
        while x < 1.86:
            cell = 0 if x < 1.0 else 1
            if facing == "S" and cell == 0 and row_index == 0:
                x = 1.0
                continue
            widths = (0.047, 0.060, 0.052, 0.043, 0.065, 0.050)
            width = widths[(spine + row_index) % len(widths)]
            x1 = min(x + width, 1.88)
            height = z1 - z0 - (0.012 if spine % 4 == 0 else 0.0)
            row_palette = palette_offset
            if facing == "S":
                row_palette = (
                    (1, 2, 3)[row_index] if cell == 0 else (0, 1, 2)[row_index]
                )
            key = book_patches[(row_palette + spine // 3) % len(book_patches)]
            add_box(m, (x, x1, 0.198, 0.325, z0 - 0.008, z0 + height), key)
            # Thin raised spine bands and small gilt marks follow each book face.
            if spine % 3 == 0:
                add_box(
                    m,
                    (x + 0.008, x1 - 0.008, 0.322, 0.330, z0 + 0.035, z0 + 0.043),
                    brass,
                )
                add_box(
                    m,
                    (x + 0.008, x1 - 0.008, 0.322, 0.330, z1 - 0.045, z1 - 0.037),
                    brass,
                )
            x = x1 + 0.006
            spine += 1
    # Carved crest: stepped rails and a supported curved profile above the bays.
    add_box(m, (0.105, 1.895, -0.19, 0.13, 1.57, 1.61), wood_front)
    for x in (
        0.16,
        0.30,
        0.44,
        0.58,
        0.72,
        0.86,
        1.00,
        1.14,
        1.28,
        1.42,
        1.56,
        1.70,
        1.84,
    ):
        add_box(m, (x, x + 0.025, 0.126, 0.148, 1.586, 1.604), brass)
    add_box(m, (0.10, 1.90, -0.20, 0.17, 1.605, 1.669), wood_edge)
    # A segmented raised arch follows the carved crown and is anchored at both ends.
    arc = []
    for step in range(17):
        angle = math.pi * step / 16
        arc.append(
            (1.0 + 0.76 * math.cos(angle), 0.173, 1.605 + 0.105 * math.sin(angle))
        )
    for a, b in zip(arc, arc[1:]):
        m.segment(a, b, 0.010, brass, sides=6)
    for x in (0.24, 1.76):
        add_box(m, (x - 0.018, x + 0.018, 0.145, 0.181, 1.585, 1.625), brass)
    # Raised toe mouldings and lower cabinet inset panels.
    for x in (0.08, 0.68, 1.32):
        add_box(m, (x, x + 0.52, 0.317, 0.326, 0.105, 0.325), brass)
        add_box(m, (x + 0.025, x + 0.495, 0.322, 0.330, 0.13, 0.300), dark)
        add_box(m, (x + 0.045, x + 0.475, 0.328, 0.335, 0.15, 0.280), wood_front)
    m.faces = [
        (
            [
                ((x - 0.5) * 0.88 + 0.5, (y - 0.03) * 0.88 + 0.03, z * 0.92)
                for x, y, z in points
            ],
            key,
            uv,
        )
        for points, key, uv in m.faces
    ]
    return m.transformed(dx=-0.5)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All six source views are required")
    facing = props.get("Facing")
    if facing not in FACING_CELLS:
        raise ValueError(f"Unexpected facing: {facing}")
    local = dict(props)
    local["_GridCells"] = FACING_CELLS[facing]
    canonical = whole(images, source_art, facing).transformed(dx=0.133, dy=-0.289)
    canonical.faces = [
        ([(x, y, z * 1.07) for x, y, z in points], key, uv)
        for points, key, uv in canonical.faces
    ]
    mesh = orient(canonical, local)
    return (
        mesh,
        "Two-cell closed wood bookcase with open, stocked front bays, carved crest, lower panels, and a plain back",
    )
