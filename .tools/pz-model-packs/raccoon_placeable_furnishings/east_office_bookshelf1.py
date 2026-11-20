"""Source-matched, volumetric East District Office bookshelf."""

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd7_8", "shisan_rpd7_9"}
PREFIX = "east_office_bookshelf1_"
FACINGS = {"shisan_rpd7_8": 0, "shisan_rpd7_9": 270}
CAMERA = (0.6123, 0.6123, 0.5)
PROJECTION_Z = 78.383666


def source_canvas(images, source_art, name):
    key = PREFIX + "source_" + name
    if key not in images:
        values, art = source_art[name]
        canvas = Image.new("RGBA", (128, 256), (76, 43, 25, 255))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def sampled_material(images, source_art, name, rect, source_name):
    key = PREFIX + name
    if key not in images:
        values, art = source_art[source_name]
        canvas = Image.new("RGBA", (128, 256), (76, 43, 25, 255))
        canvas.alpha_composite(art, (values[4], values[5]))
        crop = canvas.crop(rect).resize((32, 32), Image.Resampling.BICUBIC)
        crop.putalpha(Image.new("L", crop.size, 255))
        images[key] = crop
    return key


def add_box(boxes, bounds, material):
    bounds = tuple(round(value, 8) for value in bounds)
    if any(bounds[i + 1] <= bounds[i] for i in (0, 2, 4)):
        raise ValueError(f"Empty bookshelf solid: {bounds}")
    boxes.append((bounds, material))


def shelf_contents(boxes):
    wood = "wood_hidden"
    dark = "dark_hidden"
    file = "file_hidden"
    paper = "paper_hidden"
    blue = "blue_hidden"

    # Full-depth structural shell, assembled as overlapping solids then emitted
    # only on the external union boundary.
    add_box(boxes, (-0.48, -0.405, -0.27, 0.255, 0, 1.425), wood)
    add_box(boxes, (0.405, 0.48, -0.27, 0.255, 0, 1.425), wood)
    add_box(boxes, (-0.405, 0.405, -0.27, -0.225, 0.055, 1.405), wood)
    add_box(boxes, (-0.405, 0.405, -0.225, 0.255, 0.055, 0.115), wood)
    add_box(boxes, (-0.405, 0.405, -0.225, 0.255, 1.345, 1.425), wood)

    # Rounded-looking, slightly proud top and a continuous grounded plinth.
    add_box(boxes, (-0.505, 0.505, -0.295, 0.282, 1.405, 1.465), wood)
    add_box(boxes, (-0.495, 0.495, -0.285, 0.272, 0.015, 0.085), wood)
    add_box(boxes, (-0.47, 0.47, -0.235, 0.235, 0.0, 0.035), wood)

    # Three supported shelf boards create the open file/book bays above the doors.
    for z0, z1 in ((0.665, 0.715), (0.965, 1.015), (1.295, 1.345)):
        add_box(boxes, (-0.413, 0.413, -0.225, 0.255, z0, z1), wood)

    # Two closed cupboard leaves meet the lower carcass and leave a narrow center seam.
    add_box(boxes, (-0.402, -0.012, 0.218, 0.279, 0.11, 0.665), wood)
    add_box(boxes, (0.012, 0.402, 0.218, 0.279, 0.11, 0.665), wood)
    add_box(boxes, (-0.012, 0.012, 0.236, 0.26, 0.115, 0.66), dark)

    # Three dark archive binders occupy the upper open shelf, with light spine tabs.
    for x0, x1, ztop in (
        (-0.335, -0.12, 1.255),
        (-0.105, 0.115, 1.225),
        (0.13, 0.345, 1.255),
    ):
        add_box(boxes, (x0, x1, -0.025, 0.205, 1.015, ztop), file)
        add_box(
            boxes,
            (x0 + 0.035, x1 - 0.035, 0.205, 0.214, 1.105, min(ztop - 0.025, 1.205)),
            paper,
        )
        add_box(boxes, (x0 + 0.04, x1 - 0.04, 0.204, 0.218, 1.07, 1.082), dark)

    # Individual upright books in the lower bay. They share a real shelf floor.
    colors = (
        "book_blue",
        "book_tan",
        "book_red",
        "book_green",
        "book_cream",
        "book_blue",
        "book_tan",
        "book_red",
        "book_green",
    )
    widths = (0.045, 0.055, 0.038, 0.060, 0.042, 0.052, 0.040, 0.055, 0.044)
    x = -0.36
    for index, (width, color) in enumerate(zip(widths, colors)):
        height = (0.18, 0.205, 0.165, 0.22, 0.19, 0.215, 0.175, 0.205, 0.185)[index]
        yfront = 0.19 - (index % 3) * 0.012
        add_box(boxes, (x, x + width, -0.08, yfront, 0.715, 0.715 + height), color)
        x += width + 0.018

    # Small paired brass pulls attach through the door faces.
    for x0 in (-0.036, 0.036):
        add_box(
            boxes, (x0 - 0.014, x0 + 0.014, 0.273, 0.301, 0.375, 0.403), "pull_hidden"
        )
        add_box(
            boxes, (x0 - 0.008, x0 + 0.008, 0.268, 0.28, 0.38, 0.398), "pull_hidden"
        )

    # A blue desk file or case rests on the top; its exact identity is ambiguous
    # at this resolution, but its blocky footprint and two-tone edges are visible.
    add_box(boxes, (-0.34, -0.11, -0.12, 0.075, 1.465, 1.535), blue)
    add_box(boxes, (-0.325, -0.125, -0.105, 0.06, 1.535, 1.59), blue)
    add_box(boxes, (-0.33, -0.12, -0.11, 0.065, 1.588, 1.605), "blue_highlight")


