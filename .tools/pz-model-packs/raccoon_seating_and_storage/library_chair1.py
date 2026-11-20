"""Source-fitted Library Chair1 with rounded upholstery and joinery."""

import math
import random
import statistics

from PIL import Image

from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_rpd6_{i}" for i in range(40, 44)}
PREFIX = "library_chair1_"
FACING = {
    "shisan_rpd6_40": "S",
    "shisan_rpd6_41": "E",
    "shisan_rpd6_42": "N",
    "shisan_rpd6_43": "W",
}
ROTATION = {"S": 0, "E": 90, "N": 180, "W": 270}
ANCHOR_X = {"S": 0.22, "E": 0.24, "N": 0.25, "W": 0.19}


def _sampled(images, source_art, facing, name, predicate, fallback):
    key = PREFIX + facing + "_" + name
    if key in images:
        return key
    source = next(source_art[n][1] for n in NAMES if FACING[n] == facing)
    samples = [p for p in source.getdata() if p[3] >= 128 and predicate(p)]
    if not samples:
        samples = [fallback + (255,)]
    color = tuple(
        int(statistics.median(p[channel] for p in samples)) for channel in range(3)
    )
    rng = random.Random(key)
    texture = Image.new("RGBA", (32, 32))
    out = texture.load()
    for y in range(32):
        row = rng.randrange(-2, 3)
        for x in range(32):
            delta = row + rng.randrange(-1, 2)
            out[x, y] = (
                max(0, min(255, color[0] + delta)),
                max(0, min(255, color[1] + delta)),
                max(0, min(255, color[2] + delta)),
                255,
            )
    images[key] = texture
    return key


def _ring(x, y, hx, hy, cut, z):
    return [
        (x - hx + cut, y - hy, z),
        (x + hx - cut, y - hy, z),
        (x + hx, y - hy + cut, z),
        (x + hx, y + hy - cut, z),
        (x + hx - cut, y + hy, z),
        (x - hx + cut, y + hy, z),
        (x - hx, y + hy - cut, z),
        (x - hx, y - hy + cut, z),
    ]


def _loft(mesh, rings, material):
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _post(mesh, x, y, material, height=0.47, width=0.055):
    rings = [
        _ring(x, y, width * 0.44, width * 0.44, width * 0.12, 0.008),
        _ring(x, y, width * 0.50, width * 0.50, width * 0.13, 0.065),
        _ring(x, y, width * 0.44, width * 0.44, width * 0.12, height),
    ]
    _loft(mesh, rings, material)


