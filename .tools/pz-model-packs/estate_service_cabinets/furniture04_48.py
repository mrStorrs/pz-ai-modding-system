"""Finite source-fitted microscope and supported sample rack for Estate 39."""

import hashlib

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture04_48": "N", "robin_furniture04_49": "W"}
VALUES = {
    "robin_furniture04_48": (802, 485, 92, 180, 12, 0, 128, 256),
    "robin_furniture04_49": (585, 697, 92, 180, 22, 0, 128, 256),
}
HASHES = {
    "robin_furniture04_48": "4efc1ac477fa3360fab0b879d6035946fdec9323d69e5317e6359fe0dc06f87c",
    "robin_furniture04_49": "99ca8be94fa39c05f0639a048d5735c761d98ad7ea626cdce48c7760e76944d1",
}
PREFIX = "estate_vaxm_dec_"
TABLE_Z = 34 / 96 * 2.4494896


def _source(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _median(source, predicate, fallback):
    colors = [
        pixel[:3]
        for pixel in source.getdata()
        if pixel[3] >= 180 and predicate(*pixel[:3])
    ]
    if not colors:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*colors))


def _materials(source, name, images):
    gray = lambda r, g, b: max(r, g, b) - min(r, g, b) <= 18
    palette = {
        "body": _median(
            source, lambda r, g, b: gray(r, g, b) and 165 <= r <= 200, (181, 178, 178)
        ),
        "body_light": _median(
            source, lambda r, g, b: gray(r, g, b) and r >= 200, (213, 211, 211)
        ),
        "body_shadow": _median(
            source, lambda r, g, b: gray(r, g, b) and 65 <= r <= 150, (98, 97, 96)
        ),
        "teal": _median(
            source, lambda r, g, b: g > 120 and b > 110 and g - r > 55, (50, 149, 144)
        ),
        "blue": _median(
            source, lambda r, g, b: b > r + 20 and b > g - 10 and r > 55, (91, 139, 153)
        ),
        "dark": _median(source, lambda r, g, b: max(r, g, b) < 55, (32, 30, 30)),
        "glass": _median(
            source, lambda r, g, b: g > 100 and b > 100 and r < 80, (50, 149, 144)
        ),
        "rack": _median(
            source, lambda r, g, b: gray(r, g, b) and 175 <= r <= 205, (181, 178, 178)
        ),
    }
    result = {}
    for label, color in palette.items():
        key = PREFIX + name + "_" + label
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), color + (255,))
        result[label] = key
    return result


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _tube(mesh, a, b, radius, material, sides=10):
    mesh.segment(a, b, radius, material, sides)


