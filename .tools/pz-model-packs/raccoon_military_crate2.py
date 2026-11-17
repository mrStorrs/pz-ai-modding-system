"""Low olive military transit case with molded perimeter and actual brass hardware."""

from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_furniture_2_{i}" for i in (80, 81, 82, 83)}


def material(images, name, rgb):
    key = "raccoon_military_crate2_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def rounded(m, x0, x1, y0, y1, z0, z1, cut, key):
    r = [
        (x0 + cut, y0),
        (x1 - cut, y0),
        (x1, y0 + cut),
        (x1, y1 - cut),
        (x1 - cut, y1),
        (x0 + cut, y1),
        (x0, y1 - cut),
        (x0, y0 + cut),
    ]
    m.face(
        [(x, y, z0) for x, y in reversed(r)],
        key,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in reversed(r)],
    )
    m.face(
        [(x, y, z1) for x, y in r],
        key,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in r],
    )
    for i, (x, y) in enumerate(r):
        a, b = r[(i + 1) % len(r)]
        m.face(
            [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def prepare(images, art):
    if "raccoon_military_crate2_lid_art" in images:
        return
    v, im = art["shisan_furniture_2_80"]
    c = Image.new("RGBA", (128, 256), (47, 48, 32, 255))
    c.alpha_composite(im, (v[4], v[5]))
    # Rectify just the inset lid field, excluding the crossing straps and perimeter.
    patch = Image.new("RGBA", (96, 64))
    for j in range(64):
        for i in range(96):
            x = -0.285 + 0.57 * i / 95
            y = -0.405 + 0.365 * j / 63
            z = 0.278
            px = round(64 * (x - y) + 64)
            py = round(224 + 32 * (x + y) - 78.383666 * z)
            patch.putpixel((i, j), c.getpixel((px, py)))
    images["raccoon_military_crate2_lid_art"] = patch
    # A small clear olive region supplies subtle source surface variation.
    finish = Image.new("RGBA", (48, 24))
    for j in range(24):
        for i in range(48):
            x = -0.24 + 0.48 * i / 47
            y = 0.015
            z = 0.18 - 0.13 * j / 23
            p = c.getpixel(
                (round(64 * (x - y) + 64), round(224 + 32 * (x + y) - 78.383666 * z))
            )
            finish.putpixel((i, j), p)
    images["raccoon_military_crate2_finish"] = finish


def whole(images, art):
    prepare(images, art)
    m = Mesh()
    c = {
        k: material(images, k, rgb)
        for k, rgb in {
            "olive": (45, 48, 31),
            "edge": (103, 91, 45),
            "gold": (128, 111, 54),
            "shadow": (25, 29, 21),
            "band": (66, 65, 38),
            "metal": (147, 147, 127),
        }.items()
    }
    rounded(
        m, -0.50, 0.50, -0.45, 0.015, 0, 0.222, 0.022, "raccoon_military_crate2_finish"
    )
    # Separate lid with a visible dark gasket at the split.
    rounded(m, -0.503, 0.503, -0.453, 0.018, 0.222, 0.232, 0.022, c["shadow"])
    rounded(m, -0.505, 0.505, -0.455, 0.020, 0.232, 0.278, 0.024, c["olive"])
    # Inset top field carries only the original stencil and finish.
    m.face(
        [
            (-0.285, -0.405, 0.279),
            (0.285, -0.405, 0.279),
            (0.285, -0.04, 0.279),
            (-0.285, -0.04, 0.279),
        ],
        "raccoon_military_crate2_lid_art",
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for z in (0.012, 0.210, 0.270):
        for y in (-0.45, 0.015):
            box(m, -0.475, 0.475, y - 0.006, y + 0.006, z, z + 0.010, c["edge"])
        for x in (-0.5, 0.5):
            box(m, x - 0.006, x + 0.006, -0.425, -0.010, z, z + 0.010, c["edge"])
    for x in (-0.475, 0.475):
        for y in (-0.426, -0.009):
            box(m, x - 0.013, x + 0.013, y - 0.013, y + 0.013, 0.010, 0.282, c["edge"])
            for z in (0.035, 0.190):
                m.segment((x, y, z), (x, y, z + 0.012), 0.010, c["metal"], 6)
    # Thick protective crossing straps have an olive core between brass edges.
    for x in (-0.355, 0.355):
        box(m, x - 0.035, x + 0.035, -0.46, 0.025, 0.279, 0.296, c["edge"])
        box(m, x - 0.022, x + 0.022, -0.454, 0.019, 0.296, 0.302, c["band"])
        for y in (-0.457, 0.022):
            box(m, x - 0.035, x + 0.035, y - 0.004, y + 0.004, 0.015, 0.279, c["edge"])
            box(m, x - 0.021, x + 0.021, y - 0.006, y + 0.006, 0.030, 0.260, c["band"])
    # Latches sit on the front; hinges belong to the opposite long face.
    for x in (-0.18, 0.18):
        box(m, x - 0.025, x + 0.025, 0.021, 0.030, 0.16, 0.258, c["shadow"])
        box(m, x - 0.014, x + 0.014, 0.031, 0.044, 0.185, 0.25, c["gold"])
        box(m, x - 0.020, x + 0.020, 0.032, 0.050, 0.158, 0.183, c["edge"])
        box(m, x - 0.040, x + 0.040, -0.465, -0.454, 0.204, 0.264, c["edge"])
        m.segment(
            (x - 0.045, -0.468, 0.234), (x + 0.045, -0.468, 0.234), 0.010, c["band"], 8
        )
    # End handles have real air between the grip and recessed backing plate.
    for sign in (-1, 1):
        x = sign * 0.502
        box(m, x - 0.002, x + 0.002, -0.365, -0.080, 0.065, 0.185, c["shadow"])
        for y in (-0.365, -0.080):
            box(m, x - 0.004, x + 0.004, y - 0.008, y + 0.008, 0.060, 0.190, c["edge"])
        for z in (0.060, 0.185):
            box(
                m, x - 0.004, x + 0.004, -0.365, -0.080, z - 0.005, z + 0.005, c["gold"]
            )
        for y in (-0.335, -0.110):
            m.segment((x, y, 0.13), (x + sign * 0.024, y, 0.13), 0.009, c["gold"], 6)
        m.segment(
            (x + sign * 0.024, -0.335, 0.13),
            (x + sign * 0.024, -0.110, 0.13),
            0.010,
            c["gold"],
            6,
        )
    # Recessed horizontal rails distinguish the plainer back from the latch side.
    for z in (0.065, 0.145):
        box(m, -0.31, 0.31, -0.456, -0.451, z, z + 0.009, c["band"])
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Military Crate2 needs original lid stencil")
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        whole(images, source_art).transformed(rotation),
        "Low olive military transit crate with white source lid stencil, brass edge protectors, two crossing straps, latches, hinges and recessed end grips",
    )
