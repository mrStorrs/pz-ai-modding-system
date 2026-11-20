"""Source-shaped two-cell conference table and its visible tabletop clutter."""

import math

from PIL import Image, ImageDraw

from mesh_clip import partition
from model_geometry import Mesh

P = "conference_room_table5_"
NAMES = {f"shisan_rpd6_{i}" for i in range(80, 86)}
GROUPS = {
    "S": ("shisan_rpd6_80", "shisan_rpd6_81"),
    "E": ("shisan_rpd6_83", "shisan_rpd6_82"),
    "N": ("shisan_rpd6_84", "shisan_rpd6_85"),
}
POSITIONS = {
    "shisan_rpd6_80": (0, 0),
    "shisan_rpd6_81": (1, 0),
    "shisan_rpd6_82": (0, 1),
    "shisan_rpd6_83": (0, 0),
    "shisan_rpd6_84": (0, 0),
    "shisan_rpd6_85": (1, 0),
}
K = 78.383666
CAMERA = (0.612372436, 0.612372436, 0.5)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _face(mesh, points, material, uv=None, expected=None):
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
    mesh.face(points, material, uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        spans = [
            max(p[a] for p in points) - min(p[a] for p in points) for a in range(3)
        ]
        axes = [a for a, span in enumerate(spans) if span > 1e-9]
        a, b = axes
        lo_a, hi_a = min(p[a] for p in points), max(p[a] for p in points)
        lo_b, hi_b = min(p[b] for p in points), max(p[b] for p in points)
        mesh.faces[i] = (
            points,
            key,
            [
                ((p[a] - lo_a) / (hi_a - lo_a), (p[b] - lo_b) / (hi_b - lo_b))
                for p in points
            ],
        )


def _sampled_patch(source_art, name, box, size=None):
    values, image = source_art[name]
    x0, y0, x1, y1 = box
    raw = image.crop(
        (x0 - values[4], y0 - values[5], x1 - values[4], y1 - values[5])
    ).convert("RGBA")
    crop = Image.new("RGBA", raw.size, (133, 99, 64, 255))
    crop.alpha_composite(raw)
    if size:
        crop = crop.resize(size, Image.Resampling.LANCZOS)
    crop.putalpha(255)
    return crop


def _textures(images, source_art):
    if P + "wood" in images and P + "board_back_n" in images:
        return
    patches = {
        "front_s": ("shisan_rpd6_80", (71, 55, 120, 120), (128, 128)),
        "front_e": ("shisan_rpd6_82", (14, 27, 63, 131), (128, 128)),
        "back_n": ("shisan_rpd6_85", (7, 80, 55, 145), (128, 128)),
    }
    for face, (name, box, size) in patches.items():
        key = P + "board_" + face
        if key not in images:
            images[key] = _sampled_patch(source_art, name, box, size)

    samples = {"wood": [], "edge": [], "steel": [], "cork": []}
    for name in NAMES:
        values, source = source_art[name]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(source, (values[4], values[5]))
        for y in range(138, 223):
            for x in range(128):
                r, g, b, a = canvas.getpixel((x, y))
                if a < 200:
                    continue
                if 38 < r < 150 and r > g * 1.35 and g > b * 1.12:
                    samples["wood"].append((r, g, b))
                if 60 < r < 180 and abs(r - g) < 28 and abs(g - b) < 32 and y > 185:
                    samples["steel"].append((r, g, b))
        # The source uses a warm walnut-colored raised board frame.
        for y in range(49, 151):
            for x in range(128):
                r, g, b, a = canvas.getpixel((x, y))
                if (
                    a > 200
                    and r > 55
                    and r > g * 1.18
                    and g > b * 1.12
                    and (y < 139 or x < 13 or x > 116)
                ):
                    samples["edge"].append((r, g, b))
    colors = {}
    for key in ("wood", "edge", "steel"):
        data = samples[key]
        if not data:
            raise ValueError("No source surface samples for " + key)
        colors[key] = tuple(
            round(sum(p[c] for p in data) / len(data)) for c in range(3)
        )
    colors["darksteel"] = (68, 73, 73)
    colors["paper"] = (207, 207, 198)
    colors["paper2"] = (222, 220, 205)
    colors["ink"] = (131, 88, 66)
    colors["cup"] = (218, 218, 210)
    colors["lid"] = (230, 229, 219)
    colors["coffee"] = (82, 49, 34)
    colors["plate"] = (178, 170, 148)
    colors["food"] = (155, 105, 50)
    colors["black"] = (31, 33, 34)
    colors["screen"] = (19, 22, 22)
    colors["blue"] = (34, 89, 145)
    colors["green"] = (56, 141, 82)
    colors["red"] = (164, 54, 41)
    colors["yellow"] = (197, 156, 53)
    colors["purple"] = (142, 57, 146)
    colors["orange"] = (207, 106, 31)
    for key, rgb in colors.items():
        name = P + key
        if name not in images:
            images[name] = Image.new("RGBA", (16, 16), rgb + (255,))
    for key, base in (("map", (222, 219, 202)), ("notes", (232, 229, 214))):
        name = P + key
        if name in images:
            continue
        texture = Image.new("RGBA", (64, 64), base + (255,))
        draw = ImageDraw.Draw(texture)
        if key == "map":
            draw.line((5, 8, 24, 4, 41, 15, 58, 9), fill=(130, 147, 144, 255), width=2)
            draw.line(
                (3, 27, 19, 22, 27, 34, 45, 28, 60, 38),
                fill=(171, 105, 91, 255),
                width=2,
            )
            draw.line(
                (10, 57, 16, 42, 34, 46, 50, 21), fill=(111, 133, 149, 255), width=2
            )
            for x, y in ((14, 14), (36, 23), (48, 50)):
                draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(142, 74, 57, 255))
        else:
            for y in (12, 24, 38, 50):
                draw.line((6, y, 56, y - 3), fill=(172, 175, 171, 255), width=1)
            draw.rectangle((7, 6, 30, 8), fill=(173, 95, 76, 255))
        images[name] = texture


