"""Finite black rolling clothes-rack sections for Constown42."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {f"pineville_tiles_02_{i}" for i in range(32, 36)}
PREFIX = "constown_black_clothes_rack_"
K = 78.383666


def _source(images, name, values, image):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.paste(image, (values[4], values[5]))
    pixels = canvas.load()
    queue = deque()
    for y in range(256):
        for x in range(128):
            p = pixels[x, y]
            if p[3] >= 128:
                pixels[x, y] = (*p[:3], 255)
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 128 and 0 <= ny < 256 and pixels[nx, ny][3] < 128:
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))
    seeds = [
        pixels[x, y] for y in range(256) for x in range(128) if pixels[x, y][3] >= 128
    ]
    fallback = tuple(sorted(p[c] for p in seeds)[len(seeds) // 2] for c in range(3))
    for y in range(256):
        for x in range(128):
            if pixels[x, y][3] == 0:
                pixels[x, y] = (*fallback, 255)
    images[key] = canvas
    return key


def _dark_material(images, key, image):
    if key in images:
        return key
    samples = sorted(p[:3] for p in image.getdata() if p[3] >= 128)
    dark = [p for p in samples if max(p) < 80]
    if not dark:
        raise ValueError("Source has no opaque dark rack pixels")
    median = tuple(sorted(p[c] for p in dark)[len(dark) // 2] for c in range(3))
    images[key] = Image.new("RGBA", (8, 8), (*median, 255))
    return key


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (
        max(0.0, min(1.0, (u - 0.5) / 127.0)),
        max(0.0, min(1.0, (v - 0.5) / 255.0)),
    )


def _tube(mesh, a, b, radius, material, sides=10):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(q * q for q in axis))
    if length < 1e-8:
        raise ValueError("Rack tube has zero length")
    w = tuple(q / length for q in axis)
    ref = (1, 0, 0) if abs(w[0]) < 0.8 else (0, 1, 0)
    u = (
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    )
    norm = math.sqrt(sum(q * q for q in u))
    u = tuple(q / norm for q in u)
    v = (
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    )
    rings = []
    for center in (a, b):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    lower, upper = rings
    mesh.face(lower[::-1], material, [_uv(p) for p in lower[::-1]])
    mesh.face(upper, material, [_uv(p) for p in upper])
    for i in range(sides):
        j = (i + 1) % sides
        pts = [lower[i], lower[j], upper[j], upper[i]]
        mesh.face(pts, material, [_uv(p) for p in pts])


def _wheel(mesh, center, axis_name, dark):
    x, y, z = center
    sides = 12
    # The wheel axle runs along the rack length; the profile retains a rounded tire shoulder.
    axial = [(-0.021, 0.022), (-0.015, 0.033), (0.015, 0.033), (0.021, 0.022)]
    rows = []
    for along, radius in axial:
        row = []
        for i in range(sides):
            theta = (i + 0.5) * math.tau / sides
            height = z + radius * math.sin(theta)
            if radius > 0.031 and math.sin(theta) < -0.94:
                height = 0.0
            if axis_name == "x":
                row.append((x + along, y + radius * math.cos(theta), height))
            else:
                row.append((x + radius * math.cos(theta), y + along, height))
        rows.append(row)
    ring_winding_is_positive_axis = axis_name == "x"
    mesh.face(
        rows[0][::-1] if ring_winding_is_positive_axis else rows[0],
        dark,
        [(0, 0)] * sides,
    )
    mesh.face(
        rows[-1] if ring_winding_is_positive_axis else rows[-1][::-1],
        dark,
        [(1, 1)] * sides,
    )
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            pts = [lower[i], lower[j], upper[j], upper[i]]
            if not ring_winding_is_positive_axis:
                pts.reverse()
            mesh.face(pts, dark, [(0, 0), (1, 0), (1, 1), (0, 1)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ("S", "E"):
        raise ValueError(f"Unexpected rack facing: {facing}")
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    grid_index = grid[0] if facing == "S" else grid[1]
    if grid_index not in (0, 1):
        raise ValueError(f"Unexpected rack grid position for {name}: {grid}")
    long_axis = "x" if facing == "S" else "y"
    spans = {
        32: (51, 135, 216, ((29, 219), (70, 239))),
        33: (79, 111, 203, ((62, 207), (100, 226))),
        34: (48, 119, 203, ((29, 224), (68, 203))),
        35: (77, 133, 219, ((58, 240), (98, 219))),
    }
    number = int(name.rsplit("_", 1)[1])
    u, top, foot, caster_pixels = spans[number]
    source_key = _source(images, name, values, image)
    dark_key = _dark_material(images, PREFIX + "rubber_" + name, image)
    mesh = Mesh()

    def position(u, v, z):
        diff = (u - 64) / 64
        depth = (v - 224 + K * z) / 32
        return ((depth + diff) / 2, (depth - diff) / 2, z)

    x, y, _ = position(u, foot, 0.102)
    pole = (x, y, 0.102)
    tip = (x, y, 0.102 + (foot - top) / K)
    other_u, other_top, other_foot, _ = spans[{32: 33, 33: 32, 34: 35, 35: 34}[number]]
    a, b, _ = position(other_u, other_foot, 0.102)
    dz = 0.102 + (other_foot - other_top) / K
    delta = -1 if grid_index == 1 else 1
    other = (a + delta, b, dz) if long_axis == "x" else (a, b + delta, dz)
    seam = delta * 0.5
    axis = 0 if long_axis == "x" else 1
    fraction = (seam - tip[axis]) / (other[axis] - tip[axis])
    upper = list((1 - fraction) * l + fraction * r for l, r in zip(tip, other))
    upper[axis] -= delta * 0.0018
    lower = (*upper[:2], 0.142)
    _tube(mesh, pole, tip, 0.021, source_key)
    _tube(mesh, (x, y, tip[2] - 0.005), tuple(upper), 0.020, source_key)
    _tube(mesh, (x, y, 0.139), lower, 0.017, source_key)
    for wheel_u, wheel_v in caster_pixels:
        a, b, _ = position(wheel_u, wheel_v, 0.033)
        caster = (a, b, 0.09)
        _tube(mesh, pole, caster, 0.015, source_key)
        _tube(mesh, (x, y, 0.174), caster, 0.010, source_key)
        _tube(mesh, (a, b, 0.10), (a, b, 0.049), 0.012, source_key)
        _wheel(mesh, (a, b, 0.033), long_axis, dark_key)

    mesh.smooth({source_key})
    if mesh.triangles() > 5000:
        raise ValueError(f"{name}: rack section exceeds triangle budget")
    return mesh, (
        f"Empty black-painted rolling clothes-rack section; {facing} facing, grid={grid}, "
        "round upper garment rail and lower stretcher, one end upright, braced transverse foot, two rounded casters; no visible clothes or hangers in source"
    )
