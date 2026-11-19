"""Build a real three-tier open wooden case stack from its source projection."""

import hashlib
from itertools import product

from PIL import Image

from nearest_pixels import nearest_pixels
from model_geometry import Mesh
from projected_surface_finishes import finish_projected_surfaces

OWNER = "UnofficialMappersCommunityTilePack"
NAME = "DylansGardenStuff01_18"
PREFIX = "community_stacked_cases_"
K = 78.383666
PAD = 1
SPRITE = {
    "values": (508, 0, 115, 188, 2, 61, 128, 256),
    "sha256": "d8be4d426a5d81b46fe64beef2cb91987346a5a3995db284e240eb1383a84688",
    "properties": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Stacked Wooden Cases",
        "IsMoveAble": "",
        "Material": "Wood",
        "Material2": "Wood",
        "Material3": "Nails",
        "PickUpWeight": "100",
        "solidtrans": "",
    },
}

# Footprint and height are fit to the source's outer top and floor corners.
CX, CY = -0.095, -0.025
WIDTH = 0.90
HEIGHT = 1.66
POST = 0.075
WALL = 0.050
PANEL_DEPTH = 0.020
RAIL_BANDS = ((0.0, 0.12), (0.493, 0.613), (1.047, 1.167), (1.54, HEIGHT))
PANEL_BANDS = ((0.12, 0.493), (0.613, 1.047), (1.167, 1.54))


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _local_uv(screen, texture_size):
    u, v = screen
    width, height = texture_size
    u = max(0.0, min(128.0, u))
    v = max(0.0, min(256.0, v))
    return ((u + PAD - 0.5) / (width - 1), (v + PAD - 0.5) / (height - 1))


