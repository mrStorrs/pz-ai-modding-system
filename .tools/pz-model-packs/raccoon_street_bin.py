"""Raccoon City StreetBin2 industrial dumpster initial offline model."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_76", "shisan_furniture_2_77"}
PREFIX = "raccoon_street_bin_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def solid(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(mesh, x0, x1, y0, y1, z0, z1, key):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, key)
    mesh.faces[start:] = [(ps, mat, UV) for ps, mat, _ in mesh.faces[start:]]


def loft(mesh, rows, key):
    mesh.face(rows[0][::-1], key, UV)
    mesh.face(rows[-1], key, UV)
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([a[i], a[j], b[j], b[i]], key, UV)


def ring(x, y, z):
    return [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    green = PREFIX + "paint"
    lid = PREFIX + "lid"
    if green not in images:
        if source_art and "shisan_furniture_2_76" in source_art:
            image = source_art["shisan_furniture_2_76"][1]
        elif name.endswith("_77"):
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        # Uninterrupted painted steel and rubber patches exclude handles and bag.
        patch = (
            image.crop((87, 62, 94, 70))
            .convert("RGBA")
            .resize((64, 64), Image.Resampling.BILINEAR)
        )
        patch.putalpha(255)
        images[green] = patch
        patch = (
            image.crop((47, 27, 63, 34))
            .convert("RGBA")
            .resize((64, 32), Image.Resampling.BILINEAR)
        )
        patch.putalpha(255)
        images[lid] = patch
    rim = solid(images, "rim", (28, 77, 34))
    darkgreen = solid(images, "shadow_green", (17, 42, 23))
    dark = solid(images, "black", (16, 19, 18))
    rib = solid(images, "rubber_rib", (26, 29, 29))
    bag = solid(images, "bag", (10, 15, 11))
    tie = solid(images, "tie", (26, 36, 24))
    blue = solid(images, "carton", (34, 139, 196))
    pale = solid(images, "carton_inside", (97, 190, 230))
    yellow = solid(images, "yellow_can", (211, 211, 65))
    metal = solid(images, "can_top", (145, 157, 111))
    brown = solid(images, "litter", (54, 43, 30))
    paper = solid(images, "paper", (133, 126, 98))
    orange = solid(images, "carton_tape", (155, 108, 67))
    m = Mesh()
    # A full closed tub forms the back and sides; the front opening is inset.
    box(m, -0.57, 0.57, -0.40, 0.405, 0.10, 0.67, green)
    for a, b in ((-0.57, -0.21), (0.21, 0.57)):
        box(m, a, b, 0.405, 0.45, 0.10, 0.67, green)
    box(m, -0.21, 0.21, 0.405, 0.45, 0.10, 0.185, green)
    box(m, -0.21, 0.21, 0.405, 0.45, 0.405, 0.67, green)
    box(m, -0.21, 0.21, 0.407, 0.411, 0.185, 0.405, dark)
    for x in (-0.17, -0.09, -0.01, 0.07, 0.15):
        box(m, x, x + 0.025, 0.413, 0.421, 0.195, 0.385, darkgreen)
    loft(m, [ring(0.57, 0.41, 0.67), ring(0.61, 0.46, 0.77)], green)
    # Upper sloped lip is reinforced by individual transverse ribs.
    lip = [
        (-0.61, 0.29, 0.88),
        (0.61, 0.29, 0.88),
        (0.61, 0.46, 0.77),
        (-0.61, 0.46, 0.77),
    ]
    loft(m, [[(x, y, z - 0.018) for x, y, z in lip], lip], rim)
    box(m, -0.63, 0.63, 0.445, 0.48, 0.758, 0.795, rim)
    for x in [i * 0.135 for i in range(-4, 5)]:
        m.segment((x, 0.30, 0.877), (x, 0.452, 0.790), 0.012, rim, 4)
    # Four rubber lid leaves rest on a closed green upper core.
    box(m, -0.607, 0.607, -0.414, 0.292, 0.77, 0.866, green)
    for i in range(4):
        x0 = -0.61 + i * 0.305
        box(m, x0 + 0.004, x0 + 0.301, -0.424, 0.294, 0.866, 0.89, lid)
    box(m, -0.625, 0.625, -0.447, -0.417, 0.874, 0.92, rim)
    for x in (-0.35, 0.35):
        box(m, x - 0.054, x + 0.054, -0.457, -0.415, 0.86, 0.91, darkgreen)
    box(m, -0.047, 0.047, 0.265, 0.303, 0.892, 0.910, dark)
    # Side lift brackets and low molded ribs are finite, attached solids.
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.575, side * 0.625))
        for z in (0.12, 0.17, 0.22):
            box(m, x0, x1, -0.405, 0.41, z, z + 0.025, rim)
        for y in (-0.30, 0.29):
            m.segment((side * 0.61, y, 0.23), (side * 0.66, y, 0.75), 0.027, rim, 4)
        box(m, x0, x1, -0.19, 0.18, 0.32, 0.39, darkgreen)
        box(m, x0, x1, -0.17, 0.16, 0.338, 0.367, dark)
    for side in (-1, 1):
        m.segment((side * 0.26, 0.453, 0.40), (side * 0.52, 0.453, 0.63), 0.018, rim, 4)
    for x in (-0.43, 0.43):
        for y in (-0.29, 0.29):
            box(m, x - 0.035, x + 0.035, y - 0.025, y + 0.025, 0.065, 0.125, dark)
            wheel = Mesh()
            wheel.frustum(0, 0, 0, 0.045, 0.045, 0.055, dark, 12)
            for points, key, uv in wheel.faces:
                m.face(
                    [(px + x, pz + y - 0.0275, 0.045 - py) for px, py, pz in points],
                    key,
                    uv,
                )
    # Tied rubbish bag visible on the rear lid corner.
    m.ellipsoid(-0.36, -0.20, 0.993, 0.115, 0.10, 0.112, bag, 10, 5)
    m.ellipsoid(-0.385, -0.19, 1.05, 0.063, 0.061, 0.071, bag, 8, 4)
    m.segment((-0.385, -0.19, 1.083), (-0.378, -0.19, 1.13), 0.025, tie, 6)
    # Ground litter belongs to both source facings and rotates with the bin.
    m.frustum(-0.61, 0.51, 0, 0.032, 0.027, 0.165, yellow, 10)
    m.frustum(-0.61, 0.51, 0.165, 0.027, 0.027, 0.012, metal, 10)
    m.frustum(-0.61, 0.51, 0.177, 0.010, 0.010, 0.015, dark, 8)
    box(m, 0.47, 0.62, 0.49, 0.64, 0, 0.105, blue)
    box(m, 0.475, 0.613, 0.50, 0.63, 0.105, 0.117, pale)
    flap = Mesh()
    box(flap, 0.47, 0.62, 0.49, 0.545, 0.117, 0.127, blue)
    m.add(flap.transformed(degrees=12, dx=0.11, dy=-0.11))
    box(m, 0.545, 0.574, 0.481, 0.649, 0.097, 0.13, orange)
    m.segment((-0.18, 0.52, 0.033), (-0.13, 0.61, 0.036), 0.027, dark, 5)
    litter = Mesh()
    box(litter, -0.16, -0.01, 0.51, 0.565, 0.002, 0.014, brown)
    box(litter, -0.145, -0.025, 0.52, 0.555, 0.014, 0.018, paper)
    m.add(litter.transformed(degrees=-17))
    m.faces = [
        ([(x * 0.8, y * 0.8, z) for x, y, z in ps], mat, uv) for ps, mat, uv in m.faces
    ]
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Large reinforced green steel dumpster with ribbed black lid, tied rubbish bag and source ground litter",
    )
