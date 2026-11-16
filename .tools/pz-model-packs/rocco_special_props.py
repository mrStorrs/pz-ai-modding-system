"""Reference-specific damaged furniture and cluttered props from Rocco's second prop sheet."""

import math
import random
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer, wheel, handle, extrude_yz
from rocco_bathroom import connect
from rocco_planters import pot, wood_texture
from authored_models import project_front, pole_base


def tilt(mesh, degrees, y0=0, z0=0):
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    mesh.faces = [
        (
            [
                (x, y0 + (y - y0) * c - (z - z0) * s, z0 + (y - y0) * s + (z - z0) * c)
                for x, y, z in ps
            ],
            mat,
            uv,
        )
        for ps, mat, uv in mesh.faces
    ]
    return mesh


def spike(mesh, start, end, radius, color):
    axis = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    lateral = math.hypot(axis[0], axis[1])
    u = (axis[1] / lateral, -axis[0] / lateral, 0)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    ring = [
        tuple(
            start[k]
            + radius
            * (u[k] * math.cos(j * math.pi / 2) + v[k] * math.sin(j * math.pi / 2))
            for k in range(3)
        )
        for j in range(4)
    ]
    mesh.face(ring[::-1], color)
    for j in range(4):
        mesh.face([ring[j], ring[(j + 1) % 4], end], color)


def hollow_drum(radius, height, body, base=0):
    m = Mesh()
    n = 16

    def ring(r, z):
        return [
            (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z + base)
            for i in range(n)
        ]

    rings = [
        ring(radius * 0.93, 0.02),
        ring(radius, 0.08),
        ring(radius, height - 0.06),
        ring(radius * 0.96, height),
    ]
    for lower, upper in zip(rings, rings[1:]):
        connect(m, lower, upper, body)
    inner = ring(radius * 0.89, height)
    floor = ring(radius * 0.84, 0.08)
    connect(m, rings[-1], inner, body)
    connect(m, floor, inner, body, False)
    m.face(floor, "darkwood")
    m.face(rings[0][::-1], body)
    for z in (0.08, height * 0.35, height * 0.70, height - 0.04):
        m.torus(0, 0, base + z, radius, 0.007, body, 16, 4)
    return m


def small_cup(mesh, x, y, z, body, images):
    mesh.add(pot(body, 0.048, 0.10, "ceramic").transformed(dx=x, dy=y, dz=z))
    hoop = Mesh()
    hoop.torus(0, 0, 0, 0.028, 0.007, body, 10, 4)
    hoop.faces = [
        (
            [(a + x + 0.058, b * 0.2 + y, c + z + 0.055) for a, c, b in ps][::-1],
            mat,
            uv[::-1],
        )
        for ps, mat, uv in hoop.faces
    ]
    mesh.add(hoop)


def hanging_fabric(mesh, side, cloth):
    rng = random.Random(773)
    for i in range(10):
        a = -0.34 + i * 0.068
        b = a + 0.068
        low = 0.12 + rng.uniform(0, 0.04)
        if side == "front":
            points = [
                (a, 0.365, 0.36),
                (b, 0.365, 0.36),
                (b, 0.38, low),
                (a, 0.38, low + 0.015),
            ]
        else:
            sign = 1 if side == "right" else -1
            points = [
                (sign * 0.455, a, 0.53),
                (sign * 0.455, b, 0.53),
                (sign * (0.46 + 0.015 * math.sin(i)), b, low),
                (sign * (0.46 + 0.015 * math.sin(i + 1)), a, low + 0.015),
            ]
        for tri in (
            (points[0], points[1], points[2]),
            (points[0], points[2], points[3]),
        ):
            mesh.face(tri, cloth)
            mesh.face(tri[::-1], cloth)


def sandbag(mesh, x, y, z, rx, ry, rz, color, seam):
    n = 16
    rings = []

    # Exact axes prevent sliver triangles when a bag crosses a grid boundary.
    def root(value):
        return 0 if abs(value) < 1e-12 else math.copysign(math.sqrt(abs(value)), value)

    for scale, h in (
        (0.46, -0.95),
        (0.80, -0.72),
        (0.98, -0.25),
        (0.98, 0.30),
        (0.78, 0.76),
        (0.40, 0.95),
    ):
        row = []
        for j in range(n):
            a = j * math.tau / n
            c, t = math.cos(a), math.sin(a)
            row.append((x + rx * scale * root(c), y + ry * scale * root(t), z + rz * h))
        rings.append(row)
    for lower, upper in zip(rings, rings[1:]):
        connect(mesh, lower, upper, color)
    mesh.face(rings[0][::-1], color)
    for j in range(n):
        mesh.face(
            [rings[-1][j], rings[-1][(j + 1) % n], (x + 0.025, y + 0.015, z + rz)],
            color,
        )
    for a, b in zip(rings[2], rings[2][1:] + rings[2][:1]):
        mesh.segment(a, b, 0.002, seam, 4)


