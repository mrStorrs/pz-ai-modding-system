"""Source-shaped overturned chairs, patio stacks and folded steel chair props."""

import math

from PIL import Image

from erikas_folding_chairs import bent_frame, rounded, shell
from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh
from .fitted_pose import fit

OWNER = "HavenFall"
NUMBERS = (*range(16, 24), 44, 45, 46, 47, 52, 53, 54, 55)
NAMES = {f"HavenFall-tables-01_{i}" for i in NUMBERS}
WOOD = "havenfall_furniture_deco_wood"
CREAM = "havenfall_furniture_deco_plastic"
STEEL = "havenfall_furniture_deco_steel"
FABRIC = "havenfall_furniture_deco_fabric"
COLORS = {
    WOOD: (96, 54, 29),
    CREAM: (218, 217, 195),
    STEEL: (136, 144, 148),
    FABRIC: (48, 52, 65),
}


def wooden():
    m = Mesh()
    m.box(-0.247, 0.247, -0.23, 0.23, 0.421, 0.485, WOOD)
    for x in (-0.209, 0.209):
        for y in (-0.193, 0.193):
            height = 1.022 if y < 0 else 0.446
            m.box(x - 0.024, x + 0.024, y - 0.028, y + 0.028, 0, height, WOOD)
        m.box(x - 0.017, x + 0.017, -0.197, 0.197, 0.178, 0.221, WOOD)
    for z in (0.562, 0.680, 0.798, 0.927):
        m.box(-0.208, 0.208, -0.216, -0.177, z, z + 0.043, WOOD)
    m.box(-0.225, 0.225, -0.217, -0.173, 0.976, 1.036, WOOD)
    return m


def light_frame(mesh, path, material, radius):
    for a, b in zip(path, path[1:]):
        length = math.dist(a, b)
        overlap = tuple((q - p) * 0.006 / length for p, q in zip(a, b))
        mesh.segment(
            tuple(p - q for p, q in zip(a, overlap)),
            tuple(p + q for p, q in zip(b, overlap)),
            radius,
            material,
            sides=6,
        )


def plastic():
    m = Mesh()
    seat = rounded(0.275, 0.262, 0.073, 3)
    shell(m, [[(x, y, z) for x, y in seat] for z in (0.428, 0.485)], CREAM)
    for x in (-0.222, 0.222):
        for y in (-0.199, 0.199):
            stretch = 1 if y < 0 else -1
            path = [
                (x * 1.18, y * 1.19, 0.022),
                (x, y, 0.285),
                (x * 0.95, y, 0.446),
                (x * 0.98, y - stretch * 0.03, 0.503),
            ]
            light_frame(m, path, CREAM, 0.031)
            m.box(
                path[0][0] - 0.032,
                path[0][0] + 0.032,
                path[0][1] - 0.034,
                path[0][1] + 0.034,
                0,
                0.048,
                CREAM,
            )
        light_frame(
            m,
            [
                (x, -0.257, 0.932),
                (x, -0.267, 0.789),
                (x, -0.084, 0.642),
                (x, 0.214, 0.647),
                (x, 0.258, 0.501),
                (x, 0.235, 0.454),
            ],
            CREAM,
            0.043,
        )
    for x in (-0.162, -0.083, 0, 0.083, 0.162):
        m.segment(
            (x, -0.213, 0.467), (x, -0.261, 0.994 - 0.7 * x * x), 0.022, CREAM, sides=6
        )
    light_frame(
        m,
        [
            (-0.224, -0.253, 0.708),
            (-0.223, -0.276, 0.907),
            (-0.180, -0.274, 0.987),
            (0.173, -0.272, 0.991),
            (0.225, -0.266, 0.919),
            (0.225, -0.255, 0.725),
        ],
        CREAM,
        0.038,
    )
    return m


def folded():
    m = Mesh()

    def at(x, z, depth):
        return (x, depth - 0.17 * z, z)

    for depth, edge, base, top in (
        (0.034, 0.242, 0.031, 1.16),
        (-0.030, 0.224, 0.052, 0.922),
    ):
        bent_frame(
            m,
            [
                at(-edge, top, depth),
                at(-edge, base, depth),
                at(edge, base, depth),
                at(edge, top, depth),
            ],
            STEEL,
            0.016,
        )
    m.box(-0.218, 0.218, 0.011, 0.079, -0.015, 0.052, STEEL)
    for x in (-0.24, 0.24):
        m.box(x - 0.023, x + 0.023, -0.005, 0.064, 0, 0.059, STEEL)
        m.segment(at(x, 0.17, -0.036), at(x, 0.21, 0.030), 0.020, STEEL, sides=6)
        m.segment(at(x, 0.73, -0.035), at(x, 0.69, 0.036), 0.021, STEEL, sides=6)
    for z, radx, radz, front, thickness in (
        (0.975, 0.229, 0.188, 0.051, 0.059),
        (0.488, 0.222, 0.190, 0.059, 0.085),
    ):
        outline = rounded(radx, radz, 0.064, 4)
        panel = Mesh()
        shell(
            panel,
            [[(x, uu, depth) for x, uu in outline] for depth in (0, thickness)],
            FABRIC,
        )
        for points, key, uv in panel.faces:
            mesh_points = [
                (x, front - 0.17 * (z + vv) - dd, z + vv) for x, vv, dd in points
            ]
            m.face(mesh_points, key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    if n <= 20:
        m = fit(wooden(), n, WOOD)
        desc = "Overturned wooden dining chair with finite slats and real rails"
    elif n <= 23:
        original = plastic()
        if n == 23:
            m = fit(original, n, CREAM)
            desc = "Overturned slatted patio chair with connected molded armrests"
        else:
            m = Mesh()
            for i in range(3):
                m.add(original.transformed(dx=i * 0.0008, dy=i * 0.016, dz=i * 0.048))
            m = fit(m, n, CREAM)
            desc = (
                "Stack of three nested molded patio chairs with supported slatted backs"
            )
    else:
        original = folded()
        m = Mesh()
        count = 3 if n in (52, 53) else 2 if n in (54, 55) else 1
        for i in range(count):
            # Each folded frame has its own feet in the row, with no floating inner chairs.
            m.add(
                fit(
                    original.transformed(dx=0.016 * i, dy=-0.14 * i, dz=0.001 * i),
                    n,
                    STEEL,
                )
            )
        desc = (
            "Folded padded steel chair lying on its frame"
            if n in (46, 47)
            else "Folded navy upholstered steel chair with two physical nested frame rails"
        )
    for key, rgb in COLORS.items():
        images[key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    paint_observed_faces(m, name, values, image, images)
    return m, desc
