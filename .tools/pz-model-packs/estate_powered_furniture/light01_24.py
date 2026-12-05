"""Two-cell vanity with a fitted striped counter, bulb mirror and raised dresser."""

from PIL import Image, ImageDraw

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from mesh_clip import partition
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in range(24, 28)}


class VanityMesh(Mesh):
    def __init__(self, far_half):
        super().__init__()
        self.far_half = far_half

    def box(self, x0, x1, y0, y1, z0, z1, color):
        # Give each detachable half a closed end inside its own tile.
        if x0 < 0.5 < x1:
            if self.far_half:
                x0 = 0.5001
            else:
                x1 = 0.4999
        super().box(x0, x1, y0, y1, z0, z1, color)


def build(m, far_half):
    mesh = VanityMesh(far_half)
    # Left vanity, recessed seating space and stepped aqua fascia.
    for x in (-0.409, 0.429):
        mesh.box(x - 0.034, x + 0.033, -0.367, 0.375, 0, 0.814, m["dark"])
    mesh.box(-0.441, 0.476, -0.397, -0.324, 0, 0.836, m["dark"])
    mesh.box(-0.446, 0.477, -0.389, 0.326, 0.723, 0.827, m["dark"])
    mesh.box(-0.418, 0.461, -0.190, 0.342, 0.824, 0.832, m["striped_top"])
    points, _, _ = mesh.faces[-5]
    mesh.faces[-5] = (points, m["striped_top"], [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.box(-0.419, 0.465, 0.312, 0.352, 0.496, 0.745, m["teal"])
    for n in range(4):
        z = 0.520 + n * 0.046
        mesh.box(-0.395, 0.449, 0.349, 0.363, z, z + 0.018, m["stripe"])
    mesh.box(-0.391, 0.745, -0.363, -0.242, 0.812, 1.687, m["dark"])
    mesh.box(-0.362, 0.711, -0.372, -0.362, 0.891, 1.624, m["rear"])
    mesh.box(-0.359, 0.723, -0.249, -0.219, 0.854, 1.658, m["teal"])
    mesh.box(-0.260, 0.700, -0.222, -0.209, 0.919, 1.621, m["mirror"])
    mesh.box(-0.356, 0.731, -0.247, -0.115, 0.898, 0.923, m["rear"])
    for z in (0.952, 1.153, 1.354, 1.555):
        mesh.box(-0.355, -0.299, -0.222, -0.187, z - 0.026, z + 0.025, m["metal"])
        mesh.ellipsoid(-0.330, -0.181, z, 0.023, 0.022, 0.023, m["cream"], 8, 3)
    for x in (-0.275, 0.279):
        for y in (0.252, 0.482):
            mesh.box(x - 0.025, x + 0.026, y - 0.025, y + 0.029, 0, 0.239, m["dark"])
    mesh.box(-0.311, 0.312, 0.208, 0.526, 0.204, 0.387, m["teal"])
    mesh.box(-0.298, 0.300, 0.523, 0.531, 0.321, 0.336, m["seam"])
    mesh.box(-0.308, 0.310, 0.214, 0.524, 0.367, 0.443, m["stripe"])
    for x, y, height, color in (
        (-0.295, 0.166, 0.158, "pink"),
        (-0.213, 0.167, 0.109, "cream"),
        (0.106, -0.055, 0.131, "pink"),
        (0.199, -0.055, 0.157, "pink"),
        (0.301, -0.055, 0.108, "cream"),
    ):
        mesh.frustum(x, y, 0.824, 0.032, 0.030, height, m[color], 6)
        mesh.frustum(x, y, 0.820 + height, 0.017, 0.017, 0.022, m["metal"], 6)
    for x, color in ((-0.231, "pink"), (-0.142, "pink"), (-0.042, "teal")):
        mesh.frustum(x, -0.163, 0.921, 0.032, 0.028, 0.059, m[color], 6)
        mesh.frustum(x, -0.163, 0.978, 0.018, 0.018, 0.018, m["cream"], 6)
    mesh.ellipsoid(-0.091, 0.193, 0.844, 0.094, 0.052, 0.025, m["dark"], 8, 3)
    mesh.segment((-0.090, 0.189, 0.848), (-0.001, 0.284, 0.843), 0.014, m["dark"], 6)

    # Right dresser, split lower storage and upper product riser.
    mesh.box(0.446, 1.443, -0.394, 0.378, 0, 0.804, m["dark"])
    mesh.box(0.477, 1.414, -0.405, -0.393, 0.093, 0.685, m["rear"])
    mesh.box(0.477, 1.414, -0.397, -0.392, 0.061, 0.076, m["metal"])
    mesh.box(0.475, 1.413, 0.363, 0.396, 0.083, 0.684, m["teal"])
    mesh.box(1.017, 1.382, 0.393, 0.416, 0.108, 0.595, m["glass"])
    for row in range(3):
        z = 0.132 + row * 0.16
        mesh.box(0.511, 0.993, 0.392, 0.414, z, z + 0.133, m["glass"])
        mesh.box(0.709, 0.799, 0.411, 0.429, z + 0.057, z + 0.078, m["metal"])
    mesh.box(1.049, 1.076, 0.414, 0.434, 0.277, 0.395, m["metal"])
    mesh.box(0.478, 1.412, 0.375, 0.407, 0.671, 0.782, m["cream"])
    a, b, c, d = (
        (0.506, 0.408, 0.681),
        (0.506, 0.408, 0.766),
        (1.386, 0.408, 0.766),
        (1.386, 0.408, 0.681),
    )
    mesh.face([a, b, c, d], m["plaque"], [(0, 1), (0, 0), (1, 0), (1, 1)])
    mesh.box(0.455, 1.435, -0.390, 0.389, 0.780, 0.837, m["dark"])
    mesh.box(0.745, 1.414, -0.363, -0.096, 0.826, 1.593, m["dark"])
    mesh.box(0.768, 1.389, -0.373, -0.362, 0.880, 1.555, m["rear"])
    mesh.box(0.768, 1.394, -0.119, -0.075, 0.888, 1.573, m["teal"])
    for n in range(3):
        z = 0.956 + n * 0.190
        mesh.box(0.800, 1.366, -0.080, -0.058, z, z + 0.167, m["glass"])
        mesh.ellipsoid(1.083, -0.057, z + 0.074, 0.025, 0.016, 0.025, m["teal"], 6, 3)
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
    mesh.box(0.774, 1.084, 0.041, 0.211, 0.831, 1.016, m["pouch"])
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


def plaque_texture(image, facing):
    texture = Image.new("RGBA", (48, 9), (223, 224, 215, 255))
    for x in range(texture.width):
        u = x / (texture.width - 1)
        sx = round(88 - 47 * u) if facing == "E" else round(9 + 47 * u)
        for y in range(texture.height):
            sy = round(103 + 23 * u + y * 0.87)
            texture.putpixel((x, y), image.getpixel((sx, sy)))
    return texture


def material_patch(image, color):
    # Sample a contiguous opaque patch to preserve the tile artist's surface wear.
    best = None
    error = float("inf")
    pixels = image.load()
    for y in range(0, image.height - 3, 2):
        for x in range(0, image.width - 3, 2):
            sample = [pixels[x + dx, y + dy] for dy in range(4) for dx in range(4)]
            if any(p[3] < 255 for p in sample):
                continue
            distance = sum(sum(abs(p[k] - color[k]) for k in range(3)) for p in sample)
            if distance < error:
                best = (x, y, x + 4, y + 4)
                error = distance
    if best and error < 16 * 90:
        return image.crop(best)
    return Image.new("RGBA", (4, 4), (*color, 255))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "dark": (52, 53, 48),
        "teal": (48, 125, 122),
        "stripe": (113, 177, 166),
        "glass": (160, 194, 192),
        "mirror": (154, 182, 187),
        "rear": (68, 70, 65),
        "seam": (37, 103, 102),
        "plaque": (219, 214, 197),
        "metal": (162, 168, 159),
        "cream": (205, 196, 155),
        "pink": (158, 83, 152),
        "leaf": (91, 124, 66),
        "flower": (114, 119, 194),
    }
    mats = {label: f"estate_vanity_{name}_{label}" for label in colors}
    for label, rgb in colors.items():
        images[mats[label]] = material_patch(image.convert("RGBA"), rgb)
    if props["SpriteGridPos"] != "0,0":
        mats["plaque"] = f"estate_vanity_{name}_plaque"
        images[mats["plaque"]] = plaque_texture(image.convert("RGBA"), props["Facing"])
    mats["striped_top"] = "estate_vanity_stripes"
    striped = Image.new("RGBA", (32, 32), (59, 145, 132, 255))
    draw = ImageDraw.Draw(striped)
    for y in range(2, 32, 7):
        draw.rectangle((0, y, 31, y + 2), fill=(151, 197, 182, 255))
    images[mats["striped_top"]] = striped
    mats["pouch"] = "estate_vanity_pouch"
    pouch = Image.new("RGBA", (16, 16), (69, 141, 130, 255))
    draw = ImageDraw.Draw(pouch)
    for y in range(0, 16, 4):
        for x in range(y % 3, 16, 4):
            draw.rectangle((x, y, x + 1, y + 1), fill=(170, 115, 148, 255))
    images[mats["pouch"]] = pouch
    mesh = build(mats, props["SpriteGridPos"] != "0,0")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = ((0, 0), (1, 0))
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
        cells = ((0, 0), (0, 1))
    owned = partition(mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=cells))
    return (
        owned,
        "Two-cell aqua vanity with backed mirror, projecting light bulbs, stool, fitted drawers, cosmetic bag, bottles and flowering plant.",
    )
