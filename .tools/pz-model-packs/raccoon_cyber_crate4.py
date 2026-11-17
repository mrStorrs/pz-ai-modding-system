"""Cream TRITON case with ribbed lid and distinct X-frame and grille ends."""

from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_108", "shisan_furniture_2_109"}


def mat(images, name, rgb):
    key = "cyber_crate4_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        p, k, u = m.faces[i]
        m.faces[i] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def bevel(m, x0, x1, y0, y1, z0, z1, cut, key):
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
    for z, rr in ((z0, r[::-1]), (z1, r)):
        m.face(
            [(x, y, z) for x, y in rr],
            key,
            [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in rr],
        )
    for i, (x, y) in enumerate(r):
        a, b = r[(i + 1) % len(r)]
        m.face(
            [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def textures(images, art):
    if "cyber_crate4_front" in images:
        return
    v, im = art["shisan_furniture_2_108"]
    c = Image.new("RGBA", (128, 256), (184, 170, 147, 255))
    c.alpha_composite(im, (v[4], v[5]))
    field = Image.new("RGBA", (128, 64))
    for j in range(64):
        for i in range(128):
            x = -0.43 + 0.86 * i / 127
            y = 0.017
            z = 0.397 - 0.325 * j / 63
            field.putpixel(
                (i, j),
                c.getpixel(
                    (
                        round(64 * (x - y) + 64),
                        round(224 + 32 * (x + y) - 78.383666 * z),
                    )
                ),
            )
    images["cyber_crate4_front"] = field
    paint = Image.new("RGBA", (24, 24))
    for j in range(24):
        for i in range(24):
            x = 0.32 + 0.09 * i / 23
            y = 0.017
            z = 0.39 - 0.07 * j / 23
            paint.putpixel(
                (i, j),
                c.getpixel(
                    (
                        round(64 * (x - y) + 64),
                        round(224 + 32 * (x + y) - 78.383666 * z),
                    )
                ),
            )
    images["cyber_crate4_paint"] = paint


def whole(images, art):
    textures(images, art)
    m = Mesh()
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "cream": (190, 177, 153),
            "bright": (207, 194, 170),
            "edge": (122, 112, 91),
            "dark": (35, 33, 27),
            "slot": (89, 83, 72),
            "black": (20, 21, 18),
        }.items()
    }
    paint = "cyber_crate4_paint"
    bevel(m, -0.50, 0.50, -0.45, 0.015, 0, 0.425, 0.025, paint)
    bevel(m, -0.503, 0.503, -0.453, 0.018, 0.425, 0.438, 0.025, c["dark"])
    bevel(m, -0.505, 0.505, -0.455, 0.020, 0.438, 0.488, 0.035, c["cream"])
    # Narrow inset source panel preserves the actual TRITON logo and fine markings.
    m.face(
        [
            (0.43, 0.016, 0.072),
            (-0.43, 0.016, 0.072),
            (-0.43, 0.016, 0.397),
            (0.43, 0.016, 0.397),
        ],
        "cyber_crate4_front",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    for y in (-0.454, 0.019):
        for z in (0.025, 0.400):
            box(m, -0.466, 0.466, y - 0.006, y + 0.006, z, z + 0.012, c["edge"])
    for x in (-0.475, 0.475):
        for y in (-0.425, -0.010):
            box(m, x - 0.011, x + 0.011, y - 0.011, y + 0.011, 0.020, 0.431, c["edge"])
    # Ribbed lid panels sit above a shallow dark groove bed.
    box(m, -0.455, 0.455, -0.414, -0.027, 0.488, 0.492, c["slot"])
    for i in range(6):
        x0 = -0.325 + i * 0.110
        box(m, x0, x0 + 0.100, -0.407, -0.034, 0.492, 0.505, c["cream"])
    for x0 in (-0.453, 0.340):
        box(m, x0, x0 + 0.113, -0.406, -0.035, 0.492, 0.497, c["slot"])
        for i in range(5):
            y = -0.397 + i * 0.073
            box(m, x0, x0 + 0.113, y, y + 0.017, 0.497, 0.506, c["bright"])
    for y in (-0.443, 0.009):
        box(m, -0.465, 0.465, y - 0.008, y + 0.008, 0.485, 0.505, c["bright"])
    # Recessed black end and beige X-brace are finite, separately visible parts.
    box(m, 0.500, 0.505, -0.411, -0.024, 0.053, 0.397, c["black"])
    for y in (-0.417, -0.018):
        box(m, 0.505, 0.520, y - 0.009, y + 0.009, 0.045, 0.410, c["bright"])
    for z in (0.045, 0.410):
        box(m, 0.505, 0.520, -0.417, -0.018, z - 0.008, z + 0.008, c["bright"])
    m.segment((0.515, -0.408, 0.053), (0.515, -0.027, 0.402), 0.010, c["cream"], 4)
    m.segment((0.515, -0.027, 0.053), (0.515, -0.408, 0.402), 0.010, c["cream"], 4)
    # Opposite end is a grid of recessed slots, not a duplicate X-end.
    box(m, -0.507, -0.500, -0.414, -0.020, 0.048, 0.400, c["dark"])
    for y in (-0.415, -0.336, -0.257, -0.178, -0.099, -0.020):
        box(m, -0.522, -0.507, y - 0.009, y + 0.009, 0.040, 0.408, c["edge"])
    for z in (0.040, 0.160, 0.280, 0.408):
        box(m, -0.522, -0.507, -0.424, -0.011, z - 0.009, z + 0.009, c["cream"])
    # Small lid catch on the logo face; rear hinges are inferred concealed hardware.
    box(m, -0.047, 0.047, 0.020, 0.029, 0.434, 0.486, c["edge"])
    box(m, -0.034, 0.034, 0.028, 0.039, 0.440, 0.477, c["cream"])
    for x in (-0.28, 0.28):
        box(m, x - 0.032, x + 0.032, -0.463, -0.455, 0.407, 0.475, c["edge"])
        m.segment(
            (x - 0.039, -0.464, 0.440), (x + 0.039, -0.464, 0.440), 0.008, c["slot"], 6
        )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Cyber Crate4 requires original TRITON panel art")
    return (
        whole(images, source_art).transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Cream TRITON case with ribbed vented lid, source logo, recessed X-braced end and distinct opposite grille end",
    )
