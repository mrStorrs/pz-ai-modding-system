"""Source-projected stone statue built from finite rounded sculptural volumes."""

import math

from PIL import Image

from model_geometry import Mesh

NAME = "shisan_rpd7_68"
PREFIX = "back_room_sculpture1_"
CAMERA = (0.612372436, 0.612372436, 0.5)
K = 78.383666
CENTER = (0.40, 0.40)


def _mat(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), tuple(rgb) + (255,))
    return key


def _source(images, source_art):
    key = PREFIX + "source_surface"
    if key not in images:
        values, art = source_art[NAME]
        colors = [
            p[:3]
            for p in art.getdata()
            if p[3] > 180 and p[0] > 95 and p[1] > 95 and p[2] > 90
        ]
        if not colors:
            raise ValueError("Sculpture source contains no opaque stone pixels")
        colors.sort(key=lambda p: sum(p))
        stone = colors[len(colors) // 2]
        canvas = Image.new("RGBA", (128, 256), stone + (255,))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _normal(points):
    return _cross(
        tuple(points[1][i] - points[0][i] for i in range(3)),
        tuple(points[2][i] - points[0][i] for i in range(3)),
    )


def _loft(mesh, profiles, material, folds=0.0, sides=16):
    rings = []
    for level, cx, cy, rx, ry in profiles:
        ring = []
        for i in range(sides):
            theta = i * math.tau / sides
            wobble = folds * math.cos(6 * theta + level * 2.7) if folds else 0.0
            ring.append(
                (
                    cx + (rx + wobble) * math.cos(theta),
                    cy + (ry + wobble * 0.65) * math.sin(theta),
                    level,
                )
            )
        rings.append(ring)
    for cap_index, ring in ((0, rings[0]), (-1, rings[-1])):
        center = tuple(sum(point[axis] for point in ring) / sides for axis in range(3))
        for i in range(sides):
            j = (i + 1) % sides
            tri = (
                [center, ring[j], ring[i]]
                if cap_index == 0
                else [center, ring[i], ring[j]]
            )
            mesh.face(tri, material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _chamfered_base(mesh, cx, cy, rx, ry, z0, z1, bevel, material):
    outline = [
        (cx - rx + bevel, cy - ry),
        (cx + rx - bevel, cy - ry),
        (cx + rx, cy - ry + bevel),
        (cx + rx, cy + ry - bevel),
        (cx + rx - bevel, cy + ry),
        (cx - rx + bevel, cy + ry),
        (cx - rx, cy + ry - bevel),
        (cx - rx, cy - ry + bevel),
    ]
    lower = [(x, y, z0) for x, y in outline]
    upper = [(x, y, z1) for x, y in outline]
    mesh.face(lower[::-1], material)
    mesh.face(upper, material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def _tube(mesh, path, material, sides=10):
    rows = []
    for index, (point, radius) in enumerate(path):
        before = path[max(index - 1, 0)][0]
        after = path[min(index + 1, len(path) - 1)][0]
        axis = tuple(after[i] - before[i] for i in range(3))
        length = math.sqrt(_dot(axis, axis))
        if length < 1e-9:
            raise ValueError("Sculpture limb has a zero-length segment")
        axis = tuple(v / length for v in axis)
        reference = (0, 0, 1) if abs(axis[2]) < 0.82 else (1, 0, 0)
        u = _cross(axis, reference)
        ulen = math.sqrt(_dot(u, u))
        u = tuple(v / ulen for v in u)
        v = _cross(axis, u)
        rows.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    mesh.face(rows[0][::-1], material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([lower[j], lower[k], upper[k], upper[j]], material)


def _torus_xz(mesh, cx, cy, cz, rx, rz, tube, material, sides=24, rings=8):
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        row = []
        for j in range(rings):
            phi = j * math.tau / rings
            radial = math.cos(phi)
            row.append(
                (
                    cx + (rx + tube * radial) * math.cos(theta),
                    cy + tube * math.sin(phi),
                    cz + (rz + tube * radial) * math.sin(theta),
                )
            )
        rows.append(row)
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            mesh.face([rows[i][nj], rows[ni][nj], rows[ni][j], rows[i][j]], material)


def _fold(mesh, path, material, radius=0.008):
    _tube(mesh, [(point, radius) for point in path], material, 6)


def _statue(images, source_art):
    source = _source(images, source_art)
    marble = _mat(images, "stone_side", (137, 138, 132))
    marble_light = _mat(images, "stone_highlight", (172, 172, 165))
    base = _mat(images, "plinth_olive", (83, 83, 64))
    base_edge = _mat(images, "plinth_edge", (59, 61, 48))
    basket = _mat(images, "wreath_brown", (74, 39, 23))
    _mat(images, "wreath_shadow", (39, 22, 15))
    m = Mesh()
    cx, cy = CENTER

    # The beveled stone plinth bears the statue directly on the floor.
    _chamfered_base(m, cx, cy, 0.250, 0.180, 0.0, 0.165, 0.026, base_edge)
    _chamfered_base(m, cx, cy, 0.231, 0.163, 0.165, 0.205, 0.020, base)
    _chamfered_base(m, cx, cy, 0.216, 0.150, 0.205, 0.221, 0.016, base_edge)

    # The robe is one continuous, softly folded sculpted volume from shoulders to hem.
    robe_profiles = [
        (0.225, 0.414, 0.414, 0.145, 0.105),
        (0.290, 0.410, 0.405, 0.150, 0.110),
        (0.435, 0.405, 0.400, 0.132, 0.098),
        (0.610, 0.397, 0.395, 0.138, 0.092),
        (0.770, 0.393, 0.398, 0.116, 0.082),
        (0.910, 0.395, 0.405, 0.108, 0.078),
        (1.035, 0.390, 0.410, 0.132, 0.086),
        (1.145, 0.386, 0.414, 0.155, 0.100),
        (1.225, 0.382, 0.416, 0.160, 0.105),
        (1.275, 0.382, 0.416, 0.115, 0.085),
    ]
    _loft(m, robe_profiles, marble, folds=0.010, sides=24)

    # Overlapping neck and head are carved stone, tilted toward the held round object.
    _loft(
        m,
        [
            (1.205, 0.365, 0.425, 0.048, 0.046),
            (1.300, 0.355, 0.442, 0.050, 0.048),
            (1.360, 0.345, 0.458, 0.052, 0.050),
        ],
        marble,
        sides=16,
    )
    m.ellipsoid(0.338, 0.462, 1.445, 0.072, 0.052, 0.124, marble, sides=16, rings=8)

    # Slight facial planes and the bowed nose retain real relief without inventing fine features.
    m.ellipsoid(
        0.317, 0.525, 1.432, 0.019, 0.026, 0.031, marble_light, sides=8, rings=4
    )
    for x in (0.305, 0.359):
        m.ellipsoid(x, 0.505, 1.462, 0.009, 0.010, 0.007, base_edge, sides=6, rings=4)

    # Right arm descends from the shoulder and joins a carved hand against the robe.
    _tube(
        m,
        [
            ((0.525, 0.410, 1.205), 0.043),
            ((0.566, 0.409, 1.075), 0.039),
            ((0.566, 0.425, 0.930), 0.034),
            ((0.542, 0.449, 0.785), 0.030),
            ((0.528, 0.454, 0.690), 0.027),
        ],
        marble,
        12,
    )
    m.ellipsoid(
        0.526, 0.463, 0.665, 0.036, 0.032, 0.058, marble_light, sides=10, rings=5
    )

    # Left arm bends beneath the hollow held wreath; its hand touches the lower rim.
    _tube(
        m,
        [
            ((0.240, 0.458, 1.205), 0.040),
            ((0.198, 0.486, 1.105), 0.036),
            ((0.205, 0.512, 1.025), 0.032),
            ((0.256, 0.541, 0.955), 0.027),
        ],
        marble,
        12,
    )
    m.ellipsoid(
        0.270, 0.549, 0.929, 0.033, 0.029, 0.038, marble_light, sides=10, rings=5
    )

    # Draped ridges follow the statue's real robe contour and tie the hands to the body.
    _fold(
        m,
        [
            (0.285, 0.484, 1.205),
            (0.334, 0.529, 1.135),
            (0.415, 0.536, 1.055),
            (0.472, 0.519, 0.935),
        ],
        marble_light,
        0.010,
    )
    for offset in (-0.10, -0.045, 0.035, 0.095):
        _fold(
            m,
            [
                (cx + offset * 0.35, 0.520, 1.070),
                (cx + offset * 0.65, 0.548, 0.840),
                (cx + offset, 0.536, 0.570),
                (cx + offset * 1.25, 0.494, 0.310),
            ],
            marble_light,
            0.006,
        )
    _fold(
        m,
        [
            (0.270, 0.526, 0.720),
            (0.345, 0.547, 0.690),
            (0.425, 0.540, 0.670),
            (0.505, 0.500, 0.655),
        ],
        marble_light,
        0.008,
    )

    # Bare feet connect the hem to the plinth; the right foot projects beyond the robe.
    m.ellipsoid(
        0.337, 0.424, 0.246, 0.048, 0.091, 0.031, marble_light, sides=12, rings=5
    )
    m.ellipsoid(
        0.515, 0.335, 0.248, 0.055, 0.100, 0.030, marble_light, sides=12, rings=5
    )
    for i in range(3):
        _fold(
            m,
            [(0.493 + i * 0.020, 0.265, 0.245), (0.510 + i * 0.020, 0.242, 0.246)],
            marble,
            0.004,
        )

    # A finite brown woven ring has a genuine opening; forearm/hand support its lower right side.
    _torus_xz(m, 0.240, 0.555, 1.080, 0.125, 0.120, 0.033, basket, 28, 10)
    # Short interlaced ribs are bounded on the torus surface and follow the ring profile.
    for i in range(18):
        theta = i * math.tau / 18
        x = 0.240 + 0.125 * math.cos(theta)
        z = 1.080 + 0.120 * math.sin(theta)
        _tube(
            m,
            [
                ((x - 0.008, 0.586, z - 0.010), 0.005),
                ((x, 0.590, z), 0.006),
                ((x + 0.008, 0.585, z + 0.010), 0.005),
            ],
            basket,
            6,
        )

    # Anchor the full-floor footprint to the source tile's floor row and reduce
    # the sculpted height to match the original silhouette in the source camera.
    for index, (points, material, uv) in enumerate(m.faces):
        m.faces[index] = (
            [(x - 0.22, y - 0.23, z * 0.871) for x, y, z in points],
            material,
            uv,
        )

    _source_fronts(m, source)
    # Source-projected faces can meet at concave silhouette seams; preserve their
    # face normals so the native loader never receives an averaged inward normal.
    m.smooth({marble, marble_light})
    # Keep normals explicit so each parsed triangle preserves its authored shell
    # orientation through Viewpoint's coordinate conversion and fan triangulation.
    for index, (points, material, uv) in enumerate(m.faces):
        normal = _normal(points)
        length = math.sqrt(_dot(normal, normal))
        if length <= 1e-12:
            raise ValueError("Sculpture contains a degenerate face")
        unit = tuple(value / length for value in normal)
        authored = m.face_normals.get(index, [unit] * len(points))
        m.face_normals[index] = [n if _dot(n, unit) > 0.15 else unit for n in authored]
    return (
        m,
        "Slightly bowed, draped stone figure with sculpted head/arms/feet, supported hollow brown woven ring, and a chamfered ground-bearing plinth",
    )


def _source_fronts(mesh, source):
    for index, (points, old_material, old_uv) in enumerate(mesh.faces):
        normal = _normal(points)
        length = math.sqrt(_dot(normal, normal))
        if length < 1e-10 or _dot(tuple(v / length for v in normal), CAMERA) <= 0.03:
            continue
        uv = []
        for x, y, z in points:
            sx = 64 + 64 * (x - y)
            sy = 224 + 32 * (x + y) - K * z
            uv.append(
                (
                    max(0.5, min(126.5, sx - 0.5)) / 127,
                    max(0.5, min(254.5, sy - 0.5)) / 255,
                )
            )
        mesh.faces[index] = (points, source, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("Sculpture1 needs its audited original source image")
    mesh, description = _statue(images, source_art)
    return mesh, description