def occupied_grid(boxes):
    coords = [
        sorted({value for bounds, _ in boxes for value in (bounds[i], bounds[i + 1])})
        for i in (0, 2, 4)
    ]
    index = [{value: i for i, value in enumerate(axis)} for axis in coords]
    cells = set()
    for bounds, _part in boxes:
        starts = [axis[bounds[axis_i]] for axis, axis_i in zip(index, (0, 2, 4))]
        ends = [axis[bounds[axis_i + 1]] for axis, axis_i in zip(index, (0, 2, 4))]
        for ix in range(starts[0], ends[0]):
            for iy in range(starts[1], ends[1]):
                for iz in range(starts[2], ends[2]):
                    cells.add((ix, iy, iz))
    return coords, cells


def face_points(axis, sign, lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    if axis == 0 and sign > 0:
        return [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]
    if axis == 0:
        return [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)]
    if axis == 1 and sign > 0:
        return [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)]
    if axis == 1:
        return [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    if sign > 0:
        return [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]


def face_uv(points):
    uv = []
    for x, y, z in points:
        sx = 64 + 64 * (x - y)
        sy = 224 + 32 * (x + y) - PROJECTION_Z * z
        uv.append((min(1, max(0, (sx - 0.5) / 127)), min(1, max(0, (sy - 0.5) / 255))))
    return uv


def emit_boundary(mesh, boxes):
    coords, cells = occupied_grid(boxes)
    tiles = {}
    for ix, iy, iz in cells:
        indexes = (ix, iy, iz)
        for axis in range(3):
            for sign in (-1, 1):
                neighbor = list(indexes)
                neighbor[axis] += sign
                if tuple(neighbor) in cells:
                    continue
                other = [i for i in range(3) if i != axis]
                plane = indexes[axis] + (1 if sign > 0 else 0)
                key = (axis, sign, plane)
                tiles.setdefault(key, set()).add((indexes[other[0]], indexes[other[1]]))

    rectangles = []
    for (axis, sign, plane), remaining in sorted(tiles.items()):
        other = [i for i in range(3) if i != axis]
        while remaining:
            u0, v0 = min(remaining)
            width = 1
            while (u0 + width, v0) in remaining:
                width += 1
            height = 1
            while all((u, v0 + height) in remaining for u in range(u0, u0 + width)):
                height += 1
            for u in range(u0, u0 + width):
                for v in range(v0, v0 + height):
                    remaining.remove((u, v))
            lo = [0.0, 0.0, 0.0]
            hi = [0.0, 0.0, 0.0]
            lo[axis] = hi[axis] = coords[axis][plane]
            lo[other[0]], hi[other[0]] = (
                coords[other[0]][u0],
                coords[other[0]][u0 + width],
            )
            lo[other[1]], hi[other[1]] = (
                coords[other[1]][v0],
                coords[other[1]][v0 + height],
            )
            rectangles.append((axis, sign, tuple(lo), tuple(hi)))

    line_points = {}
    for axis, sign, lo, hi in rectangles:
        points = face_points(axis, sign, lo, hi)
        for p, q in zip(points, points[1:] + points[:1]):
            varying = next(i for i in range(3) if p[i] != q[i])
            fixed = tuple(round(p[i], 8) for i in range(3) if i != varying)
            line_points.setdefault((varying, fixed), set()).update(
                (p[varying], q[varying])
            )

    for axis, sign, lo, hi in rectangles:
        points = face_points(axis, sign, lo, hi)
        outline = []
        for p, q in zip(points, points[1:] + points[:1]):
            varying = next(i for i in range(3) if p[i] != q[i])
            fixed = tuple(round(p[i], 8) for i in range(3) if i != varying)
            lower, upper = sorted((p[varying], q[varying]))
            values = [
                value
                for value in sorted(
                    line_points.get((varying, fixed), {p[varying], q[varying]})
                )
                if lower - 1e-9 <= value <= upper + 1e-9
            ]
            if q[varying] < p[varying]:
                values = list(reversed(values))
            outline.extend(
                tuple(value if i == varying else p[i] for i in range(3))
                for value in values[:-1]
            )
        center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
        for p, q in zip(outline, outline[1:] + outline[:1]):
            mesh.face([center, p, q], "wood_hidden")


def build(images, source_art, name, props):
    for source_name in NAMES:
        source_canvas(images, source_art, source_name)
    wood = sampled_material(
        images, source_art, "wood_hidden", (91, 135, 108, 154), "shisan_rpd7_8"
    )
    boxes = []
    shelf_contents(boxes)
    mesh = Mesh()
    emit_boundary(mesh, boxes)
    mesh.faces = [
        (
            [
                (
                    round(0.916 * x - 0.02, 8),
                    round(0.916 * y - 0.254, 8),
                    round(1.06 * z, 8),
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    mesh = orient(mesh, props)
    source_key = source_canvas(images, source_art, name)
    observed = []
    for points, material, uv in mesh.faces:
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(normal[i] * CAMERA[i] for i in range(3)) > 0:
            observed.append((points, source_key, face_uv(points)))
        else:
            observed.append((points, wood, uv))
    mesh.faces = observed
    return (
        mesh,
        "Connected union bookshelf with three supported shelves, two door leaves, individual files/books, fitted desk case, source-projected finishes",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Both bookshelf source facings are required")
    expected = {"shisan_rpd7_8": "S", "shisan_rpd7_9": "E"}[name]
    if props.get("Facing") != expected:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    return build(images, source_art, name, props)
