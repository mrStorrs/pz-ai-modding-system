"""Pert's measured hooped drums, wrapped floor props, and two-cell desk barricade."""

import math

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

from .pose import fit_mesh
from .source import verify_crop

OWNER = "PertsPartyTiles"
PREFIX = "perts_reference_"
K = 78.383666
PALETTE = {
    "amber": (161, 113, 40),
    "rim": (132, 88, 41),
    "gray": (113, 119, 109),
    "bung": (47, 49, 43),
    "black": (55, 52, 41),
    "yellow": (178, 158, 55),
    "cloth": (148, 141, 118),
    "crease": (78, 74, 57),
    "wood": (112, 72, 50),
    "trim": (154, 90, 53),
    "barricade": (71, 63, 54),
    "steel": (130, 121, 99),
    "dark": (49, 44, 38),
}
BARREL_TILES = "pert_cyberdrive_systems_1_"
BODY_TILES = "pert_gross_stuff_01_"
DESK_TILES = "pert_re-phoenix_5_"


def project(u, v, z=0):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def palette(images):
    for role, rgb in PALETTE.items():
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))


def drum_finish(images):
    for role in ("amber", "rim"):
        base = PALETTE[role]
        field = Image.new("RGBA", (64, 48))
        for y in range(field.height):
            for x in range(field.width):
                angle = math.tau * x / (field.width - 1)
                wear = 4 * math.cos(13 * angle + y * 1.4)
                wear += 5 * math.cos(3 * angle - 0.53 * y)
                wear += 4 * math.sin(7 * angle) - 11 * (y / 47) ** 3
                field.putpixel(
                    (x, y), (*[round(channel + wear) for channel in base], 255)
                )
        images[PREFIX + role] = field


def bar(m, a, b, r, role, sides=10):
    m.segment(a, b, r, PREFIX + role, sides)


def box(m, x0, x1, y0, y1, z0, z1, role):
    m.box(x0, x1, y0, y1, z0, z1, PREFIX + role)


def lathe(m, x, y, levels, keys):
    sides = 20
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in levels
    ]
    m.face(rings[0][::-1], PREFIX + keys[0])
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            k = (i + 1) % sides
            u = i / sides
            next_u = (i + 1) / sides
            v, next_v = [1 - level[0] / levels[-2][0] for level in levels[j : j + 2]]
            m.face(
                [a[i], a[k], b[k], b[i]],
                PREFIX + keys[j + 1],
                [(u, v), (next_u, v), (next_u, next_v), (u, next_v)],
            )
    m.face(rings[-1], PREFIX + keys[-1])


def drum(m, x, y, height, r, phase):
    profile = (
        (0, 0.93),
        (0.024, 0.985),
        (0.057, 0.977),
        (0.089, 0.962),
        (0.265, 0.964),
        (0.294, 1.014),
        (0.320, 0.989),
        (0.493, 0.970),
        (0.521, 1.013),
        (0.554, 0.981),
        (0.732, 0.981),
        (0.759, 1.007),
        (0.789, 0.978),
        (0.804, 0.940),
        (0.801, 0.769),
    )
    z = height / 0.804
    lathe(
        m,
        x,
        y,
        [(v * z, r * r0) for v, r0 in profile],
        (
            "rim",
            "rim",
            "rim",
            "amber",
            "amber",
            "rim",
            "rim",
            "amber",
            "rim",
            "rim",
            "amber",
            "rim",
            "rim",
            "gray",
            "gray",
        ),
    )
    direction = phase * 1.71
    distance = r * 0.40
    a = x + math.cos(direction) * distance
    b = y + math.sin(direction) * distance
    m.frustum(a, b, height - 0.005, r * 0.096, r * 0.083, 0.018, PREFIX + "bung", 10)