def _color(material, suffix):
    return P + suffix


def _lathe(mesh, x, y, z, profile, material, sides=16):
    rows = [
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
    if profile[0][0] > 0:
        _face(mesh, rows[0][::-1], material, expected=(0, 0, -1))
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, [a[i], a[j], b[j], b[i]], material)
    if profile[-1][0] > 0:
        _face(mesh, rows[-1], material, expected=(0, 0, 1))


def _beam(mesh, a, b, radius, material, sides=8):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(_dot(axis, axis))
    axis = tuple(v / length for v in axis)
    ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0)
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
    _face(mesh, rows[0][::-1], material, expected=tuple(-x for x in axis))
    _face(mesh, rows[1], material, expected=axis)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [rows[0][i], rows[0][j], rows[1][j], rows[1][i]], material)


def _paper(mesh, points, material, z, thickness=0.003):
    bottom = [(x, y, z) for x, y in points]
    top = [(x, y, z + thickness) for x, y in points]
    _face(mesh, bottom[::-1], material, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, -1))
    _face(mesh, top, material, [(0, 0), (1, 0), (1, 1), (0, 1)], (0, 0, 1))
    for i in range(len(points)):
        j = (i + 1) % len(points)
        _face(mesh, [bottom[i], bottom[j], top[j], top[i]], material)


def _source_point(px, py, z):
    a = (px - 64) / 64
    b = (py - 224 + K * z) / 32
    return ((a + b) / 2, (b - a) / 2, z)


def _paper_from_pixels(mesh, points, material, z=0.754, thickness=0.003):
    _paper(
        mesh, [_source_point(x, y, z)[:2] for x, y in points], material, z, thickness
    )


def _cup(mesh, x, y, base, scale=1.0, coffee=True):
    x = max(x, 0.035)
    y = min(0.505, max(-0.415, y))
    r = 0.035 * scale
    h = 0.078 * scale
    first = len(mesh.faces)
    _lathe(
        mesh,
        x,
        y,
        base - 0.004,
        [
            (r * 0.82, 0),
            (r, 0.006 * scale),
            (r * 1.05, h * 0.91),
            (r * 1.12, h * 0.93),
            (r * 1.1, h),
            (r * 0.96, h),
        ],
        P + "cup",
        16,
    )
    for index in range(first, len(mesh.faces)):
        points, key, uv = mesh.faces[index]
        if all(point[2] > base + h * 0.91 - 0.004 for point in points):
            key = P + ("coffee" if coffee and len(points) > 4 else "lid")
            mesh.faces[index] = points, key, uv


