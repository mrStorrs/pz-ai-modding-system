"""Compact double-door teal DDR1 refrigeration unit."""

from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from estate_tabletop.light_jukebox_m1t1 import project_front, rounded_prism
from model_geometry import Mesh


NAMES = {"robin_furniture_light01_4", "robin_furniture_light01_5"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "shell": (33, 41, 41),
        "trim": (66, 177, 176),
        "dark": (19, 26, 26),
        "vent": (31, 36, 36),
        "slat": (16, 21, 21),
    }
    mats = {label: "estate_ddr1_" + label for label in colors}
    for label, rgb in colors.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*rgb, 255))
    m = mats
    def source_field(sprite):
        key = f"estate_ddr1_{sprite}_print"
        source_values, source_image = source_art[sprite]
        field = Image.new("RGBA", (128, 256), (35, 49, 48, 255))
        field.alpha_composite(source_image, (source_values[4], source_values[5]))
        images[key] = field
        return key

    key = source_field(name)
    opposite_key = source_field(next(iter(NAMES - {name})))
    _, south = source_art["robin_furniture_light01_5"]
    # The unmarked lower side supplies the same ribbed finish for the hidden casing.
    swatch = south.convert("RGBA").crop((69, 88, 85, 104))
    shell = Image.new("RGBA", (64, 128))
    for row in range(0, shell.height, swatch.height):
        for column in range(0, shell.width, swatch.width):
            shell.paste(swatch, (column, row))
    images[m["shell"]] = shell
    mesh = Mesh()
    # The centered pull sits in the door seam. The two leaves share a nearly flush front.
    rounded_prism(mesh, -0.417, 0.55, -0.286, 0.174, 0.0, 1.61, 0.045, m["shell"])
    for left, right in ((-0.41, 0.075), (0.085, 0.547)):
        rounded_prism(mesh, left, right, 0.159, 0.209, 0.06, 1.602, 0.014, m["trim"])
    mesh.box(0.049, 0.078, 0.207, 0.215, 0.76, 0.98, m["dark"])
    mesh.box(-0.30, 0.35, -0.30, -0.28, 0.16, 0.82, m["vent"])
    for row in range(5):
        z = 0.21 + row * 0.12
        mesh.box(-0.26, 0.31, -0.305, -0.299, z, z + 0.024, m["slat"])
    east = props["Facing"] == "E"
    # Each source facing exposes a different numbered side of the cabinet.
    # Transfer its actual lettering onto the opposite side before rotating the model.
    for index, (points, material, uv) in enumerate(mesh.faces):
        if material != m["shell"] or not all(abs(x + 0.417) < 1e-6 for x, y, z in points):
            continue
        donor_uv = []
        for x, y, z in points:
            x = 0.133 - x
            if not east:
                x, y = y - 0.015, x + 0.01
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            donor_uv.append(((u - 0.5) / 127, (v - 0.5) / 255))
        mesh.faces[index] = (points, opposite_key, donor_uv)
    if east:
        mesh = _reflect_diagonal(mesh, dx=-0.015, dy=0.01)
    mesh = project_front(mesh, key, {m["vent"], m["slat"], opposite_key})
    return (
        mesh,
        "DDR1 refrigeration unit with beveled cyan doors, recessed seams, a recessed center pull and rear vents.",
    )
