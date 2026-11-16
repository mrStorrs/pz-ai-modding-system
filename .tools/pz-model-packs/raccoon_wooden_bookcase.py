"""Six open compartments and a solid wood back, including all four source facings."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import orient
from raccoon_bedroom import planar_uv


def finishes(images, art):
    prefix = "raccoon_plain_bookcase_"
    key = prefix + "grain"
    if key not in images:
        sample = (
            art["shisan_furniture_1_10"][1]
            .crop((20, 40, 60, 170))
            .resize((48, 160), Image.Resampling.BICUBIC)
        )
        opaque = Image.new("RGBA", sample.size, (135, 104, 82, 255))
        opaque.alpha_composite(sample)
        opaque = ImageEnhance.Brightness(opaque).enhance(1.45)
        images[key] = opaque
        images[prefix + "across"] = opaque.transpose(Image.Transpose.ROTATE_90)
        images[prefix + "inside"] = ImageEnhance.Brightness(opaque).enhance(0.38)
        floor = images[prefix + "across"].copy()
        for y in range(floor.height):
            factor = 0.16 + 0.84 * (y / (floor.height - 1)) ** 2
            for x in range(floor.width):
                r, g, b, a = floor.getpixel((x, y))
                floor.putpixel(
                    (x, y), (round(r * factor), round(g * factor), round(b * factor), a)
                )
        images[prefix + "floor"] = floor
    return key, prefix + "across", prefix + "inside"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furniture_1_{i}" for i in (8, 9, 10, 11)
    }:
        return None
    if source_art is None:
        raise ValueError("Wooden bookcase requires its source back grain")
    grain, across, inside = finishes(images, source_art)
    mesh = Mesh()
    mesh.box(-0.50, 0.50, -0.24, -0.195, 0, 2.08, grain)
    mesh.box(-0.435, 0.435, -0.194, -0.193, 0.065, 2.01, inside)
    for x in (-0.50, 0.435):
        mesh.box(x, x + 0.065, -0.195, 0.24, 0, 2.08, grain)
    for i in range(7):
        z = i * 0.335
        board = Mesh()
        board.box(-0.435, 0.435, -0.195, 0.24, z, z + 0.065, across)
        for points, color, uv in board.faces:
            color = (
                "raccoon_plain_bookcase_floor"
                if i < 6 and all(abs(p[2] - z - 0.065) < 1e-7 for p in points)
                else color
            )
            mesh.face(points, color, uv)
    for key in (grain, across, inside, "raccoon_plain_bookcase_floor"):
        planar_uv(mesh, key, 0.3)
    return (
        orient(mesh, props),
        "Raccoon reference six-compartment wooden bookcase with solid grain back and thick shelves",
    )
