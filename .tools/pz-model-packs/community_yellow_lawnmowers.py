"""Source-fitted four-facing yellow push mower with catcher and handle."""

import math
import hashlib
from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = (
    "DylansGardenStuff01_60",
    "DylansGardenStuff01_61",
    "DylansGardenStuff01_62",
    "DylansGardenStuff01_63",
)
PREFIX = "community_yellow_lawnmowers_"
TAU = math.tau


def _unit(v):
    length = math.sqrt(sum((x * x for x in v)))
    return tuple((x / length for x in v))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, material, normal, uv=None):
    ab = tuple((points[1][i] - points[0][i] for i in range(3)))
    ac = tuple((points[2][i] - points[0][i] for i in range(3)))
    if sum((a * b for a, b in zip(_cross(ab, ac), normal))) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _material(image, key, predicate, images):
    if key in images:
        return key
    pixels = [p[:3] for p in image.getdata() if p[3] > 120 and predicate(p[:3])]
    if not pixels:
        raise ValueError(f"Missing original mower finish samples: {key}")
    rgb = tuple((sorted(channel)[len(pixels) // 2] for channel in zip(*pixels)))
    images[key] = Image.new("RGBA", (16, 16), (*rgb, 255))
    return key


def _deck(mesh, yellow):
    outline = []
    for i in range(20):
        a = TAU * i / 20
        x = 0.19 * math.copysign(abs(math.cos(a)) ** 0.35, math.cos(a))
        y = 0.335 * math.copysign(abs(math.sin(a)) ** 0.35, math.sin(a))
        outline.append((x, y + 0.02))
    rings = []
    for scale, z in ((0.9, 0.075), (1.0, 0.1), (0.96, 0.17)):
        rings.append(
            [
                (
                    x * scale,
                    y * scale,
                    z
                    - {0.075: 0.04, 0.1: 0.03, 0.17: 0.08}[z]
                    * (y * scale + 0.315)
                    / 0.67,
                )
                for x, y in outline
            ]
        )
    _face(mesh, rings[0][::-1], yellow, (0, 0, -1))
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            a, b = (outline[i], outline[j])
            outward = _unit((b[1] - a[1], a[0] - b[0], 0))
            _face(mesh, [lower[i], lower[j], upper[j], upper[i]], yellow, outward)
    _face(mesh, rings[-1], yellow, (0, 0, 1))


def _axle_x(mesh, x0, x1, y, z, radius, material, sides=12):
    rows = []
    for x in (x0, x1):
        rows.append(
            [
                (
                    x,
                    y + radius * math.cos(TAU * i / sides),
                    z + radius * math.sin(TAU * i / sides),
                )
                for i in range(sides)
            ]
        )
    _face(mesh, rows[0][::-1], material, (-1, 0, 0))
    _face(mesh, rows[1], material, (1, 0, 0))
    for i in range(sides):
        j = (i + 1) % sides
        angle = TAU * (i + 0.5) / sides
        _face(
            mesh,
            [rows[0][i], rows[1][i], rows[1][j], rows[0][j]],
            material,
            (0, math.cos(angle), math.sin(angle)),
        )


def _wheel(mesh, cx, cy, cz, radius, rubber, hub, sides=16):
    width = radius * 0.25
    sections = [
        (-width, 0.84 * radius),
        (-0.65 * width, radius),
        (0.65 * width, radius),
        (width, 0.84 * radius),
    ]
    loops = [
        [
            (
                cx + x,
                cy + r * math.cos(TAU * i / sides),
                cz + r * math.sin(TAU * i / sides),
            )
            for i in range(sides)
        ]
        for x, r in sections
    ]
    _face(mesh, loops[0], rubber, (-1, 0, 0))
    _face(mesh, loops[-1], rubber, (1, 0, 0))
    for a, b in zip(loops, loops[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            angle = TAU * (i + 0.5) / sides
            _face(
                mesh,
                [a[i], b[i], b[j], a[j]],
                rubber,
                (0, math.cos(angle), math.sin(angle)),
            )
    for side in (-1, 1):
        x0, x1 = (cx + side * width * 0.95, cx + side * (width + 0.005))
        _axle_x(mesh, min(x0, x1), max(x0, x1), cy, cz, radius * 0.55, hub, 12)


def _bag(mesh, cloth, inner):
    profiles = [
        (-0.37, 0.135, 0.13, 0.27),
        (-0.46, 0.14, 0.1, 0.31),
        (-0.55, 0.13, 0.09, 0.36),
        (-0.63, 0.115, 0.1, 0.41),
        (-0.71, 0.105, 0.1, 0.43),
    ]

    def loop(y, half_width, bottom, top, inset=0.0):
        w = half_width - inset
        low, high = (bottom + inset, top - inset)
        chamfer = min(w * 0.3, (high - low) * 0.16)
        return [
            (-w + chamfer, y, low),
            (w - chamfer, y, low),
            (w, y, low + chamfer),
            (w, y, high - chamfer),
            (w - chamfer, y, high),
            (-w + chamfer, y, high),
            (-w, y, high - chamfer),
            (-w, y, low + chamfer),
        ]

    outer = [loop(*p) for p in profiles]
    inner_loops = [
        loop(y + 0.006, w, b + 0.01, t - 0.012, 0.01) for y, w, b, t in profiles
    ]
    for a, b in zip(outer, outer[1:]):
        for i in range(8):
            j = (i + 1) % 8
            dx, dz = (a[j][0] - a[i][0], a[j][2] - a[i][2])
            normal = (dz, 0, -dx)
            _face(mesh, [a[i], a[j], b[j], b[i]], cloth, normal)
    _face(mesh, [*outer[-1]], cloth, (0, -1, 0))
    for a, b in zip(inner_loops, inner_loops[1:]):
        for i in range(8):
            j = (i + 1) % 8
            dx, dz = (a[j][0] - a[i][0], a[j][2] - a[i][2])
            normal = (-dz, 0, dx)
            _face(mesh, [a[i], b[i], b[j], a[j]], inner, normal)
    _face(mesh, inner_loops[-1], inner, (0, 1, 0))
    front, inner_front = (outer[0], inner_loops[0])
    for i in range(8):
        j = (i + 1) % 8
        normal = (0, 1, 0)
        _face(mesh, [front[i], front[j], inner_front[j], inner_front[i]], cloth, normal)


def _shroud(mesh, material, underside):
    outline = [
        (-0.105, -0.25),
        (0.105, -0.25),
        (0.13, -0.27),
        (0.13, -0.38),
        (0.105, -0.4),
        (-0.105, -0.4),
        (-0.13, -0.38),
        (-0.13, -0.27),
    ]
    outline.reverse()
    upper = [(x, y, 0.17 + (-0.25 - y) * (0.155 / 0.15)) for x, y in outline]
    lower = [(x, y, z - 0.016) for x, y, z in upper]
    _face(mesh, upper, material, (0, 1, 1))
    _face(mesh, lower, underside, (0, -1, -1))
    for i in range(8):
        j = (i + 1) % 8
        a, b = (upper[i], upper[j])
        _face(mesh, [a, b, lower[j], lower[i]], material, (b[1] - a[1], a[0] - b[0], 0))


def _crankcase(mesh, material):
    outline = [
        (-0.075, -0.055),
        (0.075, -0.055),
        (0.095, -0.035),
        (0.095, 0.13),
        (0.075, 0.15),
        (-0.075, 0.15),
        (-0.095, 0.13),
        (-0.095, -0.035),
    ]
    low = [(x, y, 0.11) for x, y in outline]
    high = [(x, y, 0.18) for x, y in outline]
    _face(mesh, low, material, (0, 0, -1))
    _face(mesh, high, material, (0, 0, 1))
    for i in range(8):
        j = (i + 1) % 8
        a, b = (outline[i], outline[j])
        _face(
            mesh,
            [low[i], low[j], high[j], high[i]],
            material,
            (b[1] - a[1], a[0] - b[0], 0),
        )


def _build_mesh(materials):
    yellow, orange, black, cloth, metal, silver, rubber, hub = materials
    mesh = Mesh()
    _deck(mesh, yellow + "_deck")
    mesh.box(-0.14, 0.14, -0.25, 0.27, 0.04, 0.065, black)
    for y, r, xspan in ((-0.23297940797940803, 0.09, 0.25), (0.25, 0.08, 0.25)):
        _axle_x(mesh, -xspan, xspan, y, r, r * 0.22, metal, 12)
        for side in (-1, 1):
            _wheel(mesh, side * 0.18929979086229085, y, r, r, rubber, hub)
    _shroud(mesh, silver + "_shroud", black)
    _crankcase(mesh, black)
    mesh.box(-0.06, 0.06, 0.149, 0.155, 0.135, 0.175, silver)
    mesh.ellipsoid(0, 0.05, 0.195, 0.092, 0.1, 0.06, orange, 16, 6)
    mesh.ellipsoid(0, 0.035, 0.245, 0.06, 0.067, 0.015, black, 12, 4)
    mesh.ellipsoid(0, 0.037, 0.26, 0.029, 0.032, 0.006, metal, 12, 4)
    mesh.ellipsoid(0, 0.05, 0.13, 0.12, 0.14, 0.015, yellow, 16, 6)
    mesh.box(-0.1, -0.09, 0, 0.1, 0.17, 0.21, silver)
    mesh.box(0.09, 0.1, 0.02, 0.11, 0.17, 0.21, metal)
    _bag(mesh, cloth, black)
    cradle = [
        (-0.37, 0.135, 0.13),
        (-0.46, 0.14, 0.1),
        (-0.55, 0.13, 0.09),
        (-0.63, 0.115, 0.1),
        (-0.71, 0.105, 0.1),
    ]
    for side in (-1, 1):
        rail_points = [(side * 0.11, -0.255, 0.16)] + [
            (side * (w - 0.04), y, z - 0.003) for y, w, z in cradle
        ]
        for a, b in zip(rail_points, rail_points[1:]):
            mesh.segment(a, b, 0.007, black, 8)
    for side in (-1, 1):
        path = [
            (side * 0.11, -0.255, 0.15),
            (side * 0.16, -0.34, 0.25),
            (side * 0.205, -0.435, 0.34),
            (side * 0.21, -0.55, 0.435),
            (side * 0.205, -0.65, 0.53),
            (side * 0.18, -0.71, 0.605),
            (side * 0.1453125000000003, -0.7376669079794083, 0.6306553196054383),
        ]
        for a, b in zip(path, path[1:]):
            mesh.segment(a, b, 0.0065, black, 8)
    mesh.segment(
        (-0.1453125000000003, -0.7376669079794083, 0.6306553196054383),
        (0.1453125000000003, -0.7376669079794083, 0.6306553196054383),
        0.008,
        black,
        10,
    )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = SOURCE[name]
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != expected["properties"]
        or list(values) != expected["values"]
        or image.mode != "RGBA"
        or image.size != tuple(values[2:4])
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["rgba_sha256"]
    ):
        raise ValueError(f"Unexpected original mower source: {name}")
    prefix = PREFIX + name.rsplit("_", 1)[-1] + "_"
    mats = [
        _material(
            image,
            prefix + "yellow",
            lambda p: p[0] > 90
            and p[1] > 70
            and (p[0] > p[1] * 0.8)
            and (p[1] > p[2] * 1.15),
            images,
        ),
        _material(
            image,
            prefix + "orange",
            lambda p: p[0] > 100 and p[0] > p[1] * 1.25 and (p[1] > p[2] * 1.1),
            images,
        ),
        _material(image, prefix + "black", lambda p: max(p) < 90, images),
        _material(
            image, prefix + "cloth", lambda p: max(p) < 90 and min(p) > 25, images
        ),
        _material(
            image,
            prefix + "metal",
            lambda p: min(p) > 100 and max(p) - min(p) < 65,
            images,
        ),
        _material(
            image,
            prefix + "silver",
            lambda p: min(p) > 120 and max(p) - min(p) < 40,
            images,
        ),
        _material(image, prefix + "rubber", lambda p: max(p) < 75, images),
        _material(
            image,
            prefix + "hub",
            lambda p: min(p) > 100 and max(p) - min(p) < 50,
            images,
        ),
    ]
    images[mats[0] + "_deck"] = images[mats[0]]
    images[mats[5] + "_shroud"] = images[mats[5]]
    mesh = _build_mesh(mats)
    facing = props.get("Facing")
    turns = {"S": 0, "E": 270, "N": 180, "W": 90}
    if facing not in turns:
        raise ValueError(f"unexpected mower facing: {facing}")
    mesh = mesh.transformed(turns[facing])
    dx, dy = {
        "S": (-0.030465733590733676, 0.15843186936936926),
        "E": (-0.005630630630630348, -0.022653233590733533),
        "N": (-0.07173523970398993, -0.2322886502574002),
        "W": (-0.3026011502574004, -0.0014227397039901502),
    }[facing]
    mesh = mesh.transformed(dx=dx, dy=dy)
    mesh.smooth({mats[6]})
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        prefix + "finish_",
        accept_source_pixel=_own_finish,
        uniform_materials=set(mats) - {mats[3]},
    )
    return (
        mesh,
        f"Finite four-wheel push mower with yellow shaped deck, orange engine, open catcher bag, and supported tubular handle ({facing}-facing)",
    )


def _own_finish(key, p):
    key = key.replace(PREFIX, "")
    r, g, b, a = p
    if a < 160:
        return False
    if "shroud" in key:
        return (
            min(r, g, b) > 100
            and max(r, g, b) - min(r, g, b) < 55
            or (r > 90 and g > 70 and (g > b * 1.2))
        )
    if "yellow" in key:
        return (
            r > 90
            and g > 70
            and (g > b * 1.15)
            or ("deck" in key and r > g * 1.25 and (b > g * 1.1) and (r > 100))
        )
    if "orange" in key:
        return r > 100 and r > g * 1.25 and (g > b * 1.1)
    if "black" in key or "rubber" in key:
        return max(r, g, b) < 80
    if "cloth" in key:
        return (
            15 < min(r, g, b)
            and max(r, g, b) < 65
            and (max(r, g, b) - min(r, g, b) < 25)
        )
    if any((k in key for k in ("metal", "silver", "hub"))):
        return min(r, g, b) > 90 and max(r, g, b) - min(r, g, b) < 65
    return True


SOURCE = {
    "DylansGardenStuff01_60": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "E",
            "GroupName": "Yellow",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "values": [652, 495, 94, 94, 5, 144, 128, 256],
        "rgba_sha256": "b37f0ec664b8249bdc85fecc74e882436abb4d75b468d985c3ce29df41b7d7c9",
    },
    "DylansGardenStuff01_61": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "S",
            "GroupName": "Yellow",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "values": [533, 657, 94, 94, 18, 149, 128, 256],
        "rgba_sha256": "91179927081f2ef6e494e674fa9d50f942bf7db8840e67d439cbc1b43fdb53db",
    },
    "DylansGardenStuff01_62": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "N",
            "GroupName": "Yellow",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "values": [107, 910, 96, 51, 9, 183, 128, 256],
        "rgba_sha256": "fc102cb0dd580b307ec2ef64a99c1ea879c7e27c6fe9df3107fe976908bb273a",
    },
    "DylansGardenStuff01_63": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Lawnmower",
            "Facing": "W",
            "GroupName": "Yellow",
            "IsMoveAble": "",
            "Material": "Screws",
            "Material2": "Screws",
            "Material3": "Electric",
            "PickUpWeight": "50",
        },
        "values": [554, 495, 96, 51, 14, 183, 128, 256],
        "rgba_sha256": "3057c5c0774d1145b60b334214135e1df5b54c8ab3865c983ca1dcc70f85cedd",
    },
}
