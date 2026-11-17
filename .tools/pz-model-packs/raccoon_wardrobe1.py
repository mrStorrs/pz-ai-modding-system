"""Source-shaped three-bay walnut wardrobe; offline geometry only."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_1_" + str(i) for i in (16, 17, 18, 24, 25, 26)}
PREFIX = "raccoon_wardrobe1_"


def finish(images, key, art, plane):
    key = PREFIX + key
    if key in images:
        return key
    values, source = art
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(source, (values[4], values[5]))
    out = Image.new("RGBA", (96, 96))
    for v in range(96):
        for u in range(96):
            a, b = u / 95, v / 95
            if plane == "top":
                x, y, z = -0.32 + a * 0.64, -0.32 + b * 0.64, 2.46
            else:
                x, y, z = -0.20 + a * 0.40, 0.40, 1.9 - b * 1.20
            px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z
            color = canvas.getpixel(
                (max(0, min(127, round(px))), max(0, min(255, round(py))))
            )
            out.putpixel((u, v), color[:3] + (255,))
    images[key] = out
    return key


def whole(images, source_art, fallback):
    mesh = Mesh()
    art = source_art.get("shisan_furniture_1_16", fallback) if source_art else fallback
    dark = finish(images, "walnut", art, "top")
    honey = finish(images, "honey", art, "back")
    silver = material(images, PREFIX + "ivory_metal", (220, 213, 177))
    gold = material(images, PREFIX + "brass", (180, 150, 77))
    shadow = material(images, PREFIX + "drawer_gaps", (50, 39, 27))
    lit = material(images, PREFIX + "upper_lining", (226, 218, 183))
    header = PREFIX + "cream_header"
    if header not in images:
        finish_image = Image.new("RGBA", (64, 32))
        for y in range(32):
            for x in range(64):
                gain = 0.88 + 0.12 * (1 - abs((x - 31.5) / 31.5)) * (1 - y / 62)
                finish_image.putpixel(
                    (x, y), tuple(round(c * gain) for c in (246, 239, 211)) + (255,)
                )
        images[header] = finish_image
    # Continuous structural roof/base and rear; partitions share actual bay walls.
    mesh.box(-0.48, 2.48, -0.48, 0.48, 2.41, 2.46, dark)
    mesh.box(-0.48, 2.48, -0.48, 0.48, 0, 0.075, dark)
    mesh.box(-0.445, 2.445, -0.48, -0.425, 0.075, 2.41, dark)
    ps, _, uv = mesh.faces[-3]
    mesh.faces[-3] = (ps, honey, uv)
    for a, b in ((-0.48, -0.435), (0.475, 0.525), (1.475, 1.525), (2.435, 2.48)):
        mesh.box(a, b, -0.48, 0.48, 0.075, 2.41, dark)
        for offset in [-1] if a < 0 else [-2] if a > 2 else [-1, -2]:
            ps, _, uv = mesh.faces[offset]
            mesh.faces[offset] = (ps, honey, uv)
        mesh.box(a, b, 0.48, 0.493, 0.075, 2.41, silver)
    mesh.box(-0.435, 2.435, 0.48, 0.493, 0.075, 0.10, silver)
    mesh.box(-0.435, 2.435, 0.48, 0.493, 2.385, 2.41, silver)
    for center in (0, 1, 2):
        mesh.box(center - 0.435, center + 0.435, -0.424, -0.419, 2.15, 2.385, lit)
        mesh.box(center - 0.435, center + 0.435, -0.425, 0.46, 2.115, 2.15, honey)
        mesh.box(center - 0.435, center + 0.435, 0.46, 0.479, 2.15, 2.385, lit)
        points, _, _ = mesh.faces[-3]
        mesh.faces[-3] = (points, header, [(0, 1), (0, 0), (1, 0), (1, 1)])
    # One left drawer; one center drawer with four cubby openings above it.
    for center in (0, 1):
        mesh.box(center - 0.43, center + 0.43, -0.425, 0.45, 0.085, 0.37, dark)
        mesh.box(center - 0.423, center + 0.423, 0.451, 0.477, 0.10, 0.35, dark)
        mesh.box(center - 0.435, center + 0.435, -0.425, 0.48, 0.37, 0.405, honey)
        mesh.box(center - 0.12, center + 0.12, 0.477, 0.50, 0.273, 0.289, gold)
    for z in (0.57, 0.78):
        mesh.box(0.565, 1.435, -0.425, 0.48, z, z + 0.025, honey)
    mesh.box(0.985, 1.015, -0.425, 0.48, 0.405, 0.78, honey)
    # Right bay has three drawers under two full-depth display shelves.
    mesh.box(1.565, 2.435, -0.425, 0.452, 0.085, 0.90, shadow)
    for z in (0.10, 0.36, 0.62):
        mesh.box(1.572, 2.428, 0.452, 0.477, z, z + 0.238, dark)
        mesh.box(1.88, 2.12, 0.477, 0.50, z + 0.16, z + 0.176, gold)
    for z in (0.90, 1.50):
        mesh.box(1.565, 2.435, -0.425, 0.48, z, z + 0.032, honey)
    for key in (dark, honey):
        planar_uv(mesh, key, 0.1)
    # Primitive UVs are replaced for every volumetric face.
    for i, (ps, key, uv) in enumerate(mesh.faces):
        if key not in (dark, honey, header):
            mesh.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    props = dict(props)
    props["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1), (0, 2))
    )
    return (
        orient(whole(images, source_art, (values, image)), props),
        "Three-bay walnut wardrobe: empty tall bay, four cubbies, shelving and five brass-pull drawers",
    )
