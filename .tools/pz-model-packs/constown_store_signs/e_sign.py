"""Build the wall-mounted E lightbox with independently mapped real faces."""

import math
import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_signs_03_11"
PREFIX = "constown_e_sign_"
X0_FRONT, X1_FRONT = -0.59, 0.41
X0_BACK, X1_BACK = -0.62, 0.27
Y_BACK, Y_FRONT = -0.50, -0.08
Z0, Z1 = 0.10, 1.00
PROJECTION_Z = 78.383666


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - PROJECTION_Z * z


def inside(point, polygon):
    x, y = point
    result = False
    previous = polygon[-1]
    for current in polygon:
        x0, y0 = previous
        x1, y1 = current
        if ((y1 > y) != (y0 > y)) and x < (x0 - x1) * (y - y1) / (y0 - y1) + x1:
            result = not result
        previous = current
    return result


def field_image(source, width, height, point_at, boundary_points):
    rgba = source.convert("RGBA")
    pixels = rgba.load()
    polygon = [project(p) for p in boundary_points]
    min_x = max(0, math.floor(min(p[0] for p in polygon)) - 1)
    max_x = min(rgba.width - 1, math.ceil(max(p[0] for p in polygon)) + 1)
    min_y = max(0, math.floor(min(p[1] for p in polygon)) - 1)
    max_y = min(rgba.height - 1, math.ceil(max(p[1] for p in polygon)) + 1)
    valid = []
    for sy in range(min_y, max_y + 1):
        for sx in range(min_x, max_x + 1):
            if pixels[sx, sy][3] >= 128 and inside((sx + 0.5, sy + 0.5), polygon):
                valid.append((sx, sy, pixels[sx, sy][:3]))
    if not valid:
        raise ValueError("No opaque source samples on measured sign surface")
    out = Image.new("RGBA", (width, height))
    dest = out.load()
    for j in range(height):
        for i in range(width):
            u, v = project(point_at((i + 0.5) / width, (j + 0.5) / height))
            sx = max(0, min(rgba.width - 1, round(u - 0.5)))
            sy = max(0, min(rgba.height - 1, round(v - 0.5)))
            if inside((u, v), polygon) and pixels[sx, sy][3] >= 128:
                color = pixels[sx, sy][:3]
            else:
                _, _, color = min(
                    valid, key=lambda p: (p[0] + 0.5 - u) ** 2 + (p[1] + 0.5 - v) ** 2
                )
            dest[i, j] = color + (255,)
    return out


def quad(mesh, points, material, uv, outward):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points, uv = tuple(reversed(points)), tuple(reversed(uv))
    mesh.face(points, material, uv)


