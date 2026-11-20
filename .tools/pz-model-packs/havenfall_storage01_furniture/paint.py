"""Apply a compact source finish to the observed surfaces."""

from PIL import Image

from model_geometry import COLORS
from projected_solid_finish import finish_source_surfaces


def paint_observed_faces(mesh, name, values, image, materials, painted_materials=None):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    original_faces = mesh.faces
    # Keep one tightly packed observed field per sprite and retain authored grain
    # on surfaces unseen from the original camera.
    mesh.faces = [(points, "wood", uv) for points, _, uv in original_faces]
    projection = {"wood": Image.new("RGBA", (1, 1), (*COLORS["wood"], 255))}
    prefix = "havenfall_storage_finish_" + name + "_"
    finish_source_surfaces(mesh, canvas, projection, prefix)
    observed = prefix + "observed_wood"
    mesh.faces = [
        painted
        if painted[1] == observed
        and (painted_materials is None or original[1] in painted_materials)
        else original
        for painted, original in zip(mesh.faces, original_faces)
    ]
    if observed in projection:
        materials[observed] = projection[observed]
