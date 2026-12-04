"""Two-storey Royale With Cheese sign with a die-cut, painted metal head."""

import math

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from raccoon_seafood_sign1 import area, contours, inside, triangulate
from source_fit import K

NAMES = tuple("location_restaurant_cheese_01_" + str(i) for i in (48, 49, 50))
STOREY = 192 / K
# The concrete base's ground ellipse centres on canvas (63,230).
X, Y = (6 / 32 - 1 / 64) / 2, (6 / 32 + 1 / 64) / 2
JOIN = (230 - 25) / K
RADIUS = 0.066
JOIN_V = 1 - (JOIN - 0.24) / (STOREY + 1.65 - 0.24)


def other_facing(u, v):
    # Registered on the crown, eyes and two cape tips in the opposing source.
    return 1.084 * u + 7.75, 1.085 * v - 1.054 * u + 50.85


def column(mesh, z0, z1, radius, key, top_radius=None, bottom_v=1, top_v=0):
    rings = [
        [
            (
                X + radius * math.cos(j * math.tau / 16),
                Y + radius * math.sin(j * math.tau / 16),
                z,
            )
            for j in range(16)
        ]
        for z, radius in ((z0, radius), (z1, top_radius or radius))
    ]
    lower, upper = rings
    mesh.face(lower[::-1], key)
    mesh.face(upper, key)
    for i in range(16):
        j = (i + 1) % 16

        def u(k):
            return 0.5 + 0.49 * math.sin(k * math.tau / 16 - math.pi / 4)

        mesh.face(
            [lower[i], lower[j], upper[j], upper[i]],
            key,
            [(u(i), bottom_v), (u(j), bottom_v), (u(j), top_v), (u(i), top_v)],
        )


def panel(mesh, name, source_art, images):
    canonical = source_art[NAMES[1]][1]
    alternate = source_art[NAMES[2]][1]
    mask = set()
    for y in range(116):
        for x in range(canonical.width):
            if 47 <= x <= 58 and y >= 81:
                continue
            u, v = other_facing(x, y)
            if (
                0 <= round(u) < alternate.width
                and 0 <= round(v) < alternate.height
                and canonical.getpixel((x, y))[3] >= 128
                and alternate.getpixel((round(u), round(v)))[3] >= 128
            ):
                mask.add((x, y))
    loops = contours(mask)
    outer = max(loops, key=area)
    holes = [p for p in loops if area(p) < -3 and inside(p[0], outer)]
    points, triangles = triangulate(outer, holes)
    west = name == NAMES[2]
    values, source = source_art[name]
    field = source.crop((0, 0, source.width, 118))
    seeds = [
        (x, y)
        for y in range(field.height)
        for x in range(field.width)
        if field.getpixel((x, y))[3] >= 128
    ]
    field.putdata(
        [field.getpixel(p)[:3] + (255,) for p in nearest_pixels(seeds, *field.size)]
    )
    key = name + "_mascot"
    images[key] = field

    def local(point):
        return other_facing(*point) if west else point

    def position(point):
        u, v = local(point)
        d = (u + values[4] - 64) / 64
        x, y = (X + 0.077, X + 0.077 - d) if west else (Y + 0.077 + d, Y + 0.077)
        return x, y, (224 + 32 * (x + y) - v - values[5]) / K

    front = [position(p) for p in points]
    thick = 0.145

    def rear(p):
        x, y, z = p
        return (x - thick, y, z) if west else (x, y - thick, z)

    back = [rear(p) for p in front]

    def uv(i):
        u, v = local(points[i])
        return (
            min(1, max(0, (u - 0.5) / (field.width - 1))),
            min(1, max(0, (v - 0.5) / (field.height - 1))),
        )

    for tri in triangles:
        mesh.face([front[i] for i in tri], key, [uv(i) for i in tri])
        mesh.face([back[i] for i in reversed(tri)], key, [uv(i) for i in reversed(tri)])
    edge = name + "_edge"
    images[edge] = (
        source.crop((85, 64, 88, 68) if not west else (77, 14, 80, 17))
        .convert("RGB")
        .convert("RGBA")
    )
    for loop in [outer, *holes]:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            p, q = position(a), position(b)
            mesh.face([q, p, rear(p), rear(q)], edge)


def make(owner, name, props, values, image, images, source_art):
    mesh = Mesh()
    lower = source_art[NAMES[0]][1]
    shaft = "royale_sign_enamel"
    images[shaft] = lower.crop((7, 30, 15, 164)).convert("RGB").convert("RGBA")
    if name == NAMES[0]:
        stone = "royale_sign_concrete"
        images[stone] = lower.crop((4, 197, 19, 207)).convert("RGB").convert("RGBA")
        column(mesh, 0, 0.25, 0.126, stone)
        column(mesh, 0.24, JOIN, 0.09, shaft, RADIUS, top_v=JOIN_V)
        return (
            mesh,
            "Cast concrete foot and painted steel pole joining the upper sign one storey above",
        )
    column(mesh, JOIN - STOREY, 1.65, RADIUS, shaft, bottom_v=JOIN_V)
    panel(mesh, name, source_art, images)
    return (
        mesh,
        "Crowned burger mascot with a double-sided die-cut face, oxide-red case and matching upper pole",
    )
