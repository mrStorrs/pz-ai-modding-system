"""Source-fitted West District Office wooden table."""

import math
import random
from collections import deque

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAME = "shisan_rpd6_91"
PREFIX = "west_office_table_"


def _solid(images, name, color):
    key = PREFIX + name
    if key not in images:
        rng = random.Random(key)
        image = Image.new("RGBA", (16, 16))
        for y in range(16):
            base = rng.randrange(-2, 3)
            for x in range(16):
                delta = base + rng.randrange(-1, 2)
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, channel + delta)) for channel in color)
                    + (255,),
                )
        images[key] = image
    return key


def _nearest_fill(image, valid):
    width, height = image.size
    pixels = image.load()
    owner = [[None] * width for _ in range(height)]
    queue = deque()
    for y in range(height):
        for x in range(width):
            if valid[y][x]:
                owner[y][x] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("No usable source wood pixels for table surface")
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and owner[ny][nx] is None:
                owner[ny][nx] = owner[y][x]
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))


def _top_texture(images, source, values):
    key = PREFIX + "source_rectified_top"
    if key in images:
        return key
    ox, oy = values[4], values[5]
    x0, x1, y0, y1, z = -0.55, 0.55, -0.47, 0.47, 0.966
    width = height = 128
    image = Image.new("RGBA", (width, height))
    out, source_pixels = image.load(), source.load()
    valid = [[False] * width for _ in range(height)]
    for py in range(height):
        for px in range(width):
            u, v = (px + 0.5) / width, (py + 0.5) / height
            x, y = x0 + (x1 - x0) * u, y1 - (y1 - y0) * v
            sx = 64 * (x - y) + 64
            sy = 224 + 32 * (x + y) - 78.383666 * z
            ix, iy = round(sx - ox - 0.5), round(sy - oy - 0.5)
            if 0 <= ix < source.width and 0 <= iy < source.height:
                color = source_pixels[ix, iy]
                r, g, b, alpha = color
                if alpha >= 245 and 18 < r < 175 and r > g * 1.07 and g > b * 0.97:
                    out[px, py] = color
                    valid[py][px] = True
    _nearest_fill(image, valid)
    images[key] = image
    return key


def _chamfered_ring(hx, hy, cut, z):
    return [
        (-hx + cut, -hy, z),
        (hx - cut, -hy, z),
        (hx, -hy + cut, z),
        (hx, hy - cut, z),
        (hx - cut, hy, z),
        (-hx + cut, hy, z),
        (-hx, hy - cut, z),
        (-hx, -hy + cut, z),
    ]


