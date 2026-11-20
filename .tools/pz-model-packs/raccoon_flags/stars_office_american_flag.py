"""Build the two source-defined sections of the Stars office flag assembly."""

import math
from collections import defaultdict
from statistics import median

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd5_88", "shisan_rpd5_89"}
PREFIX = "stars_office_american_flag_"
K = 78.383666
GROUND_Z_OFFSET = 0.2807982979515144


def _loops(mask):
    edges = set()
    w, h = mask.size
    px = mask.load()
    for y in range(h):
        for x in range(w):
            if not px[x, y]:
                continue
            if y == 0 or not px[x, y - 1]:
                edges.add(((x, y), (x + 1, y)))
            if x + 1 == w or not px[x + 1, y]:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y + 1 == h or not px[x, y + 1]:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not px[x - 1, y]:
                edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    loops = []
    while edges:
        first = min(edges)
        start, point = first
        loop = [start]
        previous = start
        edges.remove(first)
        while point != start:
            loop.append(point)
            candidates = [q for q in outgoing[point] if (point, q) in edges]
            if not candidates:
                raise ValueError("Open source alpha contour")
            dx, dy = point[0] - previous[0], point[1] - previous[1]
            # Follow the exposed pixel boundary, keeping diagonal contacts separate.
            order = {
                (dx, dy): i
                for i, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1)))
            }
            turn = {1: 0, 0: 1, 3: 2, 2: 3}
            point2 = min(
                candidates,
                key=lambda q: turn[
                    (order[(q[0] - point[0], q[1] - point[1])] - order[(dx, dy)]) % 4
                ],
            )
            edges.remove((point, point2))
            previous, point = point, point2
        # Remove collinear points to keep the exported mesh small.
        compact = []
        for i, p in enumerate(loop):
            a, b = loop[i - 1], loop[(i + 1) % len(loop)]
            if (p[0] - a[0]) * (b[1] - p[1]) != (p[1] - a[1]) * (b[0] - p[0]):
                compact.append(p)
        if len(compact) >= 3:
            loops.append(compact)
    return loops


def _area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def _triangulate(poly):
    """Ear-clip one simple polygon in source-pixel coordinates."""
    sign = 1 if _area(poly) > 0 else -1
    ids = list(range(len(poly)))
    result = []
    guard = len(ids) * len(ids)
    while len(ids) > 3 and guard:
        guard -= 1
        found = False
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            p, q, r = poly[a], poly[b], poly[c]
            turn = (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0])
            if sign * turn <= 0:
                continue
            inside = False
            for t in ids:
                if t in (a, b, c):
                    continue
                x, y = poly[t]
                c1 = (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])
                c2 = (r[0] - q[0]) * (y - q[1]) - (r[1] - q[1]) * (x - q[0])
                c3 = (p[0] - r[0]) * (y - r[1]) - (p[1] - r[1]) * (x - r[0])
                if sign * c1 >= -1e-8 and sign * c2 >= -1e-8 and sign * c3 >= -1e-8:
                    inside = True
                    break
            if inside:
                continue
            result.append((a, b, c))
            ids.pop(j)
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate source silhouette")
    if len(ids) == 3:
        result.append(tuple(ids))
    return result


def _position(point, depth, cell):
    """Invert the E-facing source projection into canonical world coordinates."""
    px, py = point
    gx, gy = cell
    # The front surface follows the source pixel centers while depth creates cloth relief.
    s = (px + 0.5 - 64) / 64
    z = (224 + 32 * (2 * depth - s) - (py + 0.5)) / K
    x = s - depth + gx
    return (x, depth, z)


def _uv(point):
    x, y = point
    return (x / 127, y / 255)


def _reverse_surface(canvas, mask):
    source = canvas.load()
    output = canvas.copy()
    pixels = output.load()
    for y in range(canvas.height):
        runs = []
        start = None
        for x in range(canvas.width + 1):
            occupied = x < canvas.width and mask.getpixel((x, y)) > 0
            if occupied and start is None:
                start = x
            elif not occupied and start is not None:
                runs.append((start, x - 1))
                start = None
        for left, right in runs:
            for x in range(left, right + 1):
                r, g, b, _ = source[left + right - x, y]
                pixels[x, y] = (r, g, b, source[x, y][3])
    return output