def _bottle(mesh, x, y, base, body, cap, h=0.17, r=0.026):
    profile = [
        (0, 0),
        (r * 0.75, 0),
        (r, 0.008),
        (r, h * 0.66),
        (r * 0.67, h * 0.76),
        (r * 0.48, h * 0.80),
        (r * 0.48, h * 0.94),
        (r * 0.65, h * 0.94),
        (r * 0.65, h),
        (0, h),
    ]
    _lathe(mesh, x, y, base, profile, body, 16)
    _lathe(
        mesh, x, y, base + h * 0.48, [(r * 1.005, 0), (r * 1.005, h * 0.13)], cap, 16
    )
    _lathe(
        mesh,
        x,
        y,
        base + h * 0.94,
        [(r * 0.65, 0), (r * 0.67, h * 0.015), (r * 0.67, h * 0.05)],
        cap,
        12,
    )


def _plate(mesh, x, y, base, r=0.066, food=True):
    x = min(1.383, max(0.026, x))
    y = min(0.466, max(-0.402, y))
    base -= 0.004
    _lathe(
        mesh,
        x,
        y,
        base,
        [
            (0, 0),
            (r * 0.72, 0),
            (r, 0.005),
            (r * 0.95, 0.012),
            (r * 0.7, 0.014),
            (r * 0.63, 0.008),
        ],
        P + "plate",
        20,
    )
    if food:
        _lathe(
            mesh,
            x,
            y,
            base + 0.006,
            [(r * 0.42, 0), (r * 0.48, 0.005), (r * 0.43, 0.013), (0, 0.016)],
            P + "food",
            16,
        )
        mesh.ellipsoid(
            x - r * 0.18,
            y + r * 0.08,
            base + 0.022,
            r * 0.16,
            r * 0.11,
            0.018,
            P + "food",
            12,
            4,
        )
        mesh.ellipsoid(
            x + r * 0.16,
            y - r * 0.10,
            base + 0.019,
            r * 0.13,
            r * 0.12,
            0.015,
            P + "red",
            12,
            4,
        )


def _phone(mesh, x, y, base):
    # Black conference desk phone with a tilted display, handset and attached cable.
    _box(
        mesh,
        x - 0.105,
        x + 0.105,
        y - 0.065,
        y + 0.065,
        base,
        base + 0.060,
        P + "black",
    )
    _box(
        mesh,
        x - 0.082,
        x + 0.066,
        y - 0.044,
        y + 0.018,
        base + 0.057,
        base + 0.086,
        P + "screen",
    )
    _box(
        mesh,
        x + 0.067,
        x + 0.091,
        y - 0.045,
        y + 0.018,
        base + 0.057,
        base + 0.086,
        P + "darksteel",
    )
    for row in range(3):
        for col in range(3):
            _box(
                mesh,
                x + 0.071 + col * 0.006,
                x + 0.075 + col * 0.006,
                y - 0.035 + row * 0.014,
                y - 0.029 + row * 0.014,
                base + 0.083,
                base + 0.089,
                P + "lid",
            )
    # The cradle arms and receiver are supported directly by the phone body.
    _beam(
        mesh,
        (x - 0.072, y + 0.035, base + 0.056),
        (x - 0.055, y + 0.052, base + 0.145),
        0.008,
        P + "darksteel",
    )
    _beam(
        mesh,
        (x + 0.066, y + 0.035, base + 0.056),
        (x + 0.047, y + 0.052, base + 0.145),
        0.008,
        P + "darksteel",
    )
    _beam(
        mesh,
        (x - 0.064, y + 0.052, base + 0.145),
        (x + 0.055, y + 0.052, base + 0.145),
        0.012,
        P + "black",
    )
    for i in range(7):
        t = i / 6
        _beam(
            mesh,
            (x + 0.102, y - 0.024 + t * 0.025, base + 0.028),
            (x + 0.13, y - 0.03 + t * 0.02, base + 0.05),
            0.0018,
            P + "darksteel",
            6,
        )


