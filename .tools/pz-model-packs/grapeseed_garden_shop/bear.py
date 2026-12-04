"""Painted bear in a waistcoat and flat cap on a weathered masonry plinth."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh
from .bear_paint import paint
from source_fit import source_canvas, render
from grapeseed_picket_fences import finish as finish_timber_faces


def loft(parts, rings, sides, coating):
    m = Mesh()
    parts.append(m)
    rows = []
    for x, y, z, rx, ry in rings:
        rows.append(
            [
                (x + rx * math.cos(a), y + ry * math.sin(a), z)
                for a in [j * math.tau / sides for j in range(sides)]
            ]
        )

    def coat(level, i):
        return (
            coating(level, (i + 0.5) * math.tau / sides)
            if callable(coating)
            else coating
        )

    if callable(coating):
        # The coat hangs below the waistcoat at the back and opens at a short center vent.
        for i, (x, y, z) in enumerate(rows[0]):
            front = math.sin(i * math.tau / sides)
            drop = 0.105 * max(0, 0.45 - front) - 0.035 * max(0, -front) ** 14
            rows[0][i] = (x, y, z - drop)
    m.face(rows[0][::-1], coat(0, 0))
    m.face(rows[-1], coat(len(rows) - 2, 0))
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            m.face((a[i], a[j], b[j], b[i]), coat(level, i))


def geometry():
    parts = []

    def oval(*args):
        mesh = Mesh()
        mesh.ellipsoid(*args)
        parts.append(mesh)

    for side in (-1, 1):
        x = 0.026 + side * 0.186
        loft(
            parts,
            [
                (x, 0.12, 0.46, 0.090, 0.167),
                (x, 0.105, 0.513, 0.102, 0.155),
                (x, 0.044, 0.557, 0.075, 0.091),
            ],
            8,
            "shoe",
        )
        loft(
            parts,
            [(x, 0.032, 0.529, 0.073, 0.074), (x, 0.025, 0.661, 0.084, 0.088)],
            7,
            "sock",
        )
        loft(
            parts,
            [
                (x, 0.024, 0.64, 0.095, 0.087),
                (x, 0.022, 0.665, 0.113, 0.102),
                (x, 0.005, 0.758, 0.136, 0.112),
                (x * 0.48, 0.003, 0.953, 0.107, 0.087),
            ],
            8,
            "trousers",
        )

    def garment(level, a):
        front = math.sin(a)
        return "vest" if front > (0.67, 0.66, 0.63, 0.72, 0.56)[level] else "coat"

    loft(
        parts,
        [
            (0.016, -0.031, 0.840, 0.225, 0.155),
            (0.012, 0.000, 0.918, 0.276, 0.191),
            (0.0, 0.012, 1.061, 0.280, 0.230),
            (-0.012, -0.007, 1.257, 0.257, 0.190),
            (-0.016, -0.027, 1.451, 0.209, 0.136),
            (-0.020, -0.035, 1.512, 0.135, 0.107),
        ],
        14,
        garment,
    )
    for side in (-1, 1):
        loft(
            parts,
            [
                (side * 0.209, 0.138, 0.985, 0.055, 0.060),
                (side * 0.241, 0.016, 1.15, 0.082, 0.098),
                (side * 0.213, -0.024, 1.309, 0.071, 0.080),
                (side * 0.159, -0.023, 1.422, 0.059, 0.060),
            ],
            7,
            "sleeve",
        )
    loft(
        parts,
        [
            (-0.033, -0.015, 1.48, 0.115, 0.11),
            (-0.045, -0.012, 1.515, 0.160, 0.147),
            (-0.047, -0.014, 1.59, 0.195, 0.172),
            (-0.046, -0.024, 1.724, 0.182, 0.154),
            (-0.046, -0.030, 1.794, 0.142, 0.13),
        ],
        10,
        "fur",
    )
    oval(-0.044, 0.126, 1.61, 0.116, 0.096, 0.077, "muzzle", 9, 3)
    oval(-0.055, 0.215, 1.63, 0.029, 0.026, 0.023, "nose", 7, 2)
    for side in (-1, 1):
        oval(-0.046 + side * 0.153, -0.020, 1.759, 0.046, 0.046, 0.053, "ear", 7, 3)
        oval(-0.048 + side * 0.060, 0.131, 1.705, 0.022, 0.015, 0.026, "eye", 6, 2)
    loft(
        parts,
        [
            (-0.05, 0.006, 1.778, 0.148, 0.149),
            (-0.05, 0.003, 1.797, 0.182, 0.170),
            (-0.053, -0.019, 1.833, 0.171, 0.151),
            (-0.065, -0.038, 1.863, 0.11, 0.105),
            (-0.070, -0.042, 1.873, 0.045, 0.044),
        ],
        9,
        "cap",
    )
    return parts


# Each field is sampled from an unmarked area of the corresponding painted material.
SWATCHES = {
    "shoe": (39, 184, 45, 188),
    "sock": (71, 186, 75, 189),
    "trousers": (67, 164, 75, 174),
    "coat": (70, 122, 75, 142),
    "sleeve": (72, 132, 78, 144),
    "vest": (49, 141, 55, 153),
    "fur": (63, 91, 68, 100),
    "muzzle": (48, 96, 52, 99),
    "ear": (65, 89, 68, 94),
    "nose": (45, 101, 47, 103),
    "eye": (54, 94, 56, 96),
    "cap": (56, 78, 64, 83),
}


def pigment(material, pixel):
    r, g, b, _ = pixel
    if material in ("coat", "sleeve"):
        return b > r + 4 and g > r + 2
    if material == "vest":
        return (r > 58 and r > b + 3) or (b > r + 5 and g > r + 2)
    if material == "shoe":
        return r > 1.24 * g and g < 66
    if material in ("fur", "ear", "muzzle"):
        return r > g + 4 and g >= b
    if material in ("nose", "eye", "cap", "trousers"):
        return max(r, g, b) < 76 and max(r, g, b) - min(r, g, b) < 26
    if material == "sock":
        return r > 65 and r > b + 12
    return True


def make(values, image, materials):
    parts = geometry()
    mesh = Mesh()
    shell_ranges = []
    for part in parts:
        start = len(mesh.faces)
        mesh.add(part)
        shell_ranges.append(range(start, len(mesh.faces)))
    canvas = source_canvas(values, image)
    plinth = Mesh()
    plinth.box(-0.438, 0.437, -0.218, 0.345, 0, 0.46, "stone")
    crop = np.array(image.convert("RGBA"))
    channels = crop[:, :, :3].astype(int)
    dust = (np.ptp(channels, axis=2) < 11) & (channels.max(axis=2) < 87)
    full_mask, _ = render(mesh, values)
    ox, oy = values[4:6]
    figure = full_mask[oy : oy + image.height, ox : ox + image.width]
    y, x = np.indices(figure.shape)
    u, v = ox + x + 0.5, oy + y + 0.5
    top = v <= 213.5 - abs(u - 70) * 0.5
    dust &= ~figure & (~top | (channels.min(axis=2) >= 58))
    crop[:, :, 3] *= dust
    finish_timber_faces(
        plinth, "bear_masonry", values, Image.fromarray(crop), materials
    )
    mesh.smooth({"coat", "sleeve", "vest", "fur", "muzzle", "cap", "trousers", "shoe"})
    paint(mesh, shell_ranges, values, canvas, materials, SWATCHES, pigment)
    mesh.add(plinth)
    return (
        mesh,
        "Painted flat-capped bear in a blue jacket, ochre waistcoat, cuffed trousers and leather shoes on weathered stone",
    )
