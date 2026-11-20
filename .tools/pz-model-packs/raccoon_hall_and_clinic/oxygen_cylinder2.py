"""Source-shaped three-cylinder oxygen bottle cluster."""

import math
from PIL import Image, ImageFilter
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_rpd7_109"
PREFIX = "oxygen_cylinder2_"


def _sample(images, source, key, select, fallback, size=(8, 8)):
    if key not in images:
        colors = sorted(
            p[:3] for p in source.convert("RGBA").getdata() if p[3] >= 210 and select(p)
        )
        color = colors[len(colors) // 2] if colors else fallback
        images[key] = Image.new("RGBA", size, tuple(color) + (255,))
    return key


def _materials(images, source_art):
    keys = {
        k: PREFIX + k
        for k in (
            "green",
            "darkgreen",
            "highlight",
            "label",
            "rust",
            "black",
            "white",
            "brass",
        )
    }
    if keys["green"] in images:
        return keys
    source = source_art[NAME][1].convert("RGBA")
    _sample(
        images,
        source,
        keys["green"],
        lambda p: p[1] > p[0] * 1.08 and p[1] > p[2] * 1.02 and p[1] > 35,
        (54, 77, 42),
    )
    _sample(
        images,
        source,
        keys["darkgreen"],
        lambda p: p[1] > p[0] * 1.07 and p[1] > p[2] * 1.02 and p[1] < 65,
        (30, 48, 27),
    )
    _sample(
        images,
        source,
        keys["highlight"],
        lambda p: p[1] > p[0] * 1.05 and p[1] > p[2] * 1.02 and p[1] > 80,
        (90, 111, 62),
    )
    _sample(
        images,
        source,
        keys["label"],
        lambda p: min(p[:3]) > 150 and max(p[:3]) - min(p[:3]) < 80,
        (183, 165, 125),
    )
    _sample(
        images,
        source,
        keys["rust"],
        lambda p: p[0] > p[1] * 1.3 and p[0] > 70 and p[1] > 20,
        (107, 52, 26),
    )
    _sample(images, source, keys["black"], lambda p: max(p[:3]) < 65, (22, 23, 20))
    _sample(
        images,
        source,
        keys["white"],
        lambda p: min(p[:3]) > 175 and max(p[:3]) - min(p[:3]) < 45,
        (205, 202, 192),
    )
    _sample(
        images,
        source,
        keys["brass"],
        lambda p: p[0] > p[1] * 1.05 and p[1] > p[2] * 1.25 and p[0] > 80 and p[1] > 45,
        (160, 119, 42),
    )
    texture_key = PREFIX + "green_surface"
    if texture_key not in images:
        # Crop the visible left bottle only; fill its clipped background from nearby green pixels.
        crop = source.crop((0, 40, 13, 137)).convert("RGBA")
        valid = [
            (x, y, crop.getpixel((x, y))[:3])
            for y in range(crop.height)
            for x in range(crop.width)
            if crop.getpixel((x, y))[3] >= 180
            and crop.getpixel((x, y))[1] > crop.getpixel((x, y))[0] * 1.03
            and crop.getpixel((x, y))[1] > crop.getpixel((x, y))[2] * 1.01
        ]
        if not valid:
            raise ValueError("Source cylinder body has no usable green finish sample")
        for y in range(crop.height):
            for x in range(crop.width):
                p = crop.getpixel((x, y))
                if p[3] < 180 or p[1] <= p[0] * 1.03 or p[1] <= p[2] * 1.01:
                    _, _, rgb = min(
                        valid, key=lambda q: (q[0] - x) ** 2 + 0.5 * (q[1] - y) ** 2
                    )
                    crop.putpixel((x, y), tuple(rgb) + (255,))
                else:
                    crop.putpixel((x, y), p[:3] + (255,))
        images[texture_key] = crop.filter(ImageFilter.GaussianBlur(1.6)).resize(
            (32, 128), Image.Resampling.BICUBIC
        )
    keys["green"] = texture_key
    return keys


def _face(mesh, points, material, uv=None):
    if uv is None:
        uv = [
            (
                0.5 + 0.48 * math.cos(i * math.tau / len(points)),
                0.5 + 0.48 * math.sin(i * math.tau / len(points)),
            )
            for i in range(len(points))
        ]
    mesh.face(points, material, uv)


def _lathe(mesh, center, profile, material, sides=24, texture_v=False):
    cx, cy = center
    z0, z1 = profile[0][0], profile[-1][0]
    rings = [
        [
            (
                cx + r * math.cos(i * math.tau / sides),
                cy + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in profile
    ]
    _face(mesh, list(reversed(rings[0])), material)
    for row in range(len(rings) - 1):
        lo, hi = rings[row], rings[row + 1]
        v0 = 1 - (profile[row][0] - z0) / (z1 - z0) if texture_v else 0
        v1 = 1 - (profile[row + 1][0] - z0) / (z1 - z0) if texture_v else 1
        for i in range(sides):
            j = (i + 1) % sides
            _face(
                mesh,
                [lo[i], lo[j], hi[j], hi[i]],
                material,
                [
                    (i / sides, v0),
                    ((i + 1) / sides, v0),
                    ((i + 1) / sides, v1),
                    (i / sides, v1),
                ],
            )
    _face(mesh, rings[-1], material)


def _box(mesh, bounds, material):
    first = len(mesh.faces)
    mesh.box(*bounds, material)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i in range(first, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, list(uv))


def _cylinder(mesh, center, z0, z1, radius, material, sides=12):
    _lathe(mesh, center, [(z0, radius), (z1, radius)], material, sides)


def _tank(mesh, cx, cy, material):
    # Welded steel shell with rounded foot, shoulder and narrow neck.
    _lathe(
        mesh,
        (cx, cy),
        [
            (0.0, 0.100),
            (0.025, 0.119),
            (0.055, 0.126),
            (0.105, 0.130),
            (0.14, 0.130),
            (1.25, 0.130),
            (1.31, 0.128),
            (1.36, 0.116),
            (1.41, 0.098),
            (1.45, 0.075),
            (1.48, 0.057),
            (1.51, 0.055),
        ],
        material["green"],
        24,
        True,
    )
    # Dark foot ferrule and the source-visible pale identification stripe.
    _lathe(
        mesh,
        (cx, cy),
        [(0.0, 0.119), (0.024, 0.132), (0.055, 0.132), (0.066, 0.126)],
        material["darkgreen"],
        20,
    )
    _lathe(
        mesh,
        (cx, cy),
        [(0.105, 0.127), (0.112, 0.132), (0.176, 0.132), (0.184, 0.127)],
        material["label"],
        20,
    )
    _lathe(
        mesh,
        (cx, cy),
        [(0.182, 0.128), (0.190, 0.131), (0.205, 0.129)],
        material["rust"],
        20,
    )
    # Protective black collar and curved guard ears around the valve handle.
    _lathe(
        mesh,
        (cx, cy),
        [(1.475, 0.058), (1.49, 0.078), (1.54, 0.078), (1.56, 0.067)],
        material["black"],
        16,
    )
    for side in (-1, 1):
        path = [
            (cx + side * 0.060, cy, 1.515),
            (cx + side * 0.070, cy, 1.625),
            (cx + side * 0.064, cy, 1.690),
            (cx + side * 0.045, cy, 1.730),
        ]
        for a, b in zip(path, path[1:]):
            mesh.segment(a, b, 0.012, material["black"], 8)
    mesh.segment(
        (cx - 0.045, cy + 0.010, 1.725),
        (cx + 0.045, cy + 0.010, 1.725),
        0.010,
        material["black"],
        8,
    )
    # Brass valve and its pale cross handle sit within the guard.
    _cylinder(mesh, (cx, cy + 0.005), 1.535, 1.679, 0.025, material["brass"], 12)
    mesh.segment(
        (cx, cy - 0.018, 1.615), (cx, cy + 0.050, 1.615), 0.012, material["brass"], 8
    )
    mesh.segment(
        (cx - 0.044, cy + 0.014, 1.675),
        (cx + 0.044, cy + 0.014, 1.675),
        0.014,
        material["white"],
        8,
    )
    mesh.ellipsoid(cx, cy + 0.014, 1.676, 0.021, 0.021, 0.023, material["brass"], 10, 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("CustomName") != "Oxygen cylinder2":
        raise ValueError("Unexpected oxygen cylinder metadata")
    if source_art is None or name not in source_art:
        raise ValueError("Oxygen cylinder requires original source pixels")
    materials = _materials(images, source_art)
    mesh = Mesh()
    # Three matching upright bottles progress along X, as shown by their source projection.
    center_x, center_y = 0.077, 0.358
    for offset in (-0.258, 0, 0.258):
        tank = Mesh()
        _tank(tank, center_x + offset, center_y, materials)
        tank.smooth({materials["green"]})
        mesh.add(tank)
    mesh.faces = [
        (
            [
                (
                    center_x + (x - center_x) * 0.956 - 0.15625,
                    center_y + (y - center_y) * 0.956 - 0.171875,
                    z * 0.88,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    return (
        mesh,
        "Three upright green oxygen cylinders with rounded shoulders, base labels and guarded brass valves",
    )
