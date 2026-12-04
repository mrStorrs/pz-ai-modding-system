"""L-shaped RF-BS01 bookcase following its two native back panels and three shelf levels."""

from PIL import Image
from estate_furnishings.furniture01_48 import opaque_nearest_fill
from model_geometry import Mesh

K = 78.383666


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_furniture01_52":
        return None
    if props.get("GroupName") != "Ro-PZ RF-BS01" or props.get("Facing") != "S":
        raise ValueError(f"Unexpected corner bookcase properties: {name}")
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, tuple(values[4:6]))
    src.putalpha(src.getchannel("A").point(lambda a: 255 if a >= 210 else 0))
    src = opaque_nearest_fill(src)
    prefix = "estate_rf_corner_"
    images[prefix + "source"] = src
    for key, bounds in (
        ("veneer", (23, 187, 29, 193)),
        ("edge", (59, 46, 62, 49)),
        ("plinth", (33, 228, 36, 230)),
    ):
        images[prefix + key] = src.crop(bounds)
    panel = src.transform(
        (60, 38),
        Image.Transform.QUAD,
        (8, 193, 8, 203, 54, 180, 54, 170),
        Image.Resampling.NEAREST,
    )
    backing = Image.new("RGBA", (66, 154))
    backing.paste(images[prefix + "edge"].resize(backing.size), (0, 0))
    backing.paste(panel.resize((60, 148), Image.Resampling.NEAREST), (3, 3))
    images[prefix + "veneer"] = backing
    mesh = Mesh()

    def box(x0, x1, y0, y1, z0, z1, hidden):
        mesh.box(x0, x1, y0, y1, z0, z1, prefix + hidden)
        for idx in (-6, -4, -2):
            pts, key, _ = mesh.faces[idx]
            mesh.faces[idx] = (pts, key, [(0, 1), (0, 0), (1, 0), (1, 1)])
        for idx in (-5, -3, -1):
            pts, _, _ = mesh.faces[idx]
            mesh.faces[idx] = (
                pts,
                prefix + "source",
                [
                    (
                        min(1, max(0, (63.5 + 64 * (x - y)) / 127)),
                        min(1, max(0, (223.5 + 32 * (x + y) - K * z) / 255)),
                    )
                    for x, y, z in pts
                ],
            )

    # First back spans X; the perpendicular arm ends flush against its inside surface.
    box(-0.5, 0.5, -0.4838, -0.397, 0, 2.0254, "veneer")
    box(-0.4998, -0.4200, -0.397, 0.483, 0, 2.0254, "veneer")
    box(-0.420, 0.476, -0.397, -0.057, 0, 0.053, "plinth")
    box(-0.420, -0.075, -0.057, 0.465, 0, 0.053, "plinth")
    for z0, z1 in ((0.053, 0.1379), (0.8111, 0.8877), (1.5239, 1.6005)):
        box(-0.420, 0.5, -0.397, -0.0301, z0, z1, "edge")
        box(-0.420, -0.043, -0.0301, 0.490, z0, z1, "edge")
    return (
        mesh,
        "Three L-shaped wood shelves on a recessed plinth with two joined timber back panels.",
    )
