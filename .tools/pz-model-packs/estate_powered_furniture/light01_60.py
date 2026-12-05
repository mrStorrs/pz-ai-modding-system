"""Ro-Miku VAX-R with a tall CRT, recessed bay and separate sample rack."""

import numpy as np
from PIL import Image

from model_geometry import Mesh


NAMES = ("robin_furniture_light01_60", "robin_furniture_light01_61")
LIFT = 34 / 96 * 2.4494896


def _case(mesh, y0, y1, profile, material):
    """Extrude the operator-side profile across the width of the terminal."""
    left = [(x, y0, z) for x, z in profile]
    right = [(x, y1, z) for x, z in profile]
    mesh.face(left, material)
    mesh.face(right[::-1], material)
    for i in range(len(left)):
        j = (i + 1) % len(left)
        mesh.face([left[j], left[i], right[i], right[j]], material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "case": (181, 179, 177),
        "edge": (126, 123, 122),
        "glass": (55, 57, 56),
        "well": (48, 45, 44),
        "cyan": (47, 188, 179),
        "paper": (205, 197, 184),
        "rack": (78, 82, 79),
        "vial": (180, 198, 201),
        "cap": (71, 70, 67),
    }
    pixels = np.asarray(image.convert("RGBA"))
    rgb = pixels[:, :, :3].astype(np.int32)
    for label, color in colors.items():
        key = f"estate_vax_r_{name}_{label}"
        distance = np.sum((rgb - color) ** 2, axis=2)
        distance[pixels[:, :, 3] < 200] = 200000
        windows = np.lib.stride_tricks.sliding_window_view(distance, (4, 4))
        y, x = np.unravel_index(windows.mean(axis=(-1, -2)).argmin(), windows.shape[:2])
        patch = rgb[y:y + 4, x:x + 4].copy()
        patch[distance[y:y + 4, x:x + 4] > 2500] = color
        if label in ("vial", "cap", "rack"):
            patch = np.clip(color + (patch - np.mean(patch, axis=(0, 1))) * 0.45, 0, 255)
        images[key] = Image.fromarray(patch.astype(np.uint8)).convert("RGBA")
        colors[label] = key
    c = colors
    m = Mesh()
    base, deck = LIFT, LIFT + 0.10
    m.box(-0.489, -0.016, -0.46, 0.085, base, deck, c["case"])

    # The rear case rises on the left into the angled cyan display.
    _case(
        m,
        -0.46,
        0.085,
        [
            (-0.489, deck - 0.003),
            (-0.242, deck - 0.003),
            (-0.334, base + 0.246),
            (-0.489, base + 0.246),
        ],
        c["case"],
    )
    _case(
        m,
        -0.173,
        0.085,
        [
            (-0.277, deck - 0.003),
            (-0.155, deck - 0.003),
            (-0.259, base + 0.212),
            (-0.352, base + 0.258),
        ],
        c["edge"],
    )
    _case(
        m,
        -0.151,
        0.068,
        [
            (-0.256, base + 0.151),
            (-0.244, base + 0.154),
            (-0.294, base + 0.234),
            (-0.305, base + 0.229),
        ],
        c["cyan"],
    )

    # The tall screen stands behind a dark recessed equipment tray.
    m.box(-0.33, -0.242, -0.423, -0.191, deck - 0.006, base + 0.169, c["edge"])
    _case(
        m,
        -0.44,
        -0.173,
        [
            (-0.397, base + 0.130),
            (-0.258, base + 0.129),
            (-0.274, base + 0.422),
            (-0.307, base + 0.422),
        ],
        c["case"],
    )
    _case(
        m,
        -0.423,
        -0.19,
        [
            (-0.259, base + 0.151),
            (-0.253, base + 0.151),
            (-0.267, base + 0.399),
            (-0.275, base + 0.399),
        ],
        c["glass"],
    )
    m.box(-0.24, -0.036, -0.431, -0.184, deck - 0.004, deck + 0.004, c["well"])
    for x in (-0.223, -0.126, -0.054):
        m.box(x, x + 0.009, -0.43, -0.184, deck, deck + 0.017, c["edge"])
    for y in (-0.433, -0.187):
        m.box(-0.24, -0.035, y, y + 0.014, deck - 0.004, deck + 0.017, c["edge"])
    m.box(-0.156, -0.038, -0.147, 0.067, deck, deck + 0.007, c["well"])
    for row in range(3):
        for column in range(5):
            x, y = -0.146 + row * 0.033, -0.129 + column * 0.037
            m.box(x, x + 0.019, y, y + 0.022, deck + 0.004, deck + 0.013, c["edge"])
    for row in range(4):
        z = base + 0.166 + 0.023 * row
        m.box(-0.493, -0.487, -0.409, -0.207, z, z + 0.009, c["well"])

    # Separate objects share the same tabletop plane as the terminal.
    m.box(-0.499, -0.235, 0.102, 0.362, base, base + 0.025, c["rack"])
    for row in range(3):
        for column in range(4):
            x, y = -0.454 + row * 0.084, 0.134 + column * 0.063
            m.frustum(x, y, base + 0.022, 0.021, 0.015, 0.134, c["vial"], 8)
            m.frustum(x, y, base + 0.146, 0.013, 0.013, 0.032, c["cap"], 8)
    m.box(-0.237, -0.004, 0.139, 0.343, base, base + 0.008, c["paper"])

    if props["Facing"] == "S":
        shift = -2 / 64
        m.faces = [
            (
                [(y + shift / 2, x - shift / 2, z) for x, y, z in points[::-1]],
                material,
                uv[::-1],
            )
            for points, material, uv in m.faces
        ]

    _finish(m, name, image, values, images, {c["rack"], c["vial"], c["cap"]})
    return (
        m,
        "VAX-R with a tall framed monitor, equipment tray, angled control display, capped vials and a tabletop printout.",
    )


def _finish(mesh, name, image, values, images, unpainted):
    canvas = Image.new("RGBA", (128, 256), (156, 153, 151, 255))
    canvas.alpha_composite(image, tuple(values[4:6]))
    for i, (points, material, _) in enumerate(mesh.faces):
        if material in unpainted:
            continue
        a, b, c = np.asarray(points[:3])
        normal = np.cross(b - a, c - a)
        normal /= np.linalg.norm(normal)
        if normal @ (0.6124, 0.6124, 0.5) <= 0.05:
            continue
        light = 0.65 + 0.35 * max(0, normal @ (0.3, 0.4, 0.866))
        exposure = round(light * 10) / 10
        key = f"estate_vax_r_{name}_finish_{exposure}"
        if key not in images:
            rgba = np.array(canvas)
            rgba[:, :, :3] = np.clip(np.rint(rgba[:, :, :3] / exposure), 0, 255)
            images[key] = Image.fromarray(rgba)
        uv = [
            (
                (np.clip(64 + 64 * (x - y) - 0.5, 0, 127)) / 127,
                (np.clip(224 + 32 * (x + y) - 78.383666 * z - 0.5, 0, 255)) / 255,
            )
            for x, y, z in points
        ]
        mesh.faces[i] = points, key, uv
