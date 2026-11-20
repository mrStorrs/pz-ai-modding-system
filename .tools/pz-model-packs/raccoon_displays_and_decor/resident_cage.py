"""Build the four source sections of the empty Resident Evil wire cage."""

import hashlib
from collections import deque

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition


PREFIX = "resident_cage_"
NAMES = tuple(f"shisan_resident_{i}" for i in range(40, 44))
HASHES = {
    "shisan_resident_40": "6d569bef2cfefbfbd1d60230575c40ed218d17e13069203025273cdfe44bcc43",
    "shisan_resident_41": "2aa94f12379c5ea677cee3c14a880e6d9f147f59503013d594fa5cd84edf88b7",
    "shisan_resident_42": "b5fdd444148816d2906fe6d9859d79ddc187f32e682c2db9b165f09d8244490e",
    "shisan_resident_43": "53b4082693f081f1ba285ba3827dbd57077215984e7e28ca645e082f94088a01",
}
CAMERA = (0.519615, 0.69282, 0.5)
BOUNDS = (-0.31, 1.42, -0.347, 0.427, 0.0, 1.325)


def _prism(mesh, bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        mesh.face(points, "unassigned")


def _beam(mesh, axis, a, b, center, width, height=None):
    half_h = width / 2 if height is None else height / 2
    if axis == "x":
        bounds = (
            a,
            b,
            center[0] - width / 2,
            center[0] + width / 2,
            center[1] - half_h,
            center[1] + half_h,
        )
    elif axis == "y":
        bounds = (
            center[0] - width / 2,
            center[0] + width / 2,
            a,
            b,
            center[1] - half_h,
            center[1] + half_h,
        )
    else:
        bounds = (
            center[0] - width / 2,
            center[0] + width / 2,
            center[1] - half_h,
            center[1] + half_h,
            a,
            b,
        )
    _prism(mesh, bounds)


def _whole_cage():
    xmin, xmax, ymin, ymax, zmin, zmax = BOUNDS
    mesh = Mesh()
    xposts = [xmin + (xmax - xmin) * i / 7 for i in range(8)]
    yposts = [ymin + (ymax - ymin) * i / 3 for i in range(4)]
    zrails = [zmin + (zmax - zmin) * i / 6 for i in range(7)]

    # The four perimeter walls are open bar grids; their outer uprights carry
    # the horizontal rails and the roof lattice.
    upright_points = {(x, y) for x in xposts for y in (ymin, ymax)}
    upright_points.update((x, y) for x in (xmin, xmax) for y in yposts)
    for x, y in sorted(upright_points):
        corner = x in (xmin, xmax) and y in (ymin, ymax)
        width = 0.040 if corner else 0.022
        _beam(mesh, "z", zmin, zmax, (x, y), width)

    for z in zrails:
        border = z in (zmin, zmax)
        width = 0.040 if border else 0.022
        for y in (ymin, ymax):
            _beam(mesh, "x", xmin, xmax, (y, z), width, width)
        for x in (xmin, xmax):
            _beam(mesh, "y", ymin, ymax, (x, z), width, width)

    # The source shows an open, gridded roof and no solid floor or contents.
    for y in yposts[1:-1]:
        _beam(mesh, "x", xmin, xmax, (y, zmax), 0.022)
    for x in xposts[1:-1]:
        _beam(mesh, "y", ymin, ymax, (x, zmax), 0.022)
    return mesh


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _pixel_uv(point, values):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return max(0, min(127, px)) / 127, max(0, min(255, py)) / 255


def _metal_color(source_art):
    samples = []
    for values, image in source_art.values():
        rgba = image.convert("RGBA")
        samples.extend(pixel[:3] for pixel in rgba.getdata() if pixel[3] >= 220)
    if not samples:
        raise ValueError("Source cage art has no solid metal samples")
    return tuple(sorted(channel)[len(samples) // 2] for channel in zip(*samples))


def _materials(images, source_art):
    for name in NAMES:
        key = PREFIX + name
        if key in images:
            continue
        values, source = source_art[name]
        page = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        page.alpha_composite(source.convert("RGBA"), (values[4], values[5]))
        pixels = page.load()
        seeds = deque(
            y * page.width + x
            for y in range(page.height)
            for x in range(page.width)
            if pixels[x, y][3] >= 96
        )
        owners = list(range(page.width * page.height))
        assigned = bytearray(page.width * page.height)
        for index in seeds:
            assigned[index] = 1
        while seeds:
            index = seeds.popleft()
            x, y = index % page.width, index // page.width
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < page.width and 0 <= ny < page.height:
                    other = ny * page.width + nx
                    if not assigned[other]:
                        assigned[other] = 1
                        owners[other] = owners[index]
                        seeds.append(other)
        for y in range(page.height):
            for x in range(page.width):
                r, g, b, alpha = pixels[x, y]
                if alpha == 0:
                    source_index = owners[y * page.width + x]
                    sx, sy = source_index % page.width, source_index // page.width
                    r, g, b = pixels[sx, sy][:3]
                pixels[x, y] = (r, g, b, 255)
        images[key] = page
    rear = PREFIX + "rear_metal"
    if rear not in images:
        color = _metal_color(source_art)
        images[rear] = Image.new("RGBA", (16, 16), (*color, 255))
    return rear


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not set(NAMES) <= source_art.keys():
        raise ValueError("The complete source set is required for both cage facings")
    for source_name in NAMES:
        if (
            hashlib.sha256(source_art[source_name][1].tobytes()).hexdigest()
            != HASHES[source_name]
        ):
            raise ValueError("Original cage source drift: " + source_name)
    if hashlib.sha256(image.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError("Original cage source drift: " + name)

    rear_key = _materials(images, source_art)
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = _whole_cage()
    cells = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    if facing == "E":
        whole = whole.transformed(90)
    local = whole.transformed(dx=-gx, dy=-gy)
    section = partition(local, dict(props, _GridCells=cells))

    source_key = PREFIX + name
    mesh = Mesh()
    for points, _, _ in section.faces:
        normal = _normal(points)
        visible = sum(normal[i] * CAMERA[i] for i in range(3)) > 0
        material = source_key if visible else rear_key
        uv = (
            [_pixel_uv(point, values) for point in points]
            if visible
            else [(0.5, 0.5)] * len(points)
        )
        mesh.face(points, material, uv)
    return (
        mesh,
        "Empty two-cell rusted metal cage with a square-bar frame, open lattice walls and open grid roof",
    )
