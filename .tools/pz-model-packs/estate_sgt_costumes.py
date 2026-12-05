"""Costumes and hangers for the stocked SGT-RS wardrobe."""
import math

from PIL import Image
from model_geometry import Mesh
from estate_showcase_casework.furniture03_08 import K, _source_canvas


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {"robin_furniture03_9", "robin_furniture03_11"}:
        return None
    south = name.endswith("_11")
    canvas = _source_canvas(values, image)
    alpha = canvas.getchannel("A")
    print_key = name + "_cloth"
    ink = Image.new("RGBA", canvas.size, (29, 50, 51, 255))
    ink.alpha_composite(canvas)
    images[print_key] = ink
    rail = name + "_hardware"
    images[rail] = Image.new("RGBA", (2, 2), (65, 73, 71, 255))
    mesh = Mesh()

    def point(u, v, fold=0):
        # The artwork wraps around the wardrobe's near corner.
        x = min(0.077, 0.374 + (u - 64) / 64) + fold
        y = x - (u - 64) / 64
        z = (224 + 32 * (x + y) - v) / K
        return (y - 0.015625, x + 0.015625, z) if south else (x, y, z)

    def face(points):
        if south:
            points = list(reversed(points))
        uv = [((64 + 64 * (x - y)) / 127, (224 + 32 * (x + y) - K*z) / 255)
              for x, y, z in points]
        mesh.face(points, print_key, uv)

    for u, bottom in ((36.5, 215), (48.5, 224), (59.5, 219), (69.5, 213), (79.5, 209)):
        sample_u = round(126-u if south else u)
        top = next(v for v in range(98, 150) if alpha.getpixel((sample_u, v)) > 90)
        top_point = point(u, top)
        anchor = (top_point[0], top_point[1], 1.695)
        mesh.segment(anchor, top_point, 0.010, rail, sides=6)
        rings = []
        for offset, width, depth in ((0, 1.3, .010), (5, 4.8, .022), (15, 6.8, .035),
                                     (40, 6.4, .039), (54, 4.5, .030),
                                     (bottom-top-12, 4.6, .030), (bottom-top, 2.7, .020)):
            ring = []
            for i in range(8):
                angle = i * math.tau / 8
                ring.append(point(u+width*math.cos(angle), top+offset,
                                  depth*(1+math.sin(angle))))
            rings.append(ring)
        face(rings[0])
        face(rings[-1][::-1])
        for upper, lower in zip(rings, rings[1:]):
            for j in range(8):
                k = (j + 1) % 8
                face([upper[j], lower[j], lower[k], upper[k]])
    return mesh, "Five suspended teal and violet costumes with printed fabric folds and backed metal hooks."
