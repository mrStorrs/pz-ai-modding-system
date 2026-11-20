"""Single-cell ivory thumbs-up hand sculpture for the Art Room."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd7_26"
PREFIX = "art_sculpture3_"


def _stone(images, image):
    key = PREFIX + "stone"
    if key in images:
        return key
    pixels = [pixel[:3] for pixel in image.getdata() if pixel[3] >= 220]
    if not pixels:
        raise ValueError("Sculpture source has no opaque stone pixels")
    rgb = tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))
    images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def _source_finish(images, image, values, color):
    key = PREFIX + "source_finish"
    if key not in images:
        texture = Image.new("RGBA", (128, 256), color)
        texture.alpha_composite(image, (values[4], values[5]))
        texture.putalpha(255)
        images[key] = texture
    return key


def _hand_core(mesh, side, bottom):
    sides = 20
    rings = [
        (0.00, 0.108, 0.098, -0.035, 0.000),
        (0.055, 0.132, 0.116, -0.032, 0.000),
        (0.15, 0.137, 0.122, -0.028, 0.000),
        (0.23, 0.135, 0.117, -0.022, 0.008),
        (0.32, 0.130, 0.112, -0.026, 0.012),
        (0.37, 0.112, 0.098, -0.018, 0.010),
        (0.405, 0.045, 0.045, 0.060, 0.020),
    ]
    points = []
    for z, rx, ry, cx, cy in rings:
        points.append(
            [
                (
                    cx + rx * math.cos(i * math.tau / sides),
                    cy + ry * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(
        list(reversed(points[0])),
        bottom,
        [(i / sides, 0.0) for i in reversed(range(sides))],
    )
    for j in range(len(rings) - 1):
        for i in range(sides):
            k = (i + 1) % sides
            mesh.face(
                [points[j][i], points[j][k], points[j + 1][k], points[j + 1][i]],
                side,
                [
                    (i / sides, j / (len(rings) - 1)),
                    ((i + 1) / sides, j / (len(rings) - 1)),
                    ((i + 1) / sides, (j + 1) / (len(rings) - 1)),
                    (i / sides, (j + 1) / (len(rings) - 1)),
                ],
            )
    apex = (0.085, 0.020, rings[-1][0] + 0.035)
    for i in range(sides):
        k = (i + 1) % sides
        mesh.face(
            [points[-1][i], points[-1][k], apex],
            side,
            [(i / sides, 1.0), ((i + 1) / sides, 1.0), (0.5, 1.0)],
        )


def _align_to_source(mesh, values, image):
    x0, y0, x1, y1 = image.getchannel("A").getbbox()
    tx = values[4] + (x0 + x1) * 0.5
    ty = values[5] + (y0 + y1) * 0.5
    projected = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for face, _, _ in mesh.faces
        for x, y, z in face
    ]
    mx = (min(p[0] for p in projected) + max(p[0] for p in projected)) * 0.5
    my = (min(p[1] for p in projected) + max(p[1] for p in projected)) * 0.5
    dx, dy = tx - mx, ty - my
    return mesh.transformed(dx=(dx / 64 + dy / 32) * 0.5, dy=(dy / 32 - dx / 64) * 0.5)


def _stretch(mesh, sx, sy, sz):
    out = Mesh()
    for points, material, uv in mesh.faces:
        out.face([(x * sx, y * sy, z * sz) for x, y, z in points], material, uv)
    return out


def _project_core(mesh, core_faces, photo, stone):
    out = Mesh()
    camera = (0.612372436, 0.612372436, 0.5)
    for index, (points, _, uv) in enumerate(mesh.faces):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if index < core_faces and sum(n * c for n, c in zip(normal, camera)) > 0:
            uv = []
            for x, y, z in points:
                sx = 64 * (x - y) + 64
                sy = 224 + 32 * (x + y) - 78.383666 * z
                uv.append((min(1.0, max(0.0, sx / 127)), min(1.0, max(0.0, sy / 255))))
            out.face(points, photo, uv)
        else:
            out.face(points, stone if index >= core_faces else PREFIX + "flat-cut", uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("CustomName") != "sculpture3"
        or props.get("GroupName") != "Art Room"
        or props.get("Facing") != "S"
    ):
        raise ValueError("Unexpected sculpture3 metadata")

    stone = _stone(images, image)
    bottom = PREFIX + "flat-cut"
    if bottom not in images:
        images[bottom] = images[stone].copy()

    mesh = Mesh()
    _hand_core(mesh, stone, bottom)
    core_faces = len(mesh.faces)

    # The source reads as a sculpted thumbs-up: a broad curled palm, low knuckles,
    # and one large raised digit on the right side of the facing view.
    mesh.ellipsoid(-0.110, 0.120, 0.300, 0.055, 0.045, 0.065, stone, sides=16, rings=10)

    # One tapered loft forms the raised thumb without a visible joint seam.
    profile = (
        (0.122, 0.019, 0.351, 0.071, 0.069),
        (0.133, 0.020, 0.438, 0.071, 0.069),
        (0.157, 0.023, 0.532, 0.061, 0.059),
        (0.176, 0.025, 0.644, 0.065, 0.060),
        (0.185, 0.025, 0.705, 0.043, 0.045),
        (0.187, 0.025, 0.735, 0.019, 0.019),
    )
    sides = 16
    rings = [
        [
            (
                x + rx * math.cos(i * math.tau / sides),
                y + ry * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for x, y, z, rx, ry in profile
    ]
    mesh.face(rings[0][::-1], stone)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lo[i], lo[j], hi[j], hi[i]], stone)
    mesh.face(rings[-1], stone)

    mesh = _stretch(mesh, 1.10, 1.10, 1.09)
    mesh = _align_to_source(mesh, values, image)
    photo = _source_finish(images, image, values, images[stone].getpixel((0, 0)))
    mesh = _project_core(mesh, core_faces, photo, stone)
    mesh.smooth({stone, photo})
    return (
        mesh,
        "Grounded carved-stone hand sculpture with a curled-finger relief and raised thumb",
    )