def chair(index, images):
    cozy = index >= 24
    m = Mesh()
    cloth = material(
        images,
        "cozy_chair_cloth" if cozy else "torn_chair_leather",
        (218, 207, 178) if cozy else (128, 57, 36),
    )
    edge = material(images, "chair_seam", (164, 143, 106) if cozy else (91, 36, 21))
    foam = material(images, "torn_chair_foam", (179, 143, 85))
    wood = material(images, "chair_feet", (106, 75, 35))
    for x in (-0.32, 0.32):
        for y in (-0.28, 0.28):
            m.box(
                x - 0.027,
                x + 0.027,
                y - 0.027,
                y + 0.027,
                0,
                0.12 if cozy else 0.06,
                wood,
            )
    chamfer(m, -0.40, 0.40, -0.34, 0.35, 0.07 if cozy else 0.035, 0.32, 0.035, cloth)
    m.ellipsoid(0, 0.04, 0.38, 0.34, 0.31, 0.085, cloth, 16, 5)
    top = 0.99 if cozy else 0.91
    profile = [
        (-0.41, 0.26),
        (0.41, 0.26),
        (0.41, top - 0.09),
        (0.36, top - 0.025),
        (0.30, top),
        (-0.30, top),
        (-0.36, top - 0.025),
        (-0.41, top - 0.09),
    ]
    rear = [(x, -0.40, z) for x, z in profile]
    front = [(x, -0.22, z) for x, z in profile]
    m.face(rear, cloth)
    m.face(front[::-1], cloth)
    for j in range(len(profile)):
        k = (j + 1) % len(profile)
        m.face([rear[j], front[j], front[k], rear[k]], cloth)
    m.ellipsoid(
        0,
        -0.20,
        0.69 if cozy else 0.65,
        0.34,
        0.055,
        0.22 if cozy else 0.20,
        cloth,
        16,
        6,
    )
    for x in (-0.37, 0.37):
        chamfer(m, x - 0.09, x + 0.09, -0.34, 0.34, 0.22, 0.51, 0.035, cloth)
        m.ellipsoid(x, 0, 0.51, 0.09, 0.34, 0.10, cloth, 12, 5)
    if cozy:
        for side in ("front", "left", "right"):
            hanging_fabric(m, side, cloth)
        blue = material(images, "chair_blue_pillow", (147, 166, 169))
        pillow = Mesh()
        chamfer(pillow, -0.16, 0.16, -0.12, 0.12, 0, 0.07, 0.03, blue)
        m.add(tilt(pillow, -28).transformed(dy=-0.10, dz=0.48))
        m.face(
            [
                (-0.23, 0.17, 0.48),
                (-0.08, 0.17, 0.50),
                (-0.08, 0.36, 0.50),
                (-0.23, 0.36, 0.48),
            ],
            "paper",
        )
        m.face(
            [
                (-0.08, 0.17, 0.50),
                (0.07, 0.17, 0.48),
                (0.07, 0.36, 0.48),
                (-0.08, 0.36, 0.50),
            ],
            "white",
        )
        small_cup(
            m,
            0.32,
            -0.02,
            0.60,
            material(images, "chair_coffee_cup", (166, 125, 80)),
            images,
        )
    else:
        for x, y in ((-0.12, 0.12), (0.08, 0.18), (0.02, 0.02)):
            m.ellipsoid(x, y, 0.453, 0.11, 0.095, 0.014, foam, 9, 3)
        for x, z in ((-0.08, 0.79), (0.05, 0.74), (0.02, 0.83)):
            m.ellipsoid(x, -0.222, z, 0.10, 0.012, 0.05, foam, 9, 3)
        m.ellipsoid(-0.37, 0.05, 0.596, 0.06, 0.11, 0.008, foam, 8, 3)
        m.frustum(-0.12, -0.02, 0.46, 0.026, 0.026, 0.075, "green", 10)
        m.frustum(0.08, 0.20, 0.46, 0.025, 0.025, 0.045, "metal", 10)
        page = "torn_chair_paper"
        texture = Image.new("RGBA", (64, 32), (171, 177, 164, 255))
        draw = ImageDraw.Draw(texture)
        for y in range(3, 30, 4):
            draw.line((4, y, 58, y), fill=(79, 92, 87, 255), width=1)
        images[page] = texture
        m.face(
            [
                (-0.16, 0.13, 0.47),
                (0.03, 0.10, 0.47),
                (0.07, 0.34, 0.47),
                (-0.13, 0.36, 0.47),
            ],
            page,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return m


def dumpster(props, name, values, image, images):
    m = Mesh()
    blue = props.get("GroupName") == "Blue"
    body = material(
        images,
        "homeless_bin_blue" if blue else "homeless_bin_orange",
        (65, 72, 157) if blue else (173, 102, 54),
    )
    steel = material(images, "dumpster_steel", (92, 97, 84))
    cloth = material(images, "dumpster_canvas", (197, 181, 145))
    shade = material(images, "dumpster_patch", (133, 134, 104))
    m.box(-0.44, 1.44, -0.38, 0.38, 0.13, 0.18, body)
    for y in (-0.40, 0.40):
        m.box(-0.46, 1.46, y - 0.025, y + 0.025, 0.15, 1.10, body)
    for x in (-0.46, 1.46):
        m.box(x - 0.025, x + 0.025, -0.38, 0.38, 0.15, 1.10, body)
    for z in (0.17, 0.59, 1.07):
        for y in (-0.43, 0.43):
            m.box(-0.49, 1.49, y - 0.02, y + 0.02, z, z + 0.045, body)
    for x in (-0.47, 1.47):
        m.box(x - 0.025, x + 0.025, -0.43, 0.43, 1.07, 1.12, body)
    m = project_front(orient(m, props), name, values, image, images)
    detail = Mesh()
    for x in (-0.34, 1.34):
        for y in (-0.29, 0.29):
            wheel(detail, x, y, 0.065, 0.06, "black", steel)
    bed = material(images, "dumpster_bedding", (126, 123, 91))
    sandbag(detail, 0.5, 0.02, 0.93, 0.79, 0.30, 0.10, bed, shade)
    for x in (-0.10, 0.75):
        sandbag(detail, x, -0.03, 1.04, 0.23, 0.15, 0.06, cloth, shade)
    for x in (-0.44, 1.44):
        detail.segment((x, -0.38, 1.1), (x, -0.42, 2.0), 0.018, steel, 8)
    detail.segment((-0.44, -0.42, 2.0), (1.44, -0.42, 1.85), 0.018, steel, 8)
    lid = [
        (-0.43, -0.40, 1.12),
        (1.43, -0.40, 1.12),
        (1.43, -0.45, 1.82),
        (-0.43, -0.45, 1.98),
    ]
    for tri in ((lid[0], lid[1], lid[2]), (lid[0], lid[2], lid[3])):
        detail.face(tri, steel)
        detail.face(tri[::-1], steel)
    for i in range(16):
        a = -0.49 + i * 0.125
        b = a + 0.125

        def p(x, y):
            return (
                x,
                y,
                1.99
                - 0.075 * (x + 0.45)
                - 0.12 * math.sin((x + 0.45) * math.pi / 1.9)
                - (0.10 if y > -0.25 else 0),
            )

        points = [p(a, -0.43), p(b, -0.43), p(b, -0.08), p(a, -0.08)]
        for tri in (
            (points[0], points[1], points[2]),
            (points[0], points[2], points[3]),
        ):
            detail.face(tri, cloth)
            detail.face(tri[::-1], cloth)
    for j in range(10):
        y = -0.43 + j * 0.085
        end = y + 0.085
        top = lambda a: 1.86 - 0.78 * (a + 0.43)
        points = [
            (1.48, y, top(y)),
            (1.48, end, top(end)),
            (1.49 + 0.02 * math.sin(j), end, 0.91 + 0.06 * math.sin(j + 1)),
            (1.49 + 0.02 * math.sin(j + 1), y, 0.91 + 0.06 * math.sin(j)),
        ]
        for tri in (
            (points[0], points[1], points[2]),
            (points[0], points[2], points[3]),
        ):
            detail.face(tri, cloth)
            detail.face(tri[::-1], cloth)
    detail.box(1.505, 1.511, -0.20, 0.03, 1.13, 1.36, shade)
    m.add(project_front(orient(detail, props), name, values, image))
    return m


def make(owner, name, props, values, image, images):
    if owner != "Roccos_Tiles" or not name.startswith("Roccos_Tiles_Props_02_"):
        return None
    i = int(name.rsplit("_", 1)[1])
    m = Mesh()
    steel = material(images, "special_steel", (139, 143, 132))
    dark = material(images, "special_dark", (37, 42, 37))
    wood = material(images, "special_wood", (126, 86, 43))
    wood_texture(images, wood)
    if i in (22, 23, 24, 25):
        return project_front(
            orient(chair(i, images), props), name, values, image
        ), "Rocco reference " + (
            "covered reading chair" if i >= 24 else "torn leather chair"
        )
    if 8 <= i <= 15:
        return (
            dumpster(props, name, values, image, images),
            "Rocco reference " + props.get("GroupName", "") + " sheltered dumpster bed",
        )
    if i in (0, 1):
        paint = material(images, "gory_oven_green", (140, 165, 137))
        inside = material(images, "gory_oven_inside", (62, 69, 57))
        red = material(images, "oven_blood", (103, 37, 26))
        flesh = material(images, "oven_flesh", (150, 75, 53))
        m.box(-0.44, 0.44, -0.33, 0.33, 0.02, 0.07, paint)
        for x in (-0.44, 0.44):
            m.box(x - 0.025, x + 0.025, -0.33, 0.33, 0.04, 0.86, paint)
        m.box(-0.42, 0.42, -0.33, -0.295, 0.07, 0.86, paint)
        m.box(-0.42, 0.42, -0.29, 0.32, 0.12, 0.15, inside)
        m.box(-0.46, 0.46, -0.35, 0.35, 0.85, 0.91, paint)
        chamfer(m, -0.45, 0.45, -0.35, -0.27, 0.91, 1.00, 0.035, paint)
        m.box(-0.42, 0.42, 0.32, 0.35, 0.72, 0.85, paint)
        for x in (-0.27, -0.09, 0.09, 0.27):
            wheel(m, x, 0.365, 0.79, 0.022, paint, steel)
        for x in (-0.22, 0.22):
            for y in (-0.16, 0.16):
                m.frustum(x, y, 0.912, 0.078, 0.078, 0.008, dark, 12)
                m.torus(x, y, 0.925, 0.088, 0.006, steel, 12, 4)
        door = Mesh()
        chamfer(door, -0.42, 0.42, 0.32, 0.35, 0.12, 0.71, 0.008, paint)
        door.box(-0.33, 0.33, 0.351, 0.356, 0.23, 0.59, dark)
        handle(door, -0.23, 0.23, 0.355, 0.65, steel)
        m.add(tilt(door, -30, 0.32, 0.12))
        for x, z, r in ((-0.22, 0.41, 0.11), (0, 0.35, 0.13), (0.21, 0.46, 0.10)):
            loop = Mesh()
            loop.torus(0, 0, 0, r, 0.018, flesh, 14, 5)
            loop.faces = [
                (
                    [(a + x, c * 0.4 + 0.34, b * 0.65 + z) for a, b, c in ps][::-1],
                    mat,
                    uv[::-1],
                )
                for ps, mat, uv in loop.faces
            ]
            m.add(loop)
        m.ellipsoid(-0.22, -0.15, 0.965, 0.12, 0.10, 0.07, red, 12, 5)
        for j in range(6):
            m.segment(
                (-0.30 + j * 0.029, -0.20, 0.99),
                (-0.28 + j * 0.029, -0.09, 1.00 + 0.012 * math.sin(j)),
                0.012,
                flesh,
                6,
            )
        for z in (0.20, 0.35, 0.52):
            m.box(0.466, 0.468, -0.05, 0.08, z, z + 0.012, red)
        return (
            project_front(orient(m, props), name, values, image, images),
            "Rocco reference open bloodied gas oven",
        )
    if i in (2, 3):
        shirt = material(images, "rat_jersey", (124, 139, 140))
        skin = material(images, "rat_skin", (150, 123, 86))
        boot = material(images, "rat_boots", (86, 88, 75))
        m.segment((0, -0.04, 0), (0, -0.04, 2.15), 0.013, wood, 6)
        m.ellipsoid(0, 0, 1.48, 0.22, 0.12, 0.32, shirt, 12, 6)
        m.frustum(0, 0, 1.78, 0.055, 0.05, 0.10, skin, 8)
        for shoulder, elbow, hand in (
            ((-0.18, 0, 1.72), (-0.53, 0.02, 1.59), (-0.78, 0.02, 1.45)),
            ((0.18, 0, 1.72), (0.34, 0, 1.99), (0.60, 0, 2.10)),
        ):
            m.segment(shoulder, elbow, 0.063, shirt, 8)
            m.segment(elbow, hand, 0.042, skin, 8)
            m.ellipsoid(*hand, 0.04, 0.035, 0.045, skin, 8, 3)
        for hip, knee, ankle in (
            ((-0.10, 0, 1.23), (-0.16, 0.02, 0.92), (-0.10, 0.05, 0.60)),
            ((0.10, 0, 1.23), (0.16, -0.02, 1.02), (0.12, 0.12, 0.84)),
        ):
            m.segment(hip, knee, 0.070, shirt, 8)
            m.segment(knee, ankle, 0.045, skin, 8)
            m.ellipsoid(
                ankle[0],
                ankle[1] + 0.025,
                ankle[2] - 0.045,
                0.06,
                0.10,
                0.085,
                boot,
                8,
                4,
            )
        text = name + "_jersey"
        tex = Image.new("RGBA", (32, 16), (124, 139, 140, 255))
        draw = ImageDraw.Draw(tex)
        draw.text((6, 2), "RAT", fill=(136, 43, 26, 255))
        images[text] = tex
        m.face(
            [
                (-0.15, 0.12, 1.40),
                (-0.15, 0.12, 1.67),
                (0.15, 0.12, 1.67),
                (0.15, 0.12, 1.40),
            ],
            text,
            [(0, 1), (0, 0), (1, 0), (1, 1)],
        )
        for z in (1.22, 1.245):
            belt = Mesh()
            belt.torus(0, 0, z, 0.15, 0.008, "lightwood", 16, 4)
            belt.faces = [
                ([(x, y * 0.65, h) for x, y, h in ps], mat, uv)
                for ps, mat, uv in belt.faces
            ]
            m.add(belt)
        if i == 2:
            m.faces = [
                (
                    [(-x, y, z) for x, y, z in ps][::-1],
                    mat,
                    [(1 - u, v) for u, v in uv[::-1]] if mat == text else uv[::-1],
                )
                for ps, mat, uv in m.faces
            ]
        return (
            project_front(orient(m, props), name, values, image),
            "Rocco reference headless RAT effigy on pole",
        )
    if 4 <= i <= 7:
        white = material(images, "c4_mailbox_ivory", (193, 195, 185))
        red = material(images, "mailbox_flag", (155, 44, 33))
        bomb = material(images, "mailbox_charge", (149, 137, 79))
        m.box(
            -0.017,
            0.017,
            -0.017,
            0.017,
            0,
            0.67,
            material(images, "mailbox_wood_post", (103, 73, 52)),
        )
        for x in (-0.13, 0.13):
            m.box(x - 0.008, x + 0.008, -0.20, 0.18, 0.64, 0.81, white)
        m.box(-0.13, 0.13, -0.20, 0.18, 0.64, 0.66, white)
        m.box(-0.13, 0.13, -0.20, -0.185, 0.65, 0.81, white)
        rings = []
        for y in (-0.20, 0.18):
            rings.append(
                [
                    (
                        0.13 * math.cos(j * math.pi / 12),
                        y,
                        0.81 + 0.13 * math.sin(j * math.pi / 12),
                    )
                    for j in range(13)
                ]
            )
        m.face(rings[0], white)
        for j in range(12):
            m.face([rings[0][j], rings[1][j], rings[1][j + 1], rings[0][j + 1]], white)
        m.ellipsoid(0, 0.30, 0.64, 0.13, 0.14, 0.009, white, 16, 3)
        m.box(0.14, 0.148, -0.10, -0.08, 0.77, 0.94, red)
        m.box(0.14, 0.15, -0.10, 0.01, 0.88, 0.94, red)
        m.box(-0.10, 0.10, 0.03, 0.18, 0.67, 0.81, bomb)
        for x in (-0.04, 0.04):
            m.box(x - 0.008, x + 0.008, 0.025, 0.185, 0.67, 0.815, dark)
        m.box(-0.035, 0.035, 0.186, 0.19, 0.72, 0.77, "black")
        for x in (-0.06, 0.01, 0.07):
            path = [
                (x, 0.192, 0.79),
                (x + 0.025, 0.22, 0.83),
                (x + 0.04, 0.23, 0.68),
                (x + 0.03, 0.27, 0.65),
            ]
            for a, b in zip(path, path[1:]):
                m.segment(a, b, 0.004, red, 5)
        base = pole_base(values, image)
        if base is None:
            raise ValueError("No verified mail-box pole base: " + name)
        return (
            orient(m, props).transformed(dx=base[0], dy=base[1]),
            "Rocco reference open C4 mailbox",
        )
    if 16 <= i <= 19:
        color = ((156, 102, 55), (155, 158, 145), (86, 108, 71), (159, 151, 100))[
            i - 16
        ]
        paint = material(images, "spiked_barrel_" + str(i), color)
        base = 0.14 if i == 17 else 0
        m = hollow_drum(0.29, 0.76, paint, base)
        if i == 17:
            m.frustum(0, 0, base + 0.745, 0.276, 0.276, 0.015, paint, 16)
            m.torus(0, 0, 0.08, 0.31, 0.065, "black", 20, 6)
            for j in range(16):
                tread = Mesh()
                tread.box(0.355, 0.375, -0.015, 0.015, 0.035, 0.12, "darkmetal")
                m.add(tread.transformed(j * 22.5))
        for z, phase in ((0.29, 0), (0.51, math.pi / 4)):
            for j in range(4):
                a = phase + j * math.pi / 2
                x, y = 0.285 * math.cos(a), 0.285 * math.sin(a)
                spike(
                    m,
                    (x, y, z + base),
                    (0.49 * math.cos(a), 0.49 * math.sin(a), z + base + 0.045),
                    0.035,
                    material(images, "spike_aged_wood", (119, 108, 87)),
                )
        if i == 19:
            m.frustum(0, 0, 0.745, 0.275, 0.275, 0.015, paint, 16)
            for y in (-0.15, 0, 0.15):
                plank = Mesh()
                plank.box(-0.24, 0.24, y - 0.035, y + 0.035, 0.76, 0.79, wood)
                m.add(plank.transformed(25))
        elif i != 17:
            m.frustum(0, 0, 0.755, 0.25, 0.25, 0.01, dark, 16)
            rng = random.Random(i)
            if i == 16:
                for x, y, z in (
                    (-0.10, -0.02, 0.82),
                    (0.04, -0.04, 0.86),
                    (0.13, 0.04, 0.80),
                ):
                    m.ellipsoid(x, y, z, 0.10, 0.08, 0.06, "paper", 9, 3)
            for j in range(18):
                x, y = rng.uniform(-0.20, 0.20), rng.uniform(-0.17, 0.17)
                m.segment(
                    (x, y, 0.72),
                    (x + rng.uniform(-0.07, 0.07), y, 0.84 + rng.random() * 0.14),
                    0.005,
                    "lightwood" if i == 18 else "rust",
                    4,
                )
        return project_front(
            orient(m, props), name, values, image, images
        ), "Rocco reference spiked drum " + str(i)
    if i in (20, 21, 28, 29):
        tall = i < 22
        width, depth, height = (0.90, 0.50, 2.0) if tall else (0.72, 0.44, 0.80)
        back = -0.47 if tall else -0.38
        front = back + depth
        m.box(-width / 2, width / 2, back, back + 0.025, 0, height, wood)
        for x in (-width / 2, width / 2):
            m.box(x - 0.02, x + 0.02, back, front, 0, height, wood)
        levels = (0.05, 0.72, 1.32, 1.96) if tall else (0.04, 0.40, 0.78)
        for j, z in enumerate(levels):
            if tall and j in (1, 2):
                m.box(
                    -width / 2 + 0.025, -0.13, back + 0.025, front, z, z + 0.035, wood
                )
                m.box(0.22, width / 2 - 0.025, back + 0.025, front, z, z + 0.035, wood)
            else:
                m.box(-width / 2, width / 2, back, front, z, z + 0.035, wood)
        if tall:
            m.segment(
                (-0.25, back + 0.10, 0.10), (0.15, front - 0.03, 0.50), 0.025, wood, 4
            )
            m.frustum(0.16, front - 0.07, 0.09, 0.025, 0.025, 0.08, "rust", 8)
        body = project_front(orient(m, props), name, values, image, images)
        if not tall:
            shoes = Mesh()
            for z, trim in ((0.08, "blue"), (0.44, "green")):
                for x in (-0.07, 0.07):
                    shoes.ellipsoid(
                        x, -0.10, z + 0.025, 0.05, 0.105, 0.028, "white", 10, 4
                    )
                    shoes.ellipsoid(
                        x, -0.16, z + 0.045, 0.044, 0.042, 0.025, trim, 8, 3
                    )
            body.add(orient(shoes, props))
        return body, "Rocco reference damaged " + (
            "tall bookcase" if tall else "two-level shoe shelf"
        )
    if i == 26:
        m = pot(wood, 0.29, 0.69, "plainwood")
        for z in (0.13, 0.37, 0.61):

            def radius(h):
                return (
                    0.29
                    * (
                        0.83 + (0.98 - 0.83) * h / 0.3795
                        if h <= 0.3795
                        else 0.98 + (0.96 - 0.98) * (h - 0.3795) / (0.69 - 0.3795)
                    )
                    + 0.003
                )

            lower = [
                (
                    radius(z - 0.022) * math.cos(j * math.tau / 16),
                    radius(z - 0.022) * math.sin(j * math.tau / 16),
                    z - 0.022,
                )
                for j in range(16)
            ]
            upper = [
                (
                    radius(z + 0.022) * math.cos(j * math.tau / 16),
                    radius(z + 0.022) * math.sin(j * math.tau / 16),
                    z + 0.022,
                )
                for j in range(16)
            ]
            connect(m, lower, upper, steel)
        rng = random.Random(726)
        for j in range(7):
            a = j * 2.39996
            r = 0.19 * math.sqrt(j / 7)
            bundle = Mesh()
            color = "orange" if j % 2 else "lightwood"
            for x in (-0.018, 0.018):
                for y in (-0.018, 0.018):
                    bundle.frustum(x, y, 0, 0.017, 0.017, 0.25, color, 8)
            for z in (0.045, 0.16):
                for y in (-0.036, 0.036):
                    bundle.box(
                        -0.037, 0.037, y - 0.004, y + 0.004, z, z + 0.027, "potgreen"
                    )
                for x in (-0.036, 0.036):
                    bundle.box(
                        x - 0.004, x + 0.004, -0.036, 0.036, z, z + 0.027, "potgreen"
                    )
            bundle.segment((0, 0, 0.25), (0.02, 0, 0.285), 0.003, dark, 4)
            m.add(
                tilt(bundle, rng.uniform(-28, 28)).transformed(
                    j * 55, dx=r * math.cos(a), dy=r * math.sin(a), dz=0.64
                )
            )
        return m, "Rocco reference dynamite-filled banded barrel"
    if i == 27:
        yellow = material(images, "broken_turret_housing", (172, 164, 112))
        copper = material(images, "broken_turret_wires", (138, 56, 32))
        for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
            m.segment(
                (0.40 * math.cos(a), 0.40 * math.sin(a), 0.025),
                (0, 0, 0.79),
                0.020,
                steel,
                8,
            )
        m.frustum(0, 0, 0.73, 0.08, 0.08, 0.12, dark, 12)
        m.box(-0.11, 0.11, -0.12, 0.14, 0.85, 1.28, dark)
        m.ellipsoid(0, 0.02, 1.30, 0.12, 0.18, 0.20, dark, 12, 5)
        for x in (-0.16, 0.16):
            for j in range(8):
                a = j * math.pi / 8
                b = (j + 1) * math.pi / 8
                outer = [
                    (0.20 * math.cos(a), 1.38 + 0.20 * math.sin(a)),
                    (0.20 * math.cos(b), 1.38 + 0.20 * math.sin(b)),
                ]
                inner = [
                    (0.15 * math.cos(a), 1.38 + 0.15 * math.sin(a)),
                    (0.15 * math.cos(b), 1.38 + 0.15 * math.sin(b)),
                ]
                profile = [outer[0], outer[1], inner[1], inner[0]]
                extrude_yz(m, x - 0.025, x + 0.025, profile, yellow)
            extrude_yz(
                m,
                x - 0.025,
                x + 0.025,
                [(0.28, 1.02), (0.38, 0.98), (0.20, 1.45), (0.12, 1.43)],
                yellow,
            )
            pivot = Mesh()
            pivot.frustum(0, 0, 0, 0.055, 0.055, 0.035, steel, 12)
            pivot.faces = [
                ([(c + x, a, b + 1.25) for a, b, c in ps], mat, uv)
                for ps, mat, uv in pivot.faces
            ]
            m.add(pivot)
        m.box(-0.10, 0.10, -0.18, -0.12, 1.23, 1.58, steel)
        m.box(-0.10, 0.10, -0.15, 0.10, 1.58, 1.62, yellow)
        m.segment((0, 0.10, 1.30), (0, 0.34, 1.20), 0.034, dark, 10)
        m.segment((0, 0.33, 1.20), (0, 0.39, 1.18), 0.040, steel, 10)
        m.box(0.12, 0.23, -0.15, 0.02, 1.57, 1.69, steel)
        m.box(
            0.121,
            0.232,
            0.021,
            0.027,
            1.59,
            1.67,
            material(images, "turret_display", (103, 113, 101)),
        )
        for j in range(4):
            x = -0.11 + j * 0.022
            path = [
                (x, 0.02, 1.50),
                (x - 0.12, 0.18, 1.40),
                (x - 0.16, 0.22, 1.13),
                (x - 0.12, 0.18, 1.04),
            ]
            for a, b in zip(path, path[1:]):
                m.segment(a, b, 0.004, copper if j % 2 else dark, 5)
        return (
            project_front(m, name, values, image, images),
            "Rocco reference damaged tripod turret",
        )
    if 30 <= i <= 33:
        green = material(images, "school_chair_green", (61, 75, 55))
        frame = material(images, "school_chair_frame", (38, 50, 36))
        plank = material(images, "school_chair_plywood", (158, 131, 84))
        if i < 32:
            m.box(-0.42, 0.42, -0.42, 0.42, 0.025, 0.06, plank)
            m.box(-0.38, 0.38, -0.38, 0.38, 0.075, 0.15, green)
            for x in (-0.37, 0.37):
                for y in (-0.37, 0.37):
                    m.segment((x, y, 0.10), (x, y, 0.91), 0.014, frame, 6)
            m.box(-0.35, 0.35, 0.355, 0.38, 0.12, 0.32, green)
            sack = material(images, "barrier_sandbag", (137, 114, 81))
            weave = Image.new("RGBA", (64, 64))
            for py in range(64):
                for px in range(64):
                    delta = (3 if px % 2 else -3) + (2 if py % 2 else -2)
                    weave.putpixel(
                        (px, py), (137 + delta, 114 + delta, 81 + delta, 255)
                    )
            images[sack] = weave
            for x, y, z, rx, ry in (
                (0, 0, 0.28, 0.34, 0.29),
                (-0.01, 0.015, 0.47, 0.33, 0.28),
                (0.02, -0.01, 0.66, 0.31, 0.27),
            ):
                sandbag(m, x, y, z, rx, ry, 0.12, sack, wood)
                m.segment(
                    (x - rx * 0.7, y - 0.04, z + 0.08),
                    (x + rx * 0.7, y - 0.04, z + 0.08),
                    0.003,
                    wood,
                    5,
                )
        else:
            seat = Mesh()
            seat.box(-0.39, 0.39, -0.39, 0.39, 0.50, 0.54, green)
            for x in (-0.35, 0.35):
                for y in (-0.35, 0.35):
                    seat.segment((x, y, 0.02), (x, y, 0.52), 0.014, frame, 6)
                seat.segment((x, -0.35, 0.50), (x, -0.35, 1.10), 0.014, frame, 6)
            seat.box(-0.37, 0.37, -0.37, -0.34, 0.80, 1.06, green)
            m.add(seat)
            upside = seat.transformed(180)
            upside.faces = [
                ([(x, y, 1.75 - z) for x, y, z in ps][::-1], mat, uv[::-1])
                for ps, mat, uv in upside.faces
            ]
            m.add(upside)
            for z in (1.10, 1.14):
                m.box(-0.42, 0.42, -0.42, 0.42, z, z + 0.025, plank)
        m = orient(m, props)
        if i < 32:
            m = project_front(m, name, values, image)
        return m, "Rocco reference " + (
            "sandbag chair barrier" if i < 32 else "inverted stacked school chairs"
        )
    if i in (34, 35):
        body = material(
            images,
            "clutter_table_oak" if i == 34 else "clutter_table_dark",
            (144, 106, 59) if i == 34 else (104, 54, 31),
        )
        m.frustum(0, 0, 0.08, 0.055, 0.05, 0.55, body, 12)
        for j in range(3):
            a = j * math.tau / 3
            m.segment(
                (0, 0, 0.14),
                (0.36 * math.cos(a), 0.36 * math.sin(a), 0.025),
                0.024,
                body,
                6,
            )
        for z in (0.60, 0.635, 0.67):
            m.frustum(0, 0, z, 0.51, 0.51, 0.028, body, 24)
        m.segment((0, -0.20, 0.69), (0, -0.20, 1.20), 0.035, body, 8)
        for j in range(3):
            a = math.pi / 4 + j * math.tau / 3
            m.segment(
                (0, -0.20, 1.20),
                (0.28 * math.cos(a), -0.20 + 0.28 * math.sin(a), 1.35),
                0.025,
                body,
                6,
            )
        if i == 34:
            box = material(images, "table_cardboard", (162, 135, 83))
            for x, y, z, w, d, h in (
                (0.14, 0.18, 0.70, 0.30, 0.27, 0.22),
                (-0.18, -0.04, 0.70, 0.22, 0.23, 0.16),
            ):
                m.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, box)
            small_cup(m, -0.27, 0.18, 0.70, "purple", images)
            m.frustum(0.29, -0.08, 0.70, 0.045, 0.045, 0.16, "red", 10)
            m.frustum(0.05, -0.20, 0.70, 0.055, 0.067, 0.10, "potgreen", 10)
            for x, y, z in ((0, -0.20, 1.04), (0.06, -0.17, 1.00), (0.08, -0.24, 1.07)):
                m.segment((0.05, -0.20, 0.79), (x, y, z), 0.004, "green", 5)
                m.ellipsoid(x, y, z, 0.022, 0.025, 0.012, "yellow", 8, 3)
        else:
            radio = material(images, "table_red_radio", (151, 62, 31))
            m.box(0.04, 0.34, 0.02, 0.22, 0.70, 0.96, radio)
            for x in (0.09, 0.17, 0.25):
                m.box(x - 0.025, x + 0.025, 0.221, 0.224, 0.80, 0.86, "black")
            for x in (0.09, 0.29):
                m.segment((x, 0.10, 0.96), (x, 0.10, 1.01), 0.009, dark, 6)
            m.segment((0.09, 0.10, 1.01), (0.29, 0.10, 1.01), 0.009, dark, 6)
            m.box(-0.32, -0.13, -0.03, 0.15, 0.70, 1.13, steel)
            for z, r in ((0.81, 0.05), (1.01, 0.035)):
                disc = Mesh()
                disc.frustum(0, 0, 0, r, r, 0.007, dark, 12)
                disc.faces = [
                    (
                        [(x - 0.225, c + 0.154, y + z) for x, y, c in ps][::-1],
                        mat,
                        uv[::-1],
                    )
                    for ps, mat, uv in disc.faces
                ]
                m.add(disc)
            placard = Mesh()
            placard.box(-0.09, 0.045, 0.30, 0.32, 0.70, 1.00, dark)
            label = name + "_placard"
            texture = Image.new("RGBA", (32, 48), (197, 181, 136, 255))
            draw = ImageDraw.Draw(texture)
            for py in (7, 14, 21, 28, 35):
                draw.line(
                    (4, py, 25 if py % 2 else 20, py), fill=(73, 66, 47, 255), width=2
                )
            images[label] = texture
            placard.face(
                [
                    (-0.075, 0.323, 0.72),
                    (-0.075, 0.323, 0.98),
                    (0.03, 0.323, 0.98),
                    (0.03, 0.323, 0.72),
                ],
                label,
                [(0, 1), (0, 0), (1, 0), (1, 1)],
            )
            m.add(tilt(placard, 12, 0.30, 0.7))
        return (
            m.transformed(dx=-0.094, dy=-0.047),
            "Rocco reference "
            + ("boxed oak" if i == 34 else "radio and speaker")
            + " round table stack",
        )
    raise ValueError("Unreviewed special prop index: " + name)
