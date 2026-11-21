"""Open-mouth lathed Ro-Pottery urn with continuous glazed bands."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_garden01_42",
    "robin_garden01_43",
    "robin_garden01_44",
    "robin_garden01_45",
}
PREFIX = "estate_garden_pottery_p01_"
Z_SCALE = 1.32
HEIGHT = (0.7743 - 0.020) * Z_SCALE
SIDES = 16
CENTERS = {
    "robin_garden01_42": (-0.0861, 0.4053),
    "robin_garden01_43": (-0.0307, 0.0062),
    "robin_garden01_44": (0.3897, -0.0705),
    "robin_garden01_45": (0.3656, 0.3912),
}

# The profile runs from the outside foot, over the flared lip, down the inner
# wall and across the real cavity floor. Axis endpoints are capped as disks.
OUTER_PROFILE = [
    (0.0, 0.020),
    (0.060, 0.020),
    (0.093, 0.038),
    (0.122, 0.085),
    (0.171, 0.195),
    (0.225, 0.255),
    (0.244, 0.315),
    (0.260, 0.424),
    (0.251, 0.490),
    (0.226, 0.538),
    (0.161, 0.598),
    (0.107, 0.651),
    (0.077, 0.694),
    (0.076, 0.721),
    (0.093, 0.748),
    (0.130, 0.767),
    (0.132, 0.7743),
    (0.099, 0.7743),
]
INNER_PROFILE = [
    (0.079, 0.759),
    (0.066, 0.706),
    (0.087, 0.662),
    (0.151, 0.601),
    (0.184, 0.528),
    (0.170, 0.425),
    (0.129, 0.289),
    (0.052, 0.176),
    (0.0, 0.170),
]


def _median_color(samples):
    if not samples:
        raise ValueError("source color sample is empty")
    return tuple(sorted(p[i] for p in samples)[len(samples) // 2] for i in range(3))


def palette(source_art):
    pix = [
        p[:3]
        for name in sorted(NAMES)
        for _, im in (source_art[name],)
        for p in im.getdata()
        if p[3] > 200
    ]
    cream = [
        p
        for p in pix
        if p[0] > 170 and p[1] > 160 and p[2] > 130 and max(p) - min(p) < 100
    ]
    brown = [
        p
        for p in pix
        if 70 < p[0] < 180 and p[1] < 140 and p[2] < 115 and p[0] > p[1] * 1.08
    ]
    deep = [p for p in pix if p[0] < 115 and p[1] < 95 and p[2] < 75]
    return _median_color(cream), _median_color(brown), _median_color(deep)


def palette_image(colors, inner=False):
    cream, brown, dark = colors
    image = Image.new("RGBA", (48, 128))
    px = image.load()
    for y in range(image.height):
        height = 1 - y / (image.height - 1)
        if inner:
            blend = max(0, min(0.83, (height - 0.85) * 5.7))
            color = tuple(round(a + (b - a) * blend) for a, b in zip(dark, cream))
        elif height < 0.225:
            color = tuple(round(c * 0.93) for c in brown)
        elif 0.249 <= height < 0.277 or 0.585 <= height < 0.728:
            color = brown
        elif 0.277 <= height < 0.295:
            color = tuple(round(0.49 * a + 0.51 * b) for a, b in zip(cream, brown))
        else:
            color = cream
        for x in range(image.width):
            fired = 2 * math.sin(x * math.tau / (image.width - 1) * 3 + y * 0.25)
            fired += ((x * 7 + y * 13) % 5) - 2
            px[x, y] = tuple(max(0, min(255, round(c + fired))) for c in color) + (255,)
    return image


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all four original pottery facings are required")
    outer_key = PREFIX + "outer_fill"
    inner_key = PREFIX + "inner_fill"
    if outer_key not in images:
        colors = palette(source_art)
        images[outer_key] = palette_image(colors)
        images[inner_key] = palette_image(colors, inner=True)
    cx, cy = CENTERS[name]
    mesh = Mesh()
    profile = OUTER_PROFILE + INNER_PROFILE
    rings = []
    for radius, source_z in profile:
        z = (source_z - 0.020) * Z_SCALE
        rings.append(
            [
                (
                    cx + radius * math.cos(i * math.tau / SIDES),
                    cy + radius * math.sin(i * math.tau / SIDES),
                    z,
                )
                for i in range(SIDES)
            ]
        )

    for row, (lower, upper) in enumerate(zip(rings, rings[1:])):
        material = outer_key if row < len(OUTER_PROFILE) - 1 else inner_key
        low_v, high_v = (1 - ring[0][2] / HEIGHT for ring in (lower, upper))
        for i in range(SIDES):
            j = (i + 1) % SIDES
            left, right = i / SIDES, (i + 1) / SIDES
            corners = [lower[i], lower[j], upper[j], upper[i]]
            uv = [(left, low_v), (right, low_v), (right, high_v), (left, high_v)]
            if profile[row][0] == 0:
                corners.pop(1)
                uv.pop(1)
            elif profile[row + 1][0] == 0:
                corners.pop()
                uv.pop()
            mesh.face(corners, material, uv)

    mesh.smooth({outer_key, inner_key})
    return (
        mesh,
        "Hollow ceramic urn with continuous brown shoulder and foot bands, a flared rim and recessed dark interior.",
    )