def barrels(num, values, image):
    m = Mesh()
    if num in (28, 29):
        groups = {
            28: (
                (34.3, 145.7, 0.825, 0.268),
                (95.2, 145.4, 0.823, 0.270),
                (64.8, 175.0, 0.816, 0.276),
            ),
            29: (
                (65.5, 133.6, 0.813, 0.260),
                (32.1, 160.3, 0.816, 0.272),
                (92.0, 159.0, 0.820, 0.274),
            ),
        }
        for i, (u, v, h, radius) in enumerate(groups[num]):
            x, y, _ = project(u, v, h)
            drum(m, x, y, h, radius, num + i)
    else:
        groups = _components(image)
        pixels = [p for group in groups for p in group]
        left = min(p[0] for p in pixels) + values[4]
        right = max(p[0] for p in pixels) + values[4] + 1
        top = min(p[1] for p in pixels) + values[5]
        bottom = max(p[1] for p in pixels) + values[5] + 1
        radius = (right - left) / (128 * math.sqrt(2))
        height = (bottom - top - 64 * math.sqrt(2) * radius) / K
        x, y, _ = project((left + right) / 2, bottom - 32 * math.sqrt(2) * radius)
        drum(m, x, y, height, radius, num)
    return m


def wrap(style):
    m = Mesh()
    color = ("black", "yellow", "cloth")[style]
    # The lower ring has a finite flat underside and the shoulders, torso and end folds follow the source.
    plan = (
        (-0.425, 0.046, 0.071),
        (-0.390, 0.122, 0.233),
        (-0.329, 0.167, 0.248),
        (-0.262, 0.169, 0.222),
        (-0.134, 0.198, 0.241),
        (-0.038, 0.209, 0.252),
        (0.137, 0.219, 0.237),
        (0.305, 0.228, 0.218),
        (0.492, 0.218, 0.227),
        (0.658, 0.194, 0.196),
        (0.805, 0.191, 0.211),
        (0.994, 0.171, 0.176),
        (1.155, 0.159, 0.170),
        (1.303, 0.147, 0.164),
        (1.369, 0.149, 0.158),
        (1.429, 0.074, 0.077),
    )
    sides = 18
    rows = []
    for i, (xx, r, h) in enumerate(plan):
        row = []
        for j in range(sides):
            a = j * math.tau / sides
            wr = 1 + (0.043 + style * 0.016) * math.sin(i * 2.13 + j * 1.77)
            z = max(0, h * (0.445 + 0.578 * math.sin(a)) * wr)
            row.append((xx, 0.007 * math.sin(i * 1.08) + math.cos(a) * r * wr, z))
        rows.append(row)
    first = rows[0]
    last = rows[-1]
    for row, reverse in ((first, True), (last, False)):
        center = (
            row[0][0],
            sum(p[1] for p in row) / sides,
            sum(p[2] for p in row) / sides,
        )
        for j in range(sides):
            k = (j + 1) % sides
            a, b = (row[k], row[j]) if reverse else (row[j], row[k])
            m.face([center, a, b], PREFIX + color)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            label = (
                "crease"
                if style == 0 and i in {2, 5, 10, 13} and j in {1, 2, 3, 6, 7}
                else color
            )
            m.face([a[j], a[k], b[k]], PREFIX + label)
            m.face([a[j], b[k], b[j]], PREFIX + label)
    return m


