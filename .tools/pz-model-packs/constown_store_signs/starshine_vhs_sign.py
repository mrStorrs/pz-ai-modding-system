"""Build finite, source-textured Starshine VHS sign modules."""

import math
import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_signs_03_5", "pineville_signs_03_6", "pineville_signs_03_7")
PREFIX = "constown_starshine_vhs_sign_"
BACK_Y = -0.5
FRONT_Y = -0.47
PROJECTION_Z = 78.383666


def convex_hull(points):
    points = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def face_outward(mesh, points, material, desired, uv=None):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * desired[i] for i in range(3)) < 0:
        points = tuple(reversed(points))
        if uv is not None:
            uv = tuple(reversed(uv))
    mesh.face(points, material, uv)


def source_pixel_to_world(point, y):
    u, v = point
    x = (u - 64) / 64 + y
    z = (224 + 32 * (x + y) - v) / PROJECTION_Z
    return x, y, z


def texture_fields(full, hull, name, images):
    front_key = PREFIX + name + "_art"
    case_key = PREFIX + name + "_case"
    xs, ys = [p[0] for p in hull], [p[1] for p in hull]
    x0, y0 = (
        max(0, math.floor(min(xs) - 0.5) - 1),
        max(0, math.floor(min(ys) - 0.5) - 1),
    )
    x1, y1 = (
        min(full.width, math.ceil(max(xs) + 0.5) + 1),
        min(full.height, math.ceil(max(ys) + 0.5) + 1),
    )
    crop = full.crop((x0, y0, x1, y1)).convert("RGBA")
    valid = [
        (x, y)
        for y in range(crop.height)
        for x in range(crop.width)
        if crop.getpixel((x, y))[3] >= 16
    ]
    if not valid:
        raise ValueError("Sign source has no visible face pixels: " + name)
    out = Image.new("RGBA", crop.size)
    source_rgb = crop.convert("RGB")
    op = out.load()
    for y in range(crop.height):
        for x in range(crop.width):
            px = crop.getpixel((x, y))
            if px[3] >= 16:
                color = px[:3]
            else:
                sx, sy = min(valid, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                color = source_rgb.getpixel((sx, sy))
            op[x, y] = color + (255,)
    if front_key not in images:
        images[front_key] = out

    edge_rgb = []
    alpha = full.getchannel("A")
    for y in range(y0, y1):
        for x in range(x0, x1):
            if alpha.getpixel((x, y)) < 16:
                continue
            if any(
                not (0 <= nx < full.width and 0 <= ny < full.height)
                or alpha.getpixel((nx, ny)) < 16
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                color = full.getpixel((x, y))[:3]
                if max(color) - min(color) <= 38:
                    edge_rgb.append(color)
    if edge_rgb:
        gray = tuple(round(statistics.median(channel)) for channel in zip(*edge_rgb))
    else:
        gray = (93, 95, 96)
    if case_key not in images:
        images[case_key] = Image.new("RGBA", (8, 8), gray + (255,))
    return front_key, case_key, (x0, y0, x1, y1)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") != "S":
        raise ValueError("Unexpected facing for " + name)
    grid = tuple(map(int, props["SpriteGridPos"].split(",")))
    expected_grid = (NAMES.index(name), 0)
    if grid != expected_grid:
        raise ValueError(f"Unexpected grid origin for {name}: {grid}")

    full = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    hull = convex_hull(
        [
            (x + 0.5, y + 0.5)
            for y in range(full.height)
            for x in range(full.width)
            if full.getpixel((x, y))[3] >= 16
        ]
    )
    if len(hull) < 4:
        raise ValueError("Sign outline is degenerate: " + name)
    front_key, case_key, crop = texture_fields(full, hull, name, images)
    x0, y0, x1, y1 = crop
    front, back = [], []
    uv = []
    for point in hull:
        front.append(source_pixel_to_world(point, FRONT_Y))
        x, _, z = front[-1]
        back.append((x, BACK_Y, z))
        uv.append(
            (
                (point[0] - x0 - 0.5) / max(1, x1 - x0 - 1),
                (point[1] - y0 - 0.5) / max(1, y1 - y0 - 1),
            )
        )

    mesh = Mesh()
    face_outward(mesh, tuple(front), front_key, (0, 1, 0), tuple(uv))
    face_outward(mesh, tuple(reversed(back)), case_key, (0, -1, 0))
    center = tuple(
        sum(p[i] for p in front + back) / (len(front) + len(back)) for i in range(3)
    )
    for i in range(len(hull)):
        j = (i + 1) % len(hull)
        points = (front[i], front[j], back[j], back[i])
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outward = (midpoint[0] - center[0], 0, midpoint[2] - center[2])
        face_outward(mesh, points, case_key, outward)
    description = "Finite extruded gray-cased wall sign panel with source-mapped face; one unique module owned by its original grid cell"
    return mesh, description
