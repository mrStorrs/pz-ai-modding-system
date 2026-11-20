"""Two-cell vanity with a fitted striped counter, bulb mirror and raised dresser."""

from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from estate_tabletop.light_jukebox_m1t1 import project_front
from mesh_clip import partition
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in range(24, 28)}


def build(m):
    mesh = Mesh()
    # Left vanity, recessed seating space and stepped aqua fascia.
    for x in (-0.409, 0.429):
        mesh.box(x - 0.034, x + 0.033, -0.367, 0.375, 0, 0.814, m["dark"])
    mesh.box(-0.441, 0.476, -0.397, -0.324, 0, 0.836, m["dark"])
    mesh.box(-0.446, 0.477, -0.389, 0.326, 0.723, 0.827, m["dark"])
    mesh.box(-0.419, 0.465, 0.312, 0.352, 0.496, 0.745, m["teal"])
    for n in range(4):
        z = 0.520 + n * 0.046
        mesh.box(-0.395, 0.449, 0.349, 0.363, z, z + 0.018, m["stripe"])
    mesh.box(-0.391, 0.420, -0.363, -0.242, 0.812, 1.687, m["dark"])
    mesh.box(-0.359, 0.399, -0.249, -0.219, 0.854, 1.658, m["teal"])
    mesh.box(-0.260, 0.365, -0.222, -0.209, 0.919, 1.621, m["glass"])
    for z in (0.952, 1.153, 1.354, 1.555):
        mesh.box(-0.355, -0.299, -0.222, -0.187, z - 0.026, z + 0.025, m["metal"])
        mesh.ellipsoid(-0.330, -0.181, z, 0.023, 0.022, 0.023, m["cream"], 8, 3)
    for x in (-0.275, 0.279):
        for y in (0.252, 0.482):
            mesh.box(x - 0.025, x + 0.026, y - 0.025, y + 0.029, 0, 0.239, m["dark"])
    mesh.box(-0.311, 0.312, 0.208, 0.526, 0.204, 0.387, m["teal"])
    mesh.box(-0.308, 0.310, 0.214, 0.524, 0.367, 0.443, m["stripe"])
    for x, y, height, color in (
        (-0.295, 0.166, 0.158, "pink"),
        (-0.213, 0.167, 0.109, "cream"),
        (0.106, -0.170, 0.131, "pink"),
        (0.199, -0.170, 0.157, "pink"),
        (0.301, -0.169, 0.108, "cream"),
    ):
        mesh.frustum(x, y, 0.824, 0.032, 0.030, height, m[color], 6)
        mesh.frustum(x, y, 0.820 + height, 0.017, 0.017, 0.022, m["metal"], 6)
    mesh.ellipsoid(-0.091, 0.193, 0.844, 0.094, 0.052, 0.025, m["dark"], 8, 3)
    mesh.segment((-0.090, 0.189, 0.848), (-0.001, 0.284, 0.843), 0.014, m["dark"], 6)

    # Right dresser, split lower storage and upper product riser.
    mesh.box(0.446, 1.443, -0.394, 0.378, 0, 0.804, m["dark"])
    mesh.box(0.475, 1.413, 0.363, 0.396, 0.083, 0.684, m["teal"])
    mesh.box(1.017, 1.382, 0.393, 0.416, 0.108, 0.595, m["glass"])
    for row in range(3):
        z = 0.132 + row * 0.16
        mesh.box(0.511, 0.993, 0.392, 0.414, z, z + 0.133, m["glass"])
        mesh.box(0.709, 0.799, 0.411, 0.429, z + 0.057, z + 0.078, m["metal"])
    mesh.box(1.049, 1.076, 0.414, 0.434, 0.277, 0.395, m["metal"])
    mesh.box(0.478, 1.412, 0.375, 0.407, 0.671, 0.782, m["cream"])
    mesh.box(0.455, 1.435, -0.390, 0.389, 0.780, 0.837, m["dark"])
    mesh.box(0.745, 1.414, -0.363, -0.096, 0.826, 1.593, m["dark"])
    mesh.box(0.768, 1.394, -0.119, -0.075, 0.888, 1.573, m["teal"])
    for n in range(3):
        z = 0.956 + n * 0.190
        mesh.box(0.800, 1.366, -0.080, -0.058, z, z + 0.167, m["glass"])
        mesh.box(1.042, 1.124, -0.060, -0.042, z + 0.062, z + 0.085, m["metal"])
    mesh.box(0.748, 1.417, -0.368, -0.087, 1.583, 1.614, m["dark"])
    for n, x in enumerate((0.864, 0.966, 1.064, 1.160)):
        mesh.box(
            x - 0.043,
            x + 0.048,
            -0.288,
            -0.152,
            1.610,
            1.731 + 0.038 * (n % 2),
            m["pink"],
        )
    for x, y, height in (
        (1.160, 0.219, 0.208),
        (1.268, 0.224, 0.261),
        (1.357, 0.200, 0.159),
    ):
        mesh.frustum(x, y, 0.831, 0.036, 0.032, height, m["cream"], 6)
        mesh.frustum(x, y, 0.827 + height, 0.021, 0.020, 0.035, m["metal"], 6)
    mesh.box(0.774, 1.084, 0.041, 0.211, 0.831, 1.016, m["teal"])
    mesh.segment((0.810, 0.118, 1.006), (0.838, 0.118, 1.065), 0.011, m["dark"], 6)
    mesh.segment((0.838, 0.118, 1.065), (1.022, 0.118, 1.065), 0.011, m["dark"], 6)
    mesh.segment((1.022, 0.118, 1.065), (1.052, 0.118, 1.007), 0.011, m["dark"], 6)
    px, py = 1.305, -0.243
    mesh.frustum(px, py, 1.608, 0.059, 0.084, 0.121, m["cream"], 8)
    mesh.frustum(px, py, 1.719, 0.073, 0.071, 0.018, m["dark"], 8)
    mesh.segment((px, py, 1.727), (px, py, 2.069), 0.012, m["leaf"], 6)
    for n in range(5):
        z = 1.752 + 0.062 * n
        side = -1 if n % 2 else 1
        mesh.segment(
            (px, py, z), (px + side * 0.089, py + 0.015, z + 0.079), 0.013, m["leaf"], 5
        )
        if n >= 2:
            mesh.ellipsoid(
                px + side * 0.087,
                py + 0.015,
                z + 0.088,
                0.028,
                0.020,
                0.053,
                m["flower"],
                6,
                3,
            )
    mesh.ellipsoid(px, py, 2.077, 0.032, 0.023, 0.060, m["flower"], 6, 3)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "dark": (52, 53, 48),
        "teal": (45, 111, 106),
        "stripe": (71, 154, 143),
        "glass": (148, 184, 171),
        "metal": (162, 168, 159),
        "cream": (205, 196, 155),
        "pink": (158, 83, 152),
        "leaf": (91, 124, 66),
        "flower": (114, 119, 194),
    }
    mats = {label: f"estate_vanity_{label}" for label in colors}
    for label, rgb in colors.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*rgb, 255))
    mesh = build(mats)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
        cells = ((0, 0), (0, 1))
    owned = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    key = f"estate_vanity_{name}_art"
    poster = Image.new("RGBA", (128, 256), (52, 66, 58, 255))
    poster.alpha_composite(image, (values[4], values[5]))
    images[key] = poster
    owned = project_front(owned, key, {mats["leaf"], mats["flower"]})
    return (
        owned,
        "Two-cell aqua vanity with backed mirror, projecting light bulbs, stool, fitted drawers, cosmetic bag, bottles and flowering plant.",
    )
