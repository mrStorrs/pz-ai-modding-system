"""Source-fitted stocked janitorial cart for the Toilet area."""

import math
import random

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAME = "shisan_rpd6_123"
PREFIX = "toilet_cleaning_cabinet_"


def _mat(images, name, source, predicate, fallback):
    key = PREFIX + name
    if key not in images:
        pixels = [p[:3] for p in source.getdata() if p[3] >= 210 and predicate(p)]
        if pixels:
            pixels.sort(key=lambda p: sum(p))
            color = pixels[len(pixels) // 2]
        else:
            color = fallback
        rng = random.Random(key)
        image = Image.new("RGBA", (16, 16))
        for y in range(16):
            row = rng.randrange(-2, 3)
            for x in range(16):
                d = row + rng.randrange(-1, 2)
                image.putpixel(
                    (x, y), tuple(max(0, min(255, c + d)) for c in color) + (255,)
                )
        images[key] = image
    return key


def _open_bin(mesh, cx, cy, half_x0, half_y0, half_x1, half_y1, z0, z1, outer, inner):
    def ring(hx, hy, inset=0.0):
        hx, hy = hx - inset, hy - inset
        return [
            (cx - hx, cy - hy),
            (cx + hx, cy - hy),
            (cx + hx, cy + hy),
            (cx - hx, cy + hy),
        ]

    bottom, top = ring(half_x0, half_y0), ring(half_x1, half_y1)
    inner_bottom, inner_top = (
        ring(half_x0, half_y0, 0.035),
        ring(half_x1, half_y1, 0.035),
    )
    mesh.face([(x, y, z0) for x, y in bottom][::-1], outer)
    mesh.face([(x, y, z0 + 0.025) for x, y in inner_bottom], inner)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [
                (bottom[i][0], bottom[i][1], z0),
                (bottom[j][0], bottom[j][1], z0),
                (top[j][0], top[j][1], z1),
                (top[i][0], top[i][1], z1),
            ],
            outer,
        )
        mesh.face(
            [
                (inner_bottom[j][0], inner_bottom[j][1], z0 + 0.025),
                (inner_bottom[i][0], inner_bottom[i][1], z0 + 0.025),
                (inner_top[i][0], inner_top[i][1], z1),
                (inner_top[j][0], inner_top[j][1], z1),
            ],
            inner,
        )
        mesh.face(
            [
                (top[i][0], top[i][1], z1),
                (top[j][0], top[j][1], z1),
                (inner_top[j][0], inner_top[j][1], z1),
                (inner_top[i][0], inner_top[i][1], z1),
            ],
            outer,
        )


def _open_pail(mesh, x, y, z0, z1, radius, body, interior, label):
    sides = 16
    outer0 = [
        (
            x + radius * 0.88 * math.cos(i * math.tau / sides),
            y + radius * 0.88 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            x + (radius - 0.03) * math.cos(i * math.tau / sides),
            y + (radius - 0.03) * math.sin(i * math.tau / sides),
            z0 + 0.02,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + (radius - 0.025) * math.cos(i * math.tau / sides),
            y + (radius - 0.025) * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], body)
    mesh.face(inner0, interior)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], body)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], body)
        mesh.face([inner0[j], inner0[i], inner1[i], inner1[j]], interior)
    # A front-facing source-color label stays attached to the curved pail wall.
    mesh.box(
        x - 0.07,
        x + 0.07,
        y + radius - 0.003,
        y + radius + 0.008,
        z0 + 0.09,
        z0 + 0.16,
        label,
    )