def _wood_palette(art):
    samples = [
        (r, g, b)
        for r, g, b, a in art.getdata()
        if a >= 200 and r >= g >= b and r - b >= 12
    ]
    if not samples:
        raise ValueError("No opaque wood finish samples in source")
    luminance = lambda pixel: pixel[0] * 0.2126 + pixel[1] * 0.7152 + pixel[2] * 0.0722
    samples.sort(key=luminance)

    def median_slice(start, end):
        group = samples[
            int(len(samples) * start) : max(
                int(len(samples) * end), int(len(samples) * start) + 1
            )
        ]
        return tuple(
            sorted(pixel[channel] for pixel in group)[len(group) // 2]
            for channel in range(3)
        )

    return {
        "dark": median_slice(0.08, 0.25),
        "panel_a": median_slice(0.32, 0.48),
        "panel_b": median_slice(0.72, 0.88),
        "frame": median_slice(0.88, 0.98),
    }


def _boxes():
    x0, x1 = CX - WIDTH / 2, CX + WIDTH / 2
    y0, y1 = CY - WIDTH / 2, CY + WIDTH / 2
    boxes = []

    def add(a, b, c, d, e, f):
        if a >= b or c >= d or e >= f:
            raise ValueError("Invalid structural box")
        boxes.append((a, b, c, d, e, f))

    # Four continuous corner posts carry all three cases.
    for x in (x0, x1 - POST):
        for y in (y0, y1 - POST):
            add(x, x + POST, y, y + POST, 0, HEIGHT)

    # Side-wall cores create closed outer walls and the deep top opening.
    add(x1 - POST, x1 - POST + (POST - WALL), y0 + POST, y1 - POST, 0, HEIGHT)
    add(x0 + POST - (POST - WALL), x0 + POST, y0 + POST, y1 - POST, 0, HEIGHT)
    add(x0 + POST, x1 - POST, y1 - POST, y1 - POST + (POST - WALL), 0, HEIGHT)
    add(x0 + POST, x1 - POST, y0 + POST - (POST - WALL), y0 + POST, 0, HEIGHT)

    # Source-visible horizontal ties form the stacked case divisions and top lip.
    for z0, z1 in RAIL_BANDS:
        add(x1 - POST, x1, y0 + POST, y1 - POST, z0, z1)
        add(x0, x0 + POST, y0 + POST, y1 - POST, z0, z1)
        add(x0 + POST, x1 - POST, y1 - POST, y1, z0, z1)
        add(x0 + POST, x1 - POST, y0, y0 + POST, z0, z1)

    # Recessed three-board panels remain distinct from the frame and from one another.
    for z0, z1 in PANEL_BANDS:
        span = WIDTH - 2 * POST
        board = span / 3.0
        for side in range(4):
            for index in range(3):
                start = (y0 if side < 2 else x0) + POST
                lo = (
                    start + index * board + 0.003,
                    start + (index + 1) * board - 0.003,
                )
                if side < 2:
                    px0, px1 = (
                        (x1 - WALL, x1 - PANEL_DEPTH)
                        if side == 0
                        else (x0 + PANEL_DEPTH, x0 + WALL)
                    )
                    add(px0, px1, lo[0], lo[1], z0, z1)
                else:
                    py0, py1 = (
                        (y1 - WALL, y1 - PANEL_DEPTH)
                        if side == 2
                        else (y0 + PANEL_DEPTH, y0 + WALL)
                    )
                    add(lo[0], lo[1], py0, py1, z0, z1)

    # The inaccessible lower interiors need no sealed cavity boundary surfaces.
    add(x0 + POST, x1 - POST, y0 + POST, y1 - POST, 0, 1.24)
    return boxes


def _occupancy(boxes):
    axes = [
        sorted({round(box[2 * axis + offset], 9) for box in boxes for offset in (0, 1)})
        for axis in range(3)
    ]
    indices = [{value: index for index, value in enumerate(axis)} for axis in axes]
    occupied = set()
    for box in boxes:
        ranges = [
            range(
                indices[axis][round(box[2 * axis], 9)],
                indices[axis][round(box[2 * axis + 1], 9)],
            )
            for axis in range(3)
        ]
        occupied.update(product(*ranges))
    return axes, occupied


def _surface_rectangles(boxes):
    axes, occupied = _occupancy(boxes)
    face_cells = {}
    for cell in occupied:
        for axis in range(3):
            for sign in (-1, 1):
                neighbor = list(cell)
                neighbor[axis] += sign
                if tuple(neighbor) in occupied:
                    continue
                plane = cell[axis] + (1 if sign > 0 else 0)
                other = [index for index in range(3) if index != axis]
                key = axis, plane, sign
                face_cells.setdefault(key, set()).add((cell[other[0]], cell[other[1]]))

    quads = []
    for (axis, plane, sign), cells in sorted(face_cells.items()):
        a_axis, b_axis = [index for index in range(3) if index != axis]
        remaining = set(cells)
        while remaining:
            a, b = min(remaining)
            ae = a + 1
            while (ae, b) in remaining:
                ae += 1
            be = b + 1
            while all((q, be) in remaining for q in range(a, ae)):
                be += 1
            remaining.difference_update(
                (q, r) for q in range(a, ae) for r in range(b, be)
            )
            boundary = (
                [(q, b) for q in range(a, ae)]
                + [(ae, r) for r in range(b, be)]
                + [(q, be) for q in range(ae, a, -1)]
                + [(a, r) for r in range(be, b, -1)]
            )
            points = []
            for q, r in boundary:
                coords = [0.0, 0.0, 0.0]
                coords[axis] = axes[axis][plane]
                coords[a_axis] = axes[a_axis][q]
                coords[b_axis] = axes[b_axis][r]
                points.append(tuple(coords))
            normal = _cross(points[0], points[1], points[-1])
            if normal[axis] * sign < 0:
                points.reverse()
            if len(points) == 4:
                quads.append((axis, sign, points))
            else:
                center = tuple(
                    sum(p[k] for p in points) / len(points) for k in range(3)
                )
                for i in range(len(points)):
                    quads.append(
                        (axis, sign, [center, points[i], points[(i + 1) % len(points)]])
                    )
    return quads


def _cross(a, b, c):
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _build(values, art, images):
    if tuple(values) != SPRITE["values"] or art.size != (115, 188):
        raise ValueError("Stacked case source packing changed")
    full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    full.paste(art, (values[4], values[5]))
    texture = Image.new(
        "RGBA", (full.width + 2 * PAD, full.height + 2 * PAD), (0, 0, 0, 0)
    )
    texture.paste(full, (PAD, PAD))
    source_key = PREFIX + "source"
    images.setdefault(source_key, texture)
    palette = _wood_palette(art)
    colors = {
        key: Image.new("RGBA", (8, 8), color + (255,)) for key, color in palette.items()
    }
    colors["inside"] = colors["dark"]
    for key, image in colors.items():
        images.setdefault(PREFIX + key, image)

    x0, x1 = CX - WIDTH / 2, CX + WIDTH / 2
    y0, y1 = CY - WIDTH / 2, CY + WIDTH / 2
    span = WIDTH - 2 * POST

    def hidden_material(axis, sign, points):
        midpoint = tuple(
            sum(point[k] for point in points) / len(points) for k in range(3)
        )
        if axis == 2:
            return PREFIX + "dark"
        if axis == 0 and midpoint[0] <= x0 + WALL + 1e-7:
            along, low, high = midpoint[1], y0 + POST, y1 - POST
        elif axis == 1 and midpoint[1] <= y0 + WALL + 1e-7:
            along, low, high = midpoint[0], x0 + POST, x1 - POST
        elif axis == 0 and abs(midpoint[0] - (x1 - POST)) < 1e-7:
            return PREFIX + "inside"
        elif axis == 1 and abs(midpoint[1] - (y1 - POST)) < 1e-7:
            return PREFIX + "inside"
        else:
            return PREFIX + "dark"
        z = midpoint[2]
        if any(lo - 1e-8 <= z <= hi + 1e-8 for lo, hi in RAIL_BANDS):
            return PREFIX + "frame"
        if along < low + 0.015 or along > high - 0.015:
            return PREFIX + "frame"
        index = min(2, max(0, int((along - low) / span * 3)))
        return PREFIX + ("panel_a" if index % 2 == 0 else "panel_b")

    mesh = Mesh()
    quads = _surface_rectangles(_boxes())
    for axis, sign, points in quads:
        source_surface = sign > 0
        material = source_key if source_surface else hidden_material(axis, sign, points)
        if source_surface:
            uv = [_local_uv(_project(point), texture.size) for point in points]
        else:
            uv = [(0.5, 0.5)] * len(points)
        mesh.face(points, material, uv)
    if mesh.triangles() > 5000:
        raise ValueError(f"Stacked cases exceed triangle budget: {mesh.triangles()}")
    field = art.copy()
    seeds = [
        (x, y)
        for y in range(field.height)
        for x in range(field.width)
        if field.getpixel((x, y))[3] >= 128
    ]
    near = nearest_pixels(seeds, field.width, field.height)
    for y in range(field.height):
        for x in range(field.width):
            if field.getpixel((x, y))[3] < 128:
                sx, sy = near[y * field.width + x]
                field.putpixel((x, y), art.getpixel((sx, sy))[:3] + (255,))
    images[source_key] = field
    finish_projected_surfaces(
        mesh,
        source_key,
        {source_key},
        values,
        images,
        texture_prefix=PREFIX + "finish_",
        hidden_is_albedo=True,
    )
    used = {material for points, material, uv in mesh.faces}
    for key in list(images):
        if key.startswith(PREFIX) and key not in used:
            images.pop(key)
    return mesh, (
        f"Three-tier 0.90 m square open case stack, height {HEIGHT:.2f} m; continuous corner supports, "
        f"four horizontal rail bands, recessed 3-board side bays, solid unobserved core beneath the open top, "
        f"and an open upper cavity with source-projected lining/floor. {mesh.triangles()} triangles; "
        "camera-visible +X/+Y/top faces use source projection, hidden faces use sampled wood."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != SPRITE["properties"] or tuple(values) != SPRITE["values"]:
        raise ValueError("Audited stacked-case metadata or source packing changed")
    if hashlib.sha256(image.tobytes()).hexdigest() != SPRITE["sha256"]:
        raise ValueError("Stacked-case source image changed")
    return _build(values, image, images)
