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
        "panel": (48, 113, 114),
        "dark": (19, 26, 26),
        "metal": (161, 177, 174),
        "roof": (40, 44, 44),
    }
    mats = {label: "estate_ddr1_" + label for label in colors}
    for label, rgb in colors.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*rgb, 255))
    m = mats
    key = f"estate_ddr1_{name}_print"
    field = Image.new("RGBA", (128, 256), (35, 49, 48, 255))
    field.alpha_composite(image, (values[4], values[5]))
    images[key] = field
    mesh = Mesh()
    rounded_prism(mesh, -0.42, 0.374, -0.442, 0.349, 0, 1.51, 0.042, m["shell"])
    for i, (points, material, uv) in enumerate(mesh.faces):
        if all(p[2] >= 1.50 for p in points):
            mesh.faces[i] = (points, m["roof"], uv)
    for i in range(13):
        x = -0.35 + i * 0.054
        mesh.box(x, x + 0.015, -0.388, 0.285, 1.507, 1.52, m["roof"])
    mesh.box(-0.365, 0.326, 0.341, 0.400, 0.082, 1.45, m["dark"])
    for left, right in ((-0.344, -0.039), (-0.021, 0.307)):
        rounded_prism(mesh, left, right, 0.393, 0.451, 0.111, 1.423, 0.019, m["trim"])
        rounded_prism(
            mesh,
            left + 0.039,
            right - 0.037,
            0.446,
            0.458,
            0.154,
            1.381,
            0.004,
            m["panel"],
        )
        for z in (0.54, 0.92):
            hx = right - 0.075 if left < -0.1 else left + 0.067
            mesh.segment((hx, 0.455, z), (hx, 0.479, z), 0.015, m["metal"], 8)
        hx = right - 0.075 if left < -0.1 else left + 0.067
        mesh.segment((hx, 0.478, 0.535), (hx, 0.478, 0.925), 0.016, m["metal"], 8)
    mesh.box(-0.28, 0.27, -0.455, -0.437, 0.16, 0.82, m["roof"])
    for row in range(5):
        z = 0.210 + row * 0.12
        mesh.box(-0.24, 0.22, -0.459, -0.453, z, z + 0.024, m["dark"])
    mesh.box(0.102, 0.240, 0.455, 0.466, 1.15, 1.224, m["dark"])
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh, dx=-0.015, dy=0.01)
    mesh = project_front(mesh, key, {m["metal"], m["roof"]})
    return (
        mesh,
        "DDR1 refrigeration unit with beveled cyan doors, recessed seams, projecting handles and rear vents.",
    )
