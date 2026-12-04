"""Wrap source leather and panel markings around the two garden balls."""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from nearest_pixels import nearest_pixels


def normal(v):
    return v / np.linalg.norm(v)


def visible(u, v):
    return np.array([u, v, math.sqrt(max(0, 1 - u * u - v * v))])


def soccer_patches(points):
    # Adjacent dark panels in the sprite anchor the truncated icosahedron.
    pole = visible(0.53, 0.11)
    adjacent = visible(-0.60, -0.19)
    east = normal(adjacent - pole * np.dot(adjacent, pole))
    north = np.cross(pole, east)
    ring = [
        pole / math.sqrt(5)
        + 2
        / math.sqrt(5)
        * (east * math.cos(i * math.tau / 5) + north * math.sin(i * math.tau / 5))
        for i in range(5)
    ]
    half = np.array([pole, *ring])
    centers = np.concatenate((half, -half))
    ink = np.zeros(points.shape[:2])
    for p in centers:
        neighbors = centers[np.isclose(centers @ p, 1 / math.sqrt(5))]
        # The five radial corners lie one third of the way to adjacent centers.
        corners = [normal(2 * p + q) for q in neighbors]
        normal0 = normal(corners[0] - p * (corners[0] @ p))
        order = sorted(
            corners, key=lambda q: math.atan2(q @ np.cross(p, normal0), q @ normal0)
        )
        margin = np.ones_like(ink)
        for a, b in zip(order, order[1:] + order[:1]):
            edge = normal(np.cross(a, b))
            margin = np.minimum(margin, points @ (edge * np.sign(edge @ p)))
        ink = np.maximum(ink, np.clip(0.5 + margin * 45, 0, 1))
    return ink


def ball_texture(crop, soccer):
    w, h = crop.size
    pixels = np.asarray(crop.convert("RGB"), dtype=float)
    lat, lon = np.meshgrid(
        np.linspace(-math.pi / 2, math.pi / 2, 81),
        np.linspace(0, math.tau, 161),
        indexing="ij",
    )
    x, y, z = np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)
    u = (x - y) / math.sqrt(2)
    v = (x + y) / math.sqrt(8) - z * math.sqrt(0.75)
    depth = (x + y) * math.sqrt(3 / 8) + z / 2
    pts = np.stack((u, v, depth), axis=-1)

    def sample(px, py):
        return pixels[
            np.clip(np.rint(py).astype(int), 0, h - 1),
            np.clip(np.rint(px).astype(int), 0, w - 1),
        ]

    source = sample((w - 1) / 2 + u * (w / 2 - 1), (h - 1) / 2 + v * (h / 2 - 1))
    yy, xx = np.mgrid[:h, :w]
    interior = ((xx - (w - 1) / 2) / (w / 2 - 1)) ** 2 + (
        (yy - (h - 1) / 2) / (h / 2 - 1)
    ) ** 2 < 1

    def material_field(mask):
        seeds = [(int(b), int(a)) for a, b in np.argwhere(interior & mask)]
        mapped = np.array(nearest_pixels(seeds, w, h)).reshape(h, w, 2)
        # Repeat the full scuffed material around the sphere without copying panel outlines.
        px = np.rint(
            (w - 1) * (0.5 + 0.46 * np.sin(lon * 2 + 0.65 * np.sin(lat * 3)))
        ).astype(int)
        py = np.rint(
            (h - 1) * (0.5 + 0.46 * np.sin(lat * 2.5 + 0.75 * np.cos(lon * 2)))
        ).astype(int)
        field = pixels[mapped[..., 1], mapped[..., 0]]
        lighting = np.asarray(
            Image.fromarray(field.astype("uint8")).filter(ImageFilter.GaussianBlur(2.4))
        )
        base = np.median(pixels[interior & mask], axis=0)
        # The sprite includes directional light. Keep local scuffs in the albedo.
        wear = np.clip(field - lighting, -24, 24) + 0.14 * (lighting - base)
        return (base + wear)[py, px]

    if soccer:
        ink = soccer_patches(pts)
        # Sample scuffed cream leather and black leather entirely within their panels.
        skin = material_field(pixels[:, :, 0] > 125)
        mark = material_field(pixels[:, :, 0] < 83)
    else:
        # Three visible channels converge at the worn seam junction on the right.
        pole = visible(0.61, 0.24)
        normals = [
            normal(np.cross(pole, visible(a, b)))
            for a, b in ((-0.73, -0.13), (-0.12, -0.80), (-0.34, 0.70))
        ]
        distance = np.min(np.abs(pts @ np.array(normals).T), axis=-1)
        ink = np.clip(1 - distance / 0.052, 0, 1)
        channels = Image.new("L", (w, h))
        trace = ImageDraw.Draw(channels)
        for line in [
            [(0, 11), (6, 14), (13, 16), (21, 18), (27, 17)],
            [(4, 3), (10, 3), (15, 6), (19, 11), (21, 18), (20, 22), (16, 26)],
            [(0, 20), (5, 23), (11, 24), (16, 23), (21, 18)],
        ]:
            trace.line(line, fill=255, width=3)
        seam = np.asarray(channels) > 0
        skin = material_field(~seam)
        mark = material_field(seam) * 0.7
    wrapped = skin * (1 - ink[..., None]) + mark * ink[..., None]
    # Preserve the native face and blend onto the reconstructed panels near its rim.
    blend = np.clip((depth - 0.35) / 0.27, 0, 1)[..., None]
    return Image.fromarray(
        np.uint8(np.clip(source * blend + wrapped * (1 - blend), 0, 255))
    ).convert("RGBA")