def _microscope(m, optics=True):
    mesh = Mesh()
    z = TABLE_Z

    # Three overlapping, closed stages carry the upright optical assembly.
    _box(mesh, (-0.08, 0.28, 0.12, 0.28, z, z + 0.085), m["teal"])
    _box(mesh, (-0.07, 0.28, 0.12, 0.28, z + 0.045, z + 0.205), m["body"])
    _box(mesh, (-0.045, 0.25, 0.14, 0.26, z + 0.170, z + 0.205), m["body_light"])

    # Column and arm connect the head to the base with a broad rear support.
    _box(mesh, (0.015, 0.205, 0.14, 0.29, z + 0.18, z + 0.455), m["body"])
    _box(mesh, (0.015, 0.225, 0.15, 0.29, z + 0.425, z + 0.475), m["body_light"])
    _box(mesh, (0.06, 0.245, 0.14, 0.29, z + 0.335, z + 0.365), m["teal"])
    _box(mesh, (0.015, 0.245, 0.14, 0.30, z + 0.445, z + 0.545), m["body"])
    _box(mesh, (0.015, 0.245, 0.14, 0.30, z + 0.525, z + 0.560), m["body_light"])

    # Eyepiece pair: real capped tubes rise from the optical housing.
    if optics:
        for y0, y1 in ((0.19, 0.235), (0.255, 0.300)):
            _tube(
                mesh,
                (0.095, y0, z + 0.540),
                (0.155, y1, z + 0.640),
                0.027,
                m["body_light"],
                10,
            )
            _tube(
                mesh,
                (0.155, y1, z + 0.640),
                (0.185, y1 + 0.008, z + 0.670),
                0.022,
                m["dark"],
                10,
            )

    # The lens barrel is mounted to the right-facing optical face, with a dark
    # aperture and a smaller teal glass core.
    if optics:
        _tube(
            mesh,
            (0.205, 0.275, z + 0.510),
            (0.242, 0.275, z + 0.510),
            0.047,
            m["dark"],
            16,
        )
        _tube(
            mesh,
            (0.239, 0.275, z + 0.510),
            (0.252, 0.275, z + 0.510),
            0.029,
            m["glass"],
            16,
        )
        _tube(
            mesh,
            (0.251, 0.275, z + 0.510),
            (0.257, 0.275, z + 0.510),
            0.014,
            m["dark"],
            12,
        )

    # Stage and slide extend from the body; their overlap forms an actual joint.
    _box(mesh, (0.08, 0.265, 0.105, 0.205, z + 0.315, z + 0.355), m["body_shadow"])
    _box(mesh, (0.09, 0.275, 0.105, 0.195, z + 0.345, z + 0.380), m["blue"])
    _box(mesh, (0.12, 0.235, 0.125, 0.175, z + 0.377, z + 0.385), m["dark"])

    # A finite tray to the left holds six individual narrow sample tubes.
    _box(mesh, (-0.345, -0.155, 0.20, 0.37, z, z + 0.035), m["body_shadow"])
    _box(mesh, (-0.34, -0.16, 0.205, 0.365, z + 0.025, z + 0.060), m["body_light"])
    for column in range(4):
        x = -0.326 + column * 0.046
        for row in range(4):
            y = 0.215 + row * 0.040
            _tube(mesh, (x, y, z + 0.050), (x, y, z + 0.300), 0.014, m["rack"], 8)
            _tube(mesh, (x, y, z + 0.294), (x, y, z + 0.304), 0.015, m["body_light"], 8)
    # Retaining lips keep the sample tubes supported in the tray.
    _box(mesh, (-0.348, -0.153, 0.198, 0.207, z + 0.035, z + 0.125), m["body"])
    _box(mesh, (-0.348, -0.153, 0.363, 0.372, z + 0.035, z + 0.125), m["body"])
    return mesh


def _rotate_n_to_w(mesh):
    turned = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        turned.face([(0.483 - y, x - 0.047, z) for x, y, z in points], material, uv)
    # The W source exposes the ocular face that is hidden after the body turn.
    # Rebuild its visible fittings on the corresponding physical housing side.
    z = TABLE_Z
    for x0, x1 in ((0.25, 0.17), (0.33, 0.24)):
        _tube(
            turned,
            (x0, 0.158, z + 0.550),
            (x1, 0.238, z + 0.660),
            0.024,
            PREFIX + "robin_furniture04_49_body_light",
            10,
        )
        _tube(
            turned,
            (x1, 0.250, z + 0.660),
            (x1 - 0.012, 0.292, z + 0.673),
            0.019,
            PREFIX + "robin_furniture04_49_dark",
            10,
        )
    _tube(
        turned,
        (0.345, 0.158, z + 0.510),
        (0.345, 0.207, z + 0.510),
        0.046,
        PREFIX + "robin_furniture04_49_dark",
        16,
    )
    _tube(
        turned,
        (0.345, 0.203, z + 0.510),
        (0.345, 0.217, z + 0.510),
        0.028,
        PREFIX + "robin_furniture04_49_glass",
        16,
    )
    return turned


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or props.get("Facing") != NAMES[name]:
        raise ValueError(f"Unexpected VAX-M metadata for {name}")
    if props.get("CustomName") != "Dec" or props.get("GroupName") != "Ro-Miku VAX-M":
        raise ValueError(f"Unexpected VAX-M source properties for {name}")
    source = _source(values, image)
    actual_hash = hashlib.sha256(source.tobytes()).hexdigest()
    if actual_hash != HASHES[name]:
        raise ValueError(f"VAX-M source image drift for {name}")
    materials = _materials(source, name, images)
    mesh = _microscope(materials, optics=NAMES[name] == "N")
    if NAMES[name] == "W":
        mesh = _rotate_n_to_w(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"VAX-M exceeds triangle budget: {name} {mesh.triangles()}")
    return (
        mesh,
        "Teal-trimmed microscope with paired eyepieces, supported stage, lens and sixteen sample tubes",
    )
