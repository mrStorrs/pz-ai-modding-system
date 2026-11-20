"""Reference-shaped Constown42 round pedestal table."""

import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
TOOLS = ROOT / ".tools/pz-model-packs"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

PIXEL_Z = 78.383666
SURFACE_HEIGHT = 36 * 2 / 96 / 0.8164966666666666
PREFIX = "constown_round_table_"


def _source_finish(images, image):
    key = PREFIX + "source_finish"
    if key not in images:
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (68, 68, 66, 255))
        background.alpha_composite(rgba)
        background.putalpha(255)
        images[key] = background
    return key


def _uv(p):
    x, y, z = p
    u = (64 + 64 * (x - y) - 5) / 106
    v = (224 + 32 * (x + y) - PIXEL_Z * z - 133) / 115
    return (min(1, max(0, u)), min(1, max(0, v)))


def _face(mesh, points, mat):
    mesh.face(points, mat, [_uv(p) for p in points])


def _disk_volume(mesh, x, y, z0, z1, radius, mat, sides=64):
    bottom = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    top = [(px, py, z1) for px, py, _ in bottom]
    _face(mesh, list(reversed(bottom)), mat)
    _face(mesh, top, mat)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [bottom[i], bottom[j], top[j], top[i]], mat)


def _vertical_frustum(mesh, x, y, z0, r0, z1, r1, mat, sides=24):
    low = [
        (
            x + r0 * math.cos(i * math.tau / sides),
            y + r0 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [
        (
            x + r1 * math.cos(i * math.tau / sides),
            y + r1 * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    _face(mesh, low[::-1], mat)
    _face(mesh, high, mat)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [low[i], low[j], high[j], high[i]], mat)


def _cylinder(mesh, a, b, radius, mat, sides=12):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ulen = math.sqrt(sum(q * q for q in u))
    u = [q / ulen for q in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for center in (a, b):
        rings.append(
            [
                tuple(
                    center[j]
                    + radius
                    * (
                        u[j] * math.cos(i * math.tau / sides)
                        + v[j] * math.sin(i * math.tau / sides)
                    )
                    for j in range(3)
                )
                for i in range(sides)
            ]
        )
    lo, hi = rings
    _face(mesh, lo[::-1], mat)
    _face(mesh, hi, mat)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [lo[i], lo[j], hi[j], hi[i]], mat)


def _loft_support(mesh, centers, radii, mat, sides=12):
    rings = []
    for i, center in enumerate(centers):
        before = centers[max(0, i - 1)]
        after = centers[min(len(centers) - 1, i + 1)]
        tangent = [after[j] - before[j] for j in range(3)]
        length = math.sqrt(sum(q * q for q in tangent))
        tangent = [q / length for q in tangent]
        ref = (1.0, 0.0, 0.0) if abs(tangent[0]) < 0.8 else (0.0, 1.0, 0.0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ulen = math.sqrt(sum(q * q for q in u))
        u = [q / ulen for q in u]
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rings.append(
            [
                tuple(
                    center[j]
                    + radii[i]
                    * (
                        u[j] * math.cos(k * math.tau / sides)
                        + v[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    _face(mesh, rings[0][::-1], mat)
    _face(mesh, rings[-1], mat)
    for row, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [low[i], low[j], high[j], high[i]], mat)


def _foot(mesh, center, radial, mat):
    cx, cy = center
    dx, dy = radial
    length = math.hypot(dx, dy)
    dx, dy = dx / length, dy / length
    # Low oval shoe: a real flat floor-bearing face and rounded upper perimeter.
    half = 0.060
    width = 0.040
    perp = (-dy, dx)
    rings = []
    for z, scale in ((0.0, 0.78), (0.031, 1.0)):
        ring = []
        for i in range(16):
            ang = i * math.tau / 16
            along = half * math.cos(ang) * scale
            across = width * math.sin(ang) * scale
            ring.append(
                (
                    cx + dx * along + perp[0] * across,
                    cy + dy * along + perp[1] * across,
                    z,
                )
            )
        rings.append(ring)
    bottom, top = rings
    _face(mesh, bottom[::-1], mat)
    _face(mesh, top, mat)
    for i in range(16):
        j = (i + 1) % 16
        _face(mesh, [bottom[i], bottom[j], top[j], top[i]], mat)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name != "pineville_tiles_02_4":
        return None
    mat = _source_finish(images, image)
    m = Mesh()
    # The source top is an approximately 80 cm circular light-wood disk.
    cx, cy = -0.0508, 0.0195
    z_top = SURFACE_HEIGHT
    _disk_volume(m, cx, cy, z_top - 0.012, z_top, 0.39, mat, 64)

    # Slim central pedestal and the asymmetrically projected three-foot base.
    # Foot centers are inverted from the three observed source contact patches.
    _vertical_frustum(m, cx, cy, 0.045, 0.072, 0.19, 0.034, mat)
    _cylinder(m, (cx, cy, 0.115), (cx, cy, z_top - 0.006), 0.034, mat, 16)
    for end in ((-0.027, 0.286), (0.231, 0.028), (0.272, 0.350)):
        dx, dy = end[0] - cx, end[1] - cy
        length = math.hypot(dx, dy)
        dx, dy = dx / length, dy / length
        path = [
            (cx + 0.052 * dx, cy + 0.052 * dy, 0.113),
            (cx + 0.15 * dx, cy + 0.15 * dy, 0.075),
            (end[0] - 0.038 * dx, end[1] - 0.038 * dy, 0.027),
        ]
        _loft_support(m, path, (0.034, 0.030, 0.025), mat, 12)
        _foot(m, end, (dx, dy), mat)
    m.smooth({mat})
    return (
        m,
        "round 64-sided tabletop, central pedestal and three splayed floor-bearing feet",
    )