def uv_corners():
    return ((0, 0), (1, 0), (1, 1), (0, 1))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Facing") != "S" or "attachedN" not in props:
        raise ValueError("Unexpected E lightbox facing or attachment")
    if props.get("LightRadius") != "2" or props.get("GroupName") != "E":
        raise ValueError("Unexpected source sign identity")
    full = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))

    front = (
        PREFIX + "front",
        round(64 * (X1_FRONT - X0_FRONT)),
        round(PROJECTION_Z * (Z1 - Z0)),
    )
    top = (
        PREFIX + "top",
        round(64 * (X1_FRONT - X0_FRONT)),
        round(64 * (Y_FRONT - Y_BACK)),
    )
    side = (
        PREFIX + "right_side",
        round(64 * (Y_FRONT - Y_BACK)),
        round(PROJECTION_Z * (Z1 - Z0)),
    )
    left_side = (
        PREFIX + "left_side",
        round(64 * (Y_FRONT - Y_BACK)),
        round(PROJECTION_Z * (Z1 - Z0)),
    )
    back = (PREFIX + "back", 8, 8)
    bottom = (PREFIX + "bottom", 8, 8)

    front_bounds = (
        (X0_FRONT, Y_FRONT, Z1),
        (X1_FRONT, Y_FRONT, Z1),
        (X1_FRONT, Y_FRONT, Z0),
        (X0_FRONT, Y_FRONT, Z0),
    )
    top_bounds = (
        (X0_BACK, Y_BACK, Z1),
        (X1_BACK, Y_BACK, Z1),
        (X1_FRONT, Y_FRONT, Z1),
        (X0_FRONT, Y_FRONT, Z1),
    )
    side_bounds = (
        (X1_BACK, Y_BACK, Z1),
        (X1_FRONT, Y_FRONT, Z1),
        (X1_FRONT, Y_FRONT, Z0),
        (X1_BACK, Y_BACK, Z0),
    )
    left_bounds = (
        (X0_BACK, Y_BACK, Z1),
        (X0_FRONT, Y_FRONT, Z1),
        (X0_FRONT, Y_FRONT, Z0),
        (X0_BACK, Y_BACK, Z0),
    )
    bottom_bounds = (
        (X0_FRONT, Y_FRONT, Z0),
        (X1_FRONT, Y_FRONT, Z0),
        (X1_BACK, Y_BACK, Z0),
        (X0_BACK, Y_BACK, Z0),
    )
    patches = {
        front[0]: field_image(
            full,
            front[1],
            front[2],
            lambda u, v: (
                X0_FRONT + u * (X1_FRONT - X0_FRONT),
                Y_FRONT,
                Z1 - v * (Z1 - Z0),
            ),
            front_bounds,
        ),
        top[0]: field_image(
            full,
            top[1],
            top[2],
            lambda u, v: (
                (X0_BACK + u * (X1_BACK - X0_BACK)) * (1 - v)
                + (X0_FRONT + u * (X1_FRONT - X0_FRONT)) * v,
                Y_BACK + v * (Y_FRONT - Y_BACK),
                Z1,
            ),
            top_bounds,
        ),
        side[0]: field_image(
            full,
            side[1],
            side[2],
            lambda u, v: (
                X1_BACK + u * (X1_FRONT - X1_BACK),
                Y_BACK + u * (Y_FRONT - Y_BACK),
                Z1 - v * (Z1 - Z0),
            ),
            side_bounds,
        ),
    }

    def median_patch(key, bounds, fallback):
        poly = [project(p) for p in bounds]
        colors = [
            full.getpixel((x, y))[:3]
            for y in range(
                max(0, math.floor(min(p[1] for p in poly))),
                min(full.height, math.ceil(max(p[1] for p in poly))),
            )
            for x in range(
                max(0, math.floor(min(p[0] for p in poly))),
                min(full.width, math.ceil(max(p[0] for p in poly))),
            )
            if full.getpixel((x, y))[3] >= 128 and inside((x + 0.5, y + 0.5), poly)
        ]
        if colors:
            fallback = tuple(
                round(statistics.median(channel)) for channel in zip(*colors)
            )
        patches[key] = Image.new("RGBA", (8, 8), fallback + (255,))

    side_channels = list(zip(*patches[side[0]].convert("RGB").getdata()))
    back_color = tuple(round(statistics.median(channel)) for channel in side_channels)
    patches[back[0]] = Image.new("RGBA", (8, 8), back_color + (255,))
    patches[bottom[0]] = Image.new("RGBA", (8, 8), back_color + (255,))
    patches[left_side[0]] = Image.new("RGBA", (8, 8), back_color + (255,))
    for key, patch in patches.items():
        if key not in images:
            images[key] = patch

    mesh = Mesh()
    uv = uv_corners()
    quad(mesh, front_bounds, front[0], uv, (0, 1, 0))
    quad(
        mesh,
        (
            (X1_BACK, Y_BACK, Z1),
            (X0_BACK, Y_BACK, Z1),
            (X0_BACK, Y_BACK, Z0),
            (X1_BACK, Y_BACK, Z0),
        ),
        back[0],
        uv,
        (0, -1, 0),
    )
    quad(mesh, top_bounds, top[0], uv, (0, 0, 1))
    quad(mesh, bottom_bounds, bottom[0], uv, (0, 0, -1))
    quad(mesh, left_bounds, left_side[0], uv, (-1, 0, 0))
    quad(mesh, side_bounds, side[0], uv, (1, 0, 0))

    for index, center in enumerate((-0.32, 0.34)):
        xlo, xhi = center - 0.03, center + 0.03
        ylo, yhi = Y_FRONT - 0.07, Y_FRONT
        zlo, zhi = 0.0, Z0 + 0.01
        key = PREFIX + f"support{index}"
        bounds = ((xlo, yhi, zhi), (xhi, yhi, zhi), (xhi, yhi, zlo), (xlo, yhi, zlo))
        images.setdefault(
            key + "_front",
            field_image(
                full,
                8,
                16,
                lambda u, v, a=xlo, b=xhi, c=ylo, d=yhi, e=zlo, f=zhi: (
                    a + u * (b - a),
                    d,
                    f - v * (f - e),
                ),
                bounds,
            ),
        )
        metal = key + "_edge"
        median_patch(
            metal,
            ((xlo, ylo, zlo), (xhi, ylo, zlo), (xhi, yhi, zhi), (xlo, yhi, zhi)),
            (48, 54, 65),
        )
        if metal not in images:
            images[metal] = patches[metal]

        quad(mesh, bounds, key + "_front", uv, (0, 1, 0))
        quad(
            mesh,
            ((xhi, ylo, zhi), (xlo, ylo, zhi), (xlo, ylo, zlo), (xhi, ylo, zlo)),
            metal,
            uv,
            (0, -1, 0),
        )
        quad(
            mesh,
            ((xlo, ylo, zhi), (xhi, ylo, zhi), (xhi, yhi, zhi), (xlo, yhi, zhi)),
            metal,
            uv,
            (0, 0, 1),
        )
        quad(
            mesh,
            ((xlo, yhi, zlo), (xhi, yhi, zlo), (xhi, ylo, zlo), (xlo, ylo, zlo)),
            metal,
            uv,
            (0, 0, -1),
        )
        quad(
            mesh,
            ((xlo, yhi, zhi), (xlo, ylo, zhi), (xlo, ylo, zlo), (xlo, yhi, zlo)),
            metal,
            uv,
            (-1, 0, 0),
        )
        quad(
            mesh,
            ((xhi, ylo, zhi), (xhi, yhi, zhi), (xhi, yhi, zlo), (xhi, ylo, zlo)),
            metal,
            uv,
            (1, 0, 0),
        )
    return (
        mesh,
        "Tapered closed E lightbox with source-mapped opaque front/top/sides, north-wall back cap, and two source-visible metal support feet reaching the floor",
    )
