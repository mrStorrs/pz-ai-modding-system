"""Backless teal pedestal stool with a single angled T-shaped footrest."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import orient
from raccoon_the_ring import fit_reference

NAMES = {f"shisan_furniture_5_{i}" for i in range(52, 56)}


def solid(images, key, rgb):
    key = "bar_stool_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def finishes(images, art):
    key = "bar_stool_teal"
    if key not in images:
        v, im = art["shisan_furniture_5_52"]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        patch = c.crop((45, 160, 59, 164))
        if patch.getextrema()[3][0] < 240:
            raise ValueError("Seat finish intersects source alpha")
        patch.putalpha(255)
        images[key] = patch.resize((1, 1)).resize((16, 16))
    top = "bar_stool_source_cushion_top"
    if top not in images:
        v, im = art["shisan_furniture_5_52"]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        tex = Image.new("RGBA", (64, 64), images[key].getpixel((0, 0)))
        for iy in range(64):
            for ix in range(64):
                x = (ix / 63 - 0.5) * 0.544
                y = (iy / 63 - 0.5) * 0.544
                if x * x + y * y > 0.272**2:
                    continue
                px = round(52.5 + 64 * (x - y) * 0.78)
                py = round(164 + 32 * (x + y) * 0.78)
                color = canvas.getpixel((px, py))
                if (
                    color[3] >= 240
                    and color[1] > color[0] * 1.25
                    and color[2] > color[0] * 1.15
                    and color[1] >= images[key].getpixel((0, 0))[1] * 0.80
                    and color[2] >= images[key].getpixel((0, 0))[2] * 0.80
                ):
                    tex.putpixel((ix, iy), color)
        images[top] = tex
    return key


def metal_finish(mesh, images, key):
    texture = "bar_stool_polished_silver"
    if texture not in images:
        tex = Image.new("RGBA", (128, 32))
        for y in range(32):
            for x in range(128):
                a = x / 127 * math.tau * 2
                nz = y / 31 * 2 - 1
                strength = (1 - nz * nz) ** 0.5
                value = round(
                    175
                    + (28 * math.cos(a - 0.6) + 18 * math.cos(3 * a + 0.3)) * strength
                    + 12 * nz
                )
                tex.putpixel(
                    (x, y),
                    (
                        max(0, min(255, value - 2)),
                        max(0, min(255, value + 2)),
                        max(0, min(255, value)),
                        255,
                    ),
                )
        images[texture] = tex
    normals = {}
    for ps, mat, uv in mesh.faces:
        if mat != key:
            continue
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = sum(q * q for q in n) ** 0.5
        n = [q / length for q in n]
        for point in ps:
            old = normals.setdefault(point, [0, 0, 0])
            for j in range(3):
                old[j] += n[j]
    for i, (ps, mat, uv) in enumerate(mesh.faces):
        if mat != key:
            continue
        coordinates = []
        for point in ps:
            n = normals[point]
            length = sum(q * q for q in n) ** 0.5
            n = [q / length for q in n]
            coordinates.append(
                [((math.atan2(n[1], n[0]) / math.tau) % 1) / 2, (n[2] + 1) / 2]
            )
        if max(q[0] for q in coordinates) - min(q[0] for q in coordinates) > 0.25:
            for q in coordinates:
                if q[0] < 0.25:
                    q[0] += 0.5
        mesh.faces[i] = (ps, texture, coordinates)


def lathe(m, profile, key, sides=32):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j in range(len(rows)):
        a, b = rows[j], rows[(j + 1) % len(rows)]
        if profile[j][0] == 0 and profile[(j + 1) % len(rows)][0] == 0:
            continue
        for i in range(sides):
            k = (i + 1) % sides
            # Axis vertices need triangular caps rather than degenerate quads.
            if profile[j][0] == 0:
                m.face([a[i], b[k], b[i]], key, [(0.5, 0.5), (1, 0), (0, 0)])
            elif profile[(j + 1) % len(rows)][0] == 0:
                m.face([a[i], a[k], b[i]], key, [(0, 1), (1, 1), (0.5, 0.5)])
            else:
                m.face(
                    [a[i], a[k], b[k], b[i]],
                    key,
                    [
                        (i / sides, j / len(rows)),
                        ((i + 1) / sides, j / len(rows)),
                        ((i + 1) / sides, (j + 1) / len(rows)),
                        (i / sides, (j + 1) / len(rows)),
                    ],
                )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Bar Stool requires complete original source_art")
    teal = finishes(images, source_art)
    silver = solid(images, "silver", (165, 171, 167))
    edge = solid(images, "seat_band", (140, 147, 139))
    dark = solid(images, "post_dark", (74, 72, 53))
    shadow = solid(images, "rim_slots", (48, 56, 51))
    light = solid(images, "highlights", (191, 194, 179))
    m = Mesh()
    lathe(
        m,
        [
            (0, 0),
            (0.25, 0),
            (0.273, 0.013),
            (0.272, 0.033),
            (0.220, 0.057),
            (0.105, 0.080),
            (0.055, 0.105),
            (0, 0.105),
        ],
        silver,
        32,
    )
    m.frustum(0, 0, 0.078, 0.055, 0.043, 0.080, silver, 20)
    m.frustum(0, 0, 0.15, 0.039, 0.039, 0.13, silver, 20)
    m.frustum(0, 0, 0.28, 0.026, 0.026, 0.355, dark, 16)
    m.frustum(0, 0, 0.625, 0.045, 0.045, 0.065, silver, 20)
    m.frustum(0, 0, 0.69, 0.045, 0.055, 0.055, dark, 20)
    lathe(
        m,
        [
            (0, 0.739),
            (0.245, 0.739),
            (0.279, 0.752),
            (0.281, 0.771),
            (0.265, 0.785),
            (0, 0.785),
        ],
        edge,
        32,
    )
    cushion_start = len(m.faces)
    lathe(
        m,
        [
            (0, 0.781),
            (0.235, 0.781),
            (0.267, 0.792),
            (0.272, 0.811),
            (0.260, 0.830),
            (0.215, 0.840),
            (0, 0.842),
        ],
        teal,
        32,
    )
    for j in range(cushion_start, len(m.faces)):
        ps, k, uv = m.faces[j]
        if min(z for x, y, z in ps) >= 0.829:
            m.faces[j] = (
                ps,
                "bar_stool_source_cushion_top",
                [(x / 0.544 + 0.5, y / 0.544 + 0.5) for x, y, z in ps],
            )
    for i in range(16):
        a = i * math.tau / 16
        m.ellipsoid(
            0.278 * math.cos(a),
            0.278 * math.sin(a),
            0.759,
            0.009,
            0.009,
            0.0035,
            shadow,
            6,
            3,
        )
    # This asymmetric angled footrest follows the original's side-specific T bar.
    m.segment((0, 0, 0.20), (0, -0.31, 0.445), 0.015, silver, 10)
    m.segment((-0.145, -0.31, 0.445), (0.145, -0.31, 0.445), 0.017, silver, 12)
    for x in (-0.145, 0.145):
        m.ellipsoid(x, -0.31, 0.445, 0.020, 0.019, 0.019, light, 8, 4)
    metal_finish(m, images, silver)
    m = m.transformed(dy=0.22)
    return (
        fit_reference(orient(m, props), values, image),
        "Round teal backless bar stool with silver pedestal, dark telescoping post and single angled T footrest",
    )
