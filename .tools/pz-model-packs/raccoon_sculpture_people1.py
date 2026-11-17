"""Pale hooded standing sculpture with draped robe and elongated held object."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image
from model_geometry import Mesh, Atlas

NAMES = {"shisan_furniture_5_58", "shisan_furniture_5_59"}
PREFIX = "sculpture_people1_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def connect(m, rows, key, caps=True):
    sides = len(rows[0])
    if caps:
        for row, reverse in ((rows[0], True), (rows[-1], False)):
            center = tuple(sum(p[j] for p in row) / len(row) for j in range(3))
            for i in range(sides):
                ps = [center, row[i], row[(i + 1) % sides]]
                m.face(ps[::-1] if reverse else ps, key)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            n = (i + 1) % sides
            ps = [a[i], a[n], b[n], b[i]]
            m.face(
                ps,
                key,
                [
                    (i / sides, j / (len(rows) - 1)),
                    ((i + 1) / sides, j / (len(rows) - 1)),
                    ((i + 1) / sides, (j + 1) / (len(rows) - 1)),
                    (i / sides, (j + 1) / (len(rows) - 1)),
                ],
            )


def normalize(v):
    length = math.sqrt(sum(q * q for q in v))
    return tuple(q / length for q in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sweep(m, path, radii, key, sides=12, cuff=False):
    rows = []
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        axis = normalize(tuple(b[j] - a[j] for j in range(3)))
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = normalize(cross(ref, axis))
        v = cross(axis, u)
        rows.append(
            [
                tuple(
                    p[j]
                    + radii[i]
                    * (
                        1
                        + (
                            0.14 * math.cos(k * math.tau * 5 / sides + i * 0.4)
                            if cuff
                            else 0
                        )
                    )
                    * (
                        u[j] * math.cos(k * math.tau / sides)
                        + v[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    connect(m, rows, key, caps=not cuff)
    if cuff:
        for i in range(sides):
            m.face([path[0], rows[0][(i + 1) % sides], rows[0][i]], key)
        p = path[-1]
        inner = [tuple(p[j] + 0.68 * (q[j] - p[j]) for j in range(3)) for q in rows[-1]]
        deep = tuple(
            p[j] + 0.045 * (path[-2][j] - p[j]) / math.dist(path[-2], p)
            for j in range(3)
        )
        inside = [
            tuple(deep[j] + 0.68 * (q[j] - p[j]) for j in range(3)) for q in rows[-1]
        ]
        for i in range(sides):
            n = (i + 1) % sides
            m.face([rows[-1][i], rows[-1][n], inner[n], inner[i]], key, UV)
            m.face([inner[i], inner[n], inside[n], inside[i]], key, UV)
        for i in range(sides):
            m.face([deep, inside[i], inside[(i + 1) % sides]], key)


def robe(m, key):
    sections = [
        (0.005, -0.155, 0.390, 0.250, 0.025),
        (0.005, -0.145, 0.375, 0.245, 0.13),
        (0.020, -0.095, 0.350, 0.220, 0.27),
        (0.025, -0.070, 0.335, 0.210, 0.40),
        (0.055, 0.025, 0.320, 0.180, 0.78),
        (0.055, 0.025, 0.330, 0.210, 1.12),
        (0.020, 0, 0.330, 0.225, 1.27),
        (0, -0.010, 0.325, 0.230, 1.40),
        (0, 0.018, 0.25, 0.18, 1.58),
        (0, -0.015, 0.26, 0.17, 1.82),
        (0, -0.020, 0.265, 0.15, 2.01),
        (0, 0, 0.19, 0.135, 2.13),
        (0, 0.012, 0.12, 0.105, 2.20),
        (0, 0.010, 0.080, 0.075, 2.28),
    ]
    rows = []
    for cx, cy, rx, ry, z in sections:
        ring = []
        for i in range(48):
            t = i * math.tau / 48
            amplitude = 0.034 if z < 0.5 else 0.021
            wave = amplitude * (
                0.72 * math.cos(10 * t + 3.3 * (1 - z / 2.2))
                + 0.28 * math.cos(15 * t - z * 2.1)
            )
            floor = 0 if z == 0.025 else z
            angle = math.pi / 4 if z <= 1.40 else 0.12
            xx = (rx + wave) * math.cos(t)
            yy = (ry + wave) * math.sin(t)
            pull = max(0, math.cos(t)) ** 4 * (
                0.10 * math.exp(-(((z - 2.0) / 0.20) ** 2))
                + 0.16 * math.exp(-(((z - 2.23) / 0.17) ** 2))
            )
            pull += (
                0.040 * max(0, -math.sin(t)) ** 8 + 0.015 * max(0, math.sin(t)) ** 8
            ) * math.exp(-(((z - 0.18) / 0.22) ** 2))
            ring.append(
                (
                    cx + xx * math.cos(angle) - yy * math.sin(angle) + pull,
                    cy + xx * math.sin(angle) + yy * math.cos(angle) - pull,
                    floor,
                )
            )
        rows.append(ring)
    connect(m, rows, key)


def hood(m, outer, inner):
    # The only aperture faces +Y; the rear is a continuous pale stone dome.
    count = 24
    front = []
    back = []
    mouth = []
    recess = []
    for i in range(count):
        t = i * math.tau / count
        sn, cs = math.sin(t), math.cos(t)
        front.append((0.185 * sn, 0.115 - 0.065 * max(0, -cs), 2.405 + 0.270 * cs))
        back.append((0.178 * sn, -0.065 - 0.060 * sn * sn, 2.405 + 0.310 * cs))
        mouth.append((0.112 * sn, 0.131 - 0.025 * max(0, -cs), 2.412 + 0.193 * cs))
        recess.append((0.103 * sn, 0.068, 2.412 + 0.181 * cs))
    mid = [
        (
            0.188 * math.sin(i * math.tau / count),
            0.020 - 0.035 * math.sin(i * math.tau / count) ** 2,
            2.405 + 0.314 * math.cos(i * math.tau / count),
        )
        for i in range(count)
    ]
    start = len(m.faces)
    for i in range(count):
        j = (i + 1) % count
        m.face(
            [front[i], front[j], mouth[j], mouth[i]],
            outer,
            [(i / count, 0), (j / count, 0), (j / count, 1), (i / count, 1)],
        )
        m.face([front[i], mid[i], mid[j], front[j]], outer, UV)
        m.face([mid[i], back[i], back[j], mid[j]], outer, UV)
        m.face([mouth[i], mouth[j], recess[j], recess[i]], inner, UV)
    previous = back
    for scale, y in ((0.66, -0.165), (0.28, -0.194)):
        row = [(x * scale, y, 2.415 + (z - 2.405) * scale) for x, yy, z in back]
        for i in range(count):
            j = (i + 1) % count
            m.face([previous[i], row[i], row[j], previous[j]], outer, UV)
        previous = row
    for i in range(count):
        j = (i + 1) % count
        m.face([(0, -0.202, 2.415), previous[j], previous[i]], outer)
        m.face([(0, 0.063, 2.412), recess[i], recess[j]], inner)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = ([(x * 0.85, y * 0.85 + 0.030, z) for x, y, z in ps], k, uv)


def face_head(m, key, shadow):
    # Shaped brow, recessed orbits, narrow nose and hollow cheeks share one shell.
    rows = []
    levels = [
        (2.25, 0.054, 0.058, 0.035),
        (2.30, 0.074, 0.066, 0.031),
        (2.35, 0.084, 0.073, 0.024),
        (2.40, 0.093, 0.078, 0.017),
        (2.445, 0.096, 0.072, 0.015),
        (2.475, 0.095, 0.066, 0.010),
        (2.505, 0.092, 0.091, 0.004),
        (2.55, 0.083, 0.083, -0.004),
        (2.59, 0.056, 0.058, -0.012),
    ]
    for z, rx, ry, cy in levels:
        row = []
        for i in range(20):
            t = i * math.tau / 20
            front = max(0, math.sin(t))
            nose = (
                0.055 * front**16
                if abs(z - 2.445) < 0.001
                else (0.020 * front**12 if z == 2.475 else 0)
            )
            cheek = -0.012 * front**3 if z == 2.40 else 0
            row.append(
                (rx * math.cos(t), cy + ry * math.sin(t) + nose + cheek + 0.070, z)
            )
        rows.append(row)
    head = Mesh()
    connect(head, rows, key)
    for i, (ps, mat, uv) in enumerate(head.faces):
        z = sum(p[2] for p in ps) / len(ps)
        x = sum(p[0] for p in ps) / len(ps)
        y = sum(p[1] for p in ps) / len(ps)
        if 2.455 < z < 2.505 and 0.022 < abs(x) < 0.083 and y > 0.10:
            mat = shadow
        out = []
        for x, y, z in ps:
            yy = y - 0.06
            zz = z - 2.36
            a = math.radians(18)
            out.append(
                (
                    x * 0.95,
                    0.09 + math.cos(a) * yy + math.sin(a) * zz,
                    2.36 - math.sin(a) * yy + math.cos(a) * zz,
                )
            )
        head.faces[i] = (out, mat, uv)
    m.add(head)


def held(m, key):
    # Closed elongated flat object; identity is unresolved, no new writing.
    x0, x1 = -0.225, 0.42
    y0, y1 = 0.313, 0.357

    def p(x, y, z):
        return (x, y, z + 0.40 * (x + 0.32))

    a, b, c, d = p(x0, y0, 1.577), p(x1, y0, 1.577), p(x1, y1, 1.577), p(x0, y1, 1.577)
    e, f, g, h = [(x, y, z + 0.018) for x, y, z in (a, b, c, d)]
    for ps in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        m.face(ps, key, UV)
    for x in (x0, x1):
        z = 1.59 + 0.4 * (x + 0.32)
        m.segment((x, 0.307, z), (x, 0.363, z), 0.014, key, 10)


def bake_source_surfaces(
    mesh, images, art, stone, cloth, facekey, preferred, occluders
):
    views = []
    from PIL import ImageDraw, ImageFilter

    for sprite, turn, camera, facepoly in (
        (
            "shisan_furniture_5_58",
            0,
            (0.612372, 0.612372, 0.5),
            [(35, 27), (46, 30), (52, 44), (48, 59), (39, 57), (32, 41)],
        ),
        (
            "shisan_furniture_5_59",
            270,
            (-0.612372, 0.612372, 0.5),
            [(78, 35), (89, 34), (95, 43), (96, 55), (84, 59), (77, 48)],
        ),
    ):
        values, pixels = art[sprite]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(pixels, (values[4], values[5]))
        opaque = (
            canvas.getchannel("A")
            .point(lambda a: 255 if a >= 235 else 0)
            .filter(ImageFilter.MinFilter(3))
        )
        face = Image.new("L", (128, 256))
        ImageDraw.Draw(face).polygon(facepoly, fill=255)
        garment = opaque.copy()
        d = ImageDraw.Draw(garment)
        d.polygon(facepoly, fill=0)
        occlusion = Image.new("L", (128, 256))
        od = ImageDraw.Draw(occlusion)
        for triangle in occluders:
            coords = []
            for x, y, z in triangle:
                x -= 0.022
                y += 0.147
                if turn:
                    x, y = y - 0.047, -x - 0.047
                    z *= 0.950
                else:
                    z *= 0.990
                coords.append((64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z))
            od.polygon(coords, fill=255)
        occlusion = occlusion.filter(ImageFilter.MaxFilter(3))
        garment = Image.composite(Image.new("L", (128, 256)), garment, occlusion)
        face = Image.composite(opaque, Image.new("L", (128, 256)), face)
        views.append(
            (
                turn,
                camera,
                canvas,
                garment.filter(ImageFilter.GaussianBlur(0.7)),
                face.filter(ImageFilter.GaussianBlur(0.7)),
            )
        )

    def project(point, turn):
        x, y, z = point
        x -= 0.022
        y += 0.147
        if turn:
            x, y = y, -x
            x -= 0.047
            y -= 0.047
            z *= 0.950
        else:
            z *= 0.990
        return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z

    # Project the selected source finish continuously across actual mesh facets.
    for view_index, (turn, camera, canvas, garment, face) in enumerate(views):
        for part, mask in (("cloth", garment), ("face", face)):
            k = PREFIX + "photo_" + part + str(view_index)
            if k not in images:
                base = Image.new("RGBA", canvas.size, (215, 213, 201, 255))
                bright = canvas.copy()
                for yy in range(256):
                    for xx in range(128):
                        r, g, b, a = bright.getpixel((xx, yy))
                        bright.putpixel(
                            (xx, yy),
                            (
                                min(255, round(r * 1.10)),
                                min(255, round(g * 1.10)),
                                min(255, round(b * 1.10)),
                                255,
                            ),
                        )
                images[k] = Image.composite(bright, base, mask)
    for i, (ps, mat, uv) in enumerate(mesh.faces):
        z = sum(p[2] for p in ps) / 3
        if mat not in (cloth, facekey) and not (mat == stone and z > 2.10):
            continue
        a, b, c = ps
        n = normalize(
            cross(
                tuple(b[j] - a[j] for j in range(3)),
                tuple(c[j] - a[j] for j in range(3)),
            )
        )
        if n[1] < -0.35:
            continue
        dots = [sum(n[j] * v[1][j] for j in range(3)) for v in views]
        view = (
            preferred
            if dots[preferred] > 0.12
            else (1 - preferred if dots[1 - preferred] > 0.22 else None)
        )
        if view is None:
            continue
        part = "face" if mat == facekey else "cloth"
        coords = []
        for point in ps:
            x, y = project(point, views[view][0])
            coords.append((x / 127, y / 255))
        if any(v < 0 or v > 1 for pair in coords for v in pair):
            continue
        mesh.faces[i] = (ps, PREFIX + "photo_" + part + str(view), coords)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Both sculpture source facings are required")
    stone = PREFIX + "stone"
    cloth = PREFIX + "carved_drapery"
    if stone not in images:
        sample = source_art["shisan_furniture_5_59"][1]
        patch = sample.crop((52, 112, 68, 136)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 235:
            raise ValueError("stone finish crossed source silhouette")
        patch.putalpha(255)
        finish = Image.blend(
            Image.new("RGBA", patch.size, (222, 220, 208, 255)), patch, 0.20
        ).resize((20, 30), Image.Resampling.BILINEAR)
        images[stone] = finish
        images[cloth] = finish.copy()
    shade = material(images, "recess_stone", (121, 118, 101))
    facekey = material(images, "face_stone", (187, 184, 162))
    m = Mesh()
    robe(m, cloth)
    m.faces = [(ps, k, [(u, 1 - v) for u, v in uv]) for ps, k, uv in m.faces]
    # Layered cowl joins torso and hood rather than separate mannequin spheres.
    rows = []
    for z, rx, ry, cy in (
        (2.08, 0.12, 0.09, 0.035),
        (2.15, 0.15, 0.12, 0.025),
        (2.23, 0.14, 0.12, 0.020),
        (2.32, 0.105, 0.09, 0.018),
    ):
        rows.append(
            [
                (
                    rx * math.cos(i * math.tau / 20),
                    cy + ry * math.sin(i * math.tau / 20),
                    z + 0.010 * math.cos(i * math.tau * 3 / 20),
                )
                for i in range(20)
            ]
        )
    connect(m, rows, stone)
    head_start = len(m.faces)
    face_head(m, facekey, shade)
    hood(m, stone, shade)
    a = math.radians(15)
    for i in range(head_start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (
            [
                (
                    x * math.cos(a) - (y - 0.02) * math.sin(a),
                    0.035 + x * math.sin(a) + (y - 0.02) * math.cos(a),
                    z + 0.025,
                )
                for x, y, z in ps
            ],
            k,
            uv,
        )
    cowl = Mesh()
    front = []
    back = []
    for j in range(6):
        row = []
        for i in range(9):
            x = -0.135 + i * 0.03375
            t = x / 0.135
            z = 2.345 - j * 0.041 + 0.055 * abs(t)
            y = (
                0.145
                + (1 - t * t) * (0.115 - j * 0.012)
                + 0.008 * math.cos(j * math.pi)
            )
            row.append((x, y, z))
        front.append(row)
        back.append([(x, y - 0.018, z) for x, y, z in row])
    for j in range(5):
        for i in range(8):
            cowl.face(
                [front[j][i], front[j + 1][i], front[j + 1][i + 1], front[j][i + 1]],
                stone,
                UV,
            )
            cowl.face(
                [back[j][i + 1], back[j + 1][i + 1], back[j + 1][i], back[j][i]],
                stone,
                UV,
            )
    for j in range(5):
        cowl.face([front[j][0], back[j][0], back[j + 1][0], front[j + 1][0]], stone, UV)
        cowl.face(
            [front[j + 1][-1], back[j + 1][-1], back[j][-1], front[j][-1]], stone, UV
        )
    for i in range(8):
        cowl.face([front[0][i + 1], back[0][i + 1], back[0][i], front[0][i]], stone, UV)
        cowl.face(
            [front[-1][i], back[-1][i], back[-1][i + 1], front[-1][i + 1]], stone, UV
        )
    cowl.faces = [(ps[::-1], k, uv[::-1]) for ps, k, uv in cowl.faces]
    m.add(cowl)
    # Draped hollow cuffs and continuous bent forearms grip the held object.
    for sign in (-1, 1):
        path = [
            (sign * 0.205, -0.005, 2.025),
            (sign * 0.282, -0.035, 1.856),
            (sign * 0.305, 0.005, 1.678),
            (sign * 0.296, 0.126, 1.590),
        ]
        sweep(m, path, [0.10, 0.135, 0.158, 0.115], cloth, 20, cuff=True)
    occluder_start = len(m.faces)
    sweep(
        m,
        [
            (-0.296, 0.080, 1.620),
            (-0.293, 0.126, 1.59),
            (-0.288, 0.243, 1.601),
            (-0.242, 0.337, 1.632),
        ],
        [0.060, 0.058, 0.049, 0.037],
        stone,
        12,
    )
    sweep(
        m,
        [
            (0.296, 0.080, 1.620),
            (0.293, 0.126, 1.625),
            (0.294, 0.235, 1.728),
            (0.268, 0.337, 1.823),
        ],
        [0.060, 0.057, 0.047, 0.035],
        stone,
        12,
    )
    for x, z in ((-0.242, 1.632), (0.268, 1.823)):
        sweep(
            m,
            [(x, 0.327, z), (x, 0.365, z + 0.006), (x, 0.390, z + 0.008)],
            [0.038, 0.039, 0.029],
            stone,
            8,
        )
        for i in range(4):
            xx = x + (i - 1.5) * 0.014
            m.segment((xx, 0.370, z + 0.013), (xx, 0.395, z - 0.009), 0.007, stone, 5)
        m.segment(
            (x - 0.035, 0.350, z + 0.012),
            (x - 0.018, 0.377, z + 0.032),
            0.010,
            stone,
            6,
        )
    held(m, stone)
    occluder_end = len(m.faces)
    # Two grounded feet emerge from the deep robe hem; no pedestal is invented.
    for x, y in ((-0.095, -0.060), (0.140, 0.053)):
        rows = []
        for yy, rx, rz, cz in (
            (-0.045, 0.040, 0.027, 0.027),
            (0.015, 0.054, 0.038, 0.038),
            (0.100, 0.050, 0.026, 0.026),
            (0.150, 0.035, 0.018, 0.018),
        ):
            rows.append(
                [
                    (
                        x + rx * math.cos(i * math.tau / 12),
                        y + yy,
                        cz + rz * math.sin(i * math.tau / 12),
                    )
                    for i in range(12)
                ]
            )
        temp = Mesh()
        connect(temp, rows, stone)
        # Y-axis rings must wind toward +Y, with an object-space ellipse.
        temp.faces = [(ps[::-1], k, uv[::-1]) for ps, k, uv in temp.faces]
        m.add(temp)
        for i in range(5):
            m.ellipsoid(
                x + (i - 2) * 0.015, y + 0.147, 0.018, 0.011, 0.014, 0.018, stone, 6, 4
            )
    # Triangulate curved facets before smoothing to retain native winding.
    triangles = Mesh()
    occluders = []
    for index, (ps, key, uv) in enumerate(m.faces):
        for j in range(1, len(ps) - 1):
            points = [ps[0], ps[j], ps[j + 1]]
            triangles.face(points, key, [uv[0], uv[j], uv[j + 1]])
            if occluder_start <= index < occluder_end:
                occluders.append(points)
    bake_source_surfaces(
        triangles,
        images,
        source_art,
        stone,
        cloth,
        facekey,
        0 if name.endswith("_58") else 1,
        occluders,
    )
    fit = 0.990 if props["Facing"] == "S" else 0.950
    triangles.faces = [
        ([(x, y, z * fit) for x, y, z in ps], k, uv) for ps, k, uv in triangles.faces
    ]
    # Recompute normals after the per-facing source projection fit.
    smooth_keys = {
        stone,
        cloth,
        facekey,
        *[
            PREFIX + "photo_" + part + str(i)
            for part in ("cloth", "face")
            for i in (0, 1)
        ],
    }
    # Source paint boundaries do not form physical creases in the carved stone.
    normal_mesh = Mesh()
    normal_mesh.faces = [
        (ps, stone if k in smooth_keys else k, uv) for ps, k, uv in triangles.faces
    ]
    normal_mesh.smooth({stone})
    triangles.face_normals = normal_mesh.face_normals
    for i, (ps, k, uv) in enumerate(triangles.faces):
        if i not in triangles.face_normals:
            continue
        a, b, c = ps
        n = normalize(
            cross(
                tuple(b[j] - a[j] for j in range(3)),
                tuple(c[j] - a[j] for j in range(3)),
            )
        )
        if any(
            sum(n[j] * nn[j] for j in range(3)) <= 0 for nn in triangles.face_normals[i]
        ):
            triangles.face_normals[i] = [n] * 3
    out = triangles.transformed(dx=-0.022, dy=0.147).transformed(
        {"S": 0, "E": 270}[props["Facing"]]
    )
    if props["Facing"] == "E":
        out = out.transformed(dx=-0.047, dy=-0.047)
    return (
        out,
        "Weathered pale hooded robed standing sculpture, bowed gaunt face, draped sleeves, grounded feet and elongated held object",
    )
