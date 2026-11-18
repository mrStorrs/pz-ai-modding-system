"""Build the source-mapped, closed steel oil drum from its single original view."""

import math
from statistics import median

from PIL import Image

from model_geometry import Mesh

NAME = "shisan_rpd5_19"
OWNER = "RaccoonCityB42"
PREFIX = "boiler_room_oil_tank_"
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
CENTER = (-0.015, -0.148)
HEIGHT = 0.80
SIDES = 24
PROFILE = [
    (0.000, 0.240),
    (0.018, 0.249),
    (0.040, 0.246),
    (0.185, 0.248),
    (0.199, 0.261),
    (0.218, 0.264),
    (0.235, 0.255),
    (0.250, 0.248),
    (0.480, 0.248),
    (0.494, 0.261),
    (0.512, 0.264),
    (0.529, 0.255),
    (0.544, 0.248),
    (0.755, 0.248),
    (0.773, 0.258),
    (0.789, 0.264),
    (0.800, 0.248),
]
BAND_SEGMENTS = {3, 4, 5, 8, 9, 10}
LID_PLUG_OFFSET = (0.147, 0.053)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def projected(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def mapped_uv(point):
    px, py = projected(point)
    return (max(0.0, min(1.0, (px - 0.5) / 127)), max(0.0, min(1.0, (py - 0.5) / 255)))


def uv_face(points):
    return [mapped_uv(point) for point in points]


def center_point(z):
    return (CENTER[0], CENTER[1], z)


def ring(z, radius, count=SIDES, center=CENTER):
    return [
        (
            center[0] + radius * math.cos(i * math.tau / count),
            center[1] + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def cylinder(mesh, center, radius, bottom, top, side_material, cap_material, sides=16):
    lower = ring(bottom, radius, sides, center)
    upper = ring(top, radius, sides, center)
    for index in range(sides):
        nxt = (index + 1) % sides
        points = [lower[index], lower[nxt], upper[nxt], upper[index]]
        mesh.face(points, side_material, [(0.5, 0.5)] * 4)
    mesh.face(lower[::-1], cap_material, [(0.5, 0.5)] * sides)
    mesh.face(upper, cap_material, [(0.5, 0.5)] * sides)


def disc(mesh, center, radius, z, material, sides=SIDES):
    perimeter = ring(z, radius, sides, center)
    origin = (center[0], center[1], z)
    for index in range(sides):
        points = [origin, perimeter[index], perimeter[(index + 1) % sides]]
        mesh.face(points, material, uv_face(points))


def back_texture(source, base):
    image = Image.new("RGBA", (64, 128))
    pixels = image.load()

    def sample(theta, z, radius):
        x = CENTER[0] + radius * math.cos(theta)
        y = CENTER[1] + radius * math.sin(theta)
        px, py = projected((x, y, z))
        return source.getpixel(
            (max(0, min(127, math.floor(px))), max(0, min(255, math.floor(py))))
        )[:3]

    for row in range(image.height):
        z = HEIGHT * row / (image.height - 1)
        i = next(
            (j for j in range(len(PROFILE) - 1) if PROFILE[j + 1][0] >= z),
            len(PROFILE) - 2,
        )
        lo, hi = PROFILE[i], PROFILE[i + 1]
        t = (z - lo[0]) / (hi[0] - lo[0])
        radius = lo[1] * (1 - t) + hi[1] * t
        left = sample(3 * math.pi / 4, z, radius)
        right = sample(7 * math.pi / 4, z, radius)
        for col in range(image.width):
            theta = math.tau * col / (image.width - 1)
            t = max(0, min(1, (theta - 3 * math.pi / 4) / math.pi))
            # Continue observed paint between the two physical silhouette seams.
            field = sample(math.pi / 4 + (t - 0.5) * 0.65, z, radius)
            weight = 0.8 * math.sin(math.pi * t) ** 2
            pixels[col, row] = tuple(
                round(
                    ((1 - t) * left[c] + t * right[c]) * (1 - weight)
                    + field[c] * weight
                )
                for c in range(3)
            ) + (255,)
    return image


def barrel_mesh():
    mesh = Mesh()
    rings = [ring(z, radius) for z, radius in PROFILE]
    for band_index, (lower, upper) in enumerate(zip(rings, rings[1:])):
        is_band = band_index in BAND_SEGMENTS
        for side in range(SIDES):
            nxt = (side + 1) % SIDES
            points = [lower[side], lower[nxt], upper[nxt], upper[side]]
            normal = cross(sub(points[1], points[0]), sub(points[2], points[0]))
            front = dot(normal, CAMERA) > 0
            if is_band:
                material = "rust_front" if front else "rust_back"
            else:
                material = "paint_front" if front else "paint_back"
            if front:
                uv = uv_face(points)
            else:
                low_v = PROFILE[band_index][0] / HEIGHT
                high_v = PROFILE[band_index + 1][0] / HEIGHT
                low_u, high_u = side / SIDES, (side + 1) / SIDES
                uv = [
                    (low_u, low_v),
                    (high_u, low_v),
                    (high_u, high_v),
                    (low_u, high_v),
                ]
            mesh.face(points, material, uv)
    mesh.face(rings[0][::-1], "floor", [(0.5, 0.5)] * SIDES)
    disc(mesh, CENTER, PROFILE[-1][1], HEIGHT, "lid", SIDES)
    mesh.parts = [("sealed_barrel", 0, len(mesh.faces))]
    return mesh


def top_bung():
    mesh = Mesh()
    center = (CENTER[0] + LID_PLUG_OFFSET[0], CENTER[1] + LID_PLUG_OFFSET[1])
    z0, z1, z2 = HEIGHT, HEIGHT + 0.006, HEIGHT + 0.014
    cylinder(mesh, center, 0.040, z0, z1, "bung_side", "bung_side", 16)
    cylinder(mesh, center, 0.031, z1, z2, "bung_top", "bung_top", 16)
    mesh.parts = [("lid_fitting", 0, len(mesh.faces))]
    return mesh


def sampled_materials(image, values, images):
    keys = {
        key: PREFIX + key
        for key in (
            "paint_front",
            "paint_back",
            "rust_front",
            "rust_back",
            "lid",
            "floor",
            "bung_side",
            "bung_top",
        )
    }
    keys["rust_front"] = keys["paint_front"]
    keys["rust_back"] = keys["paint_back"]
    if keys["paint_front"] in images:
        return keys

    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    pixels = source.load()
    body, top, bung = [], [], []
    for y in range(128, 256):
        for x in range(128):
            r, g, b, a = pixels[x, y]
            if a < 80:
                continue
            rgb = (r, g, b)
            if 174 <= y <= 230 and 52 <= x <= 96:
                if (y < 194 or 207 <= y <= 218) and max(rgb) < 105:
                    body.append(rgb)
            if 144 <= y <= 178 and 50 <= x <= 96:
                top.append(rgb)
            if 160 <= y <= 166 and 74 <= x <= 81 and b > r * 1.2:
                bung.append(rgb)
    base = (
        tuple(round(median(p[c] for p in body)) for c in range(3))
        if body
        else (38, 42, 40)
    )
    lid_base = (
        tuple(round(median(p[c] for p in top)) for c in range(3))
        if top
        else (145, 120, 98)
    )
    bung_rgb = (
        tuple(round(median(p[c] for p in bung)) for c in range(3))
        if bung
        else (80, 104, 105)
    )

    painted = Image.new("RGBA", source.size, base + (255,))
    painted.alpha_composite(source)
    lid = Image.new("RGBA", source.size, lid_base + (255,))
    lid.alpha_composite(source)
    images[keys["paint_front"]] = painted
    images[keys["lid"]] = lid
    images[keys["paint_back"]] = back_texture(painted, base)
    images[keys["floor"]] = Image.new(
        "RGBA", (2, 2), tuple(max(0, c - 12) for c in base) + (255,)
    )
    images[keys["bung_side"]] = Image.new(
        "RGBA", (2, 2), tuple(max(0, c - 18) for c in bung_rgb) + (255,)
    )
    images[keys["bung_top"]] = Image.new("RGBA", (2, 2), bung_rgb + (255,))
    return keys


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("CustomName") != "oil tank" or props.get("GroupName") != "Boiler room":
        raise ValueError("Unexpected source identity or metadata")
    keys = sampled_materials(image, values, images)
    body = barrel_mesh()
    plug = top_bung()
    output = Mesh()
    for component in (body, plug):
        for points, material, uv in component.faces:
            output.face(points, keys[material], uv)
    # Source and inferred finishes share one physical steel surface normal field.
    totals = {}
    for fi, (points, material, uv) in enumerate(output.faces[: len(body.faces)]):
        if material in (keys["lid"], keys["floor"]):
            continue
        nn = cross(sub(points[1], points[0]), sub(points[2], points[0]))
        for point in points:
            acc = totals.setdefault(point, [0.0, 0.0, 0.0])
            for j in range(3):
                acc[j] += nn[j]
    for fi, (points, material, uv) in enumerate(output.faces[: len(body.faces)]):
        if material in (keys["lid"], keys["floor"]):
            continue
        output.face_normals[fi] = [
            tuple(x / math.sqrt(dot(totals[p], totals[p])) for x in totals[p])
            for p in points
        ]
    output.smooth({keys["bung_side"]})
    output.parts = [
        ("barrel", 0, len(body.faces)),
        ("top_fitting", len(body.faces), len(output.faces)),
    ]
    return (
        output,
        "Closed floor-standing steel oil drum with two raised rusted hoops, source-finished lid and one offset capped bung",
    )
