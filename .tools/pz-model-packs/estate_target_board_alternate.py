"""West-facing Estate target board using the original facing's print and steel."""

from PIL import ImageOps
from estate_furnishings.bed_m3n2 import display_board


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_furniture02_62":
        return None
    canonical = list(values)
    canonical[4] = 56
    art = {name: (canonical, ImageOps.mirror(image))}
    materials = {}
    mesh, description = display_board(name, canonical, art, materials)
    offset = (values[4] + image.width + canonical[4] - 128) / 128
    for i, (points, material, uvs) in enumerate(mesh.faces):
        reflected = [(y+offset, x-offset, z) for x,y,z in reversed(points)]
        mesh.faces[i] = reflected, name+"_"+material, list(reversed(uvs)) if uvs else None
    images.update({name+"_"+key: value for key,value in materials.items()})
    return mesh, description
