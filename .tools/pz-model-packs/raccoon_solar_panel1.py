"""Source-faced tilted photovoltaic panel on a finite open triangular stand."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_4_48", "shisan_furniture_4_49"}
Y0, Y1 = -0.48, 0.48
HIGH, LOW = 0.899, 0.090
LENGTH = math.hypot(Y1 - Y0, HIGH - LOW)
COS = (Y1 - Y0) / LENGTH
SIN = (HIGH - LOW) / LENGTH


def texture(images, values, image, source_art):
    key = "solar_panel1_source_cells"
    if key in images:
        return key
    if source_art:
        values, image = source_art["shisan_furniture_4_48"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))

    def project(u, v):
        x = -0.445 + 0.89 * u
        y = Y0 + 0.03 + (Y1 - Y0 - 0.06) * v
        z = HIGH - (y - Y0) * (HIGH - LOW) / (Y1 - Y0)
        return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z

    a = project(0, 0)
    b = project(1, 0)
    d = project(0, 1)
    art = canvas.transform(
        (128, 160),
        Image.Transform.AFFINE,
        (
            (b[0] - a[0]) / 127,
            (d[0] - a[0]) / 159,
            a[0],
            (b[1] - a[1]) / 127,
            (d[1] - a[1]) / 159,
            a[1],
        ),
        Image.Resampling.BICUBIC,
    )
    assert min(art.getchannel("A").getdata()) > 200, "cell crop reaches source alpha"
    art.putalpha(255)
    images[key] = art
    return key


def tilt(mesh):
    out = Mesh()
    for ps, key, uv in mesh.faces:
        out.face(
            [
                (x, COS * y + SIN * z, (HIGH + LOW) / 2 - SIN * y + COS * z)
                for x, y, z in ps
            ],
            key,
            uv,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    cells = texture(images, values, image, source_art)
    aluminum = material(images, "solar_panel1_aluminum", (190, 189, 167))
    backing = material(images, "solar_panel1_backing", (157, 162, 156))
    metal = material(images, "solar_panel1_stand", (82, 87, 72))
    worn = material(images, "solar_panel1_brace_wear", (148, 128, 84))
    foot = material(images, "solar_panel1_feet", (38, 42, 38))
    panel = Mesh()
    panel.box(-0.475, 0.475, -LENGTH / 2, LENGTH / 2, -0.022, 0, backing)
    for x in (-0.475, 0.450):
        panel.box(x, x + 0.025, -LENGTH / 2, LENGTH / 2, 0, 0.010, aluminum)
    for y in (-LENGTH / 2, LENGTH / 2 - 0.025):
        panel.box(-0.450, 0.450, y, y + 0.025, 0, 0.010, aluminum)
    panel.face(
        [
            (-0.445, -LENGTH / 2 + 0.04, 0.0005),
            (0.445, -LENGTH / 2 + 0.04, 0.0005),
            (0.445, LENGTH / 2 - 0.04, 0.0005),
            (-0.445, LENGTH / 2 - 0.04, 0.0005),
        ],
        cells,
        [(0, 0), (1, 0), (1, 1), (0, 1)],
    )
    for y in (-0.36, 0.36):
        panel.box(-0.465, 0.465, y - 0.012, y + 0.012, -0.043, -0.022, aluminum)
    for key in (aluminum, backing):
        planar_uv(panel, key, 0.2)
    out = tilt(panel)
    for x in (-0.465, 0.465):
        # The rear post meets the panel below its overhanging upper end.
        out.box(x - 0.014, x + 0.014, -0.314, -0.286, 0.025, 0.735, metal)
        out.segment((x, 0.470, 0.082), (x, -0.300, 0.735), 0.015, worn, 4)
        out.box(x - 0.014, x + 0.014, -0.314, 0.484, 0.018, 0.042, metal)
        out.box(x - 0.014, x + 0.014, 0.456, 0.484, 0.025, 0.090, metal)
        for y in (-0.30, 0.47):
            out.box(x - 0.031, x + 0.031, y - 0.031, y + 0.031, 0, 0.025, foot)
    for y, z in ((-0.30, 0.035), (0.47, 0.035), (-0.30, 0.723)):
        out.box(-0.465, 0.465, y - 0.012, y + 0.012, z - 0.012, z + 0.012, metal)
    # A cross brace stiffens the open rear frame without closing its aperture.
    out.segment((-0.465, -0.30, 0.055), (0.465, -0.30, 0.680), 0.010, metal, 4)
    for key in (metal, worn, foot):
        planar_uv(out, key, 0.2)
    rotation = {"S": 0, "E": 270}[props["Facing"]]
    if props["Facing"] == "E":
        out.faces = [
            ([(x, y, z * 1.05) for x, y, z in ps], k, u) for ps, k, u in out.faces
        ]
    return (
        out.transformed(rotation),
        "Tilted source photovoltaic panel with finite aluminum frame/back and open triangular ground stand",
    )
