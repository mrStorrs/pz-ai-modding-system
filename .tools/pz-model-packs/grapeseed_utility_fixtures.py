"""Measured street utilities, restaurant fixtures and timber steps from Grapeseed."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh
from source_fit import K, project, rectify, source_silhouette

GARDEN = "location_garden_goods_02_"
STREET = "misc_street_details_01_"
CHEESE = "location_restaurant_cheese_01_"
STEPS = "grapeseed_misc_details_"
NAMES = tuple(
    prefix + str(n)
    for prefix, ids in (
        (GARDEN, (38, 39, 54, 55, 56, 57, 58, 59)),
        (STREET, (3, 4, 5, 6, 7, 61, 62)),
        (CHEESE, (40, 41, 42, 43, 44, 45, 56, 57, 58, 59)),
        (STEPS, (32, 33)),
    )
    for n in ids
)


def finish(images, key, rgb, grain=2):
    if key not in images:
        field = Image.new("RGBA", (24, 32))
        for y in range(field.height):
            for x in range(field.width):
                shade = round(
                    grain
                    * (
                        0.45 * math.cos(x * 0.91 + y * 0.21)
                        + 0.3 * math.sin(x * 0.33 - y * 0.42)
                        + 0.25 * math.cos(x * 2.7 + y * 0.13)
                    )
                )
                field.putpixel((x, y), tuple(c + shade for c in rgb) + (255,))
        images[key] = field
    return key


def front_panel(m, x0, x1, y, z0, z1, key):
    corners = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    m.face(corners[::-1], key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    return corners


def pedestal(m, n, images):
    green = finish(images, "pedestal enamel", (77, 87, 73), 4)
    rim = finish(images, "pedestal rim", (95, 105, 87))
    m.box(-0.072, 0.072, -0.072, 0.072, 0.066, 0.816, green)
    m.box(-0.077, 0.077, -0.077, 0.077, 0, 0.067, rim)
    m.box(-0.075, 0.075, -0.075, 0.075, 0.798, 0.816, rim)
    m.box(-0.076, 0.076, -0.076, 0.076, 0.816, 0.87, green)
    m.box(-0.064, 0.065, 0.071, 0.076, 0.083, 0.794, green)
    m.segment((0.039, 0.076, 0.44), (0.039, 0.085, 0.44), 0.009, "metal", 6)
    decal = (
        front_panel(m, -0.040, 0.041, 0.0764, 0.544, 0.694, "print")
        if n >= 54
        else None
    )
    return (-90 if n in (38, 54) else 0), decal


def transformer(m, n, images):
    paint = finish(images, "transformer paint", (77, 89, 74), 5)
    edge = finish(images, "transformer edges", (96, 107, 88), 3)
    gap = finish(images, "cabinet seams", (51, 58, 48))
    slab = finish(images, "utility concrete", (115, 109, 103), 7)
    m.box(-0.46, 0.46, -0.365, 0.365, 0, 0.075, slab)
    m.box(-0.392, 0.392, -0.303, 0.303, 0.075, 0.984, paint)
    m.box(-0.405, 0.405, -0.32, 0.32, 0.982, 1.026, edge)
    for x in (-0.19, 0.19):
        m.box(x - 0.181, x + 0.181, 0.302, 0.313, 0.113, 0.956, gap)
        m.box(x - 0.170, x + 0.170, 0.312, 0.322, 0.129, 0.941, paint)
    m.box(-0.306, -0.095, 0.320, 0.354, 0.534, 0.873, edge)
    for side in (-1, 1):
        a, b = sorted((0.39 * side, 0.43 * side))
        m.box(a, b, -0.006, 0.175, 0.563, 0.792, edge)
    return {56: -90, 57: 0, 58: 90, 59: 180}[n], None


def hydrant(m, n, images):
    paint = finish(images, "hydrant ochre", (160, 123, 43), 8)
    bonnet = finish(images, "hydrant teal", (90, 143, 124), 8) if n == 3 else paint
    nut = finish(images, "hydrant bolt", (84, 70, 42), 5)
    flutes = finish(
        images,
        "bonnet teal ridges" if n == 3 else "bonnet brass ridges",
        (111, 163, 146) if n == 3 else (190, 149, 63),
        3,
    )
    outlet = finish(images, "hydrant outlet lip", (190, 152, 63), 4)
    for z, r0, r1, h, mat in [
        (0, 0.13, 0.17, 0.027, paint),
        (0.026, 0.17, 0.166, 0.042, paint),
        (0.064, 0.10, 0.103, 0.397, paint),
        (0.455, 0.115, 0.103, 0.075, paint),
        (0.522, 0.129, 0.129, 0.052, bonnet),
        (0.572, 0.122, 0.105, 0.076, bonnet),
        (0.643, 0.107, 0.067, 0.052, bonnet),
        (0.692, 0.054, 0.054, 0.042, nut),
    ]:
        m.frustum(0, 0, z, r0, r1, h, mat, 12)
    for k in range(8):
        a = k * math.tau / 8
        x, y = math.cos(a), math.sin(a)
        m.frustum(0.132 * x, 0.132 * y, 0.064, 0.013, 0.013, 0.013, nut, 6)
        m.segment(
            (0.122 * x, 0.122 * y, 0.578),
            (0.10 * x, 0.10 * y, 0.666),
            0.012,
            flutes,
            5,
        )
    for x, y, r in [(0, 1, 0.067), (-1, 0, 0.048), (1, 0, 0.048)]:
        for start, end, rad, mat, sides in [
            (0.07, 0.143, r, paint, 10),
            (0.14, 0.164, r * 1.09, outlet, 10),
            (0.163, 0.185, r * 0.45, nut, 6),
        ]:
            m.segment(
                (x * start, y * start, 0.36), (x * end, y * end, 0.36), rad, mat, sides
            )
    return -45, None


def bollard(m, n, images):
    rgb = {5: (52, 50, 50), 6: (219, 216, 209), 7: (174, 140, 69)}[n]
    mat = finish(images, f"bollard {n}", rgb, 6)
    m.frustum(0, 0, 0, 0.105, 0.112, 0.020, mat, 20)
    m.frustum(0, 0, 0.020, 0.112, 0.112, 0.947, mat, 20)
    m.frustum(0, 0, 0.967, 0.112, 0.106, 0.013, mat, 20)
    return 0, None


def air_conditioner(m, n, images):
    case = finish(images, "air conditioner case", (166, 158, 154), 4)
    grille = finish(images, "AC grille", (125, 120, 116), 3)
    m.box(-0.24, 0.24, -0.155, 0.155, 0, 0.432, case)
    m.box(-0.203, 0.203, 0.155, 0.16, 0.043, 0.384, "darkmetal")
    for k in range(10):
        x = -0.20 + k * 0.044
        m.box(x, x + 0.009, 0.159, 0.168, 0.043, 0.384, grille)
    for k in range(8):
        z = 0.043 + k * 0.047
        m.box(-0.20, 0.201, 0.16, 0.168, z, z + 0.009, grille)
    for side in (-1, 1):
        a, b = sorted((side * 0.24, side * 0.245))
        m.box(a, b, -0.107, 0.092, 0.054, 0.381, "darkmetal")
        a, b = sorted((side * 0.245, side * 0.249))
        for k in range(7):
            z = 0.055 + k * 0.048
            m.box(a, b, -0.109, 0.094, z, z + 0.022, case)
        m.box(a, b, -0.019, -0.003, 0.055, 0.38, case)
    return (-90 if n == 61 else 0), None


def stairs(m, n, images):
    grain = finish(images, "stair timber", (127, 78, 41), 14)
    edge = finish(images, "stair nosing", (149, 92, 47), 9)
    for y, z in [(-0.128, 0.37), (0.128, 0.185)]:
        m.box(-0.49, 0.49, y - 0.128, y + 0.128, 0, z - 0.025, grain)
        m.box(-0.493, 0.493, y - 0.128, y + 0.136, z - 0.025, z, edge)
    return (-90 if n == 32 else 0), None


def direction_arrow(m, n, images):
    red = finish(images, "restaurant red", (126, 52, 28), 7)
    gold = finish(images, "arrow gold", (217, 169, 86), 4)
    stripe = finish(images, "reflective arrow border", (228, 220, 187), 2)
    offset = {56: -0.009, 57: 0.009, 58: 0.002, 59: -0.002}[n]
    post_y = 0.025 if n in (56, 57) else 0.005
    m.box(offset - 0.050, offset + 0.05, post_y - 0.052, post_y + 0.052, 0, 0.761, red)
    direction = -1 if n in (57, 59) else 1
    outer = [
        (-0.38, 0.642),
        (0.156, 0.642),
        (0.156, 0.545),
        (0.395, 0.774),
        (0.156, 1.006),
        (0.156, 0.905),
        (-0.38, 0.905),
    ]
    for inset, front, back, mat in [
        (0, 0.087, -0.087, red),
        (0.026, 0.09, 0.087, stripe),
        (0.026, -0.087, -0.09, stripe),
        (0.039, 0.092, 0.09, gold),
        (0.039, -0.09, -0.092, gold),
    ]:
        # Parallel inset edges preserve the re-entrant corners of the reflective border.
        inner = []
        for i, p in enumerate(outer):
            normals = []
            for a, b in ((outer[i - 1], p), (p, outer[(i + 1) % len(outer)])):
                dx, dz = b[0] - a[0], b[1] - a[1]
                length = math.hypot(dx, dz)
                normals.append((-dz / length, dx / length))
            (ax, az), (bx, bz) = normals
            distance = inset / (1 + ax * bx + az * bz)
            inner.append((p[0] + distance * (ax + bx), p[1] + distance * (az + bz)))
        for indices in ((0, 1, 5, 6), (2, 3, 4)):
            poly = [
                (
                    direction * inner[i][0],
                    0.775
                    + (inner[i][1] - 0.775) * (1.11 if n in (56, 57) else 0.98)
                    - (0.005 if n in (56, 57) else 0),
                )
                for i in indices
            ]
            if direction < 0:
                poly.reverse()
            a = [(x, back, z) for x, z in poly]
            b = [(x, front, z) for x, z in poly]
            m.face(a, mat)
            m.face(b[::-1], mat)
            for i in range(len(a)):
                j = (i + 1) % len(a)
                m.face([a[i], b[i], b[j], a[j]], mat)
    return (-90 if n in (57, 58) else 0), None


def menu_case(m, n, images):
    case = finish(images, "menu case", (73, 70, 69), 6)
    bezel = finish(images, "menu bezel", (145, 58, 28), 3)
    m.box(-0.49, 0.49, -0.245, 0.235, 0, 0.625, case)
    m.box(-0.49, 0.49, 0.234, 0.25, 0, 0.624, bezel)
    panel = front_panel(m, -0.484, 0.484, 0.2503, 0.006, 0.62, "print")
    return (-90 if n >= 43 else 0), panel


def make(owner, name, props, values, image, images, source_art=None):
    n = int(name.rsplit("_", 1)[1])
    if name.startswith(GARDEN):
        builder = pedestal if n < 56 else transformer
    elif name.startswith(STREET):
        builder = hydrant if n < 5 else bollard if n < 8 else air_conditioner
    elif name.startswith(STEPS):
        builder = stairs
    else:
        builder = menu_case if n < 50 else direction_arrow
    m = Mesh()
    rotation, panel = builder(m, n, images)
    if builder is transformer:
        height_scale = 0.775 if n in (56, 57) else 0.741
        m.faces = [
            ([(x, y, z * height_scale) for x, y, z in face], mat, uv)
            for face, mat, uv in m.faces
        ]
    m = m.transformed(rotation)
    pts = [p for face, _, _ in m.faces for p in face]
    q = np.array([project(p) for p in pts])
    mask = source_silhouette(values, image)
    v, u = np.where(mask)
    du = (u.min() + u.max() + 1 - q[:, 0].min() - q[:, 0].max()) / 2
    dv = v.max() + 1 - q[:, 1].max()
    dx, dy = (dv / 32 + du / 64) / 2, (dv / 32 - du / 64) / 2
    dz = 0
    if builder in (air_conditioner, menu_case):
        if builder is air_conditioner:
            # The rear of the window unit meets the north or west wall.
            normal = -0.5 + 0.155
        else:
            # Bank of overhead menu screens aligned over the service counters.
            normal = 0.17
        if rotation:
            dx, dy = normal, normal - du / 64
        else:
            dy, dx = normal, normal + du / 64
        dz = (32 * (dx + dy) - dv) / K
    mesh = m.transformed(dx=dx, dy=dy, dz=dz)
    if panel:
        corners = next(points[::-1] for points, key, _ in mesh.faces if key == "print")
        key = "decal_" + name
        images[key] = rectify(
            image,
            values,
            corners,
            mask,
            80 if builder is menu_case else 12,
            64 if builder is menu_case else 20,
            nearest=True,
        )
        mesh.faces = [
            (ps, key if mat == "print" else mat, uv) for ps, mat, uv in mesh.faces
        ]
    return mesh, {
        pedestal: "Enamel service pedestal with raised cap, removable face and catch",
        transformer: "Pad-mounted switch cabinet with paired doors, meter housings and concrete footing",
        hydrant: "Cast hydrant with three outlets, bolted flange and ribbed bonnet",
        bollard: "Painted round bollard with a bevelled cap and grounded foot",
        air_conditioner: "Window air conditioner with recessed grille and banked side louvers",
        stairs: "Two timber treads with separate nosings and closed risers",
        direction_arrow: "Double-sided restaurant arrow with shaped metal case and post",
        menu_case: "Overhead restaurant display with inset source print and formed bezel",
    }[builder]
