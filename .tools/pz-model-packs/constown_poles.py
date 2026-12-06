"""Constown's stacked Pineville utility poles and overhead wire spans."""
import math
from pathlib import Path

from PIL import Image
from model_geometry import Mesh
from source_assets import tiledefs

PREFIX = "pineville_streetdecoration_01_"
NAMES = {PREFIX + str(i) for i in (0, 1, 2, 8, 9, 10, 16, 18)}
STOREY = math.sqrt(6)
WIRE_HEIGHT = 1.45
# Offsets follow the three wire intercepts on the original 2x isometric canvas.
OFFSETS = (-0.645, 0.025, 0.965)


def catalogue_entries(report, owner):
    if owner != "Constown42":
        return {}
    source, = (Path(f["path"]) for f in report["tilefiles"] if f["mod"] == owner)
    props = tiledefs(source)
    return {n: {"owner": owner, "properties": props[n], "tiledef": str(source)} for n in NAMES}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    i = int(name.rsplit("_", 1)[1])
    mesh = Mesh()
    wood, iron, china = "pineville_pole_wood", "pineville_pole_iron", "pineville_pole_porcelain"
    images[iron] = Image.new("RGB", (4, 4), (41, 39, 37))
    images[china] = Image.new("RGB", (4, 4), (161, 154, 145))
    if i in (1, 9):
        for offset in OFFSETS:
            mesh.segment((-.5, offset, WIRE_HEIGHT), (.5, offset, WIRE_HEIGHT), .014, iron, 6)
        description = "three continuous overhead conductors"
    else:
        # Sample the actual shaft grain, including the dark wear at the foot.
        cx = 70 if i in (0, 8, 16) else 58
        cx -= values[4]
        top = image.height - 36 if i < 8 else 9
        grain = image.crop((cx - 5, top, cx + 5, image.height - 6)).convert("RGB")
        key = wood + str(i)
        images[key] = grain
        post_x, post_y = -.035, .055
        height = 1.44 if i < 8 else STOREY
        mesh.frustum(post_x, post_y, 0, .125 if i >= 16 else .115,
                     .115 if i >= 16 else .11, height, key, 10)
        for points, mat, uv in mesh.faces[2:]:
            uv[:] = [(0, 1), (1, 1), (1, 0), (0, 0)]
        description = "weathered timber shaft"
        if i < 8:
            mesh.box(-.055, .065, -.83, 1.02, 1.19, 1.32, key)
            for offset in OFFSETS:
                mesh.frustum(0, offset, 1.32, .029, .029, .065, iron)
                mesh.frustum(0, offset, 1.365, .044, .036, .095, china)
            for y in (-.49, .55):
                mesh.segment((0, post_y, .77), (0, y, 1.20), .024, iron, 6)
            description = "braced timber crossarm with three ceramic wire insulators"
    # The second street direction mirrors the packed art across the isometric vertical.
    if i in (0, 1, 8, 16):
        mesh.faces = [([(y, x, z) for x, y, z in reversed(pts)], mat, list(reversed(uv)))
                      for pts, mat, uv in mesh.faces]
    return mesh, description
