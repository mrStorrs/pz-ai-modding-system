"""Source-shaped fire equipment cabinet with modeled hose and extinguishers."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_42", "shisan_furniture_2_43"}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    prefix = "raccoon_fire_cabinet_"
    if prefix + "worn" not in images:
        if source_art and "shisan_furniture_2_42" in source_art:
            v, im = source_art["shisan_furniture_2_42"]
        else:
            v, im = values, image
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(im, (v[4], v[5]))
        # Rectify a clear outer side, excluding the silver frame and the contents.
        if name.endswith("_43") and not (
            source_art and "shisan_furniture_2_42" in source_art
        ):
            canvas = canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        worn = canvas.transform(
            (64, 256),
            Image.Transform.QUAD,
            (103, 90, 103, 229, 121, 218, 121, 79),
            Image.Resampling.BICUBIC,
        )
        worn.putalpha(255)
        images[prefix + "worn"] = ImageEnhance.Brightness(
            ImageEnhance.Contrast(worn).enhance(0.70)
        ).enhance(1.12)
        front = canvas.transform(
            (128, 256),
            Image.Transform.QUAD,
            (38, 56, 38, 206, 98, 235, 98, 87),
            Image.Resampling.BICUBIC,
        )
        decal = front.crop((60, 34, 112, 87))
        pixels = []
        for r, g, b, a in decal.getdata():
            pixels.append(
                (
                    r,
                    g,
                    b,
                    (
                        255
                        if (r > 150 and g > 140 and b > 90)
                        or (g > 110 and b > 110 and r < 160)
                        else 0
                    ),
                )
            )
        decal.putdata(pixels)
        images[prefix + "decal"] = decal
        label = canvas.transform(
            (48, 64),
            Image.Transform.QUAD,
            (48, 173, 48, 194, 63, 202, 63, 181),
            Image.Resampling.BICUBIC,
        )
        label.putalpha(255)
        images[prefix + "label"] = label
        roof = canvas.transform(
            (96, 64),
            Image.Transform.QUAD,
            (69, 39, 38, 50, 97, 80, 123, 66),
            Image.Resampling.BICUBIC,
        )
        opaque_roof = Image.new("RGBA", roof.size, (135, 18, 14, 255))
        opaque_roof.alpha_composite(roof)
        images[prefix + "roof"] = opaque_roof
    colors = {
        "red": (135, 18, 14),
        "inside": (87, 18, 13),
        "silver": (137, 156, 148),
        "metal": (151, 146, 122),
        "dark": (24, 29, 27),
        "hose": (156, 148, 115),
        "coil": (132, 128, 102),
        "orange": (175, 92, 49),
        "white": (180, 181, 161),
    }
    for k, c in colors.items():
        images.setdefault(prefix + k, Image.new("RGBA", (8, 8), c + (255,)))

    def mat(k):
        return prefix + k

    m = Mesh()

    def box(x0, x1, y0, y1, z0, z1, k):
        n = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, mat(k))
        for j in range(n, len(m.faces)):
            ps, ma, _ = m.faces[j]
            m.faces[j] = (ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def seg(a, b, r, k, sides=8):
        m.segment(a, b, r, mat(k), sides)

    # Open carcass; a solid backing prevents transparent holes in opposite views.
    box(-0.40, 0.58, -0.39, -0.35, 0, 2.11, "worn")
    box(-0.40, -0.365, -0.35, 0.015, 0, 2.11, "worn")
    box(0.545, 0.58, -0.35, 0.015, 0, 2.11, "worn")
    for z in (0, 0.82, 2.075):
        box(-0.365, 0.545, -0.35, 0.015, z, z + 0.035, "worn")
        if z > 2:
            points, _, _ = m.faces[-5]
            m.faces[-5] = (points, mat("roof"), [(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (-0.40, 0.545):
        box(x, x + 0.035, 0.015, 0.042, 0, 2.11, "silver")
    for z in (0, 2.075):
        box(-0.40, 0.58, 0.015, 0.042, z, z + 0.035, "silver")
    box(-0.365, 0.545, 0.016, 0.035, 0.815, 0.85, "dark")
    for x in (-0.25, 0.07, 0.39):
        m.frustum(x, -0.14, 0.035, 0.118, 0.118, 0.59, mat("red"), 16)
        m.frustum(x, -0.14, 0.625, 0.118, 0.071, 0.078, mat("red"), 16)
        m.frustum(x, -0.14, 0.703, 0.040, 0.040, 0.052, mat("dark"), 10)
        box(x - 0.075, x + 0.080, -0.17, -0.09, 0.75, 0.78, "dark")
        seg((x + 0.055, -0.11, 0.755), (x + 0.10, -0.055, 0.65), 0.012, "dark", 6)
        # Curved printed paper wrap around the actual cylinder, inset from its silhouette.
        for i in range(8):
            aa = math.pi * 0.12 + i * math.pi * 0.76 / 8
            bb = math.pi * 0.12 + (i + 1) * math.pi * 0.76 / 8
            p = [
                (x + 0.119 * math.cos(a), -0.14 + 0.119 * math.sin(a), z)
                for a, z in ((aa, 0.20), (bb, 0.20), (bb, 0.50), (aa, 0.50))
            ]
            m.face(
                p,
                mat("label"),
                [(i / 8, 1), ((i + 1) / 8, 1), ((i + 1) / 8, 0), (i / 8, 0)],
            )
    box(-0.12, 0, -0.35, -0.07, 1.09, 1.18, "metal")
    for z in (1.43, 1.94):
        box(-0.20, -0.12, -0.35, -0.25, z, z + 0.035, "metal")
    # Hose roll is a solid fabric cylinder plus raised concentric winding rings.
    coil = Mesh()
    coil.frustum(0, 0, 0, 0.29, 0.29, 0.09, mat("coil"), 24)
    for r in (0.025, 0.055, 0.087, 0.12, 0.153, 0.185, 0.217, 0.242):
        coil.torus(0, 0, 0.095, r * 1.18, 0.010, mat("hose"), 24, 4)
    for ps, ma, uv in coil.faces:
        m.face([(x - 0.06, z - 0.07, 1.15 - y) for x, y, z in ps], ma, uv)
    # Orange flexible lines hang behind the roll; each short prism is a closed tube.
    for off in (0, 0.085):
        points = [
            (0.36 - off, -0.22, 1.94),
            (0.27 - off, -0.22, 1.76),
            (0.20 - off, -0.22, 1.51),
            (0.24 - off, -0.22, 1.39),
            (0.38 - off, -0.22, 1.38),
            (0.46 - off, -0.22, 1.48),
        ]
        for a, b in zip(points, points[1:]):
            seg(a, b, 0.017, "orange", 8)
    seg((-0.16, -0.25, 1.34), (-0.16, -0.25, 1.96), 0.035, "metal", 12)
    for z in (1.43, 1.83, 1.94):
        seg((-0.16, -0.25, z), (-0.16, -0.25, z + 0.035), 0.052, "silver", 12)
    seg((0.34, -0.04, 0.92), (0.40, -0.13, 1.02), 0.058, "red", 12)
    seg((0.34, -0.04, 0.92), (0.35, -0.025, 0.91), 0.040, "silver", 12)
    # Only the thin glazing sticker uses alpha art; equipment and cabinet remain volumetric.
    m.face(
        [
            (0.12, 0.047, 1.30),
            (0.43, 0.047, 1.30),
            (0.43, 0.047, 1.77),
            (0.12, 0.047, 1.77),
        ][::-1],
        mat("decal"),
        [(0, 1), (1, 1), (1, 0), (0, 0)][::-1],
    )
    if props.get("Facing") == "E":
        m.faces = [
            ([(y, x, z) for x, y, z in ps][::-1], ma, uv[::-1])
            for ps, ma, uv in m.faces
        ]
    return (
        m,
        "Worn red fire cabinet: silver frame, three extinguishers, rolled hose, nozzle and hanging lines",
    )