def _build_section(name, cell, values, image, images):
    key_front = PREFIX + name + "_front"
    key_back = PREFIX + name + "_back"
    key_edge = PREFIX + name + "_edge"
    if key_front not in images:
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, (values[4], values[5]))
        images[key_front] = canvas
    else:
        canvas = images[key_front]
    source_pixels = canvas.load()
    mask = Image.new("L", canvas.size)
    mask_pixels = mask.load()
    for y in range(canvas.height):
        for x in range(canvas.width):
            r, g, b, a = source_pixels[x, y]
            # Low-alpha black pixels extend the cast floor shadow beyond the object.
            mask_pixels[x, y] = (
                255 if a >= 32 and not (a < 128 and max(r, g, b) < 24) else 0
            )
    loops = [loop for loop in _loops(mask) if abs(_area(loop)) >= 3]
    if not loops:
        raise ValueError("Empty exact source alpha: " + name)
    if key_back not in images:
        pixels = [
            canvas.getpixel((x, y))
            for y in range(256)
            for x in range(128)
            if mask.getpixel((x, y))
        ]
        rgb = [tuple(p[:3]) for p in pixels]
        base = tuple(round(median(c[i] for c in rgb)) for i in range(3))
        if name.endswith("_88"):
            edge = tuple(round(c * 0.72) for c in base)
        else:
            edge = tuple(round(c * 0.66) for c in base)
        images[key_back] = _reverse_surface(canvas, mask)
        images[key_edge] = Image.new("RGBA", (4, 4), edge + (255,))
    mesh = Mesh()
    thickness = 0.012 if name.endswith("_88") else 0.055
    amplitude = 0.026 if name.endswith("_88") else 0.0
    for loop in loops:
        depths = []
        for x, y in loop:
            u = x / 128
            v = y / 256
            d = thickness / 2 + amplitude * u * math.sin(
                math.tau * (1.35 * u + 2.1 * v)
            )
            depths.append(d)
        front = [_position(p, d, cell) for p, d in zip(loop, depths)]
        back = [_position(p, d - thickness, cell) for p, d in zip(loop, depths)]
        # Source contour runs clockwise in pixel coordinates, becoming the +Y face after projection inversion.
        front_uv = [_uv(p) for p in loop]
        if _area(loop) > 0:
            triangles = _triangulate(loop)
            for a, b, c in triangles:
                mesh.face(
                    [front[a], front[b], front[c]],
                    key_front,
                    [front_uv[a], front_uv[b], front_uv[c]],
                )
                mesh.face(
                    [back[c], back[b], back[a]],
                    key_back,
                    [front_uv[i] for i in (c, b, a)],
                )
        if _area(loop) > 0:
            for i in range(len(loop)):
                j = (i + 1) % len(loop)
                mesh.face(
                    [front[i], back[i], back[j], front[j]], key_edge, [(0.5, 0.5)] * 4
                )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "American Flag"
        or props.get("GroupName") != "Stars office"
    ):
        raise ValueError("Unexpected flag source metadata")
    mesh = _build_section(name, (0, 0), values, image, images)
    ray_offset = GROUND_Z_OFFSET * K / 64
    # This camera-ray translation preserves every source pixel while grounding the tripod.
    mesh = mesh.transformed(dx=-ray_offset, dy=ray_offset, dz=GROUND_Z_OFFSET)
    # Geometry is authored in canonical space and bound with the source E facing.
    mesh = mesh.transformed(270)
    if name.endswith("_88"):
        # Tight ties wrap both the fabric edge and the neighboring staff section.
        material = PREFIX + name + "_edge"
        mesh.segment((0.309, -0.429, 1.537), (0.346, -0.414, 1.551), 0.012, material, 6)
        mesh.segment((0.382, 0.122, 2.765), (0.344, 0.148, 2.753), 0.012, material, 6)
    else:
        foot = PREFIX + name + "_edge"
        mesh.box(0.303, 0.331, 0.151, 0.184, 0, 0.031, foot)
    mesh.parts = [
        (
            "folded_cloth" if name.endswith("_88") else "pole_and_tripod",
            0,
            len(mesh.faces),
        )
    ]
    return mesh, (
        "Wavy, double-sided American flag cloth with source artwork"
        if name.endswith("_88")
        else "Closed, source-shaped metal staff, finial, collars, and tripod support"
    )
