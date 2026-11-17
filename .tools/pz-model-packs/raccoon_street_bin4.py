"""Blue wheelie bin with molded recess, wheels, hinge bar and takeaway cup."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "street_bin4_"
NAMES = {"shisan_furniture_4_94", "shisan_furniture_4_95"}


def material(images, key, rgb):
    key = PREFIX + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def assets(images, name, image, source_art):
    body = PREFIX + "body"
    lid = PREFIX + "lid"
    if body not in images:
        source = source_art["shisan_furniture_4_94"][1]
        for key, bounds in ((body, (69, 75, 76, 83)), (lid, (24, 16, 35, 20))):
            patch = source.crop(bounds)
            if min(p[3] for p in patch.getdata()) < 245:
                raise ValueError("Bin finish crop includes alpha margin")
            patch = (
                patch.convert("RGB")
                .point(lambda v: min(255, round(v * 1.12)))
                .convert("RGBA")
                .resize((32, 32), Image.Resampling.BILINEAR)
            )
            images[key] = patch
    wheel = PREFIX + "rubber"
    if wheel not in images:
        patch = source_art["shisan_furniture_4_94"][1].crop((82, 108, 86, 112))
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Wheel finish crosses source alpha")
        images[wheel] = (
            patch.convert("RGB")
            .convert("RGBA")
            .resize((24, 24), Image.Resampling.BILINEAR)
        )
    front = PREFIX + name + "_front"
    side = PREFIX + name + "_side"
    if front not in images:
        quads = (
            ((9, 38, 11, 126, 46, 141, 46, 56), (48, 58, 48, 139, 82, 124, 88, 36))
            if name.endswith("_94")
            else ((45, 58, 45, 138, 84, 123, 87, 35), (45, 58, 45, 138, 9, 124, 3, 35))
        )
        for key, quad in ((front, quads[0]), (side, quads[1])):
            face = image.transform(
                (192, 256), Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
            )
            finish = images[body].resize(face.size)
            for y in range(256):
                for x in range(192):
                    r, g, b, a = face.getpixel((x, y))
                    # Remove photographed lifting hardware beneath its actual geometry.
                    if a >= 240 and (
                        not (key == front and 28 < x < 164 and 103 < y < 162)
                        or min(r, g, b) > 110
                    ):
                        finish.putpixel(
                            (x, y),
                            (
                                tuple(min(255, round(v * 1.15)) for v in (r, g, b))
                                + (255,)
                                if b > r * 1.5 and b > g * 1.1
                                else (r, g, b, 255)
                            ),
                        )
            images[key] = finish
    return body, lid, front, side


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def ring(w, d, z, edge):
    points = []
    for cx, cy, start in (
        (w / 2 - edge, -d / 2 + edge, -90),
        (w / 2 - edge, d / 2 - edge, 0),
        (-w / 2 + edge, d / 2 - edge, 90),
        (-w / 2 + edge, -d / 2 + edge, 180),
    ):
        for j in range(5):
            angle = math.radians(start + j * 22.5)
            points.append((cx + edge * math.cos(angle), cy + edge * math.sin(angle), z))
    return points


def loft(m, rows, key):
    m.face(rows[0][::-1], key, [(i / len(rows[0]), 0) for i in range(len(rows[0]))])
    m.face(rows[-1], key, [(i / len(rows[-1]), 1) for i in range(len(rows[-1]))])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def wheel(m, x, y, z, rubber, hub, wear):
    part = Mesh()
    sides = 20
    profile = [
        (0.02, -0.028),
        (0.10, -0.028),
        (0.126, -0.017),
        (0.13, 0),
        (0.126, 0.017),
        (0.10, 0.028),
        (0.02, 0.028),
    ]
    profile = profile[::-1]
    # Closed radial/axial profile, with hub closing the central axle bore.
    for k, (r, a) in enumerate(profile):
        rr, aa = profile[(k + 1) % len(profile)]
        for i in range(sides):
            t = i * math.tau / sides
            tt = (i + 1) * math.tau / sides
            part.face(
                [
                    (a, r * math.cos(t), r * math.sin(t)),
                    (aa, rr * math.cos(t), rr * math.sin(t)),
                    (aa, rr * math.cos(tt), rr * math.sin(tt)),
                    (a, r * math.cos(tt), r * math.sin(tt)),
                ],
                wear if k in (2, 3) else rubber,
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )
    part.segment((-0.031, 0, 0), (0.031, 0, 0), 0.022, hub, 12)
    for index, (ps, key, uv) in enumerate(part.faces):
        if key == rubber:
            part.faces[index] = (
                ps,
                key,
                [
                    (min(1, max(0, b / 0.26 + 0.5)), min(1, max(0, 0.5 - c / 0.26)))
                    for a, b, c in ps
                ],
            )
    m.add(part.transformed(dx=x, dy=y, dz=z))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("StreetBin4 requires complete original source_art")
    body, lid, front, side = assets(images, name, image, source_art)
    m = Mesh()
    dark = material(images, "recess", (5, 43, 72))
    rubber = material(images, "rubber", (39, 39, 33))
    metal = material(images, "hinge", (81, 65, 48))
    white = material(images, "cup_lid", (195, 200, 180))
    cup = material(images, "cup", (162, 135, 88))
    loft(
        m,
        [
            ring(0.57, 0.60, 0, 0.045),
            ring(0.61, 0.63, 0.70, 0.05),
            ring(0.70, 0.69, 1.095, 0.055),
        ],
        body,
    )
    loft(m, [ring(0.73, 0.72, 1.065, 0.055), ring(0.73, 0.72, 1.10, 0.055)], body)
    loft(
        m,
        [
            ring(0.78, 0.75, 1.10, 0.075),
            ring(0.78, 0.75, 1.132, 0.075),
            ring(0.75, 0.72, 1.14, 0.07),
        ],
        lid,
    )
    # Shallow twin panels leave the observed center channel below a rounded perimeter bead.
    for cx in (-0.171, 0.171):
        rows = [
            [(x + cx, y, z) for x, y, z in ring(0.32, 0.61, z, e)]
            for z, e in ((1.14, 0.035), (1.150, 0.035), (1.153, 0.045))
        ]
        loft(m, rows, lid)
    outer0 = ring(0.75, 0.72, 1.14, 0.07)
    outer1 = ring(0.75, 0.72, 1.157, 0.07)
    inner0 = ring(0.68, 0.65, 1.14, 0.05)
    inner1 = ring(0.68, 0.65, 1.157, 0.05)
    for i in range(len(outer0)):
        j = (i + 1) % len(outer0)
        for ps in (
            [outer0[i], outer0[j], outer1[j], outer1[i]],
            [inner0[j], inner0[i], inner1[i], inner1[j]],
            [outer1[i], outer1[j], inner1[j], inner1[i]],
            [outer0[j], outer0[i], inner0[i], inner0[j]],
        ):
            m.face(ps, lid, [(0, 1), (1, 1), (1, 0), (0, 0)])
    # Molded front uprights leave the middle body panel physically recessed.
    for x in (-0.245, 0.205):
        loft(
            m,
            [
                [
                    (x, 0.285, 0.015),
                    (x + 0.04, 0.285, 0.015),
                    (x + 0.04, 0.325, 0.015),
                    (x, 0.325, 0.015),
                ],
                [
                    (x, 0.335, 1.02),
                    (x + 0.04, 0.335, 1.02),
                    (x + 0.04, 0.385, 1.02),
                    (x, 0.385, 1.02),
                ],
            ],
            body,
        )
    for x in (-0.18, 0.18):
        box(m, x - 0.016, x + 0.016, 0.30, 0.385, 0.57, 0.62, dark)
    m.segment((-0.19, 0.382, 0.59), (0.19, 0.382, 0.59), 0.012, metal, 8)
    # Finite rear hinge rod and molded hinge knuckles support the closed lid.
    m.segment((-0.35, -0.34, 1.205), (0.35, -0.34, 1.205), 0.018, metal, 12)
    for x in (-0.30, -0.15, 0, 0.15, 0.30):
        box(m, x - 0.022, x + 0.022, -0.36, -0.315, 1.13, 1.195, body)
    wear = material(images, "wheel_edge_wear", (86, 85, 72))
    for x in (-0.33, 0.33):
        wheel(m, x, -0.27, 0.13, rubber, metal, wear)
    m.segment((-0.33, -0.27, 0.13), (0.33, -0.27, 0.13), 0.018, metal, 8)
    # Source takeaway cup rests on the closed lid, with a lipped pale cover.
    m.frustum(0.10, 0.30, 1.15, 0.024, 0.034, 0.12, cup, 16)
    m.frustum(0.10, 0.30, 1.27, 0.037, 0.037, 0.012, white, 16)
    m.frustum(0.10, 0.30, 1.282, 0.037, 0.031, 0.008, white, 16)
    m.frustum(0.10, 0.30, 1.290, 0.031, 0.031, 0.004, white, 16)
    # Preserve source face graphics across actual molded front/side surfaces.
    for index, (ps, mat, uv) in enumerate(m.faces):
        if mat != body:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(t * t for t in n))
        if n[1] > 0.8 * length:
            m.faces[index] = (
                ps,
                front,
                [
                    (min(1, max(0, (x + 0.35) / 0.70)), min(1, max(0, 1 - z / 1.10)))
                    for x, y, z in ps
                ],
            )
        elif n[0] > 0.8 * length:
            m.faces[index] = (
                ps,
                side,
                [
                    (min(1, max(0, (0.35 - y) / 0.70)), min(1, max(0, 1 - z / 1.10)))
                    for x, y, z in ps
                ],
            )
    m = m.transformed(0 if props["Facing"] == "S" else 270, scale=1.038)
    pixels = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    bounds = [min(p[j] for p in pixels) for j in (0, 1)] + [
        max(p[j] for p in pixels) for j in (0, 1)
    ]
    a = (values[4] + values[2] / 2 - (bounds[0] + bounds[2]) / 2) / 64
    b = (values[5] + values[3] / 2 - (bounds[1] + bounds[3]) / 2) / 32
    m = m.transformed(dx=(a + b) / 2, dy=(b - a) / 2)
    return (
        m,
        "Blue closed-lid wheelie bin with molded lifting recess, wheels, hinge bar, source stickers and takeaway cup",
    )
