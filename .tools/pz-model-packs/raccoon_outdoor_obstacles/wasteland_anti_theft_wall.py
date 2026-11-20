"""One continuous two-tile masonry wall and its actual wire coil."""

import math
from statistics import median

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh

NAMES = {f"shisan_wasteland_{i}" for i in range(48, 52)}


def _material_fields(images, source):
    prefix = "wasteland_masonry_"
    sample = source.crop((10, 88, 57, 146))
    colors = [p[:3] for p in sample.getdata() if p[3] > 220 and min(p) > 44]
    base = tuple(round(median(channel)) for channel in zip(*colors))
    mats = {}
    for label, rgb in (
        ("stone", base),
        ("joint", tuple(round(c * 0.69) for c in base)),
        ("cap", tuple(round(c * 1.07) for c in base)),
        ("iron", (72, 64, 53)),
        ("wire", (52, 51, 44)),
    ):
        key = prefix + label
        finish = Image.new("RGBA", sample.size, rgb + (255,))
        if label == "stone":
            finish.alpha_composite(sample)
        mats[label] = key
        images[key] = finish
    return mats


def _coil(mesh, m):
    first, last = -0.446, 1.49
    turns = 5.35
    y = -0.184
    radius = 0.238
    height = 2.26
    steps = 112
    wire = []
    rows = []
    axial = last - first
    arc = math.tau * turns * radius
    norm = math.hypot(axial, arc)
    for idx in range(steps + 1):
        t = idx / steps
        angle = math.tau * turns * t
        c, s = math.cos(angle), math.sin(angle)
        point = (first + axial * t, y + radius * c, height + radius * s)
        wire.append(point)
        row = []
        for j in range(5):
            a = math.tau * j / 5
            u, v = 0.0085 * math.cos(a), 0.0085 * math.sin(a)
            row.append(
                (
                    point[0] - v * arc / norm,
                    point[1] + u * c - axial * s * v / norm,
                    point[2] + u * s + axial * c * v / norm,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], m["wire"])
    for lo, hi in zip(rows, rows[1:]):
        for i in range(5):
            j = (i + 1) % 5
            mesh.face([lo[i], lo[j], hi[j], hi[i]], m["wire"])
    mesh.face(rows[-1], m["wire"])
    for i in (3, 34, 60, 82, 109):
        x, _, _ = wire[i]
        mesh.segment((x, y, 1.891), wire[i], 0.015, m["iron"], 7)
    for i in range(5, steps, 8):
        x, yy, z = wire[i]
        side = 1 if i % 3 == 0 else -1
        mesh.segment(
            wire[i],
            (x + 0.028 * side, yy + 0.036, z + 0.030 * side),
            0.006,
            m["wire"],
            5,
        )
    for x, inc in ((-0.454, -1), (1.485, 1)):
        mesh.segment((x, y, 1.851), (x, y, 2.487), 0.022, m["iron"], 8)
        mesh.segment((x, y, 2.239), (x + 0.136 * inc, y, 2.503), 0.013, m["iron"], 7)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = _material_fields(images, source_art["shisan_wasteland_48"][1])
    mesh = Mesh()
    y = -0.184
    mesh.box(-0.462, 1.516, y - 0.088, y + 0.088, 0.154, 1.934, m["joint"])
    for x in (-0.455, 1.505):
        mesh.box(x - 0.063, x + 0.064, y - 0.122, y + 0.121, 0, 1.996, m["stone"])
    mesh.box(-0.486, 1.548, y - 0.118, y + 0.119, 1.896, 1.977, m["cap"])
    mesh.box(-0.458, 1.518, y - 0.111, y + 0.112, 0.219, 0.323, m["stone"])
    mesh.box(-0.473, 1.532, y - 0.123, y + 0.122, 0.382, 0.471, m["cap"])
    for side in (-1, 1):
        for row in range(5):
            z = 0.48 + row * 0.278
            for col in range(7):
                left = -0.454 + col * 0.280
                center = y + side * 0.090
                mesh.box(
                    left + 0.006,
                    left + 0.273,
                    center - 0.013,
                    center + 0.016,
                    z,
                    z + 0.267,
                    m["stone"],
                )
    _coil(mesh, m)
    facing = props["Facing"]
    cells = ((0, 0), (1, 0))
    if facing == "E":
        mesh = mesh.transformed(270, dy=1)
        cells = ((0, 0), (0, 1))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    return (
        mesh,
        "Continuous raised masonry courses between grounded piers, with a supported open-wire coil",
    )
