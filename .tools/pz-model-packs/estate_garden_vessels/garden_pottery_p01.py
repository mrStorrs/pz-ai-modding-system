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


def interior_glaze(colors):
    cream, _, dark = colors
    image = Image.new("RGBA", (48, 128))
    for y in range(image.height):
        height = 1 - y / (image.height - 1)
        blend = max(0, min(0.83, (height - 0.85) * 5.7))
        color = tuple(round(a + (b - a) * blend) for a, b in zip(dark, cream))
        for x in range(image.width):
            fired = 2 * math.sin(x * math.tau / (image.width - 1) * 3 + y * 0.25)
            fired += ((x * 7 + y * 13) % 5) - 2
            image.putpixel((x, y), tuple(max(0, min(255, round(c + fired))) for c in color) + (255,))
    return image


def fired_glaze(image, values, center):
    source = image.convert("RGBA")
    rows = [[x for x in range(source.width) if source.getpixel((x, y))[3] >= 192]
            for y in range(source.height)]
    valid_y = [y for y, xs in enumerate(rows) if xs]
    foot_row = max(y for y in valid_y if len(rows[y]) >= 0.44 * source.width)
    field = Image.new("RGBA", (96, 96))
    cx, cy = center
    for v in range(field.height):
        z = HEIGHT * (1 - v / (field.height - 1))
        level = z / Z_SCALE + 0.020
        # The first profile segment is the underside disk; the last flat ring is the lip.
        radius = OUTER_PROFILE[-2][0]
        for (r0, h0), (r1, h1) in zip(OUTER_PROFILE, OUTER_PROFILE[1:]):
            if h0 <= level <= h1 and h1 > h0:
                radius = r0 + (r1 - r0) * (level - h0) / (h1 - h0)
                break
        for u in range(field.width):
            angle = math.tau * u / (field.width - 1)
            dx, dy = radius * math.cos(angle), radius * math.sin(angle)
            side = 0.55 * (dx - dy)
            depth = math.sqrt(max(0, 2 * radius * radius - side * side))
            x = round(64 + 64 * (cx - cy + side) - values[4] - 0.5)
            y = round(224 + 32 * (cx + cy + depth) - 78.383666 * z - values[5] - 0.5)
            if y > foot_row:
                y = foot_row
                clay = rows[y]
                fraction = 0.5 + 0.38 * math.cos(angle + math.pi / 4)
                x = clay[round(fraction * (len(clay) - 1))]
            y = min(valid_y, key=lambda row: abs(row - y)) if y not in valid_y else y
            x = min(rows[y], key=lambda col: abs(col - x)) if x not in rows[y] else x
            if v < 2:
                # The top ring is narrower than a texel at the source rim.
                rim = [col for col in rows[y] if min(source.getpixel((col, y))[:3]) >= 155]
                if rim:
                    x = min(rim, key=lambda col: abs(col - x))
            field.putpixel((u, v), (*source.getpixel((x, y))[:3], 255))
    return field


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all four original pottery facings are required")
    outer_key = PREFIX + name
    inner_key = PREFIX + "inner_fill"
    if outer_key not in images:
        colors = palette(source_art)
        images[outer_key] = fired_glaze(image, values, CENTERS[name])
        images.setdefault(inner_key, interior_glaze(colors))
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
