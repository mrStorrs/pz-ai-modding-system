"""Build the Stars office upholstered swivel chair from its exact source art."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd5_126"
PREFIX = "stars_office_chair2_"
K = 78.383666
CENTER = (-0.249, 0.123)
CAMERA = (0.519615, 0.69282, 0.5)
CAMERA_PRE = (CAMERA[1], -CAMERA[0], CAMERA[2])


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def projected(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def source_uv(p):
    x, y = projected(p)
    return (max(0, min(1, x / 127)), max(0, min(1, y / 255)))


def sample_texture(images, key, image, values):
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (217, 211, 196, 255))
    source = Image.new("RGBA", canvas.size)
    source.alpha_composite(image, (values[4], values[5]))
    src = source.load()
    dst = canvas.load()
    for y in range(256):
        for x in range(128):
            r, g, b, a = src[x, y]
            if a >= 128:
                dst[x, y] = (r, g, b, 255)
            elif a >= 32 and max(r, g, b) > 32:
                # Retain genuine antialiased object edges while rejecting cast shadows.
                dst[x, y] = (
                    round((r * a + 217 * (255 - a)) / 255),
                    round((g * a + 211 * (255 - a)) / 255),
                    round((b * a + 196 * (255 - a)) / 255),
                    255,
                )
    images[key] = canvas
    return key


def solid(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def rounded_rect(cx, cy, width, depth, radius, z, segments=4):
    pts = []
    for x, y, start in (
        (cx + width / 2 - radius, cy + depth / 2 - radius, 0),
        (cx - width / 2 + radius, cy + depth / 2 - radius, math.pi / 2),
        (cx - width / 2 + radius, cy - depth / 2 + radius, math.pi),
        (cx + width / 2 - radius, cy - depth / 2 + radius, math.pi * 1.5),
    ):
        for j in range(segments + 1):
            a = start + j * math.pi / (2 * segments)
            pts.append((x + radius * math.cos(a), y + radius * math.sin(a), z))
    return pts


def cushion(mesh, cx, cy, w, d, z0, z1, key_side, key_top, bulge=0.02):
    radius = min(w, d) * 0.16
    levels = ((z0, 0.94), (z0 + 0.018, 1), (z1 - 0.02, 1), (z1, 0.91))
    rows = [
        rounded_rect(cx, cy, w * scale, d * scale, radius * scale, z)
        for z, scale in levels
    ]

    def uv(p):
        return ((p[0] - (cx - w / 2)) / w, (p[1] - (cy - d / 2)) / d)

    mesh.face(rows[0][::-1], key_side, [uv(p) for p in rows[0][::-1]])
    for ri, (lower, upper) in enumerate(zip(rows, rows[1:])):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            pts = [lower[i], lower[j], upper[j], upper[i]]
            mesh.face(pts, key_side, [uv(p) for p in pts])
    center = (cx, cy, z1 + bulge)
    for i in range(len(rows[-1])):
        j = (i + 1) % len(rows[-1])
        pts = [rows[-1][i], rows[-1][j], center]
        mesh.face(pts, key_top, [source_uv(p) for p in pts])


def backrest(mesh, cx, base_y, z0, z1, w, key_side, key_front):
    levels = (
        (0, 0.82, 0.11),
        (0.10, 0.94, 0.15),
        (0.28, 1.0, 0.16),
        (0.58, 0.98, 0.16),
        (0.84, 0.86, 0.14),
        (1, 0.70, 0.105),
    )
    n = 16
    rows = []
    for fraction, scale, depth in levels:
        z = z0 + fraction * (z1 - z0)
        yy = base_y + 0.02 * (z - z0) / (z1 - z0)
        row = []
        for i in range(n):
            a = math.tau * i / n
            row.append(
                (cx + w * scale / 2 * math.cos(a), yy + depth / 2 * math.sin(a), z)
            )
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            pts = [a[i], a[j], b[j], b[i]]
            normal = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
            material = key_front if dot(normal, CAMERA_PRE) > 0 else key_side
            uv = (
                [source_uv(p) for p in pts]
                if material == key_front
                else [(0.5, 0.5)] * 4
            )
            mesh.face(pts, material, uv)
    mesh.face(rows[0][::-1], key_side, [(0.5, 0.5)] * n)
    mesh.face(rows[-1], key_side, [(0.5, 0.5)] * n)


def tube(mesh, a, b, r, key, sides=10):
    mesh.segment(a, b, r, key, sides)


def smooth(mesh, materials):
    mesh.smooth(materials)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("CustomName") != "Chair2" or props.get("GroupName") != "Stars office":
        raise ValueError("Unexpected chair source metadata")
    source = sample_texture(images, PREFIX + "source", image, values)
    cushion_color = solid(images, PREFIX + "upholstery_side", (204, 198, 181))
    leather = solid(images, PREFIX + "armrests", (38, 37, 31))
    steel = solid(images, PREFIX + "steel", (124, 128, 122))
    darksteel = solid(images, PREFIX + "darksteel", (58, 61, 58))
    rubber = solid(images, PREFIX + "rubber", (37, 38, 35))
    mesh = Mesh()
    cx, cy = CENTER

    # Rounded seat cushion and the load-bearing pan immediately beneath it.
    cushion(mesh, cx, cy - 0.08, 0.47, 0.60, 0.555, 0.69, cushion_color, source, 0.012)
    mesh.box(cx - 0.205, cx + 0.205, cy - 0.34, cy + 0.15, 0.515, 0.575, darksteel)

    # Upholstered back shell reclines into the rear seat pan and uses the source-facing print.
    backrest(mesh, cx, cy + 0.16, 0.64, 1.17, 0.54, cushion_color, source)
    for side in (-1, 1):
        x = cx + side * 0.21
        # Dark padded arm caps are supported by metal uprights that penetrate both joints.
        cushion(mesh, x, cy - 0.04, 0.105, 0.32, 0.77, 0.825, leather, leather, 0.004)
        tube(mesh, (x, cy - 0.19, 0.56), (x, cy - 0.19, 0.79), 0.014, steel, 8)
        tube(mesh, (x, cy + 0.12, 0.55), (x, cy + 0.12, 0.79), 0.014, steel, 8)
        tube(mesh, (x, cy - 0.19, 0.57), (x, cy + 0.12, 0.57), 0.014, steel, 8)
        # Back-rest brackets seat into the pan and continue inside the back shell.
        tube(
            mesh,
            (cx + side * 0.15, cy + 0.12, 0.50),
            (cx + side * 0.15, cy + 0.12, 0.78),
            0.018,
            steel,
            8,
        )
        tube(
            mesh,
            (cx + side * 0.15, cy + 0.12, 0.74),
            (cx + side * 0.15, cy + 0.215, 1.02),
            0.018,
            steel,
            8,
        )

    # Tilt plate, gas lift and tapered post form a continuous load path to the star base.
    mesh.box(cx - 0.15, cx + 0.15, cy - 0.15, cy + 0.15, 0.49, 0.54, darksteel)
    mesh.frustum(cx, cy, 0.18, 0.06, 0.045, 0.34, steel, 12)
    mesh.frustum(cx, cy, 0.49, 0.04, 0.03, 0.17, darksteel, 12)
    mesh.frustum(cx, cy, 0.105, 0.09, 0.06, 0.09, darksteel, 12)

    # Five swept steel spokes terminate in enclosed caster forks and wheels at Z=0.
    for i in range(5):
        angle = math.tau * i / 5 + math.pi / 2
        ux, uy = math.cos(angle), math.sin(angle)
        start = (cx + ux * 0.075, cy + uy * 0.075, 0.15)
        end = (cx + ux * 0.255, cy + uy * 0.255, 0.13)
        tube(mesh, start, end, 0.015, steel, 8)
        wheel = (cx + ux * 0.265, cy + uy * 0.265, 0.032)
        mesh.box(
            wheel[0] - 0.014,
            wheel[0] + 0.014,
            wheel[1] - 0.019,
            wheel[1] + 0.019,
            0,
            0.022,
            rubber,
        )
        mesh.segment(
            (wheel[0], wheel[1] - 0.021, wheel[2]),
            (wheel[0], wheel[1] + 0.021, wheel[2]),
            0.032,
            rubber,
            10,
        )
        for axle_side in (-1, 1):
            tube(
                mesh,
                (wheel[0], wheel[1] + axle_side * 0.024, 0.035),
                end,
                0.008,
                steel,
                6,
            )
        tube(
            mesh,
            (wheel[0], wheel[1] - 0.027, wheel[2]),
            (wheel[0], wheel[1] + 0.027, wheel[2]),
            0.007,
            darksteel,
            6,
        )

    smooth(mesh, {steel, darksteel, rubber, cushion_color, source})
    mesh = mesh.transformed(90, dx=cx + cy, dy=cy - cx)
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material == source:
            mesh.faces[i] = (points, material, [source_uv(p) for p in points])
    mesh.parts = [("upholstered_back", 0, len(mesh.faces))]
    return (
        mesh,
        "High-backed ivory upholstered swivel chair with shaped seat/back, paired arm rests, steel brackets, gas lift and five caster spokes",
    )