def _board(mesh, facing):
    x0, x1 = -0.34, 0.57
    yfront = -0.365
    yback = -0.405
    z0 = 0.75
    z1 = 1.93
    wood = P + "edge"
    front = P + ("board_front_e" if facing == "E" else "board_front_s")
    back = P + "board_back_n"
    # Cork panel receives the observed collage on one side and plain cork on the reverse.
    start = len(mesh.faces)
    _box(mesh, x0 + 0.03, x1 - 0.03, yback, yfront, z0 + 0.029, z1 - 0.029, front)
    for i in range(start, len(mesh.faces)):
        points, material, uv = mesh.faces[i]
        normal = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
        if all(abs(p[1] - yback) < 1e-8 for p in points) and normal[1] < 0:
            mesh.faces[i] = (points, back, uv)
    _box(
        mesh,
        x0,
        x0 + 0.032,
        yback - 0.003,
        yfront + 0.008,
        z0 + 0.003,
        z1 - 0.003,
        wood,
    )
    _box(
        mesh,
        x1 - 0.032,
        x1,
        yback - 0.003,
        yfront + 0.008,
        z0 + 0.003,
        z1 - 0.003,
        wood,
    )
    _box(mesh, x0, x1, yback - 0.005, yfront + 0.011, z1 - 0.033, z1, wood)
    _box(mesh, x0, x1, yback - 0.004, yfront + 0.010, z0, z0 + 0.033, wood)
    # Two narrow feet meet the tabletop and the framed panel.
    for x in (x0 + 0.045, x1 - 0.045):
        _box(
            mesh,
            x - 0.018,
            x + 0.018,
            yback - 0.006,
            yfront + 0.006,
            z0 - 0.015,
            z0 + 0.12,
            wood,
        )


