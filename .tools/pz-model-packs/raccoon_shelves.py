"""Complete three-tier steel shelves with reference-sampled sheet-metal surfaces."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient

INDICES = {32, 33, 40, 41, 48, 49, 52, 53, 56, 57, 60, 61}


def projection(x, y, z):
    return 128 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def finishes(images, art, military):
    prefix = "raccoon_military_shelves" if military else "raccoon_rusted_shelves"
    steel = material(
        images, prefix + "_steel", (62, 68, 61) if military else (83, 96, 101)
    )
    key = prefix + "_posts"
    if key not in images:
        source = art["shisan_furniture_1_48" if military else "shisan_furniture_1_32"][
            1
        ]
        sample = source.crop((2, 52, 5, 85) if military else (2, 28, 6, 170)).resize(
            (12, 128), Image.Resampling.BICUBIC
        )
        texture = Image.new(
            "RGBA", sample.size, (21, 50, 24, 255) if military else (91, 73, 59, 255)
        )
        texture.alpha_composite(sample)
        images[key] = texture
    tiers = (0.075, 0.855, 1.655) if military else (0.10, 0.84, 1.58)
    topkeys = []
    for j, z in enumerate(tiers):
        top = prefix + "_tier_" + str(j)
        topkeys.append(top)
        if top in images:
            continue
        patches = []
        for east, indices in (
            (False, (48, 49) if military else (32, 33)),
            (True, (52, 53) if military else (40, 41)),
        ):
            source = Image.new("RGBA", (320, 320))
            for section, index in enumerate(indices):
                gx, gy = (0, 1 - section) if east else (section, 0)
                values, pixels = art[f"shisan_furniture_1_{index}"]
                source.alpha_composite(
                    pixels,
                    (64 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy)),
                )
            corners = [
                (
                    (64 + 64 * (x + y), 256 + 32 * (y - x) - 78.383666 * z)
                    if east
                    else projection(x, y, z)
                )
                for x, y in ((-0.39, -0.29), (-0.39, 0.27), (1.39, 0.27), (1.39, -0.29))
            ]
            patches.append(
                source.transform(
                    (192, 64),
                    Image.Transform.QUAD,
                    tuple(v for p in corners for v in p),
                    Image.Resampling.BICUBIC,
                )
            )
        # Each view's front post hides a different end of the shelf surface.
        mask = Image.new("L", (192, 64))
        mask.putdata(
            [
                max(0, min(255, round((104 - x) * 255 / 16)))
                for y in range(64)
                for x in range(192)
            ]
        )
        patch = Image.composite(patches[0], patches[1], mask)
        opaque = Image.new(
            "RGBA",
            patch.size,
            (144, 147, 136, 255) if military else (93, 107, 113, 255),
        )
        opaque.alpha_composite(patch)
        images[top] = opaque
    return steel, key, tiers, topkeys


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_furniture_1_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index not in INDICES:
        return None
    if source_art is None:
        raise ValueError("Shelf finishes require both verified assembly sections")
    military = index in (48, 49, 52, 53)
    steel, post, tiers, topkeys = finishes(images, source_art, military)
    mesh = Mesh()
    height = 1.90 if military else 2.08
    width = 0.055 if military else 0.065
    thick = 0.010
    for right in (False, True):
        for front in (False, True):
            x0, x1 = (1.45 - width, 1.45) if right else (-0.45, -0.45 + width)
            y0, y1 = (0.335 - width, 0.335) if front else (-0.35, -0.35 + width)
            a, b = (x1 - thick, x1) if right else (x0, x0 + thick)
            mesh.box(a, b, y0, y1, 0, height, post)
            a, b = (x0, x1 - thick) if right else (x0 + thick, x1)
            yy = y1 - thick if front else y0
            mesh.box(a, b, yy, yy + thick, 0, height, post)
    for z, top in zip(tiers, topkeys):
        plate = Mesh()
        plate.box(-0.45, 1.45, -0.35, 0.335, z - 0.014, z, steel)
        for points, color, uv in plate.faces:
            if all(abs(p[2] - z) < 1e-7 for p in points):
                mesh.face(
                    points,
                    top,
                    [((x + 0.45) / 1.90, (y + 0.35) / 0.685) for x, y, zz in points],
                )
            else:
                mesh.face(points, color, uv)
        for y in (-0.35, 0.325):
            mesh.box(-0.43, 1.43, y, y + 0.010, z - 0.032, z - 0.014, steel)
    return (
        orient(mesh, props),
        "Raccoon reference complete three-tier "
        + ("green diamond-plate" if military else "rusted sheet-metal")
        + " shelving",
    )