def _swept_rail(mesh, path, rx, rz, material, sides=10):
    rows = []
    for i, point in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        tangent = [after[j] - before[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = [v / length for v in tangent]
        reference = (1, 0, 0)
        u = (
            tangent[1] * reference[2] - tangent[2] * reference[1],
            tangent[2] * reference[0] - tangent[0] * reference[2],
            tangent[0] * reference[1] - tangent[1] * reference[0],
        )
        length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    point[j]
                    + rx * math.cos(k * math.tau / sides) * u[j]
                    + rz * math.sin(k * math.tau / sides) * v[j]
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _cushion(mesh, material):
    rings = [
        _ring(0, -0.015, 0.263, 0.226, 0.052, 0.430),
        _ring(0, -0.015, 0.278, 0.239, 0.060, 0.452),
        _ring(0, -0.015, 0.267, 0.229, 0.058, 0.515),
        _ring(0, -0.015, 0.228, 0.194, 0.052, 0.548),
    ]
    _loft(mesh, rings, material)


def _extrude_yz(mesh, x0, x1, profile, material):
    mesh.face([(x0, y, z) for y, z in profile[::-1]], material)
    mesh.face([(x1, y, z) for y, z in profile], material)
    for i, (y, z) in enumerate(profile):
        ny, nz = profile[(i + 1) % len(profile)]
        mesh.face([(x0, y, z), (x0, ny, nz), (x1, ny, nz), (x1, y, z)], material)


def _extrude_xz(mesh, y0, y1, profile, material):
    mesh.face([(x, y0, z) for x, z in profile], material)
    mesh.face([(x, y1, z) for x, z in profile[::-1]], material)
    for i, (x, z) in enumerate(profile):
        nx, nz = profile[(i + 1) % len(profile)]
        mesh.face([(x, y0, z), (x, y1, z), (nx, y1, nz), (nx, y0, nz)], material)


def _rear_board(mesh, x0, x1, z0, z1, wood, shadow):
    y0, y1 = 0.217, 0.237
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    mesh.face((a, d, c, b), wood)
    mesh.face((e, f, g, h), wood)
    mesh.face((a, b, f, e), wood)
    mesh.face((d, h, g, c), shadow)
    mesh.face((a, e, h, d), wood)
    mesh.face((b, c, g, f), wood)


def _chair(images, source_art, facing):
    def palette(name, predicate, fallback):
        return _sampled(images, source_art, facing, name, predicate, fallback)

    wood = palette(
        "wood",
        lambda p: (
            80 < p[0] < 165 and p[1] < 82 and p[0] > p[1] * 1.32 and p[1] > p[2] * 0.94
        ),
        (88, 48, 29),
    )
    cushion = palette(
        "upholstery",
        lambda p: (
            p[0] > 110 and p[1] > 70 and p[0] > p[1] * 1.18 and p[1] > p[2] * 1.35
        ),
        (156, 117, 48),
    )
    seam = palette(
        "stitch",
        lambda p: (
            p[0] > 110 and p[1] > 70 and p[0] > p[1] * 1.18 and p[1] > p[2] * 1.35
        ),
        (122, 91, 43),
    )
    shadow = palette(
        "back_shadow",
        lambda p: p[0] < 48 and p[1] < 31 and p[2] < 24,
        (27, 15, 10),
    )
    stitch_image = images[seam]
    for py in range(stitch_image.height):
        for px in range(stitch_image.width):
            r, g, b, a = stitch_image.getpixel((px, py))
            stitch_image.putpixel(
                (px, py), (int(r * 0.72), int(g * 0.72), int(b * 0.72), a)
            )
    mesh = Mesh()

    # Four splayed feet, with back uprights continuing into the curved chair back.
    for x in (-0.235, 0.235):
        _post(mesh, x, -0.222, wood, 0.700, 0.048)
        mesh.box(x - 0.021, x + 0.021, -0.245, -0.199, 0, 0.034, wood)
        rings = [
            _ring(x, 0.207, 0.030, 0.032, 0.010, 0.0),
            _ring(x, 0.212, 0.034, 0.034, 0.011, 0.43),
            _ring(x, 0.255, 0.031, 0.032, 0.010, 0.70),
            _ring(x, 0.298, 0.030, 0.030, 0.010, 0.955),
        ]
        _loft(mesh, rings, wood)

    # Side rails and front/rear aprons support the padded seat without closing its underside.
    mesh.box(-0.214, 0.214, -0.232, -0.196, 0.365, 0.438, wood)
    mesh.box(-0.214, 0.214, 0.185, 0.213, 0.365, 0.438, wood)
    for x0, x1 in ((-0.230, -0.204), (0.204, 0.230)):
        mesh.box(x0, x1, -0.197, 0.186, 0.367, 0.430, wood)

    _cushion(mesh, cushion)
    # Subtle piping follows the padded front and sides, stopping at the rear frame.
    for y in (-0.245, 0.205):
        mesh.segment((-0.205, y, 0.493), (0.205, y, 0.493), 0.004, seam, 8)
    for x in (-0.263, 0.263):
        mesh.segment((x, -0.195, 0.493), (x, 0.165, 0.493), 0.004, seam, 8)

    # Sculpted arm supports meet front legs and rear uprights; swept rails have closed caps.
    for side in (-1, 1):
        x = side * 0.235
        _swept_rail(
            mesh,
            [
                (x, -0.220, 0.645),
                (x, -0.125, 0.678),
                (x, 0.005, 0.688),
                (x, 0.125, 0.675),
                (x, 0.205, 0.663),
            ],
            0.027,
            0.021,
            wood,
        )

    # Lower cross rail, five open-backed slats, and an arched crest rail.
    lower = [(0.248, 0.555), (0.283, 0.555), (0.283, 0.590), (0.248, 0.590)]
    _extrude_yz(mesh, -0.226, 0.226, lower, wood)
    for x in (-0.180, -0.090, 0.0, 0.090, 0.180):
        _extrude_yz(
            mesh,
            x - 0.019,
            x + 0.019,
            [(0.248, 0.580), (0.273, 0.850), (0.273, 0.896), (0.248, 0.600)],
            wood,
        )
    crest = [
        (-0.274, 0.870),
        (0.274, 0.870),
        (0.274, 0.914),
        (0.250, 0.949),
        (0.180, 0.963),
        (0.090, 0.975),
        (0.000, 0.979),
        (-0.090, 0.975),
        (-0.180, 0.963),
        (-0.250, 0.949),
        (-0.274, 0.914),
    ]
    _extrude_xz(mesh, 0.215, 0.275, crest, wood)
    # Fitted rear boards create the solid, vertically lined back shown in reverse-facing art.
    if facing != "E":
        visible_back = wood if facing == "W" else shadow
        for x0, x1 in (
            (-0.247, -0.152),
            (-0.147, -0.052),
            (-0.047, 0.047),
            (0.052, 0.147),
            (0.152, 0.247),
        ):
            _rear_board(mesh, x0, x1, 0.570, 0.918, wood, visible_back)
    mesh.smooth({wood})
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= set(source_art):
        raise ValueError("Library Chair1 requires all four source facings")
    facing = props.get("Facing")
    if facing != FACING[name]:
        raise ValueError(f"Source facing mismatch for {name}: {facing}")
    degrees = ROTATION[facing]
    mesh = _chair(images, source_art, facing).transformed(
        scale=0.94, dx=ANCHOR_X[facing]
    )
    mesh = partition(mesh.transformed(degrees), props)
    return (
        mesh,
        "Rounded wooden library armchair with a padded ochre seat, open slatted back and four grounded legs",
    )
