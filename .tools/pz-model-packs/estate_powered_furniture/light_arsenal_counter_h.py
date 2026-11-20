"""Pegboard terminals with a timber worktop and separately supported peripherals."""

from PIL import Image

from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from estate_tabletop.light_jukebox_m1t1 import project_front
from model_geometry import Mesh


NAMES = {f"robin_furniture_light01_{i}" for i in (42, 43, 44, 45)}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    colors = {
        "steel": (113, 117, 119),
        "tan": (164, 138, 100),
        "wood": (174, 131, 79),
        "screen": (30, 57, 40),
        "black": (45, 47, 46),
        "circuit": (45, 97, 88),
        "paper": (193, 172, 130),
        "wire": (34, 131, 119),
        "brown": (113, 75, 38),
        "red": (160, 51, 41),
    }
    mats = {label: "estate_terminal_" + label for label in colors}
    for label, color in colors.items():
        images[mats[label]] = Image.new("RGBA", (2, 2), (*color, 255))
    m = mats
    m["screen"] = f"estate_terminal_{name}_screen"
    key = f"estate_terminal_{name}_source"
    field = Image.new("RGBA", (128, 256), (85, 81, 72, 255))
    field.alpha_composite(image, (values[4], values[5]))
    images[key] = field
    mesh = Mesh()
    mesh.box(-0.42, 0.43, -0.372, 0.485, 0.815, 0.903, m["wood"])
    mesh.box(-0.407, 0.419, -0.389, 0.463, 0.754, 0.836, m["steel"])
    # Two front uprights hold the worktop and open-topped storage bin.
    for x in (-0.365, 0.350):
        mesh.box(x - 0.031, x + 0.031, 0.393, 0.457, 0, 0.783, m["steel"])
    mesh.box(-0.41, 0.411, -0.412, -0.340, 0, 1.534, m["steel"])
    mesh.box(-0.380, 0.380, -0.352, -0.325, 0.065, 1.498, m["tan"])
    mesh.box(-0.382, 0.385, 0.278, 0.421, 0.025, 0.089, m["steel"])
    mesh.box(-0.376, 0.378, 0.099, 0.417, 0.063, 0.125, m["steel"])
    mesh.box(-0.386, 0.388, 0.355, 0.399, 0.110, 0.292, m["steel"])
    mesh.box(-0.373, 0.372, 0.089, 0.118, 0.108, 0.237, m["steel"])
    mesh.box(-0.388, -0.357, 0.112, 0.371, 0.104, 0.244, m["steel"])
    mesh.box(0.361, 0.390, 0.111, 0.368, 0.103, 0.251, m["steel"])
    for x, y, z in (
        (-0.25, 0.23, 0.09),
        (-0.15, 0.28, 0.10),
        (0.07, 0.18, 0.09),
        (0.20, 0.27, 0.08),
    ):
        mesh.box(x, x + 0.095, y, y + 0.076, z, z + 0.057, m["brown"])

    mesh.box(-0.408, -0.291, -0.336, -0.166, 1.085, 1.169, m["steel"])
    monitor = Mesh()
    monitor.box(-0.271, 0.271, -0.045, 0.022, 1.128, 1.569, m["black"])
    monitor.box(-0.244, 0.245, 0.018, 0.032, 1.151, 1.545, m["screen"])
    mesh.add(monitor.transformed(-45, dx=-0.350, dy=-0.179))
    mesh.box(-0.351, 0.123, 0.015, 0.334, 0.894, 0.927, m["black"])
    mesh.box(-0.336, 0.099, 0.033, 0.313, 0.925, 0.938, m["paper"])
    mesh.box(0.185, 0.345, 0.115, 0.265, 0.891, 0.917, m["black"])
    mesh.frustum(0.264, 0.193, 0.914, 0.056, 0.046, 0.020, m["red"], 8)
    mesh.box(0.203, 0.346, -0.326, -0.304, 0.22, 0.52, m["circuit"])
    mesh.segment((0.266, -0.316, 0.49), (0.266, -0.316, 0.857), 0.012, m["wire"], 6)
    mesh.segment((0.266, -0.315, 0.84), (0.266, -0.248, 0.91), 0.012, m["wire"], 6)
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh, dx=0.01, dy=-0.006)
    mesh = project_front(mesh, key, {m["screen"], m["black"]})
    image_x = 50 if props["Facing"] == "E" else 29
    images[m["screen"]] = field.crop((image_x, 94, image_x + 45, 125))
    for i, (pts, material, uv) in enumerate(mesh.faces):
        if material == m["screen"]:
            mesh.faces[i] = (
                pts,
                material,
                [
                    (
                        max(
                            0,
                            min(
                                1,
                                (64 * (x - y) + (16 if props["Facing"] == "E" else 38))
                                / 44.30,
                            ),
                        ),
                        max(0, min(1, (1.545 - z) / 0.394)),
                    )
                    for x, y, z in pts
                ],
            )
    family = "H" if int(name.rsplit("_", 1)[1]) >= 44 else "R"
    return (
        mesh,
        f"ASR-{family} console with fitted monitor, map, pegboard, circuit panel, open field bin and timber tabletop.",
    )
