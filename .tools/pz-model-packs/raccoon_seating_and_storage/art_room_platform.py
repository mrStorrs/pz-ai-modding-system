"""Source-matched freestanding wooden display pedestal."""

import math
from PIL import Image
from statistics import median

from model_geometry import Mesh

PREFIX = "art_platform_"
NAME = "shisan_rpd7_40"


def _source_wood(images, key, image, bounds, factor=1.0):
    if key not in images:
        x0, y0, x1, y1 = bounds
        pixels = [
            p[:3]
            for p in image.crop(bounds).convert("RGBA").getdata()
            if p[3] >= 220 and p[0] > p[1] * 1.15 and p[1] > p[2] * 1.08
        ]
        if not pixels:
            raise ValueError("No opaque source wood pixels in " + str(bounds))
        rgb = tuple(
            max(0, min(255, round(median(p[i] for p in pixels) * factor)))
            for i in range(3)
        )
        images[key] = Image.new("RGBA", (8, 8), (*rgb, 255))
    return key


def _oriented_face(mesh, points, material, uv=None, solid_center=(0, 0, 0)):
    center = tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    if sum(n[i] * (center[i] - solid_center[i]) for i in range(3)) < 0:
        points = list(reversed(points))
        if uv:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _curved_foot(mesh, a, middle, b, material, smooth_materials):
    """Closed tapered elliptical foot with a softly bowed profile."""
    centers = (a, middle, b)
    widths = (0.14, 0.105, 0.072)
    depths = (0.09, 0.075, 0.11)
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = (dx * dx + dy * dy) ** 0.5
    px, py = -dy / length, dx / length
    sides = 8
    rings = []
    for (x, y, z), width, depth in zip(centers, widths, depths):
        rings.append(
            [
                (
                    x + px * width * 0.5 * math.cos(i * math.tau / sides),
                    y + py * width * 0.5 * math.cos(i * math.tau / sides),
                    z + depth * 0.5 * math.sin(i * math.tau / sides),
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([r0[i], r0[j], r1[j], r1[i]], material)
    smooth_materials.add(material)


def _beveled_slab(mesh, hx, hy, bevel, z0, z1, topmat, sidemat):
    ring = [
        (-hx + bevel, -hy, z1),
        (hx - bevel, -hy, z1),
        (hx, -hy + bevel, z1),
        (hx, hy - bevel, z1),
        (hx - bevel, hy, z1),
        (-hx + bevel, hy, z1),
        (-hx, hy - bevel, z1),
        (-hx, -hy + bevel, z1),
    ]
    low_z = [z0, z0, z0 + 0.025, z0 + 0.065, z0 + 0.065, z0 + 0.025, z0, z0]
    low = [
        (x * (hx - 0.008) / hx, y * (hy - 0.008) / hy, low_z[i])
        for i, (x, y, _) in enumerate(ring)
    ]
    # Source-facing top gets a rectified crop of the actual tabletop surface.
    uv = [
        (0.07, 0.05),
        (0.93, 0.05),
        (0.99, 0.20),
        (0.99, 0.80),
        (0.93, 0.95),
        (0.07, 0.95),
        (0.01, 0.80),
        (0.01, 0.20),
    ]
    solid_center = (0, 0, (z0 + z1) / 2)
    _oriented_face(mesh, ring, topmat, uv, solid_center)
    _oriented_face(mesh, low[::-1], sidemat, solid_center=solid_center)
    for i in range(8):
        j = (i + 1) % 8
        _oriented_face(
            mesh, [ring[i], low[i], low[j], ring[j]], sidemat, solid_center=solid_center
        )


def _top_texture(images, image):
    key = PREFIX + "tabletop"
    if key not in images:
        # Quad: far, left, near, right interior points of the visible tabletop.
        src = image.convert("RGBA")
        quad = (58, 12, 5, 20, 31, 33, 73, 26)
        crop = src.transform(
            (64, 64), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
        )
        # Bilinear edge filtering is kept inside the painted wood silhouette.
        crop.putdata([p[:3] + (255,) for p in crop.getdata()])
        images[key] = crop
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    # Both colors and tabletop pattern come from uncontested painted wood regions.
    top = _top_texture(images, image)
    wood = _source_wood(images, PREFIX + "wood", image, (21, 42, 48, 60), 1.02)
    dark = _source_wood(images, PREFIX + "shadowed_wood", image, (27, 44, 48, 61), 0.90)
    edge = _source_wood(images, PREFIX + "edge_wood", image, (8, 30, 39, 48), 1.00)
    feet = _source_wood(images, PREFIX + "feet", image, (0, 64, 80, 91), 1.08)

    m = Mesh()
    smooth_materials = set()
    # A thick octagonal-cornered square slab captures the source's softened edges.
    _beveled_slab(m, 0.310, 0.310, 0.035, 0.525, 0.615, top, edge)

    support = Mesh()
    # The pierced post faces the source camera on its diagonal front plane.
    support.box(-0.090, 0.090, -0.090, 0.090, 0.455, 0.570, dark)
    support.box(-0.130, -0.045, -0.085, 0.085, 0.078, 0.537, wood)
    support.box(0.045, 0.130, -0.085, 0.085, 0.078, 0.537, wood)
    support.box(-0.050, 0.050, -0.083, 0.083, 0.160, 0.205, edge)
    support.box(-0.050, 0.050, -0.083, 0.083, 0.255, 0.320, dark)
    m.add(support.transformed(-45))
    # Central four-arm cross foot; each splayed beam is a closed, tapering wood part.
    # A compact low hub joins each splayed foot without filling the pierced post.
    m.box(-0.085, 0.085, -0.085, 0.085, 0.070, 0.140, dark)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if sx == -1 and sy == -1:
                continue
            start = (sx * 0.045, sy * 0.045, 0.130)
            middle = (sx * 0.175, sy * 0.170, 0.085)
            end = (sx * 0.275, sy * 0.270, 0.055)
            if sx == -1 and sy == 1:
                middle = (-0.120, 0.040, 0.085)
            elif sx == 1 and sy == -1:
                middle = (0.120, -0.040, 0.085)
            x, y, _ = end
            m.box(x - 0.037, x + 0.037, y - 0.037, y + 0.037, 0, 0.064, feet)
            _curved_foot(
                m,
                start,
                middle,
                end,
                feet,
                smooth_materials,
            )
    # The visible object center is a few pixels right of the tile's model origin.
    m.smooth(smooth_materials)
    m.faces = [
        ([(x + 0.025, y - 0.025, z) for x, y, z in points], material, uv)
        for points, material, uv in m.faces
    ]

    # Keep the source's slightly lopsided anchor and height from trim measurements.
    # Its alpha silhouette spans roughly 80×92px; the default tile projection uses
    # 64px per horizontal unit and 78.383666px per vertical unit.
    return (
        m,
        "Freestanding wooden art platform with thick chamfered square top, a small open carved pier aperture, and three visible splayed floor supports",
    )
