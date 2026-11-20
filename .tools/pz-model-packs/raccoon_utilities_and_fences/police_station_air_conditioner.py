"""Finite portable air conditioner with a real slatted grille and corrugated hose."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd6_124", "shisan_rpd6_125"}
PREFIX = "police_station_air_conditioner_"
EXPECTED = {"shisan_rpd6_124": "S", "shisan_rpd6_125": "E"}


def _materials(images, art):
    names = (
        "case",
        "case_side",
        "case_top",
        "trim",
        "black",
        "grille",
        "screen",
        "hose",
        "hose_shadow",
        "foot",
    )
    if all(PREFIX + n in images for n in names):
        return
    source = art["shisan_rpd6_124"][1]
    cabinet, hose = [], []
    for r, g, b, a in source.getdata():
        if a < 180:
            continue
        if (
            120 < r < 230
            and 105 < g < 220
            and 75 < b < 195
            and r >= g >= b
            and r - b > 20
        ):
            cabinet.append((r, g, b))
        if abs(r - g) < 30 and abs(g - b) < 35 and 110 < r < 205:
            hose.append((r, g, b))
    if not cabinet or not hose:
        raise ValueError("Unable to recover original cabinet/hose surface colors")

    def mean(ps):
        return tuple(round(sum(p[i] for p in ps) / len(ps)) for i in range(3))

    body, tube = mean(cabinet), mean(hose)
    colors = {
        "case": body,
        "case_side": tuple(round(c * 0.93) for c in body),
        "trim": tuple(round(c * 0.78) for c in body),
        "black": (21, 20, 18),
        "grille": (133, 125, 108),
        "screen": (106, 109, 101),
        "hose": tuple(min(255, round(c * 1.10)) for c in tube),
        "hose_shadow": tuple(round(c * 0.94) for c in tube),
        "foot": (67, 52, 36),
    }
    values, original = art["shisan_rpd6_124"]
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(original.convert("RGBA"), (values[4], values[5]))
    for key, rgb in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    for key, box, size in (
        ("case", (50, 157, 91, 182), (64, 64)),
        ("case_side", (94, 163, 101, 180), (48, 64)),
        ("case_top", (75, 108, 97, 119), (48, 32)),
    ):
        patch = (
            canvas.crop(box)
            .convert("RGBA")
            .resize((8, 8), Image.Resampling.LANCZOS)
            .resize(size, Image.Resampling.BILINEAR)
        )
        background = Image.new("RGBA", patch.size, colors["case"] + (255,))
        background.alpha_composite(patch)
        background.putalpha(255)
        images[PREFIX + key] = background


def _box(mesh, x0, x1, y0, y1, z0, z1, material, omit=()):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    for i, points in enumerate(faces):
        if i in omit:
            continue
        spans = [
            max(p[k] for p in points) - min(p[k] for p in points) for k in range(3)
        ]
        axes = [k for k, value in enumerate(spans) if value > 1e-9]
        u, v = axes
        ulo, uhi = min(p[u] for p in points), max(p[u] for p in points)
        vlo, vhi = min(p[v] for p in points), max(p[v] for p in points)
        uv = [((p[u] - ulo) / (uhi - ulo), (p[v] - vlo) / (vhi - vlo)) for p in points]
        key = (
            material.get(i, material.get("default"))
            if isinstance(material, dict)
            else material
        )
        mesh.face(points, key, uv)


def _front(mesh, x0, x1, z0, z1, y, material):
    mesh.face(
        [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)],
        material,
        [(0, 0), (0, 1), (1, 1), (1, 0)],
    )


def _segment(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def _outward_triangle(mesh, points, material, expected):
    a = (
        points[1][0] - points[0][0],
        points[1][1] - points[0][1],
        points[1][2] - points[0][2],
    )
    b = (
        points[2][0] - points[0][0],
        points[2][1] - points[0][1],
        points[2][2] - points[0][2],
    )
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(n[i] * expected[i] for i in range(3)) < 0:
        points = list(reversed(points))
        n = tuple(-v for v in n)
    length = math.sqrt(sum(v * v for v in n))
    if length < 1e-10:
        raise ValueError("Degenerate air-conditioner surface triangle")
    normal = tuple(v / length for v in n)
    mesh.face(points, material)
    mesh.face_normals[len(mesh.faces) - 1] = [normal] * 3


def _diag_endpoints(x0, x1, z0, z1, slope, b):
    candidates = []
    for x in (x0, x1):
        z = slope * x + b
        if z0 - 1e-8 <= z <= z1 + 1e-8:
            candidates.append((x, z))
    for z in (z0, z1):
        x = (z - b) / slope
        if x0 - 1e-8 <= x <= x1 + 1e-8:
            candidates.append((x, z))
    points = []
    for p in candidates:
        if not any(math.dist(p, q) < 1e-7 for q in points):
            points.append(p)
    return points[:2]


def _grille(mesh, x0, x1, z0, z1, y, material, r=0.003):
    # The diagonal bars meet their supporting rectangular bezel and one another.
    spacing = 0.034
    for slope in (1, -1):
        low = min(slope * x0, slope * x1)
        high = max(slope * x0, slope * x1)
        for b in [
            z0 - high + i * spacing
            for i in range(int((z1 - z0 + high - low) / spacing) + 2)
        ]:
            pts = _diag_endpoints(x0, x1, z0, z1, slope, b)
            if len(pts) == 2:
                _segment(
                    mesh,
                    (pts[0][0], y, pts[0][1]),
                    (pts[1][0], y, pts[1][1]),
                    r,
                    material,
                    6,
                )


def _hose(mesh):
    # One continuous parallel-frame tube, ribbed in object space and capped at the remote end.
    controls = [
        (0.355, -0.17, 0.06),
        (0.381, -0.18, 0.11),
        (0.405, -0.19, 0.23),
        (0.41, -0.20, 0.55),
        (0.41, -0.21, 0.92),
        (0.40, -0.22, 1.29),
        (0.385, -0.23, 1.69),
        (0.35, -0.25, 2.05),
        (0.305, -0.27, 2.23),
        (0.27, -0.29, 2.26),
    ]

    def catmull(a, b, c, d, t):
        return tuple(
            0.5
            * (
                (2 * b[k])
                + (-a[k] + c[k]) * t
                + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
            )
            for k in range(3)
        )

    centers = []
    for i in range(len(controls) - 1):
        a = controls[max(0, i - 1)]
        b = controls[i]
        c = controls[i + 1]
        d = controls[min(len(controls) - 1, i + 2)]
        for j in range(11):
            centers.append(catmull(a, b, c, d, j / 11))
    centers.append(controls[-1])
    rows = []
    distances = [0.0]
    for a, b in zip(centers, centers[1:]):
        distances.append(distances[-1] + math.dist(a, b))
    sides = 10
    for index, p in enumerate(centers):
        tangent = tuple(
            centers[min(index + 1, len(centers) - 1)][k] - centers[max(index - 1, 0)][k]
            for k in range(3)
        )
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = tuple(v / length for v in tangent)
        ref = (0, 1, 0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ul = math.sqrt(sum(v * v for v in u))
        u = tuple(v / ul for v in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        phase = math.tau * distances[index] / 0.065
        radius = 0.038 + 0.002 * math.cos(phase)
        rows.append(
            [
                tuple(
                    p[k]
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
    _front_cap = rows[0][::-1]
    mesh.face(_front_cap, PREFIX + "hose")
    mesh.face(rows[-1], PREFIX + "hose")
    for ring, (a, b) in enumerate(zip(rows, rows[1:])):
        phase = math.tau * (distances[ring] + distances[ring + 1]) / (2 * 0.065)
        mat = PREFIX + ("hose_shadow" if math.cos(phase) < -0.18 else "hose")
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([a[j], a[k], b[k]], mat)
            mesh.face([a[j], b[k], b[j]], mat)


def _canonical(images):
    m = Mesh()
    case = PREFIX + "case"
    side = PREFIX + "case_side"
    trim = PREFIX + "trim"
    black = PREFIX + "black"
    grille = PREFIX + "grille"
    screen = PREFIX + "screen"
    foot = PREFIX + "foot"
    x0, x1 = -0.37, 0.37
    y0, y1 = -0.29, 0.29
    z0, z1 = 0.065, 1.40
    front = y1
    # A closed case behind two real openings supports the finite trim and rails.
    back_y = 0.125
    _box(
        m,
        x0,
        x1,
        y0,
        back_y,
        z0,
        z1,
        {"default": case, 1: PREFIX + "case_top", 4: side, 5: side},
    )
    v0, v1 = -0.30, 0.30
    gz0, gz1 = 0.26, 0.73
    vz0, vz1 = 1.105, 1.325
    spans = (
        (x0 + 0.001, x1 - 0.001, z0 + 0.001, gz0 + 0.012),
        (x0 + 0.002, v0 + 0.013, gz0 + 0.005, gz1 + 0.007),
        (v1 - 0.013, x1 - 0.002, gz0 + 0.006, gz1 + 0.008),
        (x0 + 0.001, x1 - 0.001, gz1 - 0.004, vz0 + 0.009),
        (x0 + 0.002, v0 + 0.013, vz0 + 0.004, vz1 + 0.006),
        (v1 - 0.013, x1 - 0.002, vz0 + 0.004, vz1 + 0.008),
        (x0 + 0.003, x1 - 0.003, vz1 - 0.005, z1 - 0.001),
    )
    for index, (a, b, c, d) in enumerate(spans):
        _box(m, a, b, back_y - 0.008, front - 0.002 + index * 0.0007, c, d, case)
    _box(
        m,
        v0 - 0.017,
        v1 + 0.017,
        back_y - 0.008,
        back_y + 0.008,
        gz0 - 0.008,
        gz1 + 0.008,
        side,
    )
    _box(
        m,
        v0 - 0.015,
        v1 + 0.015,
        back_y - 0.010,
        back_y + 0.013,
        vz0 - 0.007,
        vz1 + 0.007,
        black,
    )
    for x in (x0, x1):
        _box(
            m,
            x - 0.006,
            x + 0.006,
            back_y - 0.012,
            front - 0.009,
            z0 + 0.005,
            z1 - 0.004,
            side,
        )
    # Upper exhaust outlet: five real horizontal slats across a shadowed cavity.
    for z in (1.126, 1.165, 1.204, 1.243, 1.282):
        _box(
            m,
            v0 + 0.006,
            v1 - 0.007,
            front - 0.018,
            front + 0.003,
            z - 0.008,
            z + 0.008,
            black,
        )
    # Lower intake is an open diamond-wire grille; wires are joined to the bezel.
    _grille(
        m,
        v0 + 0.012,
        v1 - 0.012,
        gz0 + 0.012,
        gz1 - 0.010,
        front - 0.014,
        grille,
        0.0024,
    )
    # Small display/control inset on the broad upper case panel.
    _box(m, 0.035, 0.19, front - 0.011, front + 0.002, 0.875, 0.942, trim)
    _box(m, 0.050, 0.175, front - 0.005, front + 0.005, 0.891, 0.928, screen)
    for i in range(3):
        m.ellipsoid(
            0.213 + i * 0.025, front + 0.001, 0.912, 0.007, 0.004, 0.007, grille, 8, 4
        )
    # Fine molded horizontal case joint and lower fascia lip.
    _box(m, x0 + 0.005, x1 - 0.005, front - 0.004, front + 0.004, 0.735, 0.744, trim)
    _box(m, x0 - 0.012, x1 + 0.012, y0 - 0.012, y1 + 0.012, 0, 0.065, foot)
    _box(m, x0 + 0.018, x1 - 0.018, y0 + 0.012, y1 - 0.012, 0.045, 0.082, trim)
    # Short side louvers are real raised rails, supported at both ends.
    for z in (1.16, 1.19, 1.22, 1.25, 1.28):
        _box(m, x1 - 0.005, x1 + 0.003, -0.12, 0.12, z - 0.004, z + 0.004, trim)
    # Hose outlet collar seats in the upper sidewall and overlaps the flexible duct.
    m.ellipsoid(0.355, -0.18, 0.07, 0.035, 0.075, 0.070, trim, 12, 6)
    hose_start = len(m.faces)
    _hose(m)
    hose_end = len(m.faces)
    # Flat source-facing normals avoid averaging across intentional intersecting grille/support joints.
    for index, (points, material, uv) in enumerate(m.faces):
        a = (
            points[1][0] - points[0][0],
            points[1][1] - points[0][1],
            points[1][2] - points[0][2],
        )
        b = (
            points[2][0] - points[0][0],
            points[2][1] - points[0][1],
            points[2][2] - points[0][2],
        )
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(v * v for v in n))
        if length < 1e-10:
            raise ValueError("Degenerate face in air-conditioner mesh")
        m.face_normals[index] = [tuple(v / length for v in n)] * len(points)
    return m, (hose_start, hose_end)


def _scale_horizontal(mesh, scale):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face([(x * scale, y * scale, z) for x, y, z in points], material, uv)
    for index, (points, material, uv) in enumerate(out.faces):
        a = (
            points[1][0] - points[0][0],
            points[1][1] - points[0][1],
            points[1][2] - points[0][2],
        )
        b = (
            points[2][0] - points[0][0],
            points[2][1] - points[0][1],
            points[2][2] - points[0][2],
        )
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(v * v for v in n))
        normal = tuple(v / length for v in n)
        out.face_normals[index] = [normal] * len(points)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original air-conditioner views are required")
    if props.get("Facing") != EXPECTED[name]:
        raise ValueError("Unexpected source facing for " + name)
    _materials(images, source_art)
    m, hose_range = _canonical(images)
    if props["Facing"] == "S":
        for index in range(*hose_range):
            points, material, uv = m.faces[index]
            points = [(x, y, 0.06 + (z - 0.06) * 0.92) for x, y, z in points]
            m.faces[index] = (points, material, uv)
            a = (
                points[1][0] - points[0][0],
                points[1][1] - points[0][1],
                points[1][2] - points[0][2],
            )
            b = (
                points[2][0] - points[0][0],
                points[2][1] - points[0][1],
                points[2][2] - points[0][2],
            )
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            length = math.sqrt(sum(v * v for v in n))
            m.face_normals[index] = [tuple(v / length for v in n)] * len(points)
    m = _scale_horizontal(m, 0.90)
    if props["Facing"] == "E":
        m = m.transformed(degrees=-90, dx=-0.375, dy=-0.125)
    else:
        m = m.transformed(dx=-0.115, dy=-0.415)
    return (
        m,
        "Floor-standing beige portable air conditioner with slatted exhaust opening, real diamond intake grille, controls, dark plinth and supported corrugated exhaust hose",
    )
