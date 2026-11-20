"""Wall-seated slate and the damaged leaning board from the furniture sheet."""

from statistics import median

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

NAMES = {f"HavenFall-tables-01_{i}" for i in range(56, 60)}
WOOD = "havenfall_slate_frame"
SLATE = "havenfall_slate_face"
K = 78.383666


def wall_bounds(values, image):
    pixels = image.load()
    amount = image.width
    sample = []
    for x in range(3, amount - 3):
        rows = [y for y in range(image.height) if pixels[x, y][3] >= 160]
        if rows:
            world_y = (64 + 64 * (-0.47) - values[4] - x - 0.5) / 64
            scale = 224 + 32 * (-0.47 + world_y)
            sample.append(
                (
                    (scale - values[5] - rows[-1] - 0.5) / K,
                    (scale - values[5] - rows[0] - 0.5) / K,
                )
            )
    zmin, zmax = map(median, zip(*sample))
    left = (64 + 64 * (-0.47) - values[4] - 0.5) / 64
    right = left - (amount - 1) / 64
    return right, left, zmin, zmax


def mounted(mesh, values, image):
    a, b, z0, z1 = wall_bounds(values, image)
    rail = 0.034
    mesh.box(-0.5, -0.472, a, b, z0, z1, WOOD)
    mesh.box(-0.474, -0.457, a, a + rail, z0 + 0.002, z1 - 0.002, WOOD)
    mesh.box(-0.473, -0.457, b - rail, b, z0 + 0.002, z1 - 0.002, WOOD)
    mesh.box(-0.474, -0.454, a + 0.003, b - 0.003, z1 - rail, z1, WOOD)
    mesh.box(-0.475, -0.451, a + 0.003, b - 0.003, z0, z0 + rail, WOOD)
    mesh.box(
        -0.474,
        -0.466,
        a + rail - 0.003,
        b - rail + 0.003,
        z0 + rail - 0.003,
        z1 - rail + 0.003,
        SLATE,
    )


def leaning(mesh):
    original = Mesh()
    original.box(-0.036, -0.005, -0.470, 0.420, 0.034, 1.097, WOOD)
    original.box(-0.009, 0.013, -0.438, 0.389, 0.075, 1.045, SLATE)
    for y in (-0.469, 0.386):
        original.box(-0.013, 0.019, y, y + 0.033, 0.030, 1.082, WOOD)
    original.box(-0.015, 0.025, -0.467, 0.417, 1.043, 1.101, WOOD)
    original.box(-0.017, 0.049, -0.467, 0.419, 0.022, 0.081, WOOD)
    for points, material, uv in original.faces:
        mesh.face([(x - 0.130 * z - 0.407, y, z) for x, y, z in points], material, uv)
    for y in (-0.446, 0.392):
        mesh.box(-0.445, -0.348, y - 0.038, y + 0.040, 0, 0.043, WOOD)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    mesh = Mesh()
    if name.endswith("_58"):
        leaning(mesh)
        shape = "Leaning slate board with real thick bottom rail and grounded feet"
    else:
        mounted(mesh, values, image)
        shape = "Wall-seated frame with inset slate and finite rear support"
    images[WOOD] = Image.new("RGBA", (1, 1), (112, 91, 58, 255))
    images[SLATE] = Image.new("RGBA", (1, 1), (52, 62, 57, 255))
    paint_observed_faces(mesh, name, values, image, images)
    return mesh, shape
