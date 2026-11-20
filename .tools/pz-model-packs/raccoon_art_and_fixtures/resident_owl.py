"""Carved owl on a rounded wood stump with a finite floor footprint."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_resident_30"


def _material(images, label, color):
    name = NAME + "_" + label
    images[name] = Image.new("RGBA", (12, 12), color + (255,))
    return name


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    colors = [p[:3] for p in image.getdata() if p[3] > 221 and p[0] > p[2] * 1.1]
    rgb = tuple(round(median(channels)) for channels in zip(*colors))
    body = _material(images, "body", rgb)
    bark = _material(images, "bark", tuple(round(v * 0.71) for v in rgb))
    eyes = _material(images, "eyes", (156, 122, 58))
    chin = _material(images, "chin", (132, 102, 65))
    light = _material(images, "woodcut", (107, 78, 51))
    dark = _material(images, "pupils", (38, 31, 25))
    m = Mesh()
    m.frustum(0.03, -0.005, 0, 0.173, 0.193, 0.085, bark, 16)
    m.frustum(0.03, -0.005, 0.068, 0.191, 0.142, 0.366, bark, 16)
    m.frustum(0.03, -0.005, 0.415, 0.145, 0.141, 0.031, light, 16)
    for i in range(10):
        a = i * math.tau / 10
        c, s = math.cos(a), math.sin(a)
        m.segment(
            (0.03 + 0.185 * c, 0.172 * s, 0.047),
            (0.03 + 0.14 * c, 0.14 * s, 0.411),
            0.010,
            light,
            6,
        )
    for x in (-0.035, 0.10):
        m.ellipsoid(x, 0.038, 0.451, 0.044, 0.062, 0.027, chin, 10, 4)
    m.ellipsoid(0.03, 0.002, 0.616, 0.154, 0.108, 0.192, body, 18, 9)
    m.ellipsoid(0.03, 0.018, 0.807, 0.156, 0.115, 0.122, body, 18, 9)
    for sign in (-1, 1):
        x = 0.03 + 0.085 * sign
        m.ellipsoid(x, 0.085, 0.817, 0.073, 0.053, 0.069, chin, 14, 7)
        m.ellipsoid(x, 0.127, 0.827, 0.031, 0.025, 0.032, eyes, 10, 5)
        m.ellipsoid(x, 0.149, 0.827, 0.014, 0.012, 0.018, dark, 10, 5)
        m.segment((x, 0.027, 0.877), (x + 0.031 * sign, 0.013, 0.969), 0.032, body, 10)
        m.ellipsoid(
            0.03 + 0.120 * sign, -0.024, 0.624, 0.079, 0.079, 0.164, bark, 14, 7
        )
    m.segment((0.03, 0.108, 0.787), (0.035, 0.165, 0.771), 0.022, light, 8)
    for z in (0.555, 0.585, 0.617, 0.65, 0.685):
        for x in (-0.025, 0.044, 0.097):
            m.ellipsoid(x, 0.096, z, 0.019, 0.014, 0.012, chin, 8, 4)
    x0, y0, x1, y1 = (
        image.getchannel("A").point(lambda a: 255 if a > 160 else 0).getbbox()
    )
    points = [p for ps, _, _ in m.faces for p in ps]
    horizontal = [64 * (x - y) for x, y, z in points]
    scale = (x1 - x0) / (max(horizontal) - min(horizontal))
    zscale = 0.97
    vertical = [32 * scale * (x + y) - 78.383666 * z * zscale for x, y, z in points]
    u = (
        values[4] + (x0 + x1) / 2 - 64 - (max(horizontal) + min(horizontal)) * scale / 2
    ) / 64
    v = (values[5] + (y0 + y1) / 2 - 224 - (max(vertical) + min(vertical)) / 2) / 32
    for i, (points, material, uv) in enumerate(m.faces):
        m.faces[i] = (
            [
                (x * scale + (v + u) / 2, y * scale + (v - u) / 2, z * zscale)
                for x, y, z in points
            ],
            material,
            uv,
        )
    m.smooth({body, chin})
    return (
        m,
        "Round carved owl with inlaid eyes and folded wings, perched on a grounded bark stump",
    )
