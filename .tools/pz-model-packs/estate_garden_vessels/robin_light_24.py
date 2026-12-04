"""Finite ground-supported SPA-LG01 lantern with the source-visible light stones."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_light_{i}" for i in range(24, 28))
PREFIX = "estate_robin_light24_"
K = 78.383666

# Separate glowing stones are measured from each source-facing canvas.
STONES = {
    "robin_light_24": [
        (35.9, 209.8, 8, 6),
        (86.9, 209.4, 9, 6),
        (25.1, 219.7, 9, 6),
        (88.2, 226.1, 13, 7),
        (97.3, 220.8, 13, 8),
        (34.6, 221, 7, 5),
        (35.8, 225.2, 8, 5),
        (42.7, 205.7, 7, 6),
        (112, 225.5, 5, 4),
        (73.6, 238.6, 8, 4),
    ],
    "robin_light_25": [
        (105.4, 219.1, 6, 5),
        (95.9, 222.4, 9, 6),
        (36, 225.5, 5, 4),
        (44, 229.5, 8, 7),
        (82.3, 216.7, 8, 6),
        (22.6, 227.7, 8, 6),
    ],
    "robin_light_26": [
        (26.4, 219.6, 10, 6),
        (92.2, 221.7, 12, 11),
        (100.6, 225.5, 8, 6),
        (39.0, 210.4, 7, 4),
        (43, 211.7, 6, 5),
        (109.2, 222.6, 7, 6),
        (15.4, 222.4, 8, 4),
        (46.2, 231.8, 5, 4),
    ],
    "robin_light_27": [
        (26.6, 214.4, 6, 4),
        (35.9, 218.4, 5, 4),
        (40.7, 217.5, 6, 4),
        (82.8, 211.7, 9, 6),
        (93.6, 214.4, 8, 4),
        (104.2, 226.8, 5, 4),
    ],
}


def _face(mesh, points, material, outward, uv=None):
    points = [tuple(p) for p in points]
    a, b, c = (np.asarray(p, dtype=float) for p in points[:3])
    if np.dot(np.cross(b - a, c - a), np.asarray(outward, dtype=float)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _box(mesh, bounds, material, projected=False, back_material=None):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, outward in (
        ([a, d, c, b], (0, 0, -1)),
        ([e, f, g, h], (0, 0, 1)),
        ([a, b, f, e], (0, -1, 0)),
        ([d, h, g, c], (0, 1, 0)),
        ([a, e, h, d], (-1, 0, 0)),
        ([b, c, g, f], (1, 0, 0)),
    ):
        uv = None
        front = (
            np.dot(np.asarray(outward, dtype=float), np.asarray((0.6124, 0.6124, 0.5)))
            > 0
        )
        face_material = material if projected and front else (back_material or material)
        if projected and front:
            uv = [
                ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - K * z) / 256)
                for x, y, z in points
            ]
        _face(mesh, points, face_material, outward, uv)


def _tapered_prism(
    mesh, lower, upper, z0, z1, material, back_material, projected=False
):
    xb0, xb1, yb0, yb1 = lower
    xt0, xt1, yt0, yt1 = upper
    bottom = [(xb0, yb0, z0), (xb1, yb0, z0), (xb1, yb1, z0), (xb0, yb1, z0)]
    top = [(xt0, yt0, z1), (xt1, yt0, z1), (xt1, yt1, z1), (xt0, yt1, z1)]
    center = np.mean(np.asarray(bottom + top), axis=0)
    faces = [(bottom[::-1], (0, 0, -1)), (top, (0, 0, 1))]
    for i in range(4):
        j = (i + 1) % 4
        p, q, r, s = bottom[i], bottom[j], top[j], top[i]
        mid = np.mean(np.asarray([p, q, r, s]), axis=0)
        normal = np.asarray((mid[0] - center[0], mid[1] - center[1], 0))
        faces.append(([p, q, r, s], normal))
    for points, normal in faces:
        front = (
            projected
            and np.dot(
                np.asarray(normal, dtype=float), np.asarray((0.6124, 0.6124, 0.5))
            )
            > 0
        )
        uv = (
            [
                ((64 + 64 * (x - y)) / 128, (224 + 32 * (x + y) - K * z) / 256)
                for x, y, z in points
            ]
            if front
            else None
        )
        _face(mesh, points, material if front else back_material, normal, uv)


def _frame_ring(mesh, bounds, inner, z0, z1, material):
    x0, x1, y0, y1 = bounds
    ix0, ix1, iy0, iy1 = inner
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    hole = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
    for i in range(4):
        j = (i + 1) % 4
        ob, ot = (outer[i][0], outer[i][1], z0), (outer[j][0], outer[j][1], z0)
        ib, it = (hole[i][0], hole[i][1], z0), (hole[j][0], hole[j][1], z0)
        _face(mesh, [ob, ot, it, ib], material, (0, 0, -1))
        ob1, ot1 = (outer[i][0], outer[i][1], z1), (outer[j][0], outer[j][1], z1)
        ib1, it1 = (hole[i][0], hole[i][1], z1), (hole[j][0], hole[j][1], z1)
        _face(mesh, [ob1, ib1, it1, ot1], material, (0, 0, 1))
        side = (
            outer[i][0] + outer[j][0] - ix0 - ix1,
            outer[i][1] + outer[j][1] - iy0 - iy1,
            0,
        )
        _face(mesh, [ob, ot, ot1, ob1], material, side)
        inner_side = (
            ix0 + ix1 - hole[i][0] - hole[j][0],
            iy0 + iy1 - hole[i][1] - hole[j][1],
            0,
        )
        _face(mesh, [ib, it, it1, ib1], material, inner_side)


def _ellipsoid(mesh, center, radii, material, sides=8, rings=4):
    cx, cy, cz = center
    rx, ry, rz = radii
    profile = ((0.28, 0.88), (0.66, 1.0), (0.91, 0.58))
    rows = [
        [
            (
                cx + rx * radial * math.cos(math.tau * i / sides),
                cy + ry * radial * math.sin(math.tau * i / sides),
                cz + rz * (2 * height - 1),
            )
            for i in range(sides)
        ]
        for height, radial in profile
    ]
    bottom = [
        (
            cx + rx * 0.48 * math.cos(math.tau * i / sides),
            cy + ry * 0.48 * math.sin(math.tau * i / sides),
            0.0,
        )
        for i in range(sides)
    ]
    top = (cx, cy, cz + rz)
    _face(mesh, bottom, material, (0, 0, -1))
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [bottom[i], bottom[j], rows[0][j], rows[0][i]],
            material,
            (rows[0][i][0] - cx, rows[0][i][1] - cy, rows[0][i][2] / 2),
        )
        for k in range(len(rows) - 1):
            points = [rows[k][i], rows[k][j], rows[k + 1][j], rows[k + 1][i]]
            _face(
                mesh,
                points,
                material,
                (
                    sum(p[0] for p in points) / 4 - cx,
                    sum(p[1] for p in points) / 4 - cy,
                    sum(p[2] for p in points) / 4 - cz,
                ),
            )
        _face(
            mesh,
            [rows[-1][i], rows[-1][j], top],
            material,
            (rows[-1][i][0] - cx, rows[-1][i][1] - cy, rows[-1][i][2] - cz),
        )


def _palette(images, source, name):
    surfaces = {
        "wood": ((45, 197, 59, 204, 59, 206, 45, 199), (16, 3)),
        "dark": ((65, 229, 77, 223, 77, 225, 65, 231), (16, 3)),
        "pane": ((47, 203.5, 57, 208.5, 57, 210.5, 47, 205.5), (12, 3)),
        "pane_top": ((61, 197, 63, 197, 63, 199, 61, 199), (4, 3)),
    }
    materials = {}
    for material, (quad, dimensions) in surfaces.items():
        ax, ay, bx, by, cx, cy, dx, dy = quad
        key = PREFIX + name + "_" + material
        image = source.transform(
            dimensions,
            Image.Transform.QUAD,
            (ax, ay, dx, dy, cx, cy, bx, by),
            Image.Resampling.NEAREST,
        )
        if image.getchannel("A").getextrema()[0] < 200:
            raise ValueError(f"Lantern finish crosses the source silhouette: {key}")
        images[key] = image.convert("RGB").convert("RGBA")
        materials[material] = key
    return materials


def _world_from_pixel(u, v, z):
    diff = (u - 64) / 64
    summation = (v - 224 + K * z) / 32
    return ((summation + diff) / 2, (summation - diff) / 2)


def _lantern(mesh, mats):
    cx, cy = _world_from_pixel(61, 210, 0.10)
    half_bottom, half_top = 0.20, 0.17
    x0, x1, y0, y1 = (
        cx - half_bottom,
        cx + half_bottom,
        cy - half_bottom,
        cy + half_bottom,
    )
    topx0, topx1, topy0, topy1 = cx - 0.17, cx + 0.17, cy - 0.17, cy + 0.17

    def panel(bounds, material="wood", projected=False, back_material=None):
        _box(
            mesh,
            bounds,
            mats[material],
            projected=projected,
            back_material=mats[back_material] if back_material else None,
        )

    # The source shows a low square timber lantern, with three lit courses on
    # each visible side and four inset top panes.
    panel((x0 - 0.025, x1 + 0.025, y0 - 0.025, y1 + 0.025, 0, 0.035), "dark")
    panel((x0, x1, y0, y1, 0.035, 0.045), "wood")
    post = 0.032

    def half_at(z):
        return half_bottom + (half_top - half_bottom) * ((z - 0.035) / (0.23 - 0.035))

    for sx in (-1, 1):
        for sy in (-1, 1):
            hb, ht = half_at(0.045), half_at(0.23)
            bx0 = cx + (hb - post if sx > 0 else -hb)
            by0 = cy + (hb - post if sy > 0 else -hb)
            tx0 = cx + (ht - post if sx > 0 else -ht)
            ty0 = cy + (ht - post if sy > 0 else -ht)
            _tapered_prism(
                mesh,
                (bx0, bx0 + post, by0, by0 + post),
                (tx0, tx0 + post, ty0, ty0 + post),
                0.045,
                0.23,
                mats["dark"],
                mats["dark"],
            )

    # Continuous rails make each luminous panel a real framed opening.
    def rail(axis, side, z0, z1, width):
        h0, h1 = half_at(z0), half_at(z1)

        def bounds(h):
            if axis == "x":
                x0, x1 = (
                    (cx - h, cx - h + width) if side < 0 else (cx + h - width, cx + h)
                )
                return (x0, x1, cy - h + post, cy + h - post)
            y0, y1 = (cy - h, cy - h + width) if side < 0 else (cy + h - width, cy + h)
            return (cx - h + post, cx + h - post, y0, y1)

        _tapered_prism(mesh, bounds(h0), bounds(h1), z0, z1, mats["wood"], mats["wood"])

    for z in (0.045, 0.102, 0.159, 0.216):
        height = 0.014 if z == 0.045 else 0.012
        for axis in ("x", "y"):
            for side in (-1, 1):
                rail(axis, side, z, z + height, 0.022)
    # Pale opaque panes are backed by the opposite real panel faces.
    for z0, z1 in ((0.061, 0.097), (0.116, 0.154), (0.173, 0.211)):
        h0, h1 = half_at(z0), half_at(z1)
        for side in (-1, 1):
            xbounds0 = (
                (cx - h0, cx - h0 + 0.008, cy - h0 + post, cy + h0 - post)
                if side < 0
                else (cx + h0 - 0.008, cx + h0, cy - h0 + post, cy + h0 - post)
            )
            xbounds1 = (
                (cx - h1, cx - h1 + 0.008, cy - h1 + post, cy + h1 - post)
                if side < 0
                else (cx + h1 - 0.008, cx + h1, cy - h1 + post, cy + h1 - post)
            )
            _tapered_prism(mesh, xbounds0, xbounds1, z0, z1, mats["pane"], mats["pane"])
            ybounds0 = (
                (cx - h0 + post, cx + h0 - post, cy - h0, cy - h0 + 0.008)
                if side < 0
                else (cx - h0 + post, cx + h0 - post, cy + h0 - 0.008, cy + h0)
            )
            ybounds1 = (
                (cx - h1 + post, cx + h1 - post, cy - h1, cy - h1 + 0.008)
                if side < 0
                else (cx - h1 + post, cx + h1 - post, cy + h1 - 0.008, cy + h1)
            )
            _tapered_prism(mesh, ybounds0, ybounds1, z0, z1, mats["pane"], mats["pane"])
    # A single ring keeps the top rim closed around its actual opening.
    rim = 0.035
    inner = (topx0 + rim, topx1 - rim, topy0 + rim, topy1 - rim)
    _frame_ring(
        mesh,
        (topx0 - 0.012, topx1 + 0.012, topy0 - 0.012, topy1 + 0.012),
        inner,
        0.23,
        0.245,
        mats["wood"],
    )

    def dividers(low, high):
        gap = (high - low) / 3
        return (low + gap, low + gap * 2)

    div_x, div_y = dividers(*inner[:2]), dividers(*inner[2:])
    rail_radius = 0.0065
    for x in div_x:
        panel(
            (x - rail_radius, x + rail_radius, inner[2], inner[3], 0.233, 0.251), "wood"
        )
    for y in div_y:
        panel(
            (inner[0], inner[1], y - rail_radius, y + rail_radius, 0.232, 0.249), "wood"
        )

    def panes(low, high, cuts):
        a, b = cuts
        return (
            (low, a - rail_radius),
            (a + rail_radius, b - rail_radius),
            (b + rail_radius, high),
        )

    for xa, xb in panes(*inner[:2], div_x):
        for ya, yb in panes(*inner[2:], div_y):
            panel((xa, xb, ya, yb, 0.225, 0.239), "pane_top")
    return cx, cy


def _stones(mesh, source, name, images):
    for index, (u, v, w, h) in enumerate(STONES[name]):
        x0, y0 = math.floor(u - w / 2), math.floor(v - h / 2)
        sw, sh = math.ceil(w) + 2, math.ceil(h) + 2
        samples = []
        for dx in range(sw):
            for dy in range(sh):
                red, green, blue, alpha = source.getpixel((x0 + dx, y0 + dy))
                brown_stone = name == "robin_light_26" and index == 1
                if (
                    alpha >= 140
                    and min(red, green, blue) > 55
                    and (red - blue < (85 if brown_stone else 50))
                    and green - blue < 40
                ):
                    samples.append((dx, dy))
        if not samples:
            raise ValueError(f"Missing source stone finish for {name} / {index}")
        key = f"{name}_stone_{index}"
        patch = Image.new("RGBA", (sw, sh))
        for dx in range(sw):
            for dy in range(sh):
                px, py = min(samples, key=lambda pt: math.dist(pt, (dx, dy)))
                patch.putpixel(
                    (dx, dy), (*source.getpixel((px + x0, py + y0))[:3], 255)
                )
        images[key] = patch
        rx, ry = w / 172, w / 190
        rz = max(0.012, h / 175)
        x, y = _world_from_pixel(u + 0.5, v + 0.5, rz)
        start = len(mesh.faces)
        _ellipsoid(mesh, (x, y, rz), (rx, ry, rz), key, sides=10)
        for idx in range(start, len(mesh.faces)):
            points, mat, _ = mesh.faces[idx]
            uv = [
                (
                    (64 + 64 * (a - b) - 0.5 - x0) / (sw - 1),
                    (224 + 32 * (a + b) - K * z - 0.5 - y0) / (sh - 1),
                )
                for a, b, z in points
            ]
            mesh.faces[idx] = (
                points,
                mat,
                [(min(1, max(0, xx)), min(1, max(0, yy))) for xx, yy in uv],
            )


def _fit_source_aspect(mesh, cx, cy):
    base_x, base_y = _world_from_pixel(62, 223.5, 0)
    for index, (points, material, uv) in enumerate(mesh.faces):
        adjusted = []
        for x, y, z in points:
            half = 0.20 - 0.03 * min(1, max(0, (z - 0.035) / 0.195))
            factor = 0.143 / half
            adjusted.append(
                (base_x + (x - cx) * factor, base_y + (y - cy) * factor, z * 1.35)
            )
        mesh.faces[index] = adjusted, material, uv


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = {
        "BlocksPlacement": "",
        "CustomName": "Lights",
        "GroupName": "Ro-Miku SPA-LG01",
        "IsMoveAble": "",
        "LightRadius": "3",
        "Material": "MetalPipe",
        "Material2": "Electric",
        "PickUpWeight": "30",
        "lightB": "80",
        "lightG": "100",
        "lightR": "255",
        "lightswitch": "",
    }
    if dict(props) != expected:
        raise ValueError(f"Unexpected {name} metadata: {props}")
    if tuple(values[-2:]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(f"Unexpected {name} source dimensions: {values}, {image.size}")
    expected_values = {
        "robin_light_24": (316, 440, 96, 56, 20, 188, 128, 256),
        "robin_light_25": (470, 309, 92, 59, 18, 188, 128, 256),
        "robin_light_26": (107, 440, 105, 48, 11, 188, 128, 256),
        "robin_light_27": (590, 115, 95, 49, 13, 188, 128, 256),
    }
    if tuple(values) != expected_values[name]:
        raise ValueError(f"Unexpected {name} atlas packing or trim: {values}")
    if not source_art or name not in source_art:
        raise ValueError("All four original source facings are required")
    own = Image.new("RGBA", (128, 256), (30, 34, 38, 0))
    own.alpha_composite(image, (values[4], values[5]))
    mats = _palette(images, own, name)
    mesh = Mesh()
    cx, cy = _lantern(mesh, mats)
    _fit_source_aspect(mesh, cx, cy)
    _stones(mesh, own, name, images)
    return (
        mesh,
        "Low square timber light box with a nine-pane top, three lit side courses and separate grounded pale forms",
    )
