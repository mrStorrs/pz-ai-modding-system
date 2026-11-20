"""Build the source-visible director's low cabinet, runner and vase bouquet."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = ("shisan_rpd6_46", "shisan_rpd6_47")
PREFIX = "directors_rpd6_lockers2_"


def _median_material(images, key, pixels, fallback):
    if key not in images:
        if pixels:
            pixels = sorted(pixels)
            color = pixels[len(pixels) // 2]
        else:
            color = fallback
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _palette(images, source_art):
    if PREFIX + "wood" in images:
        return {
            key: PREFIX + key
            for key in (
                "wood",
                "dark",
                "light",
                "cloth",
                "green",
                "red",
                "purple",
                "cream",
                "vase",
            )
        }
    all_pixels = []
    for name in NAMES:
        im = source_art[name][1].convert("RGBA")
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                if a >= 220:
                    all_pixels.append((x, y, r, g, b))
    brown_pixels = [
        p[2:]
        for p in all_pixels
        if p[1] > 65 and p[2] > p[3] * 1.22 and p[3] > p[4] * 1.25
    ]
    brown_pixels.sort(key=sum)
    classes = {
        "wood": brown_pixels[int((len(brown_pixels) - 1) * 0.70) :],
        "dark": [
            p[2:] for p in all_pixels if p[1] > 65 and p[2] < 100 and p[2] > p[3] * 1.15
        ],
        "light": [
            p[2:] for p in all_pixels if p[1] > 60 and p[2] > 130 and p[3] > p[4] * 1.5
        ],
        "cloth": [
            p[2:]
            for p in all_pixels
            if p[1] < 85 and min(p[2:]) > 155 and max(p[2:]) - min(p[2:]) < 50
        ],
        "green": [
            p[2:]
            for p in all_pixels
            if p[1] < 65 and p[3] > p[2] * 1.03 and p[3] > p[4] * 1.18
        ],
        "red": [
            p[2:]
            for p in all_pixels
            if p[1] < 53
            and 20 < p[0] < 72
            and p[2] > 140
            and p[3] < 80
            and p[4] < 90
            and p[2] > p[3] * 1.3
        ],
        "purple": [
            p[2:]
            for p in all_pixels
            if p[1] < 53
            and 20 < p[0] < 72
            and p[4] > 80
            and p[4] > p[2] * 0.85
            and p[4] > p[3] * 1.35
            and p[3] < 90
        ],
        "cream": [
            p[2:]
            for p in all_pixels
            if p[1] < 62 and min(p[2:]) > 125 and max(p[2:]) - min(p[2:]) < 70
        ],
        "vase": [
            p[2:]
            for p in all_pixels
            if p[1] > 43 and p[2] > 70 and p[2] < 180 and p[3] > p[4] * 1.1
        ],
    }
    fallback = {
        "wood": (111, 55, 23),
        "dark": (49, 24, 13),
        "light": (150, 93, 45),
        "cloth": (211, 207, 190),
        "green": (60, 93, 38),
        "red": (162, 43, 38),
        "purple": (102, 50, 122),
        "cream": (230, 213, 163),
        "vase": (112, 83, 36),
    }
    result = {
        k: _median_material(images, PREFIX + k, classes[k], fallback[k])
        for k in classes
    }
    wood_key = result["wood"]
    source = source_art["shisan_rpd6_46"][1].convert("RGBA")
    patch = source.crop((50, 103, 60, 111)).resize((32, 32), Image.Resampling.NEAREST)
    base = images[wood_key].copy()
    base.alpha_composite(patch)
    images[wood_key] = base
    return result


def _box(mesh, bounds, material):
    first = len(mesh.faces)
    mesh.box(*bounds, material)
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i in range(first, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, list(uv))


def _lathe(mesh, x, y, profile, material, sides=16):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in profile
    ]
    mesh.face(list(reversed(rings[0])), material)
    for row in range(len(rings) - 1):
        lo, hi = rings[row], rings[row + 1]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [lo[i], lo[j], hi[j], hi[i]], material, [(0, 0), (1, 0), (1, 1), (0, 1)]
            )
    mesh.face(rings[-1], material)


def _ellipsoid_at(mesh, center, radii, material, angle=0, sides=8, rings=4):
    part = Mesh()
    part.ellipsoid(0, 0, 0, *radii, material, sides, rings)
    mesh.add(part.transformed(degrees=angle, dx=center[0], dy=center[1], dz=center[2]))


def _flower(mesh, center, color, scale=1.0):
    x, y, z = center
    for i in range(6):
        a = math.tau * i / 6
        px, py = x + math.cos(a) * 0.035 * scale, y + math.sin(a) * 0.035 * scale
        _ellipsoid_at(
            mesh,
            (px, py, z),
            (0.032 * scale, 0.018 * scale, 0.016 * scale),
            color,
            math.degrees(a),
            8,
            4,
        )
    _ellipsoid_at(
        mesh,
        (x, y, z + 0.005),
        (0.021 * scale, 0.021 * scale, 0.018 * scale),
        "directors_rpd6_lockers2_cream",
        0,
        8,
        4,
    )


def _model(materials):
    mesh = Mesh()
    wood, dark, light, cloth = (
        materials[k] for k in ("wood", "dark", "light", "cloth")
    )
    green, red, purple, vase = (
        materials[k] for k in ("green", "red", "purple", "vase")
    )
    # 0.74 by 0.62 cabinet footprint centered in the source tile.
    x0, x1, y0, y1 = 0.13, 0.87, 0.19, 0.81
    # Four feet contact the floor and penetrate the solid lower cabinet.
    for x in (x0 + 0.035, x1 - 0.075):
        for y in (y0 + 0.03, y1 - 0.07):
            _box(mesh, (x, x + 0.040, y, y + 0.040, 0.0, 0.19), dark)
    _box(mesh, (x0, x1, y0, y1, 0.14, 0.76), wood)
    # Raised rails sit over the inset front and frame the rounded cabinet corners.
    _box(mesh, (0.197, 0.802, 0.806, 0.823, 0.206, 0.696), wood)
    for x in (0.158, 0.801):
        _box(mesh, (x, x + 0.04, 0.802, 0.832, 0.164, 0.756), light)
    for z in (0.168, 0.696):
        _box(mesh, (0.186, 0.817, 0.803, 0.831, z, z + 0.030), light)
    for y in (0.213, 0.753):
        _box(mesh, (0.862, 0.883, y, y + 0.028, 0.176, 0.734), light)
    for z in (0.170, 0.703):
        _box(mesh, (0.862, 0.882, 0.202, 0.772, z, z + 0.029), light)
    _box(mesh, (0.433, 0.568, 0.814, 0.836, 0.571, 0.600), dark)
    mesh.segment((0.447, 0.832, 0.589), (0.551, 0.832, 0.589), 0.009, light, 8)
    _box(mesh, (x0 - 0.018, x1 + 0.018, y0 - 0.018, y1 + 0.018, 0.72, 0.79), light)
    # White rectangular runner/inset is a separate thin, supported top surface.
    _box(mesh, (0.255, 0.745, 0.335, 0.665, 0.787, 0.799), cloth)
    # Small closed vase, seated at the runner center.
    _lathe(
        mesh,
        0.50,
        0.50,
        [
            (0.796, 0.035),
            (0.812, 0.047),
            (0.855, 0.055),
            (0.895, 0.044),
            (0.910, 0.023),
            (0.965, 0.022),
            (0.978, 0.031),
            (0.987, 0.027),
        ],
        vase,
        12,
    )
    # The vase neck supports a compact branched bouquet with individual stems, leaves and blooms.
    blooms = [
        (-0.075, -0.025, 1.37, "red", 0.90),
        (-0.035, 0.055, 1.47, "purple", 1.0),
        (0.030, -0.055, 1.43, "red", 0.92),
        (0.080, 0.018, 1.36, "purple", 0.92),
        (-0.050, 0.055, 1.53, "red", 0.92),
        (-0.085, 0.075, 1.30, "purple", 0.82),
        (0.090, -0.075, 1.30, "red", 0.82),
    ]
    for i, (dx, dy, z, color, scale) in enumerate(blooms):
        x, y = 0.50 + dx, 0.50 + dy
        base = (0.50, 0.50, 0.965)
        mid = ((0.50 + x) * 0.5, (0.50 + y) * 0.5, 1.08 + 0.02 * (i % 3))
        mesh.segment(base, mid, 0.008, green, 6)
        mesh.segment(mid, (x, y, z + 0.002), 0.006, green, 6)
        a = math.degrees(math.atan2(dy, dx))
        for side in (-1, 1):
            leaf_angle = a + side * 48
            lx = x - math.cos(math.radians(leaf_angle)) * 0.064
            ly = y - math.sin(math.radians(leaf_angle)) * 0.064
            _ellipsoid_at(
                mesh,
                (lx, ly, z - 0.075),
                (0.078, 0.021, 0.014),
                green,
                leaf_angle,
                8,
                4,
            )
            _ellipsoid_at(
                mesh,
                (0.50 + dx * 0.65, 0.50 + dy * 0.65, 1.13 + 0.015 * (i % 3)),
                (0.052, 0.016, 0.012),
                green,
                leaf_angle + side * 18,
                8,
                4,
            )
        _flower(mesh, (x, y, z), materials[color], scale)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Lockers2" or props.get("GroupName") != "Director's":
        raise ValueError("Unexpected Director's Lockers2 properties")
    if props.get("Facing") not in ("S", "E"):
        raise ValueError("Unexpected facing for Director's Lockers2")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both source facings are required for the bouquet material")
    mesh = _model(_palette(images, source_art))
    facing = props.get("Facing")
    if facing == "E":
        mesh = (
            mesh.transformed(dx=-0.5, dy=-0.5)
            .transformed(degrees=270)
            .transformed(dx=0.5, dy=0.5)
        )
        shift_x, shift_y = -0.1796875, -0.4609375
        scale_z = 0.86
    else:
        shift_x, shift_y = -0.4783, -0.1814
        scale_z = 0.86
    mesh.faces = [
        (
            [
                (
                    0.5 + (x - 0.5) * 0.92 + shift_x,
                    0.5 + (y - 0.5) * 0.92 + shift_y,
                    z * scale_z,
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
        "Low director's cabinet with white top runner and a source-shaped vase bouquet",
    )
