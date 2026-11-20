"""Source-shaped freestanding turned-wood coat stand."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd6_96"
PREFIX = "police_station_coat_hanger_"


def _texture(images, source):
    key = PREFIX + "source_wood"
    if key not in images:
        pixels = sorted(
            p[:3]
            for p in source.convert("RGBA").getdata()
            if p[3] >= 230 and p[0] > p[1] * 1.15 and p[1] > p[2] * 1.15
        )
        if not pixels:
            raise ValueError("Source has no usable wood pixels")
        color = pixels[len(pixels) // 2]
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    for suffix, predicate in (
        ("shadow", lambda p: sum(p) < 200),
        ("highlight", lambda p: sum(p) > 280),
    ):
        material = PREFIX + suffix
        if material not in images:
            colors = sorted(
                p[:3]
                for p in source.convert("RGBA").getdata()
                if p[3] >= 230
                and p[0] > p[1] * 1.15
                and p[1] > p[2] * 1.15
                and predicate(p)
            )
            if colors:
                images[material] = Image.new(
                    "RGBA", (8, 8), colors[len(colors) // 2] + (255,)
                )
            else:
                images[material] = images[key].copy()
    return key, PREFIX + "shadow", PREFIX + "highlight"


def _face(mesh, points, material, uv=None):
    if uv is None:
        uv = (
            [(0, 0), (1, 0), (1, 1), (0, 1)]
            if len(points) == 4
            else [
                (
                    0.5 + 0.48 * math.cos(i * math.tau / len(points)),
                    0.5 + 0.48 * math.sin(i * math.tau / len(points)),
                )
                for i in range(len(points))
            ]
        )
    mesh.face(points, material, uv)


def _lathe(mesh, profile, material, sides=16):
    """Closed surface of revolution; profile is (z,r) from bottom to top."""
    rings = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for z, r in profile
    ]
    _face(mesh, list(reversed(rings[0])), material)
    for row in range(len(rings) - 1):
        low, high = rings[row], rings[row + 1]
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [low[i], low[j], high[j], high[i]], material)
    _face(mesh, rings[-1], material)


def _ellipsoid(mesh, center, radii, material, sides=12, rings=6):
    cx, cy, cz = center
    rx, ry, rz = radii
    levels = []
    for ri in range(1, rings):
        phi = -math.pi / 2 + math.pi * ri / rings
        levels.append(
            [
                (
                    cx + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                    cy + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                    cz + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    bottom, top = (cx, cy, cz - rz), (cx, cy, cz + rz)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [bottom, levels[0][j], levels[0][i]], material, [(0.5, 0.5)] * 3)
        _face(mesh, [levels[-1][i], levels[-1][j], top], material, [(0.5, 0.5)] * 3)
    for lo, hi in zip(levels, levels[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [lo[i], lo[j], hi[j], hi[i]], material)


def _swept_tube(mesh, points, radii, material, sides=8):
    rings = []
    for k, point in enumerate(points):
        if k == 0:
            tangent = [points[1][i] - point[i] for i in range(3)]
        elif k == len(points) - 1:
            tangent = [point[i] - points[k - 1][i] for i in range(3)]
        else:
            tangent = [points[k + 1][i] - points[k - 1][i] for i in range(3)]
        mag = math.sqrt(sum(x * x for x in tangent))
        tangent = [x / mag for x in tangent]
        ref = (0, 0, 1) if abs(tangent[2]) < 0.9 else (0, 1, 0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        mag = math.sqrt(sum(x * x for x in u))
        u = tuple(x / mag for x in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rings.append(
            [
                (
                    point[0]
                    + radii[k]
                    * (
                        u[0] * math.cos(i * math.tau / sides)
                        + v[0] * math.sin(i * math.tau / sides)
                    ),
                    point[1]
                    + radii[k]
                    * (
                        u[1] * math.cos(i * math.tau / sides)
                        + v[1] * math.sin(i * math.tau / sides)
                    ),
                    point[2]
                    + radii[k]
                    * (
                        u[2] * math.cos(i * math.tau / sides)
                        + v[2] * math.sin(i * math.tau / sides)
                    ),
                )
                for i in range(sides)
            ]
        )
    _face(mesh, list(reversed(rings[0])), material)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [lo[i], lo[j], hi[j], hi[i]], material)
    _face(mesh, rings[-1], material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("CustomName") != "coat hanger"
        or props.get("GroupName") != "Police station"
    ):
        raise ValueError("Unexpected coat hanger properties")
    if source_art is None or name not in source_art:
        raise ValueError("Coat stand requires its source art")
    wood, shadow, highlight = _texture(images, source_art[name][1])
    mesh = Mesh()
    # Broad, low turned foot with a dark edge bead; the bottom lies exactly on floor.
    _lathe(
        mesh, [(0.0, 0.248), (0.018, 0.260), (0.034, 0.259), (0.050, 0.247)], shadow, 24
    )
    _lathe(
        mesh,
        [
            (0.025, 0.255),
            (0.035, 0.263),
            (0.060, 0.247),
            (0.080, 0.208),
            (0.100, 0.125),
            (0.125, 0.058),
        ],
        wood,
        24,
    )
    # Turned spindle with several source-visible rings and a small finial.
    _lathe(
        mesh,
        [
            (0.11, 0.073),
            (0.15, 0.056),
            (0.20, 0.042),
            (0.26, 0.031),
            (0.33, 0.029),
            (0.34, 0.032),
            (0.35, 0.029),
            (0.67, 0.028),
            (0.68, 0.031),
            (0.69, 0.028),
            (1.18, 0.027),
            (1.20, 0.036),
            (1.22, 0.029),
            (1.27, 0.033),
            (1.30, 0.027),
            (1.35, 0.040),
            (1.39, 0.031),
            (1.43, 0.026),
            (1.51, 0.022),
            (1.58, 0.030),
            (1.62, 0.022),
            (1.70, 0.022),
            (1.745, 0.008),
        ],
        wood,
        16,
    )
    # Curved wooden hooks rise from a small hub and curl slightly upward at their tips.
    for i in range(6):
        a = math.tau * i / 6 + math.pi / 6
        ca, sa = math.cos(a), math.sin(a)
        path = [
            (0.012 * ca, 0.012 * sa, 1.43),
            (0.050 * ca, 0.050 * sa, 1.49),
            (0.100 * ca, 0.100 * sa, 1.52),
            (0.148 * ca, 0.148 * sa, 1.56),
            (0.174 * ca, 0.174 * sa, 1.62),
            (0.165 * ca, 0.165 * sa, 1.69),
            (0.126 * ca, 0.126 * sa, 1.72),
        ]
        radii = [0.024, 0.022, 0.020, 0.018, 0.016, 0.014, 0.012]
        for segment in range(len(path) - 1):
            mesh.segment(
                path[segment],
                path[segment + 1],
                (radii[segment] + radii[segment + 1]) * 0.5,
                wood,
                8,
            )
        _ellipsoid(mesh, path[0], (0.027, 0.027, 0.027), wood, 10, 4)
        _ellipsoid(mesh, path[-1], (0.015, 0.015, 0.019), wood, 10, 4)
    # Decorative bead and collar immediately below the hook assembly.
    _ellipsoid(mesh, (0, 0, 1.40), (0.043, 0.043, 0.036), highlight, 12, 6)
    _lathe(mesh, [(0.20, 0.044), (0.205, 0.051), (0.218, 0.044)], shadow, 16)
    mesh.faces = [
        ([(x + 0.0234, y, z * 0.985) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    return (
        mesh,
        "Freestanding turned walnut coat stand with weighted round foot, spindle, six curled hooks and finial",
    )
