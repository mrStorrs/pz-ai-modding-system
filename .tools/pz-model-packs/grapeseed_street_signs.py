"""Folded street sign plates, channel posts and the town noticeboard."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh
from source_fit import K, rectify, source_canvas, source_silhouette


def plate(mesh, loop, front, thickness, print_key):
    # Loop runs counter-clockwise in the local X/Z plane, facing away from +Y.
    back = [(x, front - thickness, z) for x, z in loop]
    face = [(x, front, z) for x, z in loop]
    xmin, xmax = min(x for x, z in loop), max(x for x, z in loop)
    low, high = min(z for x, z in loop), max(z for x, z in loop)
    uv = [((x - xmin) / (xmax - xmin), (high - z) / (high - low)) for x, z in loop]
    mesh.face(back, "galvanized")
    mesh.face(face[::-1], print_key, uv[::-1])
    for i in range(len(loop)):
        j = (i + 1) % len(loop)
        mesh.face([back[i], face[i], face[j], back[j]], "metal")


def make_sign(name, values, image, images, west):
    index = int(name.rsplit("_", 1)[1])
    board = index == 38
    diamond = index in (32, 34, 35, 39)
    mask = source_silhouette(values, image)
    v, u = np.where(mask)
    toe = (u < u.min() + 6) if board else np.ones_like(u, dtype=bool)
    floor_v = v[toe].max() + 0.5
    foot_u = np.median(u[toe & (v >= floor_v - 25) & (v < floor_v - 5)]) + 0.5
    slope = -0.5 if west else 0.5
    depth_sum = (floor_v - 224) / 32
    depth_diff = (foot_u - 64) / 64
    cx, cy = (depth_sum + depth_diff) / 2, (depth_sum - depth_diff) / 2

    def world(x, y, z):
        return (cx + y, cy - x, z) if west else (cx + x, cy + y, z)

    front = 0.027
    # Undo the iso shear before measuring the sheet, independently of its post.
    heights = np.floor(v + 0.5 - slope * (u + 0.5)).astype(int)
    if diamond:
        rgb = source_canvas(values, image)[v, u, :3]
        selected = (
            (rgb[:, 0] > 128) & (rgb[:, 1] > 100) & (rgb[:, 2] < rgb[:, 0] * 0.75)
        )
    else:
        spans = {h: np.ptp(u[heights == h]) for h in np.unique(heights)}
        active = [h for h, span in spans.items() if span >= 0.78 * np.ptp(u)]
        if board:
            active = [h for h in active if 155 <= h <= 212]
        selected = np.isin(heights, active)

    left, right = u[selected].min(), u[selected].max() + 1
    top, bottom = heights[selected].min(), heights[selected].max() + 1
    shift = front * (1 if west else -1)
    x0, x1 = (left - foot_u) / 64 - shift, (right - foot_u) / 64 - shift

    def height(h):
        return (floor_v - slope * foot_u + 64 * front - h) / K

    z0, z1 = height(bottom), height(top)
    mid_x, mid_z = (x0 + x1) / 2, (z0 + z1) / 2
    if diamond:
        loop = [(mid_x, z0), (x1, mid_z), (mid_x, z1), (x0, mid_z)]
    else:
        bevel = 0.012 if board else 0.018
        loop = [
            (x0 + bevel, z0),
            (x1 - bevel, z0),
            (x1, z0 + bevel),
            (x1, z1 - bevel),
            (x1 - bevel, z1),
            (x0 + bevel, z1),
            (x0, z1 - bevel),
            (x0, z0 + bevel),
        ]

    mesh = Mesh()
    corners = [world(x, front, z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    region = mask.copy()
    region[v[~selected], u[~selected]] = False
    if diamond:
        region = mask & (np.indices(mask.shape)[0] < v[selected].max() + 1)
    images[name] = rectify(
        image,
        values,
        corners,
        region,
        max(32, (right - left) * 2),
        max(24, bottom - top),
        min_coverage=0.42 if diamond else 0.85,
        nearest=True,
    )
    plate(mesh, loop, front, 0.024 if board else 0.009, name)
    if board:
        for x in (0, 0.818):
            mesh.box(
                x - 0.023,
                x + 0.023,
                -0.024,
                0.023,
                0,
                height(149) - 0.019,
                "galvanized",
            )
        for z in (height(152) - 0.017, height(224) - 0.017):
            mesh.box(-0.018, 0.839, -0.023, 0.021, z, z + 0.038, "galvanized")
        for z in (z0, z1 - 0.025):
            mesh.box(x0, x1, -0.035, front + 0.002, z, z + 0.025, "galvanized")
    else:
        post_top = (
            min(z1 + 0.11, height(heights.min()))
            if index in (10, 11, 12, 13, 36, 37)
            else mid_z + 0.16
        )
        # The rear channel is open between its flanges.
        half = 0.024 if diamond else 0.034
        mesh.box(-half, half, -0.004, 0.018, 0, post_top, "galvanized")
        for x in (-half, half - 0.009):
            mesh.box(x, x + 0.009, -0.024, -0.004, 0, post_top, "galvanized")
        for z in (mid_z - 0.10, mid_z + 0.10):
            mesh.segment((0, -0.023, z), (0, -0.003, z), 0.024, "darkmetal", 4)
    if "galvanized" not in images:
        grain = Image.new("RGBA", (24, 32))
        for y in range(grain.height):
            for x in range(grain.width):
                wear = round(3 * math.sin(x * 2 + y * 0.18) + 3 * math.cos(x + y * 0.7))
                grain.putpixel((x, y), (119 + wear, 114 + wear, 110 + wear, 255))
        images["galvanized"] = grain
    return mesh.transformed(-90 if west else 0, cx, cy), (
        "Framed town bulletin case with two uprights, header and lower tie rail"
        if board
        else "Stamped sign plate with rectified print, galvanized channel post and rear fasteners"
    )