def _loft(mesh, rings, material):
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _slab(mesh, material, top):
    rings = [
        _chamfered_ring(0.540, 0.460, 0.045, 0.892),
        _chamfered_ring(0.550, 0.470, 0.050, 0.908),
        _chamfered_ring(0.545, 0.465, 0.050, 0.950),
        _chamfered_ring(0.523, 0.443, 0.048, 0.966),
    ]
    mesh.face(rings[0][::-1], material)
    for lower, upper in zip(rings, rings[1:-1]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    lower, upper = rings[-2], rings[-1]
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(
        rings[-1],
        top,
        [((x + 0.55) / 1.10, (0.47 - y) / 0.94) for x, y, z in rings[-1]],
    )


def _turned_leg(mesh, x, y, material, sides=16):
    profile = (
        (0.000, 0.030),
        (0.025, 0.042),
        (0.060, 0.040),
        (0.092, 0.030),
        (0.125, 0.027),
        (0.152, 0.040),
        (0.180, 0.044),
        (0.205, 0.031),
        (0.235, 0.028),
        (0.285, 0.030),
        (0.340, 0.030),
        (0.390, 0.032),
        (0.425, 0.046),
        (0.455, 0.044),
        (0.485, 0.032),
        (0.535, 0.030),
        (0.605, 0.030),
        (0.675, 0.032),
        (0.720, 0.046),
        (0.750, 0.043),
        (0.785, 0.032),
        (0.845, 0.032),
    )
    rows = [
        [
            (
                x + radius * math.cos(i * math.tau / sides),
                y + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in profile
        for z in (z + max(0.0, z - 0.5) * 0.145,)
    ]
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _inset_panel(mesh, side, material, trim, xcenter=0.0):
    # Front-facing drawer panel, inset between its rails; its back stays inside the apron.
    if side == "front":
        y0, y1 = 0.386, 0.410
        mesh.box(xcenter - 0.245, xcenter + 0.245, y0, y1, 0.740, 0.860, material)
        mesh.box(
            xcenter - 0.255, xcenter - 0.235, y1 - 0.003, y1 + 0.005, 0.733, 0.867, trim
        )
        mesh.box(
            xcenter + 0.235, xcenter + 0.255, y1 - 0.003, y1 + 0.005, 0.733, 0.867, trim
        )
        mesh.box(
            xcenter - 0.255, xcenter + 0.255, y1 - 0.005, y1 + 0.004, 0.731, 0.751, trim
        )
        mesh.box(
            xcenter - 0.255, xcenter + 0.255, y1 - 0.005, y1 + 0.004, 0.849, 0.869, trim
        )


def _side_panel(mesh, material, trim):
    x0, x1 = 0.496, 0.515
    mesh.box(x0, x1, -0.245, 0.245, 0.748, 0.862, material)
    for y0, y1 in ((-0.257, -0.237), (0.237, 0.257)):
        mesh.box(x1 - 0.003, x1 + 0.012, y0, y1, 0.738, 0.872, trim)
    mesh.box(x1 - 0.006, x1 + 0.011, -0.255, 0.255, 0.738, 0.758, trim)
    mesh.box(x1 - 0.006, x1 + 0.011, -0.255, 0.255, 0.852, 0.872, trim)


def _table(images, source_art):
    values, source = source_art[NAME]
    source_pixels = [
        p
        for p in source.getdata()
        if p[3] >= 245 and 20 < p[0] < 165 and p[0] > p[1] * 1.08 and p[1] > p[2] * 0.95
    ]
    mean = tuple(
        round(sum(p[channel] for p in source_pixels) / max(1, len(source_pixels)))
        for channel in range(3)
    )
    wood = _solid(images, "dark_wood", mean)
    edge = _solid(images, "edge_wood", tuple(min(255, int(c * 0.78)) for c in mean))
    leg_wood = _solid(
        images, "turned_wood", tuple(min(255, int(c * 0.90)) for c in mean)
    )
    dark = _solid(images, "drawer_shadow", (35, 27, 22))
    brass = _solid(images, "aged_metal", (88, 74, 52))
    top = _top_texture(images, source, values)
    mesh = Mesh()

    _slab(mesh, edge, top)

    # Aprons form a supported open frame with one visible inset drawer and dark pull.
    mesh.box(-0.490, 0.490, -0.405, -0.355, 0.730, 0.890, wood)
    mesh.box(-0.490, 0.490, 0.355, 0.405, 0.730, 0.890, wood)
    for xlo, xhi in ((-0.505, -0.455), (0.455, 0.505)):
        mesh.box(xlo, xhi, -0.355, 0.355, 0.730, 0.890, wood)

    for x in (-0.490, 0.490):
        for y in (-0.400, 0.400):
            _turned_leg(mesh, x, y, leg_wood)

    _inset_panel(mesh, "front", edge, wood)
    _side_panel(mesh, edge, wood)
    mesh.ellipsoid(0.0, 0.405, 0.798, 0.024, 0.013, 0.024, brass, 12, 4)
    mesh.ellipsoid(0.0, 0.420, 0.798, 0.016, 0.014, 0.016, dark, 12, 4)

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("West District Office Table1 requires its audited source art")
    mesh = _table(images, source_art)
    return (
        orient(mesh, props),
        "Rectangular dark wood office table with a paneled apron, turned legs and drawer pull; top finish retains the source paper detail",
    )
