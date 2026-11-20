"""Build the two source facings of the HavenFall messy wooden counter."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh


TASK = "havenfall_conuters01_48"
FACING_ROTATION = {"S": 0, "E": 270}
K = 78.383666
SCALE_X, SCALE_Y = 0.90, 0.82


def full_source(values, image):
    _, _, _, _, ox, oy, width, height = values
    canvas = Image.new("RGBA", (width, height))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    return canvas


def opaque_field(canvas):
    pixels = canvas.load()
    width, height = canvas.size
    filled = bytearray(width * height)
    queue = deque()
    for y in range(height):
        for x in range(width):
            if pixels[x, y][3] >= 32:
                index = y * width + x
                filled[index] = 1
                queue.append((x, y, pixels[x, y][:3]))
    colors = [None] * (width * height)
    while queue:
        x, y, rgb = queue.popleft()
        index = y * width + x
        if colors[index] is not None:
            continue
        colors[index] = rgb
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                nindex = ny * width + nx
                if not filled[nindex]:
                    filled[nindex] = 1
                    queue.append((nx, ny, rgb))
    out = Image.new("RGBA", (width, height))
    out.putdata([(*rgb, 255) for rgb in colors])
    return out


def add_box(mesh, bounds, kind="wood"):
    x0, x1, y0, y1, z0, z1 = bounds
    index = getattr(mesh, "part_count", 0)
    mesh.part_count = index + 1
    dx = ((index % 7) - 3) * 0.0002
    dy = ((index % 11) - 5) * 0.00012
    dz = ((index % 13) - 6) * 0.0001
    x0, x1 = x0 - 0.002 + dx, x1 + 0.002 + dx
    y0, y1 = y0 - 0.002 + dy, y1 + 0.002 + dy
    z0, z1 = max(0.0, z0 - 0.002 + dz), z1 + 0.002 + dz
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
        mesh.face(points, kind)


def add_countertop(mesh):
    lower = [
        (-0.535, -0.355, 0.753),
        (0.535, -0.355, 0.753),
        (0.535, 0.355, 0.753),
        (-0.535, 0.355, 0.753),
    ]
    shoulder = [
        (-0.565, -0.385, 0.780),
        (0.565, -0.385, 0.780),
        (0.565, 0.385, 0.780),
        (-0.565, 0.385, 0.780),
    ]
    top_edge = [
        (-0.55, -0.37, 0.868),
        (0.55, -0.37, 0.868),
        (0.55, 0.37, 0.868),
        (-0.55, 0.37, 0.868),
    ]
    mesh.face(list(reversed(lower)), "stone")
    mesh.face(top_edge, "stone")
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lower[i], lower[j], shoulder[j], shoulder[i]], "stone")
        mesh.face([shoulder[i], shoulder[j], top_edge[j], top_edge[i]], "stone")


def add_sphere(mesh, center, radius):
    mesh.ellipsoid(*center, radius, radius, radius, "metal", sides=8, rings=4)


def canonical_counter():
    mesh = Mesh()

    # Floor plinth, hollow cabinet carcass walls, and a narrow top support deck.
    add_box(mesh, (-0.49, 0.49, -0.33, 0.33, 0.000, 0.085))
    add_box(mesh, (-0.49, -0.445, -0.285, 0.285, 0.075, 0.755))
    add_box(mesh, (0.445, 0.49, -0.285, 0.285, 0.075, 0.755))
    add_box(mesh, (-0.445, 0.445, -0.33, -0.285, 0.085, 0.755), "inside")
    add_box(mesh, (-0.445, 0.445, -0.28, 0.28, 0.085, 0.135), "inside")
    add_box(mesh, (-0.445, 0.445, -0.28, 0.28, 0.705, 0.755))

    # Front frame leaves two cabinet bays and supports the door rails.
    add_box(mesh, (-0.445, -0.405, 0.265, 0.325, 0.125, 0.715))
    add_box(mesh, (0.405, 0.445, 0.265, 0.325, 0.125, 0.715))
    add_box(mesh, (-0.025, 0.025, 0.265, 0.325, 0.125, 0.715))
    add_box(mesh, (-0.405, 0.405, 0.265, 0.325, 0.675, 0.715))
    add_box(mesh, (-0.405, 0.405, 0.265, 0.325, 0.125, 0.165))

    # The damaged left bay is open behind the irregular lower door opening.
    add_box(mesh, (-0.405, -0.025, -0.245, 0.255, 0.155, 0.195), "inside")
    add_box(mesh, (-0.405, -0.025, -0.275, -0.235, 0.195, 0.455), "inside")
    add_box(mesh, (-0.405, -0.365, -0.235, 0.265, 0.195, 0.465), "inside")
    add_box(mesh, (-0.065, -0.025, -0.235, 0.265, 0.195, 0.465), "inside")

    # Right door is intact and recessed inside its four-piece frame.
    add_box(mesh, (0.03, 0.40, 0.305, 0.33, 0.165, 0.675))
    add_box(mesh, (0.03, 0.067, 0.326, 0.345, 0.155, 0.685))
    add_box(mesh, (0.363, 0.40, 0.326, 0.345, 0.155, 0.685))
    add_box(mesh, (0.067, 0.363, 0.326, 0.345, 0.155, 0.202))
    add_box(mesh, (0.067, 0.363, 0.326, 0.345, 0.638, 0.685))
    add_box(mesh, (0.067, 0.363, 0.322, 0.332, 0.200, 0.640))

    # Broken left door keeps its upper panel and rails around the real opening.
    add_box(mesh, (-0.40, -0.363, 0.326, 0.345, 0.155, 0.685))
    add_box(mesh, (-0.067, -0.03, 0.326, 0.345, 0.155, 0.685))
    add_box(mesh, (-0.363, -0.067, 0.326, 0.345, 0.155, 0.202))
    add_box(mesh, (-0.363, -0.067, 0.326, 0.345, 0.638, 0.685))
    add_box(mesh, (-0.363, -0.067, 0.326, 0.345, 0.442, 0.478))
    add_box(mesh, (-0.363, -0.067, 0.326, 0.345, 0.476, 0.640))

    # Small broken rails frame the cavity while leaving a broad, visible aperture.
    add_box(mesh, (-0.363, -0.322, 0.326, 0.345, 0.202, 0.235))
    add_box(mesh, (-0.108, -0.067, 0.326, 0.345, 0.202, 0.410))
    add_box(mesh, (-0.363, -0.337, 0.326, 0.345, 0.410, 0.442))
    add_box(mesh, (-0.363, -0.26, 0.326, 0.345, 0.235, 0.270))

    # Two small latches/knobs are mounted on the door faces.
    add_sphere(mesh, (-0.045, 0.342, 0.602), 0.014)
    add_sphere(mesh, (0.045, 0.342, 0.602), 0.014)

    # A few source-visible pale fragments lie on the cavity floor, not in empty space.
    add_box(mesh, (-0.31, -0.23, 0.105, 0.185, 0.198, 0.224), "debris")
    add_box(mesh, (-0.22, -0.14, 0.155, 0.225, 0.198, 0.218), "debris")
    add_box(mesh, (-0.13, -0.08, 0.090, 0.155, 0.198, 0.233), "debris")

    add_countertop(mesh)
    return mesh


def project_uv(point, source_size):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - K * z
    width, height = source_size
    return (
        max(0.0, min(1.0, (sx - 0.5) / (width - 1))),
        max(0.0, min(1.0, (sy - 0.5) / (height - 1))),
    )


def local_uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda axis: spans[axis], reverse=True)[:2]
    bounds = [(min(p[a] for p in points), max(p[a] for p in points)) for a in axes]
    return [
        tuple(
            0.5 if hi - lo < 1e-9 else (point[axis] - lo) / (hi - lo)
            for axis, (lo, hi) in zip(axes, bounds)
        )
        for point in points
    ]


def fallback_fields(canvas, values, images, prefix):
    regions = {
        "wood": (44, 74, 16, 16),
        "stone": (30, 15, 16, 16),
        "inside": (26, 80, 16, 16),
        "debris": (28, 85, 12, 12),
        "metal": (49, 76, 10, 10),
    }
    for kind, (x, y, width, height) in regions.items():
        key = prefix + "_" + kind
        if key in images:
            continue
        crop = canvas.crop(
            (
                values[4] + x,
                values[5] + y,
                values[4] + x + width,
                values[5] + y + height,
            )
        )
        colors = [pixel[:3] for pixel in crop.getdata() if pixel[3] >= 32]
        if not colors:
            raise ValueError(f"No source samples for {kind} finish")
        sample = tuple(sorted(channel)[len(colors) // 2] for channel in zip(*colors))
        images[key] = Image.new("RGBA", (32, 32), (*sample, 255))


def face_normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in {
        "HavenFall-conuters-01_48",
        "HavenFall-conuters-01_50",
    }:
        return None
    if (
        props.get("GroupName") != "ESHF_messy 04"
        or props.get("CustomName") != "Counter"
    ):
        return None
    facing = props.get("Facing")
    if facing not in FACING_ROTATION:
        raise ValueError(f"Unexpected counter facing {facing!r} for {name}")
    canvas = full_source(values, image)
    projection = name + "_projection"
    if projection not in images:
        images[projection] = opaque_field(canvas)
    fallback_fields(canvas, values, images, name + "_finish")

    canonical = Mesh()
    for points, material, uv in canonical_counter().faces:
        canonical.face(
            [(SCALE_X * x - 0.0155, SCALE_Y * y - 0.1485, z) for x, y, z in points],
            material,
            uv,
        )
    rotated = canonical.transformed(FACING_ROTATION[facing])
    mesh = Mesh()
    camera = (0.6123724357, 0.6123724357, 0.5)
    for points, kind, _ in rotated.faces:
        normal = face_normal(points)
        if sum(normal[i] * camera[i] for i in range(3)) > 0.02:
            material = projection
            uv = [project_uv(point, (values[6], values[7])) for point in points]
        else:
            material = name + "_finish_" + kind
            uv = local_uv(points)
        mesh.face(
            points,
            material,
            uv,
        )
    return (
        mesh,
        "floor counter with pale stone cap, two wood doors, one broken opening, and cavity debris",
    )
