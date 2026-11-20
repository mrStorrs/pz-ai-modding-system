"""Source-shaped blue-and-white porcelain vessel for HavenFall."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_storage02_30"
NAME = "HavenFall-Storage-02_30"
SOURCE_KEY = PREFIX + "_porcelain"
BASE_KEY = PREFIX + "_underside"
K = 78.383666
SEGMENTS = 48
ROOT2 = math.sqrt(2.0)

OUTER_PROFILE = (
    (0.275, 0.225, 0.000),
    (0.288, 0.235, 0.006),
    (0.300, 0.245, 0.020),
    (0.292, 0.239, 0.039),
    (0.300, 0.246, 0.060),
    (0.335, 0.275, 0.100),
    (0.380, 0.310, 0.140),
    (0.410, 0.338, 0.220),
    (0.440, 0.361, 0.300),
    (0.455, 0.374, 0.380),
    (0.460, 0.380, 0.480),
    (0.455, 0.375, 0.560),
    (0.435, 0.359, 0.620),
    (0.450, 0.371, 0.700),
    (0.460, 0.380, 0.745),
    (0.455, 0.376, 0.765),
)
RIM_PROFILE = (
    (0.455, 0.376, 0.765),
    (0.448, 0.370, 0.779),
    (0.423, 0.349, 0.782),
    (0.397, 0.328, 0.778),
    (0.380, 0.313, 0.765),
)
INNER_PROFILE_BOTTOM_TO_TOP = (
    (0.155, 0.128, 0.700),
    (0.205, 0.170, 0.702),
    (0.255, 0.211, 0.708),
    (0.300, 0.248, 0.723),
    (0.342, 0.282, 0.744),
    (0.380, 0.313, 0.765),
)


def _solid(rgb):
    return Image.new("RGBA", (4, 4), tuple(rgb) + (255,))


def _opaque_source(image):
    base = (224, 224, 212)
    rgba = image.convert("RGBA")
    pixels = []
    for red, green, blue, alpha in rgba.getdata():
        a = alpha / 255
        pixels.append(
            (
                round(red * a + base[0] * (1 - a)),
                round(green * a + base[1] * (1 - a)),
                round(blue * a + base[2] * (1 - a)),
                255,
            )
        )
    opaque = Image.new("RGBA", rgba.size)
    opaque.putdata(pixels)
    padded = Image.new("RGBA", (opaque.width + 2, opaque.height + 2))
    padded.paste(opaque, (1, 1))
    for x in range(opaque.width):
        padded.putpixel((x + 1, 0), opaque.getpixel((x, 0)))
        padded.putpixel(
            (x + 1, opaque.height + 1), opaque.getpixel((x, opaque.height - 1))
        )
    for y in range(opaque.height):
        padded.putpixel((0, y + 1), opaque.getpixel((0, y)))
        padded.putpixel(
            (opaque.width + 1, y + 1), opaque.getpixel((opaque.width - 1, y))
        )
    for point, sample in (
        ((0, 0), (0, 0)),
        ((opaque.width + 1, 0), (opaque.width - 1, 0)),
        ((0, opaque.height + 1), (0, opaque.height - 1)),
        ((opaque.width + 1, opaque.height + 1), (opaque.width - 1, opaque.height - 1)),
    ):
        padded.putpixel(point, opaque.getpixel(sample))
    return padded


def _ring(rh, rv, z):
    points = []
    for i in range(SEGMENTS):
        angle = i * math.tau / SEGMENTS
        d = rh * math.cos(angle)
        q = rv * math.sin(angle)
        points.append(((d + q) / ROOT2, (q - d) / ROOT2, z))
    return points


def _source_uv(point, values, image_size):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - K * z
    u = (sx - values[4] + 0.5) / (image_size[0] + 1)
    v = (sy - values[5] + 0.5) / (image_size[1] + 1)
    return min(1.0, max(0.0, u)), min(1.0, max(0.0, v))


def _connect_outer(mesh, lower, upper, values, image_size):
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        a0, a1 = i * math.tau / SEGMENTS, (i + 1) * math.tau / SEGMENTS
        middle = (a0 + a1) * 0.5
        front = math.sin(middle) >= 0
        points = [lower[i], lower[j], upper[j], upper[i]]
        # The visible floral band continues by reflection around the unseen
        # half, aligned at the silhouette and following the same glaze bands.
        painted_points = points if front else [(-y, -x, z) for x, y, z in points]
        uvs = [_source_uv(p, values, image_size) for p in painted_points]
        mesh.face(points, SOURCE_KEY, uvs)


def _connect_rim(mesh, outer, inner, values, image_size):
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        points = [outer[i], outer[j], inner[j], inner[i]]
        mesh.face(
            points, SOURCE_KEY, [_source_uv(p, values, image_size) for p in points]
        )


def _connect_inner(mesh, lower, upper, values, image_size):
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        points = [lower[i], upper[i], upper[j], lower[j]]
        mesh.face(
            points, SOURCE_KEY, [_source_uv(p, values, image_size) for p in points]
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name != NAME:
        return None
    image = image.convert("RGBA")
    images[SOURCE_KEY] = _opaque_source(image)
    images[BASE_KEY] = _solid((91, 83, 67))
    mesh = Mesh()

    outer_rings = [_ring(*profile) for profile in OUTER_PROFILE]
    for lower, upper in zip(outer_rings, outer_rings[1:]):
        _connect_outer(mesh, lower, upper, values, image.size)

    rim_rings = [_ring(*profile) for profile in RIM_PROFILE]
    for outer, inner in zip(rim_rings, rim_rings[1:]):
        _connect_rim(mesh, outer, inner, values, image.size)

    inner_rings = [_ring(*profile) for profile in INNER_PROFILE_BOTTOM_TO_TOP]
    for lower, upper in zip(inner_rings, inner_rings[1:]):
        _connect_inner(mesh, lower, upper, values, image.size)

    underside_center = (0.0, 0.0, 0.0)
    for i in range(SEGMENTS):
        j = (i + 1) % SEGMENTS
        mesh.face(
            [underside_center, outer_rings[0][j], outer_rings[0][i]],
            BASE_KEY,
            [(0.5, 0.5)] * 3,
        )

        cavity_center = (0.0, 0.0, INNER_PROFILE_BOTTOM_TO_TOP[0][2])
        points = [cavity_center, inner_rings[0][i], inner_rings[0][j]]
        mesh.face(
            points, SOURCE_KEY, [_source_uv(p, values, image.size) for p in points]
        )

    mesh.smooth({SOURCE_KEY})
    return mesh, (
        "One finite closed porcelain vessel: source-fitted asymmetric elliptical "
        "bulb profile, grounded foot, rolled annular mouth, continuous inward bowl "
        "wall and shallow ceramic floor. The visible blue-and-white finish is mapped "
        "from the exact authored facing, including its shallow pale basin; the unseen "
        "rear continuation is inferred."
    )
