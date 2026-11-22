"""Finite tabletop bottles and potted flowers from the Ro-Miku MD-LD art."""

import math
from collections import deque

import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_mdld_recordbox"
SURFACE_Z = 34 / 96 * 2.4494896
SIDES = 12


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    arr = np.asarray(canvas)
    valid = arr[:, :, 3] > 0
    nearest = np.full((256, 128), -1, dtype=np.int32)
    queue = deque()
    for y, x in zip(*np.nonzero(valid)):
        index = y * 128 + x
        nearest[y, x] = index
        queue.append(index)
    while queue:
        index = queue.popleft()
        y, x = divmod(index, 128)
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < 256 and 0 <= nx < 128 and nearest[ny, nx] < 0:
                nearest[ny, nx] = nearest[y, x]
                queue.append(ny * 128 + nx)
    rgb = arr[:, :, :3].reshape((-1, 3))[nearest.reshape(-1)].reshape((256, 128, 3))
    opaque = np.dstack((rgb, np.full((256, 128), 255, dtype=np.uint8)))
    return Image.fromarray(opaque, "RGBA"), arr[:, :, 3].copy()


def _project_uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - 78.383666 * z) / 255
    return max(0, min(1, u)), max(0, min(1, v))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n) if length else (0, 0, 0)


def _loft(mesh, center, rings, material, sides=16, exponent=4):
    cx, cy = center
    rows = []
    for z, rx, ry in rings:
        row = []
        for i in range(sides):
            angle = math.tau * i / sides
            ca, sa = math.cos(angle), math.sin(angle)
            row.append(
                (
                    cx + rx * math.copysign(abs(ca) ** (2 / exponent), ca),
                    cy + ry * math.copysign(abs(sa) ** (2 / exponent), sa),
                    z,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _vase(mesh, center, z0, material, sides=16):
    x, y = center
    z1 = z0 + 0.25
    zfloor = z0 + 0.035
    outer0 = [
        (
            x + 0.095 * math.cos(math.tau * i / sides),
            y + 0.082 * math.sin(math.tau * i / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + 0.132 * math.cos(math.tau * i / sides),
            y + 0.112 * math.sin(math.tau * i / sides),
            z1,
        )
        for i in range(sides)
    ]
    outer_rim = [
        (
            x + 0.138 * math.cos(math.tau * i / sides),
            y + 0.117 * math.sin(math.tau * i / sides),
            z1 - 0.006,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + 0.108 * math.cos(math.tau * i / sides),
            y + 0.089 * math.sin(math.tau * i / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            x + 0.080 * math.cos(math.tau * i / sides),
            y + 0.068 * math.sin(math.tau * i / sides),
            zfloor,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], material)
        mesh.face([outer1[i], outer1[j], outer_rim[j], outer_rim[i]], material)
        mesh.face([outer_rim[i], outer_rim[j], inner1[j], inner1[i]], material)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], material)
    mesh.face(inner0, material)


def _flower(mesh, center, material, center_material, petals=4):
    x, y, z = center
    phase = (round((x * 997 + y * 433) * 10) % 12) * math.tau / 12
    for i in range(petals):
        angle = phase + math.tau * i / petals
        px = x + 0.032 * math.cos(angle)
        py = y + 0.032 * math.sin(angle)
        part = Mesh()
        part.ellipsoid(0, 0, 0, 0.030, 0.022, 0.012, material, sides=5, rings=2)
        mesh.add(part.transformed(degrees=math.degrees(angle), dx=px, dy=py, dz=z))
    mesh.ellipsoid(
        x, y, z + 0.004, 0.027, 0.026, 0.020, center_material, sides=5, rings=2
    )


def _leaf(mesh, start, end, material, width=0.025):
    a, b = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    delta = b - a
    angle = math.degrees(math.atan2(delta[1], delta[0]))
    midpoint = (a + b) / 2
    midpoint[2] = a[2] + 0.002
    length = float(np.linalg.norm(delta[:2]))
    leaf = Mesh()
    leaf.ellipsoid(0, 0, 0, length * 0.58, width, 0.012, material, sides=5, rings=2)
    mesh.add(
        leaf.transformed(degrees=angle, dx=midpoint[0], dy=midpoint[1], dz=midpoint[2])
    )


def _bottle(mesh, center, z0, body, cap):
    x, y = center
    neck = (x + 0.046, y - 0.008)
    _loft(
        mesh,
        center,
        [
            (z0, 0.126, 0.087),
            (z0 + 0.024, 0.145, 0.103),
            (z0 + 0.264, 0.140, 0.103),
            (z0 + 0.312, 0.121, 0.084),
        ],
        body,
        sides=10,
    )
    _loft(
        mesh,
        neck,
        [
            (z0 + 0.284, 0.084, 0.078),
            (z0 + 0.399, 0.079, 0.067),
            (z0 + 0.482, 0.059, 0.055),
        ],
        body,
        sides=10,
    )
    path = (
        (x - 0.106, y, z0 + 0.280),
        (x - 0.133, y, z0 + 0.371),
        (x - 0.095, y - 0.004, z0 + 0.444),
        (x + 0.016, y - 0.008, z0 + 0.451),
    )
    for a, b in zip(path, path[1:]):
        tip = tuple(q + (q - p) * 0.13 for p, q in zip(a, b))
        mesh.segment(a, tip, 0.023, body, 8)
    _loft(
        mesh,
        neck,
        [(z0 + 0.475, 0.061, 0.058), (z0 + 0.539, 0.065, 0.059)],
        cap,
        sides=8,
        exponent=2,
    )
    _loft(
        mesh,
        neck,
        [(z0 + 0.530, 0.036, 0.032), (z0 + 0.629, 0.037, 0.034)],
        cap,
        sides=8,
        exponent=2,
    )
    cx, cy = neck
    mesh.box(
        cx - 0.040, cx + 0.043, cy - 0.013, cy + 0.071, z0 + 0.608, z0 + 0.667, cap
    )
    mesh.segment(
        (cx, cy + 0.048, z0 + 0.646), (cx, cy + 0.101, z0 + 0.642), 0.011, cap, 6
    )


def _layout(name):
    if name.endswith("_22"):
        return {
            "white": (-0.085, 0.055),
            "purple": (0.207, 0.012),
            "pot": (0.36, -0.08),
        }
    return {"pot": (-0.085, 0.335), "white": (0.161, 0.298), "purple": (0.396, 0.110)}


def _build(images, source, alpha, name):
    key = f"{PREFIX}_print_{name.rsplit('_', 1)[1]}"
    images[key] = source
    layout = _layout(name)
    mesh = Mesh()
    z0 = SURFACE_Z
    _bottle(mesh, layout["white"], z0, f"{PREFIX}_cream", f"{PREFIX}_pink")
    _bottle(mesh, layout["purple"], z0, f"{PREFIX}_ivory", f"{PREFIX}_lavender")

    pot = layout["pot"]
    _vase(mesh, pot, z0, f"{PREFIX}_ceramic")
    # Root stems extend from the vase floor through its opening into each bloom.
    blooms = [
        (-0.115, -0.035, 1.25),
        (-0.083, 0.055, 1.34),
        (-0.045, -0.085, 1.22),
        (-0.018, 0.035, 1.31),
        (0.025, -0.035, 1.38),
        (0.06, 0.065, 1.26),
        (0.10, -0.065, 1.34),
        (0.125, 0.025, 1.23),
        (0.00, 0.105, 1.39),
        (-0.075, -0.015, 1.29),
        (0.078, 0.005, 1.30),
        (0.035, 0.112, 1.30),
        (-0.109, 0.104, 1.24),
        (0.122, -0.084, 1.24),
    ]
    for i, (dx, dy, z) in enumerate(blooms):
        fx, fy = pot[0] + dx, pot[1] + dy
        root = (pot[0] + dx * 0.33, pot[1] + dy * 0.33, z0 + 0.018)
        tip = (fx, fy, z + 0.007)
        mesh.segment(root, tip, 0.007, f"{PREFIX}_stem", sides=4)
        leaf_z = 0.68 if i % 2 else 0.53
        base = tuple(a + (b - a) * leaf_z for a, b in zip(root, tip))
        side = 1 if i % 2 else -1
        _leaf(
            mesh,
            base,
            (base[0] + side * 0.092, base[1] + 0.045, base[2] + 0.013),
            f"{PREFIX}_leaf",
            0.034,
        )
        flower_mat = f"{PREFIX}_rose" if i % 3 == 0 else f"{PREFIX}_pink_flower"
        _flower(mesh, (fx, fy, z), flower_mat, f"{PREFIX}_rose_center", petals=4)

    # Jointly fit the whole arrangement to its canvas anchor while keeping each
    # bottle and vase base exactly on the authored tabletop offset.
    dx, dy = (-0.13375, -0.08625) if name.endswith("_22") else (-0.11, -0.11)
    z_scale = 0.85 if name.endswith("_22") else 0.90
    for i, (points, material, uv) in enumerate(mesh.faces):
        fitted = []
        for x, y, z in points:
            x, y = x + dx, y + dy
            if name.endswith("_23"):
                u = 64 + 64 * (x - y)
                fitted_u = 58 + (u - 58) * 0.956 + 0.5
                total = x + y
                delta = (fitted_u - 64) / 64
                x, y = (total + delta) / 2, (total - delta) / 2
            fitted.append((x, y, z0 + (z - z0) * z_scale))
        mesh.faces[i] = (fitted, material, uv)

    # Project bottle graphics onto their own outward panels.
    camera = (0.6123724357, 0.6123724357, 0.5)
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material not in {f"{PREFIX}_cream", f"{PREFIX}_ivory"}:
            continue
        if sum(_normal(points)[j] * camera[j] for j in range(3)) <= 0.05:
            continue
        pixels = []
        for p in points:
            pu, pv = _project_uv(p)
            pixels.append((int(round(pu * 127)), int(round(pv * 255))))
        cx = int(round(sum(p[0] for p in pixels) / len(pixels)))
        cy = int(round(sum(p[1] for p in pixels) / len(pixels)))
        if alpha[cy, cx] > 0:
            mesh.faces[i] = (points, key, [_project_uv(p) for p in points])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        "robin_furniture04_22",
        "robin_furniture04_23",
    }:
        return None
    source, alpha = _source_canvas(values, image)
    palette = {
        "cream": (232, 226, 212),
        "ivory": (223, 216, 205),
        "pink": (224, 158, 156),
        "lavender": (173, 143, 211),
        "blue": (53, 73, 123),
        "ceramic": (221, 219, 207),
        "stem": (67, 95, 55),
        "leaf": (67, 115, 66),
        "rose": (184, 47, 86),
        "pink_flower": (213, 99, 137),
        "rose_center": (118, 36, 57),
    }
    for material, rgb in palette.items():
        atlas_key = f"{PREFIX}_{material}"
        if atlas_key not in images:
            images[atlas_key] = Image.new("RGBA", (16, 16), rgb + (255,))
    mesh = _build(images, source, alpha, name)
    return (
        mesh,
        "two rounded pump bottles with fitted caps and labels plus an open ceramic vase with rooted stems, closed leaves and individual petal-volume flowers",
    )