def _cart(images, source):
    black = _mat(
        images, "black_tubular_frame", source, lambda p: max(p[:3]) < 58, (27, 29, 28)
    )
    yellow = _mat(
        images,
        "yellow_plastic",
        source,
        lambda p: p[0] > 125 and p[1] > 75 and p[0] > p[2] * 1.6,
        (184, 145, 36),
    )
    dark = _mat(
        images, "open_bin_interior", source, lambda p: max(p[:3]) < 48, (31, 27, 20)
    )
    gray = _mat(
        images,
        "gray_bucket",
        source,
        lambda p: p[0] > 85 and abs(p[0] - p[1]) < 18 and abs(p[1] - p[2]) < 18,
        (116, 125, 122),
    )
    light_gray = _mat(
        images,
        "pail_interior",
        source,
        lambda p: p[0] > 125 and abs(p[0] - p[1]) < 20 and abs(p[1] - p[2]) < 20,
        (148, 153, 150),
    )
    blue = _mat(
        images,
        "blue_cleaner",
        source,
        lambda p: p[2] > p[0] * 1.35 and p[2] > 65,
        (33, 65, 99),
    )
    white = _mat(
        images,
        "white_bottle",
        source,
        lambda p: min(p[:3]) > 135 and max(p[:3]) - min(p[:3]) < 40,
        (183, 181, 165),
    )
    red = _mat(
        images,
        "red_label",
        source,
        lambda p: p[0] > p[1] * 1.6 and p[0] > p[2] * 1.5 and p[0] > 90,
        (161, 52, 35),
    )
    silver = _mat(
        images,
        "metal_bucket",
        source,
        lambda p: p[0] > 100 and abs(p[0] - p[1]) < 14 and abs(p[1] - p[2]) < 14,
        (132, 139, 136),
    )
    mop = _mat(
        images,
        "yellow_tool_handles",
        source,
        lambda p: p[0] > 145 and p[1] > 100 and p[0] > p[2] * 1.5,
        (194, 153, 32),
    )

    mesh = Mesh()
    # Long, low wheeled base and four swiveling casters.
    x0, x1, y0, y1 = -0.381, 0.569, -0.069, 0.381
    mesh.box(x0, x1, y0, y1, 0.12, 0.20, black)
    for x in (x0 + 0.075, x1 - 0.075):
        for y in (y0 + 0.055, y1 - 0.055):
            mesh.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.065, 0.13, black)
            mesh.box(x - 0.029, x + 0.029, y - 0.029, y + 0.029, 0, 0.025, black)
            mesh.ellipsoid(x, y, 0.068, 0.072, 0.072, 0.068, black, 12, 6)

    # Side rails, uprights and shelf frame form a connected open trolley.
    for x in (x0 + 0.045, x1 - 0.045):
        for y in (y0 + 0.035, y1 - 0.035):
            mesh.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.16, 1.13, black)

    # Open yellow side bin and the taller front waste/cleaning bucket.
    _open_bin(mesh, -0.25, 0.28, 0.12, 0.095, 0.13, 0.105, 0.20, 0.72, yellow, dark)
    _open_bin(mesh, 0.15, 0.05, 0.14, 0.10, 0.17, 0.12, 0.20, 0.92, yellow, yellow)
    mesh.box(-0.02, 0.32, -0.074, -0.045, 0.88, 0.94, black)
    mesh.box(-0.02, 0.32, 0.162, 0.191, 0.88, 0.94, black)
    mesh.box(-0.02, 0.009, -0.049, 0.167, 0.88, 0.94, black)
    mesh.box(0.291, 0.32, -0.048, 0.168, 0.88, 0.94, black)
    mesh.box(0.01, 0.30, -0.035, 0.15, 0.924, 0.949, yellow)
    mesh.box(0.06, 0.20, 0.142, 0.178, 0.54, 0.65, red)

    # Top pail, spray bottles and small supply containers are individually supported.
    _open_pail(mesh, 0.11, 0.235, 0.90, 1.10, 0.11, silver, light_gray, yellow)
    mesh.ellipsoid(0.305, 0.10, 1.115, 0.055, 0.058, 0.205, blue, 12, 6)
    mesh.ellipsoid(0.305, 0.10, 1.34, 0.055, 0.05, 0.045, blue, 12, 6)
    mesh.box(0.28, 0.33, 0.08, 0.105, 1.37, 1.43, black)
    mesh.box(-0.13, -0.04, 0.13, 0.22, 0.48, 0.72, white)
    mesh.box(-0.105, -0.05, 0.15, 0.20, 0.714, 0.79, white)
    mesh.box(-0.094, -0.068, 0.153, 0.197, 0.786, 0.84, gray)
    mesh.box(0.54, 0.65, -0.05, 0.09, 0.13, 0.19, gray)

    # Mop and broom shafts rise above the bins and join the lower frame.
    mesh.box(-0.192, -0.169, 0.28, 0.305, 0.18, 1.22, mop)
    mesh.box(-0.198, -0.163, 0.274, 0.311, 1.217, 1.265, black)
    mesh.box(-0.22, -0.14, 0.25, 0.32, 0.18, 0.25, yellow)
    mesh.box(0.62, 0.64, 0.26, 0.285, 0.18, 1.34, mop)
    mesh.box(0.614, 0.646, 0.254, 0.291, 1.337, 1.385, black)
    mesh.box(0.55, 0.655, 0.25, 0.295, 0.165, 0.27, yellow)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("Toilet cleaning cart requires its audited source art")
    mesh = _cart(images, source_art[NAME][1])
    return (
        orient(mesh, props),
        "Wheeled janitorial trolley with open side bin, rimmed cleaning tub, bottles and upright tool handles",
    )
