"""Source-fitted object-space model of Constown's tabletop VHS camcorder."""

from __future__ import annotations

import math
from PIL import Image
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

PREFIX = "constown_vhs_camera_"
NAMES = {f"pineville_tiles_01_{i}" for i in range(64, 68)}
ROTATION = {"S": 0, "W": 90, "N": 180, "E": 270}
CAMERA = (1.0, 1.0, 0.8164966)


def _mat(images, key, rgb):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return name


def _box(m, bounds, mat):
    x0, x1, y0, y1, z0, z1 = bounds
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    faces = (
        ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)),
        ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
        ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
    )
    start = len(m.faces)
    for f in faces:
        m.face(f, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m._shells = getattr(m, "_shells", []) + [(start, len(m.faces), "box")]


def _body(m, x0, x1, y0, y1, z0, z1, bevel, mat):
    # Closed octagonal-prism camcorder case with real clipped corners.
    b = min(bevel, (x1 - x0) * 0.25, (y1 - y0) * 0.25)
    ring = (
        (x0 + b, y0),
        (x1 - b, y0),
        (x1, y0 + b),
        (x1, y1 - b),
        (x1 - b, y1),
        (x0 + b, y1),
        (x0, y1 - b),
        (x0, y0 + b),
    )
    start = len(m.faces)
    m.face(list(reversed([(x, y, z0) for x, y in ring])), mat)
    m.face([(x, y, z1) for x, y in ring], mat)
    for i in range(8):
        j = (i + 1) % 8
        m.face(
            (
                (ring[i][0], ring[i][1], z0),
                (ring[j][0], ring[j][1], z0),
                (ring[j][0], ring[j][1], z1),
                (ring[i][0], ring[i][1], z1),
            ),
            mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    m._shells = getattr(m, "_shells", []) + [(start, len(m.faces), "body")]


def _cyl_y(m, y0, y1, cx, cz, r, mat, sides=16):
    if y1 < y0:
        y0, y1 = y1, y0
    a = [
        (
            cx + r * math.cos(i * math.tau / sides),
            y0,
            cz + r * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    b = [
        (
            cx + r * math.cos(i * math.tau / sides),
            y1,
            cz + r * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    start = len(m.faces)
    m.face(a, mat)
    m.face(list(reversed(b)), mat)
    for i in range(sides):
        j = (i + 1) % sides
        m.face((a[i], b[i], b[j], a[j]), mat, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m._shells = getattr(m, "_shells", []) + [(start, len(m.faces), "cylinder-y")]


def _ring_y(m, y0, y1, cx, cz, ro, ri, mat, sides=16):
    outer0 = [
        (
            cx + ro * math.cos(i * math.tau / sides),
            y0,
            cz + ro * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            cx + ro * math.cos(i * math.tau / sides),
            y1,
            cz + ro * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            cx + ri * math.cos(i * math.tau / sides),
            y0,
            cz + ri * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            cx + ri * math.cos(i * math.tau / sides),
            y1,
            cz + ri * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    start = len(m.faces)
    for i in range(sides):
        j = (i + 1) % sides
        m.face(
            (outer0[i], outer1[i], outer1[j], outer0[j]),
            mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face(
            (inner0[j], inner1[j], inner1[i], inner0[i]),
            mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
        m.face((outer0[i], outer0[j], inner0[j], inner0[i]), mat)
        m.face((outer1[j], outer1[i], inner1[i], inner1[j]), mat)
    m._shells = getattr(m, "_shells", []) + [(start, len(m.faces), "lens-ring")]


def _tube(m, a, b, r, mat, sides=10):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(x * x for x in axis))
    if length < 1e-9:
        return
    axis = tuple(x / length for x in axis)
    helper = (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0)
    u = (
        axis[1] * helper[2] - axis[2] * helper[1],
        axis[2] * helper[0] - axis[0] * helper[2],
        axis[0] * helper[1] - axis[1] * helper[0],
    )
    ln = math.sqrt(sum(x * x for x in u))
    u = tuple(x / ln for x in u)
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
                    center[k]
                    + r
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    start = len(m.faces)
    m.face(list(reversed(rings[0])), mat)
    m.face(rings[1], mat)
    for i in range(sides):
        j = (i + 1) % sides
        m.face(
            (rings[0][i], rings[0][j], rings[1][j], rings[1][i]),
            mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    m._shells = getattr(m, "_shells", []) + [(start, len(m.faces), "tube")]


def _rotate(m, degrees):
    a = math.radians(degrees)
    c, s = math.cos(a), math.sin(a)
    out = Mesh()
    for f, k, uv in m.faces:
        out.face([(c * x - s * y, s * x + c * y, z) for x, y, z in f], k, uv)
    out._shells = list(getattr(m, "_shells", []))
    return out


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _fit(m, values, image, surface_z):
    alpha = image.getchannel("A").point(lambda v: 255 if v >= 32 else 0)
    bb = alpha.getbbox()
    if bb is None:
        raise ValueError("Source has no visible physical silhouette")
    target = (
        values[4] + bb[0],
        values[5] + bb[1],
        values[4] + bb[2],
        values[5] + bb[3],
    )
    pts = [p for f, _, _ in m.faces for p in f]
    projected = [_project(p) for p in pts]
    sx = (target[2] - target[0]) / (
        max(p[0] for p in projected) - min(p[0] for p in projected)
    )
    # Preserve all physical proportions and round cross-sections with a uniform scale.
    scaled = [(x * sx, y * sx, z * sx + surface_z) for x, y, z in pts]
    pp = [_project(p) for p in scaled]
    du = (target[0] + target[2] - min(p[0] for p in pp) - max(p[0] for p in pp)) / 2
    dv = target[3] - max(p[1] for p in pp)
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    out = Mesh()
    for f, k, uv in m.faces:
        out.face(
            [(x * sx + dx, y * sx + dy, z * sx + surface_z) for x, y, z in f], k, uv
        )
    out._shells = list(getattr(m, "_shells", []))
    return out, target


def _source_texture(images, name, source_art):
    key = PREFIX + "source_" + name
    if key not in images:
        im = source_art[name][1].convert("RGBA")
        pix = im.load()
        w, h = im.size
        seeds = [
            (x, y, pix[x, y][:3])
            for y in range(h)
            for x in range(w)
            if pix[x, y][3] >= 32
        ]
        for y in range(h):
            for x in range(w):
                if pix[x, y][3] == 0:
                    _, _, rgb = min(
                        seeds, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2
                    )
                    pix[x, y] = rgb + (255,)
                else:
                    pix[x, y] = pix[x, y][:3] + (255,)
        images[key] = im
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Constown camera source art is required")
    facing = props.get("Facing")
    if facing not in ROTATION:
        raise ValueError(f"Unknown camera Facing={facing!r}")
    surface_z = 0.87
    body = _mat(images, "body", (44, 47, 48))
    rubber = _mat(images, "rubber", (23, 25, 25))
    metal = _mat(images, "metal", (75, 80, 80))
    silver = _mat(images, "silver", (86, 92, 92))
    glass = _mat(images, "lens", (20, 32, 38))
    yellow = _mat(images, "control", (112, 105, 41))
    dark = _mat(images, "recess", (9, 11, 12))
    m = Mesh()
    # Compact hand-carry VHS housing with flat support base and clipped shell corners.
    _body(m, -0.070, 0.070, -0.140, 0.140, 0, 0.091, 0.016, body)
    # Separate closed sole and panel remain physically joined to the case at actual seams.
    _box(m, (-0.066, 0.066, -0.132, 0.132, 0, 0.010), rubber)
    # Raised closed top deck; the source-painted surface carries printed labels/controls.
    _box(m, (-0.055, 0.055, -0.110, 0.090, 0.087, 0.097), body)
    # Front lens barrel points toward the source-visible front; its glass sits behind a real annular rim.
    _cyl_y(m, 0.130, 0.189, 0, 0.060, 0.034, body, 14)
    _ring_y(m, 0.180, 0.204, 0, 0.060, 0.036, 0.027, silver, 14)
    _cyl_y(m, 0.186, 0.192, 0, 0.060, 0.025, glass, 14)
    # Top carry loop has a real opening and four posts that merge into the deck.
    for x in (-0.047, 0.047):
        for y in (0.065, 0.131):
            _box(m, (x - 0.005, x + 0.005, y - 0.005, y + 0.005, 0.084, 0.115), rubber)
        _box(m, (x - 0.006, x + 0.006, 0.063, 0.133, 0.108, 0.118), rubber)
    for y in (0.065, 0.131):
        _box(m, (-0.047, 0.047, y - 0.004, y + 0.004, 0.109, 0.117), rubber)
    # Source-visible side tape door, raised seam and eject/record controls.
    _box(m, (0.066, 0.073, -0.084, 0.055, 0.021, 0.061), dark)
    _box(m, (0.072, 0.076, -0.078, 0.048, 0.025, 0.057), body)
    _box(m, (0.073, 0.078, -0.064, -0.052, 0.034, 0.045), silver)
    _cyl_y(m, 0.030, 0.043, 0.042, 0.078, 0.009, yellow, 10)
    _box(m, (-0.046, -0.026, -0.098, -0.072, 0.074, 0.079), dark)
    _box(m, (-0.044, -0.028, -0.096, -0.074, 0.077, 0.082), yellow)
    # Small hand strap on the opposite broad side; its loop is anchored at both ends.
    for y in (-0.098, 0.085):
        _box(m, (-0.074, -0.064, y - 0.012, y + 0.012, 0.027, 0.058), metal)
    _tube(m, (-0.071, -0.098, 0.056), (-0.083, -0.088, 0.076), 0.004, rubber, 10)
    _tube(m, (-0.083, -0.088, 0.076), (-0.083, 0.075, 0.076), 0.004, rubber, 10)
    _tube(m, (-0.083, 0.075, 0.076), (-0.071, 0.085, 0.056), 0.004, rubber, 10)

    # These four source crops are pixel-identical; retain their common depicted pose.
    # The source-visible lens is at the screen-right end; orient the long body axis to +X.
    m = _rotate(m, -90)
    m, _ = _fit(m, values, image, surface_z)
    paint_observed_faces(m, name, values, image, images)
    return (
        m,
        "Constown VHS camcorder: closed compact body, raised recessed round lens at the source-right end, supported open carry handle, side cassette controls and grounded tabletop sole; unseen rear finish inferred",
    )
