"""Physical West District Office executive desk with its loose desktop clutter."""

from __future__ import annotations

import math

from PIL import Image, ImageDraw

from mesh_clip import partition
from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd6_{i}" for i in range(112, 120))
PREFIX = "west_office_desk2"


def _texture(images, source_art, key, source, box, size=None, tint=None):
    cache_key = f"{PREFIX}_{key}"
    if cache_key in images:
        return cache_key
    patch = source_art[source][1].crop(box).convert("RGBA")
    pixels = patch.load()
    opaque = [
        pixels[x, y][:3]
        for y in range(patch.height)
        for x in range(patch.width)
        if pixels[x, y][3] > 220
    ]
    if not opaque:
        raise ValueError(f"empty physical source sample: {source}/{box}")
    average = tuple(sum(p[i] for p in opaque) // len(opaque) for i in range(3))
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = pixels[x, y]
            if a < 255:
                pixels[x, y] = (*average, 255)
            elif tint:
                pixels[x, y] = (
                    min(255, r * tint[0] // 255),
                    min(255, g * tint[1] // 255),
                    min(255, b * tint[2] // 255),
                    255,
                )
    if size:
        patch = patch.resize(size, Image.Resampling.NEAREST)
    images[cache_key] = patch
    return cache_key


def _solid(images, key, rgb, size=(16, 16)):
    name = f"{PREFIX}_{key}"
    if name not in images:
        images[name] = Image.new("RGBA", size, (*rgb, 255))
    return name


def _mats(images, source_art):
    mats = {
        "wood": _texture(
            images,
            source_art,
            "wood",
            "shisan_rpd6_119",
            (40, 63, 74, 83),
            (64, 64),
            (330, 318, 305),
        ),
        "top": _texture(
            images,
            source_art,
            "worktop",
            "shisan_rpd6_119",
            (45, 70, 78, 88),
            (64, 64),
            (330, 318, 305),
        ),
        "red": _texture(
            images, source_art, "red_book", "shisan_rpd6_112", (42, 5, 73, 28), (32, 32)
        ),
        "blue": _texture(
            images,
            source_art,
            "blue_book",
            "shisan_rpd6_113",
            (30, 0, 67, 19),
            (32, 32),
        ),
        "cyan": _texture(
            images,
            source_art,
            "cyan_folder",
            "shisan_rpd6_115",
            (28, 7, 62, 24),
            (32, 32),
        ),
        "paper": _solid(images, "paper", (199, 202, 184)),
        "page": _solid(images, "page", (189, 181, 147)),
        "dark": _solid(images, "dark_wood", (61, 34, 24)),
        "gold": _solid(images, "hardware", (222, 188, 112)),
        "blue_spine": _solid(images, "blue_spine", (42, 61, 116)),
        "cream": _solid(images, "cream_file", (204, 201, 169)),
        "black": _solid(images, "plaque", (22, 25, 22)),
        "ink": _solid(images, "ink", (53, 49, 39)),
    }
    mats["news"] = _texture(
        images, source_art, "newspaper", "shisan_rpd6_113", (8, 70, 45, 92), (64, 48)
    )
    plaque_key = f"{PREFIX}_plaque_art"
    if plaque_key not in images:
        plaque = (
            source_art["shisan_rpd6_115"][1].crop((68, 69, 115, 88)).convert("RGBA")
        )
        mask = Image.new("L", plaque.size)
        ImageDraw.Draw(mask).polygon(((3, 3), (45, 7), (45, 15), (2, 10)), fill=255)
        plaque.putalpha(mask)
        background = Image.new("RGBA", plaque.size, (22, 25, 22, 255))
        background.alpha_composite(plaque)
        images[plaque_key] = background.resize((64, 32), Image.Resampling.NEAREST)
    mats["plaque_art"] = plaque_key
    return mats


def _face(mesh, points, material, uvs=None):
    if uvs is None:
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
    mesh.face(points, material, uvs)


def _box(mesh, bounds, material, uv=None):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for points, coords in faces:
        _face(mesh, points, material, uv or coords)


def _profile_cheek(mesh, x0, x1, material):
    profile = [
        (0.04, 0.08),
        (0.96, 0.08),
        (0.96, 0.97),
        (0.55, 0.97),
        (0.50, 0.99),
        (0.45, 1.02),
        (0.41, 1.07),
        (0.37, 1.13),
        (0.33, 1.20),
        (0.29, 1.28),
        (0.26, 1.37),
        (0.25, 1.48),
        (0.04, 1.48),
    ]
    center = (0.53, 0.68)

    def profile_uv(points):
        return [((p[1] - 0.04) / 0.92, (p[2] - 0.08) / 1.40) for p in points]

    for i, (y0, z0) in enumerate(profile):
        y1, z1 = profile[(i + 1) % len(profile)]
        side = [(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)]
        _face(mesh, side, material, profile_uv(side))
        left = [(x0, center[0], center[1]), (x0, y1, z1), (x0, y0, z0)]
        right = [(x1, center[0], center[1]), (x1, y0, z0), (x1, y1, z1)]
        _face(mesh, left, material, profile_uv(left))
        _face(mesh, right, material, profile_uv(right))


def _oriented_box(mesh, center, size, yaw, material):
    cx, cy, cz = center
    sx, sy, sz = size
    temp = Mesh()
    _box(temp, (-sx / 2, sx / 2, -sy / 2, sy / 2, -sz / 2, sz / 2), material)
    c, s = math.cos(yaw), math.sin(yaw)
    for ps, mat, uv in temp.faces:
        mesh.face(
            [
                (cx + p[0] * c - p[1] * s, cy + p[0] * s + p[1] * c, cz + p[2])
                for p in ps
            ],
            mat,
            uv,
        )


def _book(mesh, center, size, yaw, cover, page, spine):
    cx, cy, cz = center
    sx, sy, sz = size
    _oriented_box(
        mesh, (cx, cy, cz - sz * 0.19), (sx * 0.94, sy * 0.94, sz * 0.58), yaw, page
    )
    _oriented_box(mesh, (cx, cy, cz - sz * 0.48), (sx, sy, sz * 0.10), yaw, cover)
    _oriented_box(mesh, (cx, cy, cz + sz * 0.48), (sx, sy, sz * 0.10), yaw, cover)
    c, s = math.cos(yaw), math.sin(yaw)
    # Spine edge is a real, attached cover strip along the near side of the volume.
    offset = -sy * 0.49
    _oriented_box(
        mesh, (cx - s * offset, cy + c * offset, cz), (sx, sy * 0.055, sz), yaw, spine
    )


def _sheet(mesh, center, size, yaw, material, thickness=0.008):
    _oriented_box(
        mesh,
        (center[0], center[1], center[2] - thickness * 0.5),
        (size[0], size[1], thickness),
        yaw,
        material,
    )


def _clutter(mesh, m):
    top_z = 0.845
    # Hardcover stacks and folders sit on the raised organizer roof, not in its shelves.
    hutch_z = 1.603
    _book(
        mesh,
        (0.32, 0.23, hutch_z + 0.045),
        (0.31, 0.24, 0.045),
        -0.17,
        m["red"],
        m["page"],
        m["dark"],
    )
    _book(
        mesh,
        (0.33, 0.23, hutch_z + 0.085),
        (0.29, 0.23, 0.042),
        -0.17,
        m["red"],
        m["page"],
        m["dark"],
    )
    _book(
        mesh,
        (1.25, 0.30, hutch_z + 0.041),
        (0.34, 0.23, 0.035),
        0.13,
        m["blue"],
        m["page"],
        m["blue_spine"],
    )
    _book(
        mesh,
        (1.66, 0.34, hutch_z + 0.039),
        (0.30, 0.18, 0.032),
        -0.20,
        m["cyan"],
        m["page"],
        m["blue_spine"],
    )
    # Loose documents are slightly fanned, with finite paper thickness.
    _sheet(mesh, (0.65, 0.63, top_z + 0.006), (0.31, 0.24, 0), -0.10, m["paper"])
    _sheet(mesh, (0.72, 0.66, top_z + 0.011), (0.29, 0.22, 0), 0.02, m["paper"])
    _sheet(mesh, (1.01, 0.52, top_z + 0.006), (0.19, 0.16, 0), 0.20, m["cream"])
    # Open newspaper is a shallow layered volume rather than a painted top decal.
    _sheet(mesh, (1.38, 0.70, top_z + 0.006), (0.36, 0.27, 0), -0.12, m["news"])
    _sheet(mesh, (1.40, 0.71, top_z + 0.011), (0.17, 0.25, 0), -0.12, m["paper"])
    _sheet(mesh, (1.57, 0.71, top_z + 0.012), (0.17, 0.25, 0), -0.12, m["news"])
    # An angled black-and-brass desk plaque, joined to two short feet at the writing surface.
    _box(mesh, (1.58, 1.88, 0.78, 0.84, top_z - 0.004, top_z + 0.035), m["gold"])
    _oriented_box(
        mesh, (1.73, 0.812, top_z + 0.075), (0.30, 0.018, 0.085), 0.0, m["black"]
    )
    _box(
        mesh,
        (1.585, 1.875, 0.818, 0.824, top_z + 0.035, top_z + 0.114),
        m["plaque_art"],
    )


def _desk(source_art, images):
    m = _mats(images, source_art)
    mesh = Mesh()
    wood, top, gold, dark = m["wood"], m["top"], m["gold"], m["dark"]

    # Low, broad plinths support the drawer stack and opposite curved side panel.
    _box(mesh, (-0.01, 0.56, 0.02, 0.98, 0.00, 0.105), wood)
    _box(mesh, (1.43, 2.01, 0.02, 0.98, 0.00, 0.105), wood)
    _box(mesh, (0.05, 0.16, 0.09, 0.92, 0.08, 0.73), wood)
    _box(mesh, (1.46, 1.95, 0.08, 0.91, 0.09, 0.71), wood)
    # Lower rear modesty panel and knee-space rail leave the front opening genuine.
    _box(mesh, (0.13, 1.86, 0.82, 0.91, 0.12, 0.69), wood)
    # The rear face is fully paneled; the open knee space is on the opposite side.
    _box(mesh, (0.13, 1.86, 0.035, 0.11, 0.12, 0.72), wood)
    _box(mesh, (0.15, 1.49, 0.73, 0.83, 0.43, 0.50), dark)
    _box(mesh, (0.15, 1.49, 0.70, 0.84, 0.50, 0.55), wood)

    # Desktop slabs overlap the supports by a visible join; gold edge bead is separate and seated.
    _box(mesh, (0.00, 2.00, 0.00, 1.00, 0.706, 0.781), wood)
    _box(mesh, (0.025, 1.975, 0.025, 0.975, 0.777, 0.805), top)
    _box(mesh, (0.00, 2.00, 0.015, 0.985, 0.801, 0.826), wood)
    _box(mesh, (0.015, 1.985, 0.03, 0.97, 0.824, 0.834), gold)
    _box(mesh, (0.00, 2.00, 0.00, 1.00, 0.830, 0.845), top)

    # Full-height end cheeks have a curved upper shoulder and continue into the desk's feet.
    _profile_cheek(mesh, 0.07, 0.27, wood)
    _profile_cheek(mesh, 1.73, 1.93, wood)
    # Their broad facing panels and foot bands follow the same continuous support footprint.
    _box(mesh, (0.035, 0.16, 0.03, 0.98, 0.065, 0.12), wood)
    _box(mesh, (1.84, 1.965, 0.03, 0.98, 0.065, 0.12), wood)

    # Rear hutch/back panel reaches the worktop, with a front-facing open sorter above it.
    _box(mesh, (0.14, 1.86, 0.025, 0.095, 0.805, 1.605), wood)
    _box(mesh, (0.11, 1.89, 0.04, 0.40, 1.590, 1.635), top)
    _box(mesh, (0.12, 1.88, 0.015, 0.055, 1.615, 1.64), wood)
    _box(mesh, (0.12, 1.88, 0.39, 0.43, 1.615, 1.64), wood)
    # Organizer frame and actual supported shelves create four cubbies with a center divider.
    for x0, x1 in ((0.14, 0.21), (1.79, 1.86), (0.96, 1.04)):
        _box(mesh, (x0, x1, 0.10, 0.36, 0.84, 1.605), wood)
    for z in (0.84, 1.035, 1.22, 1.595):
        _box(mesh, (0.18, 1.82, 0.075, 0.37, z - 0.018, z + 0.018), top)
    # Small pigeonholes, one shallow drawer, and upright files are finite objects inside the bays.
    _box(mesh, (0.22, 0.91, 0.10, 0.16, 0.86, 0.92), dark)
    _box(mesh, (1.09, 1.75, 0.10, 0.16, 0.86, 0.92), wood)
    for i, (x, color) in enumerate(
        (
            (0.35, m["cream"]),
            (0.47, m["blue_spine"]),
            (0.59, m["cream"]),
            (1.17, m["dark"]),
            (1.29, m["cream"]),
        )
    ):
        _box(mesh, (x, x + 0.09, 0.13, 0.31, 0.849, 1.12 - i % 2 * 0.05), color)
        _box(mesh, (x + 0.01, x + 0.08, 0.125, 0.132, 0.93, 0.99), gold)
    # A shallow drawer front is mechanically connected to its organizer floor.
    _box(mesh, (1.13, 1.70, 0.336, 0.39, 0.851, 0.92), dark)
    _box(mesh, (1.14, 1.69, 0.383, 0.397, 0.874, 0.911), wood)
    _oriented_box(mesh, (1.415, 0.403, 0.893), (0.09, 0.022, 0.018), 0, gold)

    # One deep, fully boxed pedestal contains three fitted drawer fronts and attached brass pulls.
    for i, z0 in enumerate((0.16, 0.34, 0.52)):
        z1 = z0 + 0.15
        _box(mesh, (1.51, 1.90, 0.10, 0.91, z0, z1), dark)
        _box(mesh, (1.49, 1.92, 0.875, 0.975, z0 - 0.005, z1 + 0.005), wood)
        _box(mesh, (1.52, 1.89, 0.97, 0.988, z0 + 0.015, z1 - 0.015), top)
        _oriented_box(
            mesh, (1.705, 0.992, (z0 + z1) / 2), (0.16, 0.026, 0.017), 0, gold
        )
        for x in (1.64, 1.77):
            _oriented_box(
                mesh, (x, 0.982, (z0 + z1) / 2), (0.018, 0.028, 0.034), 0, gold
            )

    # Upper organizer books and loose sheets stay supported by the actual desk top/shelf boards.
    _book(
        mesh,
        (0.55, 0.22, 1.069),
        (0.19, 0.18, 0.06),
        0.03,
        m["blue"],
        m["page"],
        m["blue_spine"],
    )
    _book(
        mesh,
        (1.42, 0.22, 1.069),
        (0.19, 0.18, 0.06),
        -0.04,
        m["red"],
        m["page"],
        m["dark"],
    )
    _clutter(mesh, m)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or any(n not in source_art for n in NAMES):
        raise ValueError("West Office desk2 needs all eight original facing sprites")
    mesh = _desk(source_art, images)
    # Center the two-by-one footprint on the world-oriented cell centers before clipping.
    mesh = mesh.transformed(dx=-0.5, dy=-0.5)
    facing = props["Facing"]
    turn, dx, dy = {
        "S": (0, 0, 0),
        "E": (270, 0, 1),
        "N": (180, 1, 0),
        "W": (90, 0, 0),
    }[facing]
    mesh = mesh.transformed(turn, dx=dx, dy=dy)
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if facing in ("S", "N") else ((0, 0), (0, 1))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = partition(mesh.transformed(dx=-gx, dy=-gy), p)
    return (
        mesh,
        "Two-cell executive desk with sculpted wood cheeks, open organizer, drawer pedestal, fitted brass pulls, individual books, paper stacks, newspaper, folders and nameplate",
    )
