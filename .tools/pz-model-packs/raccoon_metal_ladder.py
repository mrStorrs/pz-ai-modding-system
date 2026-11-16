"""Dark folded metal stepladder with mint top, built from verified source art."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_102", "shisan_furniture_2_103"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    colors = {
        "rail": (54, 50, 38),
        "edge": (78, 74, 59),
        "step": (123, 121, 104),
        "mint": (79, 166, 143),
        "slot": (43, 101, 83),
        "blue": (64, 114, 155),
        "rubber": (37, 34, 27),
        "hinge": (99, 97, 76),
    }
    for key, rgb in colors.items():
        k = "raccoon_metal_ladder_" + key
        if k not in images:
            images[k] = Image.new("RGBA", (16, 16), rgb + (255,))

    def mat(k):
        return "raccoon_metal_ladder_" + k

    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, key):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, mat(key))
        for i in range(start, len(m.faces)):
            ps, ma, _ = m.faces[i]
            m.faces[i] = (ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def rail(xb, xt, yb, yt, z1, width, depth, key):
        a = Mesh()
        a.box(-width / 2, width / 2, -depth / 2, depth / 2, 0, z1, mat(key))
        for ps, ma, uv in a.faces:
            m.face(
                [
                    (x + xb + (xt - xb) * z / z1, y + yb + (yt - yb) * z / z1, z)
                    for x, y, z in ps
                ],
                ma,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )

    # The two reference views show a nearly folded ladder rather than an open A-frame.
    for xb, xt in ((-0.26, 0.10), (0.52, 0.60)):
        rail(xb, xt, -0.185, -0.12, 2.075, 0.058, 0.07, "rail")
        rail(xb + 0.025, xt, -0.36, -0.245, 2.075, 0.046, 0.055, "rail")
        box(xb - 0.038, xb + 0.038, -0.232, -0.138, 0, 0.045, "rubber")
        box(xb - 0.008, xb + 0.058, -0.400, -0.326, 0, 0.045, "rubber")
    for z in (0.25, 0.59, 0.94, 1.29, 1.64):
        t = z / 2.075
        xl = -0.26 + 0.36 * t
        xr = 0.52 + 0.08 * t
        y = -0.185 + 0.065 * t
        box(xl + 0.02, xr - 0.02, y - 0.065, y + 0.045, z, z + 0.042, "step")
        box(xl + 0.02, xr - 0.02, y + 0.041, y + 0.054, z - 0.013, z + 0.031, "edge")
        for d in (-0.038, -0.006, 0.026):
            box(
                xl + 0.045,
                xr - 0.045,
                y + d,
                y + d + 0.006,
                z + 0.042,
                z + 0.045,
                "edge",
            )
    for z in (0.53, 1.48):
        t = z / 2.015
        xl = -0.235 + 0.27 * t
        xr = 0.545 + 0.09 * t
        y = -0.36 + 0.115 * t
        box(xl, xr, y - 0.015, y + 0.018, z, z + 0.032, "edge")
    box(0.08, 0.66, -0.205, -0.075, 2.055, 2.16, "mint")
    for x in (0.15, 0.28, 0.49, 0.59):
        box(x - 0.025, x + 0.025, -0.074, -0.070, 2.092, 2.108, "slot")
    box(0.306, 0.366, -0.074, -0.069, 2.089, 2.123, "blue")
    for x in (0.10, 0.60):
        box(x - 0.025, x + 0.025, -0.139, -0.079, 1.96, 2.06, "hinge")
    for x in (0.10, 0.60):
        m.segment((x, -0.141, 2.015), (x, -0.147, 2.015), 0.012, mat("hinge"), 8)
    # E is the mirrored image of the source-facing ladder around the tile center.
    if props.get("Facing") == "E":
        m.faces = [
            ([(y, x, z) for x, y, z in ps][::-1], ma, uv[::-1])
            for ps, ma, uv in m.faces
        ]
    return (
        m,
        "Tall folded dark-metal ladder: five ribbed steps, narrow rear frame and mint cap",
    )
