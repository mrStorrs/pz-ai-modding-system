"""Two-cell sand garden with a flowering tree and a mounted lantern."""

from math import cos, sin, tau

from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from mesh_clip import partition
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in range(28, 32)}
SURFACE = 0.43376


def lantern(mesh, x, y, m):
    mesh.box(
        x - 0.095, x + 0.095, y - 0.095, y + 0.095, SURFACE - 0.007, 0.461, m["beam"]
    )
    for dx in (-0.076, 0.076):
        for dy in (-0.076, 0.076):
            mesh.box(
                x + dx - 0.012,
                x + dx + 0.012,
                y + dy - 0.012,
                y + dy + 0.012,
                0.451,
                0.701,
                m["beam"],
            )
    mesh.box(x - 0.073, x + 0.073, y - 0.074, y + 0.075, 0.454, 0.696, m["paper"])
    mesh.box(x - 0.105, x + 0.105, y - 0.104, y + 0.104, 0.684, 0.717, m["beam"])
    roof = [
        (x - 0.106, y - 0.106, 0.711),
        (x + 0.106, y - 0.106, 0.711),
        (x + 0.106, y + 0.106, 0.711),
        (x - 0.106, y + 0.106, 0.711),
    ]
    cap = [
        (x - 0.037, y - 0.037, 0.77),
        (x + 0.037, y - 0.037, 0.77),
        (x + 0.037, y + 0.037, 0.77),
        (x - 0.037, y + 0.037, 0.77),
    ]
    mesh.face(roof[::-1], m["beam"])
    mesh.face(cap, m["beam"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([roof[i], roof[j], cap[j], cap[i]], m["beam"])


def flowering_tree(mesh, m):
    trunk = [
        ((0.377, 0.004, 0.417), (0.407, -0.025, 0.760), 0.037),
        ((0.407, -0.025, 0.760), (0.344, 0.016, 1.199), 0.030),
        ((0.344, 0.016, 1.199), (0.387, -0.028, 1.548), 0.024),
        ((0.387, -0.028, 1.548), (0.315, -0.014, 1.894), 0.018),
        ((0.315, -0.014, 1.894), (0.385, 0.005, 2.238), 0.011),
    ]
    for a, b, radius in trunk:
        mesh.segment(a, b, radius, m["bark"], 6)
    boughs = [
        ((0.404, -0.024, 0.77), (0.152, 0.011, 1.055), (-0.122, 0.052, 1.382)),
        ((0.357, 0.009, 1.115), (0.651, -0.069, 1.325), (0.949, -0.033, 1.493)),
        ((0.362, 0.001, 1.326), (0.188, -0.111, 1.488), (-0.086, -0.146, 1.678)),
        ((0.386, -0.027, 1.542), (0.557, 0.047, 1.695), (0.814, 0.079, 1.892)),
        ((0.330, -0.015, 1.829), (0.153, -0.018, 1.930), (0.102, 0.011, 2.121)),
        ((0.347, -0.004, 2.055), (0.481, 0.070, 2.194), (0.495, 0.060, 2.340)),
    ]
    for i, (a, b, c) in enumerate(boughs):
        mesh.segment(a, b, 0.022 - i * 0.002, m["bark"], 7)
        mesh.segment(b, c, 0.014 - i * 0.001, m["bark"], 6)
        for j, direction in enumerate((-1, 1)):
            start = tuple(b[k] * (1 - 0.29 * j) + c[k] * 0.29 * j for k in range(3))
            tip = (
                start[0] + direction * 0.133,
                start[1] + (-1) ** i * 0.065,
                start[2] + 0.140,
            )
            mesh.segment(start, tip, 0.008, m["bark"], 6)
            bloom(mesh, tip, m, i + j)
        bloom(mesh, c, m, i)
    bloom(mesh, trunk[-1][1], m, 0)
    for x, y in ((0.154, 0.039), (0.512, 0.151), (0.483, -0.140)):
        mesh.segment((0.377, 0.004, 0.435), (x, y, 0.439), 0.026, m["bark"], 7)
        mesh.ellipsoid(x, y, 0.449, 0.11, 0.069, 0.034, m["moss"], 8, 3)


def bloom(mesh, pos, m, variation):
    x, y, z = pos
    mesh.ellipsoid(x, y, z, 0.046, 0.029, 0.043, m["petal"], 5, 2)
    for petal in range(4):
        angle = tau * petal / 4 + 0.2 * (variation % 4)
        mesh.ellipsoid(
            x + 0.044 * cos(angle),
            y - 0.006,
            z + 0.042 * sin(angle),
            0.031,
            0.021,
            0.028,
            m["pink"] if (variation + petal) % 3 else m["petal"],
            5,
            2,
        )


def build(m):
    mesh = Mesh()
    mesh.box(-0.44, 1.454, -0.384, 0.373, 0.289, 0.409, m["board"])
    for x0, x1 in ((-0.418, -0.091), (1.121, 1.431)):
        mesh.box(x0, x1, -0.366, 0.355, 0, 0.319, m["board"])
    mesh.box(-0.448, 1.460, -0.390, 0.381, 0.402, 0.430, m["trim"])
    mesh.box(-0.422, 1.435, -0.365, 0.357, 0.423, SURFACE, m["sand"])
    tree = Mesh()
    flowering_tree(tree, m)
    for points, surface, uv in tree.faces:
        moved = [(0.377 + (x - 0.377) * 1.28, y * 1.15, z) for x, y, z in points]
        mesh.face(moved, surface, uv)
    lantern(mesh, 1.14, 0.037, m)
    for x, y, radius in (
        (-0.26, 0.13, 0.054),
        (-0.171, 0.08, 0.044),
        (0.042, -0.22, 0.049),
        (0.68, 0.241, 0.059),
        (0.80, 0.094, 0.049),
        (1.303, -0.14, 0.056),
        (1.28, 0.187, 0.045),
    ):
        mesh.ellipsoid(
            x, y, SURFACE + 0.013, radius, radius * 0.80, 0.023, m["stone"], 7, 3
        )
    for x, y in (
        (-0.03, 0.25),
        (0.19, -0.213),
        (0.49, 0.244),
        (0.63, -0.108),
        (1.22, 0.228),
    ):
        mesh.ellipsoid(x, y, SURFACE + 0.002, 0.026, 0.016, 0.007, m["petal"], 5, 2)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    palette = {
        "board": (74, 70, 60),
        "trim": (171, 139, 92),
        "sand": (218, 209, 174),
        "beam": (76, 48, 27),
        "paper": (223, 201, 177),
        "stone": (231, 226, 207),
        "moss": (103, 115, 63),
        "bark": (116, 91, 66),
        "petal": (253, 203, 214),
        "pink": (216, 146, 163),
    }
    mats = {label: f"estate_sand_garden_{label}" for label in palette}
    for label, rgb in palette.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*rgb, 255))
    mesh = build(mats)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
        cells = ((0, 0), (0, 1))
    owned = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    return (
        owned,
        "Two-cell sand garden with an open pedestal base, rooted flowering tree, white stones and a framed lantern.",
    )
