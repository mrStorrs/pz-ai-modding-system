"""Cathaya supply displays with grounded pallets and continuous timber cases."""

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_supply_cases_"
NAMES = tuple(f"cathaya_furniture_01_{i}" for i in (40, 41, 122, 123))


def box(m, bounds, key):
    m.box(*bounds, PREFIX + key)


def shipping():
    m = Mesh()
    left, right, rear, front = -0.342, 0.337, -0.329, 0.338
    box(
        m,
        (left + 0.019, right - 0.017, rear + 0.019, front - 0.015, 0.049, 0.760),
        "pine",
    )
    for x in (left, right - 0.047):
        for y in (rear, front - 0.045):
            box(m, (x, x + 0.048, y, y + 0.047, 0, 0.793), "cleat")
    for y in (rear - 0.003, front - 0.031):
        box(m, (left + 0.019, right - 0.015, y, y + 0.035, 0.003, 0.149), "cleat")
        box(
            m,
            (left + 0.016, right - 0.018, y + 0.001, y + 0.039, 0.731, 0.802),
            "cleat",
        )
    for x in (left + 0.001, right - 0.038):
        box(m, (x, x + 0.035, rear + 0.021, front - 0.017, 0.009, 0.144), "cleat")
        box(
            m,
            (x - 0.002, x + 0.038, rear + 0.019, front - 0.021, 0.730, 0.802),
            "cleat",
        )
    for z in (0.168, 0.695):
        for x in (left + 0.040, right - 0.043):
            for y in (rear + 0.022, front - 0.021):
                m.frustum(x, y, z - 0.012, 0.009, 0.009, 0.018, PREFIX + "iron", 6)
    for y in (rear + 0.013, front - 0.010):
        m.segment(
            (left + 0.044, y, 0.125),
            (right - 0.040, y, 0.742),
            0.025,
            PREFIX + "cleat",
            4,
        )
        m.segment(
            (left + 0.047, y + 0.002, 0.743),
            (right - 0.042, y + 0.002, 0.126),
            0.025,
            PREFIX + "cleat",
            4,
        )
    for x in (left + 0.015, right - 0.013):
        m.segment(
            (x, rear + 0.044, 0.125),
            (x, front - 0.040, 0.742),
            0.025,
            PREFIX + "cleat",
            4,
        )
        m.segment(
            (x + 0.002, rear + 0.047, 0.743),
            (x + 0.002, front - 0.042, 0.126),
            0.025,
            PREFIX + "cleat",
            4,
        )
    for index in range(5):
        y = rear + 0.023 + index * 0.126
        box(m, (left + 0.025, right - 0.021, y, y + 0.124, 0.745, 0.769), "pine")
    return m


def military():
    m = Mesh()
    for y in (-0.28, 0.285):
        box(m, (-0.478, 0.465, y - 0.053, y + 0.048, 0, 0.079), "pallet")
    for x in (-0.374, -0.169, 0.036, 0.241, 0.446):
        box(m, (x - 0.082, x + 0.082, -0.395, 0.378, 0.067, 0.133), "pallet")
    box(m, (-0.423, 0.437, -0.350, 0.229, 0.105, 0.829), "green")
    for x in (-0.380, -0.096, 0.224):
        box(m, (x, x + 0.027, -0.353, 0.248, 0.118, 0.826), "green_dark")
    box(m, (-0.436, 0.454, -0.365, 0.237, 0.798, 0.862), "green")
    for y in (-0.278, -0.144, -0.003, 0.137):
        box(m, (0.422, 0.448, y - 0.014, y + 0.014, 0.186, 0.793), "green_dark")
    for z in (0.277, 0.458, 0.631):
        box(m, (0.423, 0.453, -0.342, 0.223, z - 0.013, z + 0.015), "green")
    for z in (0.105, 0.472, 0.817):
        box(m, (-0.432, -0.154, -0.291, 0.227, z, z + 0.353), "green")
        box(m, (-0.443, -0.141, -0.301, 0.236, z + 0.316, z + 0.367), "green_dark")
        for y in (0.219, -0.285):
            box(
                m,
                (-0.389, -0.220, y - 0.013, y + 0.025, z + 0.111, z + 0.246),
                "green_dark",
            )
    box(m, (-0.428, -0.205, -0.132, 0.104, 0.788, 1.383), "wood")
    for z in (1.268, 1.308, 1.349):
        box(m, (-0.453, -0.192, -0.157, 0.123, z - 0.012, z + 0.017), "pallet")
    box(m, (-0.378, -0.214, 0.229, 0.363, 0.111, 0.841), "wood")
    box(m, (-0.359, -0.204, 0.226, 0.378, 0.794, 0.876), "pallet")
    box(m, (-0.222, 0.238, 0.153, 0.363, 0.112, 0.237), "wood")
    for x in (-0.226, 0.193):
        box(m, (x, x + 0.054, 0.151, 0.367, 0.186, 0.689), "card")
    for y in (0.150, 0.329):
        box(m, (-0.210, 0.223, y - 0.004, y + 0.039, 0.176, 0.664), "card")
    box(m, (-0.239, -0.159, 0.142, 0.379, 0.641, 0.715), "card")
    box(m, (0.181, 0.279, 0.136, 0.388, 0.634, 0.713), "card")
    box(m, (-0.127, 0.065, 0.205, 0.326, 0.223, 0.657), "wood")
    box(m, (0.103, 0.192, 0.218, 0.320, 0.223, 0.612), "card")
    m.frustum(-0.055, -0.056, 0.847, 0.043, 0.045, 0.137, PREFIX + "metal", 12)
    m.frustum(-0.055, -0.056, 0.961, 0.048, 0.047, 0.027, PREFIX + "metal", 12)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    for key, rgb in (
        ("pine", (154, 127, 88)),
        ("cleat", (170, 141, 100)),
        ("iron", (68, 59, 48)),
        ("pallet", (150, 118, 80)),
        ("green", (84, 97, 61)),
        ("green_dark", (63, 73, 48)),
        ("wood", (132, 105, 74)),
        ("card", (182, 151, 116)),
        ("metal", (107, 119, 112)),
    ):
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    n = int(name.rsplit("_", 1)[1])
    if n in (40, 41):
        m = military()
        if props["Facing"] == "E":
            m.faces = [
                ([(y - 0.033, x + 0.043, z) for x, y, z in ps[::-1]], key, uv[::-1])
                for ps, key, uv in m.faces
            ]
        label = "Loaded timber pallet with layered green cases, opened cardboard carton and a supported small tin"
    else:
        m = shipping()
        dx, dy = (-0.017, 0.018) if n == 122 else (0.028, -0.014)
        m = m.transformed(degrees=90 if n == 123 else 0, dx=dx, dy=dy)
        label = "Closed stencil-marked shipping crate with inset lid boards, continuous cleats and crossed timber bracing"
    paint_observed_faces(m, name, values, image, images)
    return m, label
