"""Worn metal and timber offcuts registered to the top and edge pixels."""

import math

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels


# Top outlines, thickness and two exposed edge strips measured on the original art.
PROFILES = {
    48: (
        (((1.3, 18.6), (10.7, 9.6), (26.8, 0.8), (56.6, 10.0), (36.4, 27.5)),),
        0.021, ((34.9, 26.8), (3.2, 18.5)), ((55.6, 10.4), (36.5, 27.1)),
    ),
    49: (
        (((1.1, 21.2), (34.2, 1.1), (39.5, 2.8), (7.3, 23.5)),),
        0.032, ((38.7, 3.7), (7.4, 23.5)), ((7.1, 23.4), (1.5, 21.6)),
    ),
    50: (
        (((0.4, 1.7), (7.4, 1.2), (26.8, 26.2), (19.1, 27.5)),
         ((20.9, 13.0), (28.2, 12.6), (40.7, 38.2), (33.1, 39.3))),
        0.035, ((1.2, 3.2), (18.6, 26.5)), ((39.6, 38.5), (33.4, 39.3)),
    ),
}


def offcuts(name, n, values, image, images, position):
    outlines, thickness, long_edge, short_edge = PROFILES[n]
    box = image.getchannel("A").point(lambda a: 255 * (a >= 200)).getbbox()
    crop = image.crop(box)
    seeds = [
        (x, y) for y in range(crop.height) for x in range(crop.width)
        if crop.getpixel((x, y))[3] >= 200
    ]
    field = Image.new("RGBA", crop.size)
    field.putdata([(*crop.getpixel(point)[:3], 255)
                   for point in nearest_pixels(seeds, *crop.size)])
    images[name] = field

    def tex(u, v):
        return (min(1, max(0, (u - box[0] - 0.5) / (crop.width - 1))),
                min(1, max(0, (v - box[1] - 0.5) / (crop.height - 1))))

    mesh = Mesh()
    for outline in outlines:
        top = [position(values[4] + u, values[5] + v, thickness) for u, v in outline]
        bottom = [(x, y, 0) for x, y, _ in top]
        uv = [tex(*point) for point in outline]
        mesh.face(top, name, uv)
        mesh.face(bottom[::-1], name, uv[::-1])
        for i, p in enumerate(outline):
            j = (i + 1) % len(top)
            q = outline[j]
            if n == 48:
                strip = long_edge if abs(q[0] - p[0]) > 1.5 * abs(q[1] - p[1]) else short_edge
            else:
                strip = long_edge if math.dist(p, q) > 14 else short_edge
            (u0, v0), (u1, v1) = strip
            lower = 78.383666 * thickness
            mesh.face([top[j], top[i], bottom[i], bottom[j]], name, [
                tex(u1, v1), tex(u0, v0), tex(u0, v0 + lower), tex(u1, v1 + lower),
            ])
    return mesh