def _canonical(images, facing):
    m = Mesh()
    walnut = P + "wood"
    edge = P + "edge"
    steel = P + "steel"
    dark = P + "darksteel"
    top = 0.75
    # Chamfered, two-cell tabletop with a thin source-matched dark edge band.
    outline = [
        (-0.00, -0.45),
        (1.40, -0.45),
        (1.45, -0.40),
        (1.45, 0.50),
        (1.40, 0.55),
        (-0.00, 0.55),
        (-0.05, 0.50),
        (-0.05, -0.40),
    ]
    lower = [(x, y, top - 0.042) for x, y in outline]
    upper = [(x, y, top) for x, y in outline]
    _face(m, lower[::-1], edge, expected=(0, 0, -1))
    _face(m, upper, walnut, expected=(0, 0, 1))
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        _face(m, [lower[i], lower[j], upper[j], upper[i]], edge)
    # Four metal square-tube legs and perimeter aprons form a grounded support frame.
    for x in (0.04, 1.36):
        for y in (-0.35, 0.45):
            _box(m, x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0, top - 0.039, steel)
            _box(
                m,
                x - 0.030,
                x + 0.030,
                y - 0.030,
                y + 0.030,
                top - 0.056,
                top - 0.035,
                dark,
            )
    for y in (-0.33, 0.43):
        _box(m, 0.06, 1.34, y - 0.017, y + 0.017, 0.364, 0.405, dark)
        _box(m, 0.06, 1.34, y - 0.010, y + 0.010, 0.402, top - 0.038, steel)
    for x in (0.06, 1.34):
        _box(m, x - 0.018, x + 0.018, -0.335, 0.435, 0.363, 0.407, dark)
        _box(m, x - 0.009, x + 0.009, -0.334, 0.434, 0.399, top - 0.037, steel)
    # Cross braces attach the long rails to the legs without floating joints.
    for x in (0.06, 1.34):
        for y in (-0.33, 0.43):
            _beam(
                m,
                (x, y, 0.38),
                (
                    x + (-0.07 if x < 0.7 else 0.07),
                    y + (0.10 if y < 0.05 else -0.10),
                    0.06,
                ),
                0.008,
                steel,
                6,
            )
    # Source-shaped framed cork divider is attached to the far long edge of the top.
    _board(m, facing)
    # Broad printed sheets and maps retain finite lifted edges above the tabletop.
    _paper_from_pixels(
        m, [(37, 165), (59, 157), (85, 170), (61, 182)], P + "map", 0.75, 0.003
    )
    _paper_from_pixels(
        m, [(54, 174), (80, 166), (107, 179), (80, 190)], P + "notes", 0.753, 0.004
    )
    _paper_from_pixels(
        m, [(103, 183), (119, 178), (130, 185), (114, 192)], P + "notes", 0.755, 0.003
    )
    _paper_from_pixels(
        m, [(128, 190), (142, 187), (149, 192), (135, 197)], P + "map", 0.752, 0.003
    )
    # S0: cups, a small plate and colored bottles clustered around the papers.
    for x, y in (
        (72, 153),
        (80, 148),
        (88, 155),
        (96, 154),
        (104, 159),
        (111, 166),
        (61, 157),
    ):
        px, py, _ = _source_point(x, y, 0.75)
        _cup(m, px, py, 0.75, 0.88 if x > 100 else 1.0, True)
    px, py, _ = _source_point(37, 162, 0.75)
    _plate(m, px, py, 0.75, 0.055)
    for pos, body, cap, h in (
        ((111, 177), "green", "lid", 0.17),
        ((119, 173), "red", "yellow", 0.15),
        ((102, 169), "orange", "lid", 0.16),
    ):
        px, py, _ = _source_point(*pos, 0.75)
        _bottle(m, px, py, 0.75, P + body, P + cap, h, 0.024)
    # S1: bound documents, bottle, plates, cups and tabletop communication device.
    grid_dx, grid_dy = 64, 32

    def point1(px, py, z):
        return _source_point(px + grid_dx, py + grid_dy, z)

    _paper(
        m,
        [
            point1(x, y, 0.75)[:2]
            for x, y in [(32, 145), (57, 139), (78, 153), (51, 164)]
        ],
        P + "map",
        0.75,
        0.004,
    )
    _paper(
        m,
        [
            point1(x, y, 0.754)[:2]
            for x, y in [(46, 157), (66, 151), (75, 160), (55, 168)]
        ],
        P + "notes",
        0.754,
        0.003,
    )
    px, py, _ = point1(83, 159, 0.75)
    _phone(m, px, py, 0.75)
    px, py, _ = point1(65, 144, 0.75)
    _bottle(m, px, py, 0.75, P + "blue", P + "lid", 0.19, 0.026)
    for pos, r in (((48, 176), 0.057), ((101, 176), 0.050), ((36, 186), 0.050)):
        px, py, _ = point1(*pos, 0.75)
        _plate(m, px, py, 0.75, r)
    for x, y in ((75, 179), (84, 180), (56, 187)):
        px, py, _ = point1(x, y, 0.75)
        _cup(m, px, py, 0.75, 0.88, True)
    # Marker and a pen lie on the paper surface.
    a = _source_point(82, 181, 0.758)
    b = _source_point(94, 175, 0.758)
    _beam(m, a, b, 0.004, P + "purple", 8)
    return m


def _orient(mesh, facing):
    if facing == "S":
        return mesh
    if facing == "E":
        # East uses the opposite world grid axis; the phone half moves to y=0.
        out = mesh.transformed(degrees=-90, dx=0.03, dy=1.0)
        out.faces = [
            ([(x, y, z * 1.10) for x, y, z in points], material, uv)
            for points, material, uv in out.faces
        ]
        return out
    # North reverses the contents and presents the plain cork back.
    return mesh.transformed(degrees=180, dx=0.977, dy=-0.042)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All six original Table5 source images are required")
    _textures(images, source_art)
    facing = props.get("Facing")
    if facing not in GROUPS:
        raise ValueError("Unexpected Table5 facing: " + str(facing))
    mesh = _orient(_canonical(images, facing), facing)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if facing == "S":
        cells = ((0, 0), (1, 0))
    elif facing == "E":
        cells = ((0, 0), (0, 1))
    else:
        cells = ((0, 0), (1, 0))
    local = dict(props)
    local["_GridCells"] = cells
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    return (
        partition(mesh, local),
        "Two-cell walnut conference table with steel leg frame, framed two-sided cork divider, source-matched papers, cups, plates, bottles, marker and tabletop phone",
    )
