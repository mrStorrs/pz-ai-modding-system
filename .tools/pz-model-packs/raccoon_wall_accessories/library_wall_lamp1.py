"""Source-fitted finite library wall lamp with a supported open glass shade."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd6_{i}" for i in range(8, 12)}
PREFIX = "library_wall_lamp1_"
K = 78.383666
EXPECTED = {
    "shisan_rpd6_8": ("S", "attachedN"),
    "shisan_rpd6_9": ("E", "attachedW"),
    "shisan_rpd6_10": ("N", "attachedS"),
    "shisan_rpd6_11": ("W", "attachedE"),
}


def _materials(images, art):
    names = ("wood", "woodlight", "wooddark", "glass", "glassshade", "socket")
    if all(PREFIX + n in images for n in names):
        return
    samples = {"wood": [], "glass": []}
    for name in sorted(NAMES):
        src = art[name][1]
        for r, g, b, a in src.getdata():
            if a > 180 and r > g * 1.13 and g > b * 1.12 and r < 130:
                samples["wood"].append((r, g, b))
            if a > 180 and min(r, g, b) > 175 and max(r, g, b) - min(r, g, b) < 65:
                samples["glass"].append((r, g, b))
    if not samples["wood"] or not samples["glass"]:
        raise ValueError("Could not sample the source wood/glass finishes")
    wood = tuple(
        sum(p[i] for p in samples["wood"]) // len(samples["wood"]) for i in range(3)
    )
    glass = tuple(
        sum(p[i] for p in samples["glass"]) // len(samples["glass"]) for i in range(3)
    )
    colors = {
        "wood": wood,
        "woodlight": tuple(min(255, round(c * 1.22)) for c in wood),
        "wooddark": tuple(round(c * 0.52) for c in wood),
        "glass": glass,
        "glassshade": tuple(min(255, round(c * 0.95)) for c in glass),
        "socket": (70, 57, 44),
    }
    for name, rgb in colors.items():
        images[PREFIX + name] = Image.new("RGBA", (8, 8), rgb + (255,))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _face(m, points, material, uv=None, expected=None):
    if (
        expected is not None
        and _dot(
            _cross(_sub(points[1], points[0]), _sub(points[2], points[0])), expected
        )
        < 0
    ):
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    m.face(points, material, uv)


def _tube(m, a, b, radius, material, sides=10):
    axis = _sub(b, a)
    length = math.sqrt(_dot(axis, axis))
    axis = tuple(v / length for v in axis)
    ref = (1, 0, 0) if abs(axis[0]) < 0.9 else (0, 0, 1)
    u = _cross(axis, ref)
    scale = math.sqrt(_dot(u, u))
    u = tuple(v / scale for v in u)
    v = _cross(axis, u)
    rows = []
    for p in (a, b):
        rows.append(
            [
                tuple(
                    p[j]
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
    _face(m, rows[0][::-1], material, expected=tuple(-x for x in axis))
    _face(m, rows[1], material, expected=axis)
    for i in range(sides):
        j = (i + 1) % sides
        _face(m, [rows[0][i], rows[0][j], rows[1][j], rows[1][i]], material)


def _lathe_open_cup(m, x, y, z, material, inner, sides=16):
    """Closed-bottom hollow shade with an open mouth and annular glass rim."""
    profile = [
        (0.038, 0),
        (0.050, 0.012),
        (0.073, 0.070),
        (0.110, 0.153),
        (0.134, 0.211),
        (0.137, 0.225),
        (0.124, 0.225),
        (0.116, 0.209),
        (0.095, 0.153),
        (0.061, 0.070),
        (0.040, 0.020),
        (0.030, 0.014),
    ]
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z + h,
            )
            for i in range(sides)
        ]
        for r, h in profile
    ]
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        key = material if index < 7 else inner
        for i in range(sides):
            j = (i + 1) % sides
            _face(m, [a[i], a[j], b[j], b[i]], key)
    # Close the lower shell around its small socket opening.
    a, b = rings[-1], rings[0]
    for i in range(sides):
        j = (i + 1) % sides
        _face(m, [a[i], a[j], b[j], b[i]], material)


def _canonical(images):
    wood, light, dark = (PREFIX + k for k in ("wood", "woodlight", "wooddark"))
    glass, shade, socket = (PREFIX + k for k in ("glass", "glassshade", "socket"))
    m = Mesh()
    # The oval wooden escutcheon meets the north wall at its rear-most point y=-.5.
    cx, cz = -0.5, 1.64
    m.box(cx - 0.052, cx + 0.052, -0.5, -0.466, cz - 0.088, cz + 0.088, wood)
    m.ellipsoid(cx, -0.463, cz, 0.115, 0.035, 0.164, wood, 16, 6)
    # Carved inner boss and a narrow raised bead make the visible backing relief.
    m.ellipsoid(cx, -0.435, cz, 0.077, 0.012, 0.116, light, 16, 6)
    for r_x, r_z, y, tube_r, mat in (
        (0.089, 0.133, -0.442, 0.008, dark),
        (0.078, 0.119, -0.420, 0.006, light),
    ):
        n = 18
        for i in range(n):
            a0 = i * math.tau / n
            a1 = (i + 1) * math.tau / n
            _tube(
                m,
                (cx + r_x * math.cos(a0), y, cz + r_z * math.sin(a0)),
                (cx + r_x * math.cos(a1), y, cz + r_z * math.sin(a1)),
                tube_r,
                mat,
                6,
            )
    # Arm and short yoke form a continuous support from the wall boss to the shade socket.
    path = [
        (cx, -0.438, 1.57),
        (cx, -0.410, 1.51),
        (cx, -0.352, 1.49),
        (cx, -0.284, 1.52),
    ]
    for a, b in zip(path, path[1:]):
        _tube(m, a, b, 0.018, wood, 10)
    _tube(m, (cx, -0.352, 1.49), (cx, -0.320, 1.425), 0.014, wood, 10)
    m.ellipsoid(cx, -0.320, 1.418, 0.024, 0.024, 0.032, light, 12, 6)
    m.ellipsoid(cx, -0.276, 1.53, 0.045, 0.036, 0.034, dark, 12, 6)
    # Hollow upward-facing frosted glass shade; its lip is supported by the socket collar.
    _lathe_open_cup(m, cx, -0.275, 1.535, glass, shade)
    # A shallow frosted diffuser is recessed below the open lip, matching the source's bright center.
    m.ellipsoid(cx, -0.275, 1.724, 0.129, 0.129, 0.012, glass, 16, 6)
    # Small metal/wood socket stem is physically joined to both the arm yoke and shade base.
    _tube(m, (cx, -0.278, 1.505), (cx, -0.278, 1.553), 0.027, socket, 12)
    return m


def _fit_shape(mesh):
    """Expand only around the real wall-plane pivot so the back remains mounted."""
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face(
            [
                (
                    -0.5 + (x + 0.5) * 1.12,
                    -0.5 + (y + 0.5) * 1.12,
                    1.64 + (z - 1.64) * 1.03,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original wall-lamp views are required")
    facing, attachment = EXPECTED[name]
    if (
        props.get("Facing") != facing
        or attachment not in props
        or props.get("MoveType") != "WallObject"
    ):
        raise ValueError("Wall-lamp facing/attachment metadata changed for " + name)
    _materials(images, source_art)
    m = _fit_shape(_canonical(images))
    # Facing-specific anchor corrections retain exact wall contact while matching each source canvas.
    if facing == "S":
        m = m.transformed(dx=-0.01, dz=0.11)
    elif facing == "E":
        m = m.transformed(degrees=-90, dy=-0.36, dz=0.11)
    elif facing == "N":
        m = m.transformed(degrees=180, dx=0.02, dz=0.445)
    elif facing == "W":
        m = m.transformed(degrees=90, dy=0.37, dz=0.455)
    return (
        m,
        "Source-shaped walnut wall sconce with exact wall-plane escutcheon, connected curved support, socket and hollow flared frosted shade",
    )
