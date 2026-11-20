"""Open-mouth lathed Ro-Pottery urn with source-projected facing finishes."""

from collections import deque
import math
from pathlib import Path
import sys

from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_garden01_42",
    "robin_garden01_43",
    "robin_garden01_44",
    "robin_garden01_45",
}
PREFIX = "estate_garden_pottery_p01_"
K = 78.383666
Z_SCALE = 1.32
HEIGHT = (0.7743 - 0.020) * Z_SCALE
SIDES = 16
CAMERA = (0.659, 0.659, 0.538)
CENTERS = {
    "robin_garden01_42": (-0.0861, 0.4053),
    "robin_garden01_43": (-0.0307, 0.0062),
    "robin_garden01_44": (0.3897, -0.0705),
    "robin_garden01_45": (0.3656, 0.3912),
}

# The profile runs from the outside foot, over the flared lip, down the inner
# wall and across the real cavity floor. Axis endpoints are capped as disks.
PROFILE = [
    (0.0, 0.020),
    (0.060, 0.020),
    (0.093, 0.038),
    (0.122, 0.085),
    (0.148, 0.145),
    (0.171, 0.195),
    (0.202, 0.226),
    (0.225, 0.255),
    (0.244, 0.315),
    (0.257, 0.382),
    (0.260, 0.438),
    (0.256, 0.478),
    (0.244, 0.508),
    (0.226, 0.538),
    (0.199, 0.567),
    (0.161, 0.598),
    (0.124, 0.632),
    (0.094, 0.664),
    (0.077, 0.694),
    (0.076, 0.721),
    (0.086, 0.744),
    (0.109, 0.758),
    (0.132, 0.7743),
    (0.099, 0.7743),
    (0.079, 0.759),
    (0.069, 0.730),
    (0.066, 0.697),
    (0.081, 0.668),
    (0.116, 0.635),
    (0.151, 0.601),
    (0.174, 0.568),
    (0.184, 0.528),
    (0.183, 0.482),
    (0.171, 0.425),
    (0.153, 0.357),
    (0.126, 0.292),
    (0.092, 0.228),
    (0.052, 0.176),
    (0.0, 0.170),
]


def opaque_copy(source):
    image = source.copy().convert("RGBA")
    px = image.load()
    owner = {}
    queue = deque()
    for y in range(image.height):
        for x in range(image.width):
            if px[x, y][3] > 200:
                owner[x, y] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("empty pottery source")
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < image.width and 0 <= q[1] < image.height and q not in owner:
                owner[q] = owner[x, y]
                queue.append(q)
    for y in range(image.height):
        for x in range(image.width):
            if px[x, y][3] < 255:
                nx, ny = owner[x, y]
                px[x, y] = px[nx, ny][:3] + (255,)
    return image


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
    image = Image.new("RGBA", (64, 128))
    px = image.load()
    for y in range(image.height):
        z = HEIGHT * (1 - y / (image.height - 1)) / Z_SCALE + 0.020
        if inner:
            # Pottery darkens inward; a real floor closes the cavity beneath it.
            factor = 0.66 + 0.16 * z / HEIGHT
            color = tuple(round(c * factor) for c in cream)
        elif z < 0.185:
            color = tuple(round(c * 0.79) for c in brown)
        elif 0.205 <= z < 0.235:
            color = cream
        elif 0.49 <= z < 0.595:
            color = brown
        else:
            color = cream
        for x in range(image.width):
            # A faint source-sampled variation keeps the unobserved back matte.
            shade = ((x * 7 + y * 11) % 5) - 2
            base = dark if inner and y > 20 else color
            px[x, y] = tuple(max(0, min(255, c + shade)) for c in base) + (255,)
    return image


def source_uv(point, values, image):
    x, y, z = point
    u = 64 * (x - y) + 64 - values[4]
    v = 224 + 32 * (x + y) - K * z - values[5]
    return (
        min(1, max(0, u / max(1, image.width - 1))),
        min(1, max(0, v / max(1, image.height - 1))),
    )


def radial_uv(theta, z):
    return (theta / math.tau, 1 - z / HEIGHT)


def face_normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    if length < 1e-12:
        raise ValueError("degenerate lathe face")
    return tuple(q / length for q in n)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all four original pottery facings are required")
    cream, brown, dark = palette(source_art)
    if PREFIX + "outer_fill" not in images:
        colors = (cream, brown, dark)
        images[PREFIX + "outer_fill"] = palette_image(colors)
        images[PREFIX + "inner_fill"] = palette_image(colors, inner=True)
    art = opaque_copy(image)
    art_key = PREFIX + name + "_source"
    images[art_key] = art
    outer_key = PREFIX + "outer_fill"
    inner_key = PREFIX + "inner_fill"
    cx, cy = CENTERS[name]
    m = Mesh()
    rings = []
    for radius, source_z in PROFILE:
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
    for row, ((r0, z0), (r1, z1)) in enumerate(zip(PROFILE, PROFILE[1:])):
        outer = row < 22
        inner_surface = row >= 23
        if r0 == 0 and r1 == 0:
            continue
        if r0 == 0 or r1 == 0:
            center_source_z = z0 if r0 == 0 else z1
            center = (cx, cy, (center_source_z - 0.020) * Z_SCALE)
            ring = rings[row + 1] if r0 == 0 else rings[row]
            for i in range(SIDES):
                j = (i + 1) % SIDES
                ps = (
                    [center, ring[j], ring[i]]
                    if r0 == 0
                    else [ring[i], ring[j], center]
                )
                normal = face_normal(ps)
                facing = sum(normal[k] * CAMERA[k] for k in range(3)) > 0
                if outer:
                    mat = art_key if facing else outer_key
                else:
                    mat = art_key if facing else inner_key
                if mat == art_key:
                    uvs = [source_uv(p, values, art) for p in ps]
                else:
                    angles = [i * math.tau / SIDES, j * math.tau / SIDES]
                    uvs = (
                        [
                            (0.5, 1 - center[2] / HEIGHT),
                            radial_uv(angles[1], ring[j][2]),
                            radial_uv(angles[0], ring[i][2]),
                        ]
                        if r0 == 0
                        else [
                            radial_uv(angles[0], ring[i][2]),
                            radial_uv(angles[1], ring[j][2]),
                            (0.5, 1 - center[2] / HEIGHT),
                        ]
                    )
                m.face(ps, mat, uvs)
            continue
        for i in range(SIDES):
            j = (i + 1) % SIDES
            ps = [rings[row][i], rings[row][j], rings[row + 1][j], rings[row + 1][i]]
            normal = face_normal(ps)
            facing = sum(normal[k] * CAMERA[k] for k in range(3)) > 0
            mat = art_key if facing else (inner_key if inner_surface else outer_key)
            if mat == art_key:
                uvs = [source_uv(p, values, art) for p in ps]
            else:
                uvs = [
                    radial_uv(i * math.tau / SIDES, ps[0][2]),
                    radial_uv(j * math.tau / SIDES, ps[1][2]),
                    radial_uv(j * math.tau / SIDES, ps[2][2]),
                    radial_uv(i * math.tau / SIDES, ps[3][2]),
                ]
            m.face(ps, mat, uvs)
    m.smooth({art_key, outer_key, inner_key})
    return (
        m,
        "Hollow lathed ceramic urn with rounded foot/belly, source-matched brown shoulder band, flared annular rim, and closed inner cavity floor.",
    )
