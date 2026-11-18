"""Offline geometry for RaccoonCityB42 shisan_rpd5_7."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "boiler_room_device3_"
OWNER = "RaccoonCityB42"
SPRITE = "shisan_rpd5_7"
ATTRIBUTION_FILES = ()


def _project(x, y, z):
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _sampled_plane(source, bounds, size, fallback):
    x0, x1, y0, y1, z0, z1 = bounds
    image = Image.new("RGBA", size, (*fallback, 255))
    px = image.load()
    src = source.convert("RGBA")
    sw, sh = src.size
    for j in range(size[1]):
        z = z0 + (z1 - z0) * (j / max(1, size[1] - 1))
        for i in range(size[0]):
            x = x0 + (x1 - x0) * (i / max(1, size[0] - 1))
            sx, sy = _project(x, y0, z)
            sx, sy = int(math.floor(sx)), int(math.floor(sy))
            if 0 <= sx < sw and 0 <= sy < sh:
                color = src.getpixel((sx, sy))
                if color[3] > 8:
                    px[i, size[1] - 1 - j] = color
    return image


def _front_box(mesh, bounds, side_material, front_material, front_is_y1=False):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)

    def face(points, material, uv=None):
        if uv is None:
            axes = [
                axis
                for axis in range(3)
                if max(p[axis] for p in points) - min(p[axis] for p in points) > 1e-8
            ]
            lo = [min(p[axis] for p in points) for axis in axes]
            span = [max(p[axis] for p in points) - v for axis, v in zip(axes, lo)]
            uv = [
                ((p[axes[0]] - lo[0]) / span[0], 1 - (p[axes[1]] - lo[1]) / span[1])
                for p in points
            ]
        mesh.face(points, material, uv)

    face((a, d, c, b), side_material)
    face((e, f, g, h), side_material)
    face((a, b, f, e), side_material)
    face(
        (d, h, g, c),
        front_material if front_is_y1 else side_material,
        [(0, 1), (0, 0), (1, 0), (1, 1)] if front_is_y1 else None,
    )
    face((a, e, h, d), side_material)
    face((b, c, g, f), side_material)


def _ring_xz(mesh, x, y, z, radius, tube, material, segments=20, tube_segments=4):
    rows = []
    for i in range(segments):
        a = i * math.tau / segments
        row = []
        for j in range(tube_segments):
            b = j * math.tau / tube_segments
            row.append(
                (
                    x + (radius + tube * math.cos(b)) * math.cos(a),
                    y + tube * math.sin(b),
                    z + (radius + tube * math.cos(b)) * math.sin(a),
                )
            )
        rows.append(row)
    for i in range(segments):
        ni = (i + 1) % segments
        for j in range(tube_segments):
            nj = (j + 1) % tube_segments
            mesh.face((rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]), material)


def _disc_xz(mesh, x, y, z, rx, rz, depth, material, sides=16):
    front = [
        (
            x + rx * math.cos(i * math.tau / sides),
            y,
            z + rz * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    back = [(p[0], y + depth, p[2]) for p in front]
    mesh.face(front, material)
    mesh.face(list(reversed(back)), material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face((front[i], back[i], back[j], front[j]), material)


def _blade(mesh, cx, cy, cz, angle, material):
    # A broad, finite, gently tapered fan blade in the fan's vertical plane.
    ca, sa = math.cos(angle), math.sin(angle)
    outline = [
        (0.010, 0),
        (0.020, 0.020),
        (0.019, 0.072),
        (0.004, 0.095),
        (-0.012, 0.075),
        (-0.010, 0.025),
    ]
    pts = []
    for r, w in outline:
        pts.append((cx + ca * r - sa * w, cy, cz + sa * r + ca * w))
    back = [(x, cy + 0.004, z) for x, _, z in pts]
    mesh.face(pts, material)
    mesh.face(list(reversed(back)), material)
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        mesh.face((pts[i], back[i], back[j], pts[j]), material)


def _cylinder(mesh, x, y, z0, z1, radius, body, top, sides=20, ribs=False):
    lower, upper = [], []
    for i in range(sides):
        a = i * math.tau / sides
        lower.append((x + radius * math.cos(a), y + radius * math.sin(a), z0))
        r = radius * (1.04 if ribs and i % 2 == 0 else 1.0)
        upper.append((x + r * math.cos(a), y + r * math.sin(a), z1))
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(((x, y, z0), lower[j], lower[i]), body)
        mesh.face(
            ((x, y, z1), upper[i], upper[j]),
            top,
            [
                (0.5, 0.5),
                (
                    (upper[i][0] - x) / (2 * radius * 1.04) + 0.5,
                    (upper[i][1] - y) / (2 * radius * 1.04) + 0.5,
                ),
                (
                    (upper[j][0] - x) / (2 * radius * 1.04) + 0.5,
                    (upper[j][1] - y) / (2 * radius * 1.04) + 0.5,
                ),
            ],
        )
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (lower[i], lower[j], upper[j], upper[i]),
            body,
            [(i / sides, 1), (j / sides, 1), (j / sides, 0), (i / sides, 0)],
        )


def _solid(images, key, rgb):
    images[key] = Image.new("RGBA", (4, 4), (*rgb, 255))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != SPRITE:
        return None
    src = (source_art or {}).get(name, (values, image))[1].convert("RGBA")
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(src, (values[4], values[5]))
    for key, rect, size in (
        ("bin_body", (105, 203, 121, 224), (128, 128)),
        ("bin_lid", (105, 191, 122, 203), (64, 64)),
    ):
        patch = canvas.crop(rect)
        background = Image.new("RGBA", patch.size, (92, 84, 70, 255))
        background.alpha_composite(patch)
        images[PREFIX + key] = background.resize(size, Image.Resampling.NEAREST)

    cabinet_front = PREFIX + "cabinet_front"
    paper_left = PREFIX + "paper_left"
    paper_right = PREFIX + "paper_right"
    side = PREFIX + "cabinet_side"
    images[cabinet_front] = _sampled_plane(
        canvas, (-0.5, 0.25, -0.313, -0.313, 0, 0.8165), (128, 128), (47, 49, 44)
    )
    # Remove paper pixels from the cabinet skin so the raised sheets have one visible surface.
    front = images[cabinet_front]
    for row in range(128):
        z = 0.8165 * (1 - row / 127)
        for col in range(128):
            x = -0.5 + 0.75 * col / 127
            sx, sy = _project(x, -0.313, z)
            sx, sy = math.floor(sx), math.floor(sy)
            if (56 <= sx <= 74 and 144 <= sy <= 180) or (
                80 <= sx <= 97 and 154 <= sy <= 193
            ):
                edge_x = 54 if sx < 75 else 78
                replacement = canvas.getpixel(
                    (edge_x, max(0, min(canvas.height - 1, sy)))
                )
                if replacement[3] <= 8:
                    replacement = (47, 49, 44, 255)
                front.putpixel((col, row), replacement)
    observed_side = canvas.crop((98, 172, 102, 190)).convert("RGB").convert("RGBA")
    images[side] = observed_side.resize((8, 32), Image.Resampling.BILINEAR)
    lid = Image.new("RGBA", (32, 32), (107, 103, 91, 255))
    for j in range(32):
        for i in range(32):
            x, y = 0.425 + (i / 31 - 0.5) * 0.2184, -0.33 + (j / 31 - 0.5) * 0.2184
            sx, sy = _project(x, y, 0.423)
            color = canvas.getpixel((math.floor(sx), math.floor(sy)))
            if color[3] > 24 and max(color[:3]) - min(color[:3]) < 55:
                lid.putpixel((i, j), (*color[:3], 255))
    images[PREFIX + "bin_lid"] = lid
    for material, bounds, crop in (
        (
            paper_left,
            (-0.4375, -0.203125, -0.299, -0.299, 0.33, 0.75),
            (57, 147, 73, 177),
        ),
        (
            paper_right,
            (-0.078125, 0.15625, -0.299, -0.299, 0.33, 0.75),
            (81, 159, 94, 184),
        ),
    ):
        samples = [
            c
            for c in canvas.crop(crop).getdata()
            if c[3] > 100 and min(c[:3]) > 95 and max(c[:3]) - min(c[:3]) < 55
        ]
        tone = tuple(sorted(c[k] for c in samples)[len(samples) // 2] for k in range(3))
        field = _sampled_plane(canvas, bounds, (16, 32), tone)
        for yy in range(field.height):
            for xx in range(field.width):
                color = field.getpixel((xx, yy))
                if min(color[:3]) < 95 or max(color[:3]) - min(color[:3]) > 55:
                    field.putpixel((xx, yy), (*tone, 255))
        images[material] = field
    for material in (paper_left, paper_right):
        layer = images[material]
        opaque = Image.new("RGBA", layer.size, (173, 170, 150, 255))
        opaque.alpha_composite(layer)
        images[material] = opaque

    mesh = Mesh()
    for key, color in {
        "paper_edge": (173, 170, 150),
        "fan_base": (35, 45, 43),
        "fan_yellow": (190, 155, 43),
        "fan_hub": (174, 106, 57),
        "fan_guard": (199, 194, 178),
        "radio_side": (104, 110, 107),
        "radio_body": (163, 164, 151),
        "speaker": (28, 29, 27),
        "speaker_ring": (82, 83, 77),
        "radio_face": (140, 141, 130),
        "radio_handle": (158, 158, 145),
        "bin_handle": (79, 42, 31),
    }.items():
        _solid(images, PREFIX + key, color)
    _front_box(
        mesh, (-0.5, 0.25, -0.46875, -0.3125, 0, 0.8165), side, cabinet_front, True
    )
    _front_box(
        mesh,
        (-0.4375, -0.203125, -0.3135, -0.299, 0.33, 0.75),
        PREFIX + "paper_edge",
        paper_left,
        True,
    )
    _front_box(
        mesh,
        (-0.078125, 0.15625, -0.3135, -0.299, 0.33, 0.75),
        PREFIX + "paper_edge",
        paper_right,
        True,
    )
    mesh.box(-0.414, -0.376, -0.314, -0.298, 0.735, 0.765, PREFIX + "paper_edge")
    mesh.box(-0.286, -0.248, -0.314, -0.298, 0.735, 0.765, PREFIX + "paper_edge")

    fan_x, fan_y, table_z = -0.34, -0.34, 0.8165
    mesh.ellipsoid(
        fan_x, fan_y, table_z + 0.018, 0.105, 0.065, 0.025, PREFIX + "fan_base", 16, 6
    )
    rotor_z = table_z + 0.185
    mesh.segment(
        (fan_x, fan_y, table_z + 0.03),
        (fan_x, fan_y, rotor_z + 0.01),
        0.012,
        PREFIX + "fan_yellow",
        8,
    )
    for i in range(4):
        _blade(
            mesh, fan_x, fan_y - 0.012, rotor_z, i * math.pi / 2, PREFIX + "fan_yellow"
        )
    _disc_xz(
        mesh, fan_x, fan_y - 0.015, rotor_z, 0.025, 0.025, 0.032, PREFIX + "fan_hub", 12
    )
    _ring_xz(
        mesh, fan_x, fan_y + 0.012, rotor_z, 0.125, 0.004, PREFIX + "fan_guard", 24, 4
    )
    _ring_xz(
        mesh, fan_x, fan_y + 0.011, rotor_z, 0.105, 0.0022, PREFIX + "fan_guard", 24, 4
    )
    for angle in range(0, 360, 30):
        a = math.radians(angle)
        mesh.segment(
            (fan_x, fan_y + 0.009, rotor_z),
            (fan_x + 0.121 * math.cos(a), fan_y + 0.009, rotor_z + 0.121 * math.sin(a)),
            0.0015,
            PREFIX + "fan_guard",
            5,
        )

    rx0, rx1, ry0, ry1 = -0.12, 0.24, -0.466, -0.365
    rz0, rz1 = table_z, table_z + 0.205
    _front_box(
        mesh,
        (rx0, rx1, ry0, ry1, rz0, rz1),
        PREFIX + "radio_side",
        PREFIX + "radio_body",
        True,
    )
    mesh.box(
        -0.095, -0.005, -0.367, -0.349, rz0 + 0.025, rz1 - 0.02, PREFIX + "speaker"
    )
    mesh.box(0.112, 0.212, -0.367, -0.349, rz0 + 0.025, rz1 - 0.02, PREFIX + "speaker")
    mesh.box(
        0.006, 0.105, -0.367, -0.349, rz0 + 0.03, rz1 - 0.025, PREFIX + "radio_face"
    )
    for sx in (-0.05, 0.162):
        _ring_xz(
            mesh,
            sx,
            -0.3484,
            (rz0 + rz1) / 2,
            0.027,
            0.002,
            PREFIX + "speaker_ring",
            16,
            4,
        )
    mesh.segment(
        (-0.075, -0.405, rz1 - 0.002),
        (-0.075, -0.405, rz1 + 0.065),
        0.008,
        PREFIX + "radio_handle",
        8,
    )
    mesh.segment(
        (0.195, -0.405, rz1 - 0.002),
        (0.195, -0.405, rz1 + 0.065),
        0.008,
        PREFIX + "radio_handle",
        8,
    )
    mesh.segment(
        (-0.075, -0.405, rz1 + 0.065),
        (0.195, -0.405, rz1 + 0.065),
        0.009,
        PREFIX + "radio_handle",
        8,
    )

    bx, by = 0.425, -0.33
    _cylinder(
        mesh, bx, by, 0, 0.405, 0.102, PREFIX + "bin_body", PREFIX + "bin_lid", 24, True
    )
    _cylinder(
        mesh, bx, by, 0.398, 0.423, 0.105, PREFIX + "bin_lid", PREFIX + "bin_lid", 24
    )
    mesh.segment(
        (bx, by, 0.421), (bx + 0.01, by - 0.005, 0.452), 0.012, PREFIX + "bin_handle", 8
    )
    mesh.smooth({PREFIX + "bin_body", PREFIX + "bin_lid", PREFIX + "fan_guard"})
    return (
        mesh,
        "Boiler room cabinet with two attached paper sheets, tabletop fan and handled radio, plus adjacent ribbed lidded bin",
    )
