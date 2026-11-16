"""Source-decorated refrigerator and three distinct hollow retail freezer cases."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from rocco_bathroom import connect
from raccoon_seafood import glass_box

INDICES = {64, 65, 68, 69, 72, 73, 76, 77, 96, 97, 100, 101, 118, 119}


def palette(images):
    return {
        key: material(images, "raccoon_refrigeration_" + key, rgb)
        for key, rgb in {
            "white": (211, 212, 198),
            "bright": (228, 227, 211),
            "gray": (148, 151, 141),
            "steel": (124, 139, 144),
            "dark": (43, 49, 46),
            "black": (20, 25, 22),
            "floor": (218, 218, 204),
            "cream": (218, 212, 182),
            "inside": (160, 151, 124),
            "footer": (99, 108, 99),
            "wheel": (59, 54, 38),
        }.items()
    }


def reference(art, indices):
    source = Image.new("RGBA", (384, 384))
    for gx, index in enumerate(indices):
        values, pixels = art[f"shisan_furniture_1_{index}"]
        source.alpha_composite(pixels, (64 + values[4] + 64 * gx, values[5] + 32 * gx))
    left, top, right, bottom = source.getbbox()
    pixels = source.crop((left, top, right, bottom))
    return [0, 0, right - left, bottom - top, left - 64, top, 128, 256], pixels


def photograph(mesh, points, source, images, key, base):
    values, pixels = source
    if key not in images:
        opaque = Image.new("RGBA", pixels.size, base + (255,))
        opaque.alpha_composite(pixels)
        images[key] = opaque
    _, _, w, h, ox, oy, ow, oh = values
    uv = [
        ((64 * (x - y) + 64 - ox) / w, (224 + 32 * (x + y) - 78.383666 * z - oy) / h)
        for x, y, z in points
    ]
    if any(not (-0.04 <= u <= 1.04 and -0.04 <= v <= 1.04) for u, v in uv):
        raise ValueError("Reference graphic exceeds its verified source crop: " + key)
    mesh.face(points, key, [(max(0, min(1, u)), max(0, min(1, v))) for u, v in uv])


def front(mesh, x0, x1, y, z0, z1, source, images, key, base=(211, 212, 198)):
    photograph(
        mesh,
        [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
        source,
        images,
        key,
        base,
    )


def outline(x0, x1, y0, y1, r):
    points = []
    for x, y, start in (
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
        (x1 - r, y0 + r, 270),
    ):
        for i in range(3):
            angle = math.radians(start + i * 45)
            points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
    return points


def low_case(mesh, c, source, images, fresh):
    outer = outline(-0.52, 1.48, -0.45, 0.45, 0.065)
    inner = outline(-0.475, 1.435, -0.405, 0.405, 0.045)
    chamfer(mesh, -0.50, 1.46, -0.43, 0.43, 0, 0.075, 0.055, c["footer"])
    bottom = [(x, y, 0.075) for x, y in outer]
    top = [(x, y, 0.47) for x, y in outer]
    inside = [(x, y, 0.47) for x, y in inner]
    floor = [(x, y, 0.30) for x, y in inner]
    mesh.face(bottom[::-1], c["white"])
    connect(mesh, bottom, top, c["white"])
    connect(mesh, floor, inside, c["bright"], False)
    mesh.face(floor, c["floor"])
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        mesh.face([top[i], top[j], inside[j], inside[i]], c["bright"])
    for i in range(1, 4):
        x = -0.475 + i * 1.91 / 4
        mesh.box(x - 0.008, x + 0.008, -0.40, 0.40, 0.302, 0.312, c["gray"])
    glass_box(mesh, images, -0.49, 1.45, -0.42, 0.42, 0.47, 0.605)
    for i, (x, y) in enumerate(outer):
        xx, yy = outer[(i + 1) % len(outer)]
        mesh.segment((x, y, 0.61), (xx, yy, 0.61), 0.018, c["steel"], 6)
    for x in (-0.48, 1.40):
        for y in (-0.41, 0.365):
            mesh.box(x, x + 0.065, y, y + 0.065, 0.47, 0.605, c["white"])
    key = "raccoon_fresh_case_art" if fresh else "raccoon_cooler_case_art"
    front(mesh, -0.44, 1.40, 0.451, 0.075, 0.475, source, images, key)
    for x in (-0.40, 1.35):
        mesh.box(x, x + 0.065, 0.452, 0.456, 0.431, 0.451, c["gray"])
    if fresh:
        for i in range(6):
            x = -0.30 + i * 0.30
            mesh.box(x, x + 0.065, 0.457, 0.461, 0.447, 0.467, c["bright"])
            mesh.box(x + 0.020, x + 0.041, 0.462, 0.464, 0.452, 0.462, c["cream"])


def sloped_box(mesh, x0, x1, y0, y1, thickness, color):
    box = Mesh()
    box.box(x0, x1, y0, y1, -thickness, 0, color)
    for points, key, uv in box.faces:
        mesh.face(
            [(x, y, z + 1.16 - (y + 0.45) * 0.37 / 0.90) for x, y, z in points], key, uv
        )


def supermarket(mesh, c, source, images):
    mesh.box(-0.50, 1.50, -0.45, 0.45, 0.04, 0.53, c["white"])
    mesh.box(-0.46, 1.46, -0.41, 0.41, 0.53, 0.54, c["cream"])
    mesh.box(-0.50, 1.50, 0.41, 0.45, 0.53, 0.79, c["white"])
    mesh.box(-0.50, 1.50, -0.45, -0.41, 0.53, 1.16, c["white"])
    mesh.face(
        [
            (1.46, -0.409, 0.54),
            (-0.46, -0.409, 0.54),
            (-0.46, -0.409, 1.145),
            (1.46, -0.409, 1.145),
        ],
        c["inside"],
    )
    for x0, x1 in ((-0.50, -0.46), (1.46, 1.50)):
        ring = [
            (x0, -0.45, 0.53),
            (x0, 0.45, 0.53),
            (x0, 0.45, 0.79),
            (x0, -0.45, 1.16),
        ]
        other = [(x1, y, z) for x, y, z in ring]
        mesh.face(ring[::-1], c["white"])
        mesh.face(other, c["white"])
        connect(mesh, ring, other, c["white"])
    for i in range(5):
        x = -0.50 + i * 0.50
        sloped_box(mesh, x - 0.024, x + 0.024, -0.45, 0.45, 0.035, c["dark"])
    for y in (-0.45, 0.43):
        sloped_box(mesh, -0.51, 1.51, y, y + 0.035, 0.035, c["dark"])
    for i in range(4):
        x0, x1 = -0.483 + i * 0.50, -0.017 + i * 0.50
        ps = [
            (x0, -0.43, 1.16 - 0.02 * 0.37 / 0.90 - 0.008),
            (x1, -0.43, 1.16 - 0.02 * 0.37 / 0.90 - 0.008),
            (x1, 0.43, 1.16 - 0.88 * 0.37 / 0.90 - 0.008),
            (x0, 0.43, 1.16 - 0.88 * 0.37 / 0.90 - 0.008),
        ]
        lid = "raccoon_supermarket_frosted_lids"
        photograph(mesh, ps, source, images, lid, (229, 222, 199))
        photograph(mesh, ps[::-1], source, images, lid, (229, 222, 199))
        images[lid].putalpha(200)
    for x in (-0.46, 1.42):
        for y in (-0.40, 0.36):
            mesh.box(x, x + 0.04, y, y + 0.04, 0, 0.04, c["dark"])
    front(
        mesh,
        -0.45,
        1.45,
        0.451,
        0.09,
        0.67,
        source,
        images,
        "raccoon_supermarket_freezer_art",
    )
    for x in (-0.501, 1.501):
        mesh.box(x - 0.003, x + 0.003, -0.24, -0.025, 0.18, 0.51, c["dark"])
        for i in range(8):
            mesh.box(
                x - 0.005,
                x + 0.005,
                -0.225,
                -0.04,
                0.20 + i * 0.037,
                0.212 + i * 0.037,
                c["gray"],
            )
        mesh.box(x - 0.005, x + 0.005, 0.20, 0.255, 0.36, 0.44, c["dark"])


def upright(mesh, c, source, images):
    mesh.box(-0.35, 0.43, -0.55, 0.35, 0.10, 2.10, c["gray"])
    mesh.box(-0.34, 0.42, 0.351, 0.362, 0.45, 1.69, c["white"])
    mesh.box(-0.34, 0.42, 0.351, 0.362, 1.71, 2.095, c["white"])
    for x in (-0.29, 0.37):
        for y in (-0.48, 0.28):
            mesh.segment(
                (x - 0.015, y, 0.04), (x + 0.015, y, 0.04), 0.04, c["wheel"], 12
            )
            mesh.box(
                x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.065, 0.105, c["gray"]
            )
    front(
        mesh,
        -0.345,
        0.425,
        0.363,
        0.105,
        2.095,
        source,
        images,
        "raccoon_upright_fridge_art",
        (153, 154, 141),
    )
    photograph(
        mesh,
        [
            (0.431, 0.35, 2.10),
            (0.431, -0.55, 2.10),
            (0.431, -0.55, 0.10),
            (0.431, 0.35, 0.10),
        ],
        source,
        images,
        "raccoon_upright_fridge_art",
        (153, 154, 141),
    )
    mesh.box(-0.325, 0.405, 0.364, 0.370, 0.12, 0.44, c["dark"])
    for i in range(9):
        mesh.box(
            -0.325,
            0.405,
            0.370,
            0.380,
            0.13 + i * 0.033,
            0.143 + i * 0.033,
            c["bright"],
        )
    mesh.box(-0.29, -0.23, 0.364, 0.372, 0.98, 1.36, c["dark"])
    for z in (1.015, 1.325):
        mesh.segment((-0.26, 0.372, z), (-0.26, 0.405, z), 0.012, c["gray"], 8)
    mesh.segment((-0.26, 0.405, 1.015), (-0.26, 0.405, 1.325), 0.013, c["dark"], 8)
    mesh.box(-0.35, 0.43, -0.55, 0.35, 2.10, 2.12, c["white"])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_furniture_1_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index not in INDICES:
        return None
    if source_art is None:
        raise ValueError("Refrigeration models require their source graphics")
    mesh = Mesh()
    c = palette(images)
    if index in (118, 119):
        upright(mesh, c, reference(source_art, (118,)), images)
    elif index in (96, 97, 100, 101):
        supermarket(mesh, c, reference(source_art, (96, 97)), images)
    else:
        fresh = index in (72, 73, 76, 77)
        low_case(
            mesh,
            c,
            reference(source_art, (72, 73) if fresh else (64, 65)),
            images,
            fresh,
        )
    return orient(mesh, props), "Raccoon reference " + (
        "decorated upright refrigerator"
        if index in (118, 119)
        else (
            "hollow sloped retail freezer"
            if index in (96, 97, 100, 101)
            else (
                "low glass-rimmed fresh freezer"
                if fresh
                else "low glass-rimmed cooler freezer"
            )
        )
    )