def desk():
    m = Mesh()
    box(m, -0.422, 0.469, -0.439, 1.469, 0.647, 0.799, "wood")
    box(m, 0.425, 0.503, -0.463, 1.492, 0.680, 0.780, "trim")
    box(m, -0.443, 0.494, -0.465, 1.492, 0.784, 0.866, "trim")
    box(m, -0.447, 0.468, -0.461, -0.376, 0, 0.793, "wood")
    box(m, -0.420, 0.428, 1.055, 1.456, 0, 0.783, "wood")
    box(m, -0.424, -0.377, -0.404, 1.076, 0.366, 0.677, "wood")
    for i, z in enumerate((0.116, 0.324, 0.529)):
        box(m, 0.411, 0.451, 1.082, 1.439, z, z + 0.179, "wood")
        bar(m, (0.455, 1.204, z + 0.103), (0.455, 1.322, z + 0.103), 0.019, "steel", 8)
        for y in (1.207, 1.321):
            bar(m, (0.446, y, z + 0.100), (0.455, y, z + 0.102), 0.013, "steel", 6)
    box(m, -0.452, -0.396, 0.777, 1.460, 0.847, 1.558, "end_board")
    box(m, -0.467, -0.406, 0.773, 1.465, 1.533, 1.579, "end_board")
    box(m, -0.393, -0.332, 1.379, 1.453, 0.858, 1.472, "dark")
    box(m, -0.370, 0.296, -0.357, 0.389, 0.846, 1.535, "barricade")
    box(m, -0.382, 0.292, -0.404, -0.352, 1.494, 1.786, "dark")
    box(m, -0.312, 0.315, -0.333, 0.395, 1.489, 1.562, "barricade")
    for z in (0.957, 1.237):
        box(m, 0.280, 0.326, -0.319, 0.354, z, z + 0.238, "dark")
        box(m, 0.319, 0.340, -0.292, 0.329, z + 0.024, z + 0.204, "barricade")
        bar(m, (0.346, -0.063, z + 0.139), (0.346, 0.133, z + 0.139), 0.020, "steel", 9)
        for y in (-0.063, 0.133):
            bar(m, (0.331, y, z + 0.138), (0.351, y, z + 0.138), 0.012, "steel", 6)
    return m


def pair_image(source_art, names, facing, position):
    origin_x, origin_y = position
    canvas = Image.new("RGBA", (128, 256))
    for index, name in enumerate(names):
        values, image = source_art[name]
        verify_crop(name, values, image)
        x, y = (
            (index, 0) if facing == "W" and name.startswith(BODY_TILES) else (0, index)
        )
        x -= origin_x
        y -= origin_y
        canvas.alpha_composite(
            image, (values[4] + 64 * (x - y), values[5] + 32 * (x + y))
        )
    return canvas


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith((BARREL_TILES, BODY_TILES, DESK_TILES)):
        return None
    number = int(name.rsplit("_", 1)[1])
    palette(images)
    if name.startswith(BARREL_TILES):
        if number not in (7, 15, 28, 29):
            return None
        m = barrels(number, values, image)
        drum_finish(images)
        paint_observed_faces(m, name, values, image, images)
        return (
            m,
            "Grounded hooped warning drum with independent gray lid, bung and exact source warning graphics",
        )
    facing = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if name.startswith(BODY_TILES):
        style = number // 4
        m = wrap(style)
        if facing == "N":
            m.faces = [
                ([(y, x, z) for x, y, z in reversed(ps)], role, uv[::-1])
                for ps, role, uv in m.faces
            ]
        names = (
            (style * 4, style * 4 + 1)
            if facing == "W"
            else (style * 4 + 3, style * 4 + 2)
        )
        names = [BODY_TILES + str(k) for k in names]
        cells = ((0, 0), (1, 0)) if facing == "W" else ((0, 0), (0, 1))
        desc = (
            "Gathered black canvas bag with floor-seated folds and closed tied ends",
            "Grounded yellow containment wrap with source hazard markings and folded ends",
            "Grounded bundled linen sheet with uneven source-colored cloth folds",
        )[style]
    else:
        m = desk()
        cells = ((0, 0), (0, 1))
        names = [DESK_TILES + "31", DESK_TILES + "30"]
        desc = "Two-cell wooden desk barricade with open space beneath, individual drawers, handles, and raised dark boards"
    fit_mesh(m, min(names))
    m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
    canvas = pair_image(source_art, names, facing, (gx, gy))
    painted_materials = None
    if name.startswith(DESK_TILES):
        images[PREFIX + "end_board"] = Image.new("RGBA", (1, 1), (69, 61, 53, 255))
        painted_materials = {PREFIX + role for role in PALETTE}
    paint_observed_faces(
        m, name, (0, 0, 128, 256, 0, 0, 128, 256), canvas, images, painted_materials
    )
    return m, desc
