"""Rusted tubular pedestrian barriers in straight and corner arrangements."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient


def palette(images, art):
    key = "raccoon_road_barrier_rust"
    if key not in images:
        sample = (
            art["shisan_furniture_1_124"][1]
            .crop((5, 10, 8, 45))
            .resize((12, 96), Image.Resampling.BICUBIC)
        )
        opaque = Image.new("RGBA", sample.size, (126, 85, 49, 255))
        opaque.alpha_composite(sample)
        images[key] = opaque
    return key, material(images, "raccoon_road_barrier_feet", (157, 157, 142))


def rail(mesh, steel, feet, omit_right=False):
    y = -0.47
    for x, skip in ((-0.47, False), (0.47, omit_right)):
        if not skip:
            mesh.segment((x, y, 0.055), (x, y, 0.625), 0.012, steel, 8)
        for sign in (-1, 1):
            mesh.segment((x, y, 0.070), (x, y + sign * 0.085, 0.012), 0.010, feet, 6)
            mesh.box(
                x - 0.012,
                x + 0.012,
                y + sign * 0.085 - 0.015,
                y + sign * 0.085 + 0.015,
                0,
                0.012,
                feet,
            )
    path = []
    for i in range(5):
        angle = math.pi - i * math.pi / 8
        path.append(
            (-0.365 + 0.105 * math.cos(angle), y, 0.625 + 0.105 * math.sin(angle))
        )
    path.append((0.365, y, 0.730))
    for i in range(1, 5):
        angle = math.pi / 2 - i * math.pi / 8
        path.append(
            (0.365 + 0.105 * math.cos(angle), y, 0.625 + 0.105 * math.sin(angle))
        )
    for a, b in zip(path, path[1:]):
        mesh.segment(a, b, 0.012, steel, 8)
    mesh.segment((-0.47, y, 0.14), (0.47, y, 0.14), 0.011, steel, 8)
    for i in range(7):
        x = -0.345 + i * 0.115
        mesh.segment((x, y, 0.14), (x, y, 0.725), 0.007, steel, 6)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furniture_1_{i}" for i in (124, 125, 126)
    }:
        return None
    if source_art is None:
        raise ValueError("Road barriers require their rusted source finish")
    steel, feet = palette(images, source_art)
    mesh = Mesh()
    rail(mesh, steel, feet)
    corner = name.endswith("_126")
    if corner:
        other = Mesh()
        rail(other, steel, feet, True)
        mesh.add(other.transformed(270))
    return orient(
        mesh, props
    ), "Raccoon reference rusted tubular pedestrian barrier " + (
        "corner" if corner else "straight"
    )
