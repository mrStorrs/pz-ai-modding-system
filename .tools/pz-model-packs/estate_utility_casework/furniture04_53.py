"""Physical six-cell Ro-Miku SPA-HS wooden spa bath and its accessories."""

from __future__ import annotations

import hashlib
import math

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh


PREFIX = "estate_spa_bath_"
NAMES = {f"robin_furniture04_{n}" for n in (53, 54, 55, 61, 62, 63)}
GRID = [(x, y) for y in range(3) for x in range(2)]
CAMERA_K = 78.383666
SOURCE_SIZE = (320, 384)
OUTER = (-0.5, 1.5, -0.5, 2.5)
INNER = (-0.05, 1.25, -0.05, 2.25)
BOTTOM_Z = 0.0
FLOOR_Z = 0.015
RIM_Z = 0.14
SHELF_Z = 0.19
WATER_Z = 0.05

EXPECTED = {
    "robin_furniture04_53": (
        (128, 66, 125, 82, 1, 174, 128, 256),
        "dba13175551b1603fc48b6f82dd70dee1e529ec164b3d8e62bfa2294154277b6",
    ),
    "robin_furniture04_54": (
        (0, 0, 126, 70, 0, 186, 128, 256),
        "df37b77be4683b5ed5cb446b49ff6048e0954dccc0482082b44143e33e08bb24",
    ),
    "robin_furniture04_55": (
        (127, 150, 124, 91, 0, 165, 128, 256),
        "7feea495869a65245da281819a2c641911975e5edf67371f4dcf16e52230ff6f",
    ),
    "robin_furniture04_61": (
        (128, 0, 126, 64, 0, 192, 128, 256),
        "8979a4454a4719176877f5a196c92d1f19849a64ee7db90ec554ba7ca41babc6",
    ),
    "robin_furniture04_62": (
        (0, 72, 126, 64, 0, 192, 128, 256),
        "3d6c94b1f7c0563d907649354647fb2fab77ee4764ad1e9f43eb4f7ea11fbaa5",
    ),
    "robin_furniture04_63": (
        (0, 138, 125, 93, 0, 163, 128, 256),
        "d58c0b5935f65781305e13cca6bffca213d3a72dd62a93775e67a0a80e23ad7a",
    ),
}


def _hash(values, image):
    import json

    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _source_canvas(art):
    canvases = {}
    for name in NAMES:
        values, crop = art[name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(crop, (values[4], values[5]))
        canvases[name] = canvas
    whole = Image.new("RGBA", SOURCE_SIZE, (0, 0, 0, 0))
    records = []
    for name, canvas in canvases.items():
        props = art_props(name)
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        records.append((gx + gy, gy, gx, name, canvas))
    for depth, gy, gx, name, canvas in sorted(records):
        whole.alpha_composite(canvas, (128 + 64 * (gx - gy), 32 * (gx + gy)))
    return whole


def art_props(name):
    return _PROPS[name]


_PROPS = {
    "robin_furniture04_53": {"SpriteGridPos": "0,2"},
    "robin_furniture04_54": {"SpriteGridPos": "0,1"},
    "robin_furniture04_55": {"SpriteGridPos": "0,0"},
    "robin_furniture04_61": {"SpriteGridPos": "1,2"},
    "robin_furniture04_62": {"SpriteGridPos": "1,1"},
    "robin_furniture04_63": {"SpriteGridPos": "1,0"},
}


def _water_field(source):
    key = PREFIX + "water_source"
    field = Image.new("RGBA", SOURCE_SIZE, (87, 109, 112, 255))
    polygon = ((191, 209), (281, 252), (128, 327), (38, 283))

    fixture = ((209, 223), (230, 209), (268, 228), (268, 236), (250, 250), (209, 231))

    def inside(points, x, y):
        hit = False
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                hit = not hit
        return hit

    src = source.load()
    out = field.load()
    for y in range(SOURCE_SIZE[1]):
        for x in range(SOURCE_SIZE[0]):
            if not inside(polygon, x + 0.5, y + 0.5):
                continue
            r, g, b, a = src[x, y]
            blue = a > 180 and g >= r and b >= r
            petal = a > 180 and r >= g * 1.18 and b >= g * 1.12
            if not petal and inside(fixture, x + 0.5, y + 0.5):
                # Borrow submerged mosaic from directly inboard of the modeled spout.
                r, g, b, a = src[x - 22, y + 17]
                blue = a > 180 and g >= r and b >= r
            if blue or petal:
                out[x, y] = (r, g, b, 255)
    field.info["kind"] = "source-derived spa water surface"
    return key, field


def _sample(source, box, accept):
    pixels = []
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        for x in range(x0, x1):
            pixel = source.getpixel((x, y))
            if pixel[3] > 180 and accept(pixel[:3]):
                pixels.append(pixel[:3])
    if not pixels:
        raise ValueError(f"No source finish samples in {box}")
    pixels.sort(key=lambda c: (sum(c), c[0]))
    return pixels[len(pixels) // 2]


def _material(images, key, color, size=(8, 8)):
    name = PREFIX + key
    images.setdefault(name, Image.new("RGBA", size, tuple(color) + (255,)))
    return name


def _project_uv(point):
    x, y, z = point
    u = 192 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_K * z
    return (
        min(1.0, max(0.0, u / (SOURCE_SIZE[0] - 1))),
        min(1.0, max(0.0, v / (SOURCE_SIZE[1] - 1))),
    )


def _wood_field(source, fallback):
    field = Image.new("RGBA", SOURCE_SIZE, tuple(fallback) + (255,))
    src = source.load()
    dst = field.load()
    for y in range(SOURCE_SIZE[1]):
        for x in range(SOURCE_SIZE[0]):
            r, g, b, a = src[x, y]
            if a > 180 and r > g + 15 and g > b + 18 and r < 238:
                dst[x, y] = (r, g, b, 255)
    field.info["kind"] = "source-projected timber finish"
    return field


def _face(mesh, points, key, uv=None):
    if uv is None:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
    mesh.face(points, key, uv)


def _box(mesh, bounds, keys):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for pts, mat in (
        ((a, d, c, b), keys["bottom"]),
        ((e, f, g, h), keys["top"]),
        ((a, b, f, e), keys["south"]),
        ((d, h, g, c), keys["north"]),
        ((a, e, h, d), keys["west"]),
        ((b, c, g, f), keys["east"]),
    ):
        uv = (
            [_project_uv(p) for p in pts]
            if mat.startswith(PREFIX + "source_wood")
            else None
        )
        _face(mesh, pts, mat, uv)


def _disk_rings(mesh, center, profile, color_keys, sides=12, axis="z"):
    """Build a closed, finite profile whose rings have round object-space sections."""
    cx, cy, cz = center
    rings = []
    for offset, radius in profile:
        row = []
        for i in range(sides):
            angle = math.tau * i / sides
            c, s = math.cos(angle) * radius, math.sin(angle) * radius
            if axis == "x":
                row.append((cx + offset, cy + c, cz + s))
            elif axis == "y":
                row.append((cx + c, cy + offset, cz + s))
            else:
                row.append((cx + c, cy + s, cz + offset))
        rings.append(row)
    mesh.face(rings[0][::-1], color_keys[0])
    for ri in range(len(rings) - 1):
        mat = color_keys[min(ri + 1, len(color_keys) - 1)]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [rings[ri][i], rings[ri][j], rings[ri + 1][j], rings[ri + 1][i]], mat
            )
    mesh.face(rings[-1], color_keys[-1])


def _bottle(mesh, x, y, z, body, label, cap, scale=1.0):
    h = 0.20 * scale
    profile = (
        (0, 0.043 * scale),
        (0.025 * scale, 0.052 * scale),
        (0.125 * scale, 0.048 * scale),
        (0.145 * scale, 0.025 * scale),
        (0.175 * scale, 0.024 * scale),
        (0.18 * scale, 0.032 * scale),
        (h, 0.032 * scale),
    )
    _disk_rings(
        mesh, (x, y, z), profile, (body, body, label, body, body, cap, cap, cap), 10
    )


def _open_cup(mesh, x, y, z, body, inside, liquid, radius=0.046, height=0.075):
    sides = 12
    bottom_r, top_r = radius * 0.75, radius
    outer0 = [
        (
            x + bottom_r * math.cos(i * math.tau / sides),
            y + bottom_r * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + top_r * math.cos(i * math.tau / sides),
            y + top_r * math.sin(i * math.tau / sides),
            z + height,
        )
        for i in range(sides)
    ]
    inner1 = [
        (
            x + (top_r - 0.012) * math.cos(i * math.tau / sides),
            y + (top_r - 0.012) * math.sin(i * math.tau / sides),
            z + height,
        )
        for i in range(sides)
    ]
    inner0 = [
        (
            x + (bottom_r - 0.01) * math.cos(i * math.tau / sides),
            y + (bottom_r - 0.01) * math.sin(i * math.tau / sides),
            z + 0.012,
        )
        for i in range(sides)
    ]
    mesh.face(outer0[::-1], body)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], body)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], body)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], inside)
    mesh.face(inner0, inside)
    liquid_r = top_r - 0.014
    liquid_top = [
        (
            x + liquid_r * math.cos(i * math.tau / sides),
            y + liquid_r * math.sin(i * math.tau / sides),
            z + height - 0.01,
        )
        for i in range(sides)
    ]
    liquid_bottom = [(px, py, max(z + 0.014, pz - 0.053)) for px, py, pz in liquid_top]
    mesh.face(liquid_bottom[::-1], liquid)
    mesh.face(liquid_top, liquid)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [liquid_bottom[i], liquid_bottom[j], liquid_top[j], liquid_top[i]], liquid
        )


def _shelf(mesh, x0, x1, y0, y1, z, wood, edge, support_bottom=None):
    _box(
        mesh,
        (x0, x1, y0, y1, z - 0.045, z),
        {
            "bottom": edge,
            "top": wood,
            "south": edge,
            "north": edge,
            "west": edge,
            "east": edge,
        },
    )
    support_bottom = z - 0.15 if support_bottom is None else support_bottom
    for x in (x0 + 0.06, x1 - 0.06):
        _box(
            mesh,
            (x - 0.018, x + 0.018, y0 + 0.04, y1 - 0.04, support_bottom, z - 0.045),
            {
                "bottom": edge,
                "top": wood,
                "south": edge,
                "north": edge,
                "west": edge,
                "east": edge,
            },
        )


def _fixture(
    mesh, wood, side, ceramic, teal, navy, gold, purple, towel, dark, steel, cascade
):
    # Rim-mounted toiletries at the near-left corner.
    _shelf(mesh, -0.49, -0.27, 1.77, 2.48, SHELF_Z, wood, side, 0.12)
    # The narrow shelf brackets terminate on the tub's end board and its feet.
    for x in (-0.43, -0.33):
        _box(
            mesh,
            (x - 0.018, x + 0.018, 2.43, 2.51, 0.08, 0.12),
            {
                "bottom": side,
                "top": side,
                "south": side,
                "north": side,
                "west": side,
                "east": side,
            },
        )
    _bottle(mesh, -0.375, 1.96, SHELF_Z - 0.003, ceramic, navy, gold, 1.62)
    _open_cup(mesh, -0.38, 2.12, SHELF_Z - 0.003, ceramic, navy, navy, 0.054, 0.065)
    _open_cup(mesh, -0.38, 2.28, SHELF_Z - 0.003, ceramic, navy, navy, 0.052, 0.064)
    _open_cup(mesh, -0.35, 2.42, SHELF_Z - 0.003, ceramic, navy, navy, 0.050, 0.061)

    # Back-corner shelf, folded towels and individual bath-product bottles.
    _shelf(mesh, -0.48, 0.007, 0.02, 0.34, SHELF_Z, wood, side, 0.12)
    # These two concealed stretcher brackets bridge each shelf foot back to the tub rim.
    for x in (-0.42, -0.042):
        _box(
            mesh,
            (x - 0.018, x + 0.018, -0.51, 0.07, 0.08, 0.12),
            {
                "bottom": side,
                "top": side,
                "south": side,
                "north": side,
                "west": side,
                "east": side,
            },
        )
    _disk_rings(
        mesh,
        (-0.25, 0.18, SHELF_Z + 0.067),
        ((-0.24, 0.067), (0.24, 0.067)),
        (towel, towel, towel),
        12,
        "x",
    )
    _disk_rings(
        mesh,
        (-0.25, 0.18, SHELF_Z + 0.185),
        ((-0.24, 0.061), (0.24, 0.061)),
        (towel, towel, towel),
        12,
        "x",
    )
    _shelf(mesh, 0.024, 0.677, -0.286, -0.056, SHELF_Z, wood, side, RIM_Z - 0.013)
    for x, y, main, label, cap, height in (
        (0.127, -0.174, teal, ceramic, ceramic, 1.61),
        (0.248, -0.194, teal, ceramic, ceramic, 1.69),
        (0.326, -0.121, teal, purple, ceramic, 1.25),
        (0.475, -0.192, purple, gold, gold, 1.28),
        (0.560, -0.119, navy, gold, gold, 1.15),
    ):
        _bottle(mesh, x, y, SHELF_Z - 0.002, main, label, cap, height)

    # The source's square stone fixture has a supported metal waterfall lip.
    _box(
        mesh,
        (0.96, 1.40, -0.345, -0.035, RIM_Z - 0.02, RIM_Z + 0.10),
        {
            "bottom": dark,
            "top": side,
            "south": dark,
            "north": dark,
            "west": dark,
            "east": dark,
        },
    )
    _box(
        mesh,
        (0.910, 1.390, -0.342, -0.049, RIM_Z + 0.096, RIM_Z + 0.297),
        {
            "bottom": dark,
            "top": wood,
            "south": side,
            "north": side,
            "west": side,
            "east": side,
        },
    )
    _box(
        mesh,
        (0.945, 1.363, -0.167, 0.054, RIM_Z + 0.284, RIM_Z + 0.324),
        {
            "bottom": dark,
            "top": steel,
            "south": steel,
            "north": steel,
            "west": steel,
            "east": steel,
        },
    )
    _box(
        mesh,
        (1.02, 1.320, -0.029, 0.145, RIM_Z + 0.285, RIM_Z + 0.306),
        {
            "bottom": dark,
            "top": steel,
            "south": steel,
            "north": steel,
            "west": steel,
            "east": steel,
        },
    )
    # The two raised control bars run across the housing at opposite ends.
    for x, finish in ((0.985, navy), (1.305, purple)):
        _box(
            mesh,
            (x, x + 0.046, -0.310, -0.106, RIM_Z + 0.293, RIM_Z + 0.340),
            dict.fromkeys(("bottom", "top", "south", "north", "west", "east"), finish),
        )
    _box(
        mesh,
        (1.051, 1.292, 0.127, 0.144, WATER_Z + 0.002, RIM_Z + 0.289),
        dict.fromkeys(("bottom", "top", "south", "north", "west", "east"), cascade),
    )


def _build_whole(source, images):
    water_key, water_img = _water_field(source)
    images.setdefault(water_key, water_img)
    wood_top = _sample(
        source, (8, 270, 72, 308), lambda c: c[0] > c[1] * 1.13 and c[1] > c[2] * 1.35
    )
    wood_side = _sample(
        source, (58, 304, 116, 337), lambda c: c[0] > c[1] * 1.12 and c[1] > c[2] * 1.3
    )
    darkwood = _sample(
        source, (84, 311, 130, 348), lambda c: c[0] > c[1] * 1.1 and c[1] > c[2] * 1.25
    )
    towel_rgb = _sample(
        source, (110, 176, 164, 205), lambda c: min(c) > 190 and max(c) - min(c) < 40
    )
    teal_rgb = _sample(
        source,
        (180, 186, 214, 222),
        lambda c: c[1] > c[0] * 1.15 and c[2] > c[0] * 1.15,
    )
    blue_rgb = _sample(
        source, (13, 237, 62, 282), lambda c: c[2] > c[0] * 1.35 and c[2] > c[1] * 1.05
    )
    steel_rgb = _sample(
        source, (236, 228, 286, 260), lambda c: max(c) - min(c) < 50 and min(c) > 45
    )
    ceramic_rgb = _sample(
        source, (5, 238, 57, 285), lambda c: min(c) > 190 and max(c) - min(c) < 45
    )
    wood = PREFIX + "source_wood_top"
    side = PREFIX + "source_wood_side"
    images.setdefault(wood, _wood_field(source, wood_top))
    images.setdefault(side, _wood_field(source, wood_side))
    dark = _material(images, "source_wood_inner", darkwood)
    towel = _material(images, "source_towel", towel_rgb)
    teal = _material(images, "source_teal_bottles", teal_rgb)
    navy = _material(images, "source_blue_bottles", blue_rgb)
    steel = _material(images, "source_fixture_steel", steel_rgb)
    ceramic = _material(images, "source_white_bathware", ceramic_rgb)
    cascade = PREFIX + "waterfall"
    images[cascade] = Image.new("RGBA", (8, 32), (122, 181, 183, 59))
    gold = _material(
        images,
        "source_cap_gold",
        _sample(
            source,
            (14, 235, 70, 282),
            lambda c: c[0] > c[1] * 1.1 and c[1] > c[2] * 1.2,
        ),
    )
    purple = _material(
        images,
        "source_purple_bottle",
        _sample(
            source,
            (204, 180, 252, 226),
            lambda c: c[2] > c[0] * 1.05 and c[0] > c[1] * 1.08,
        ),
    )
    water = _material(images, "source_water_fallback", (87, 109, 112))
    mesh = Mesh()
    x0, x1, y0, y1 = OUTER
    ix0, ix1, iy0, iy1 = INNER
    # Tub side walls, raised inner basin and the four-board wooden surround form one closed shell.
    for pts, mat in (
        (
            [(x0, y0, BOTTOM_Z), (x1, y0, BOTTOM_Z), (x1, y0, RIM_Z), (x0, y0, RIM_Z)],
            side,
        ),
        (
            [(x1, y1, BOTTOM_Z), (x0, y1, BOTTOM_Z), (x0, y1, RIM_Z), (x1, y1, RIM_Z)],
            side,
        ),
        (
            [(x0, y1, BOTTOM_Z), (x0, y0, BOTTOM_Z), (x0, y0, RIM_Z), (x0, y1, RIM_Z)],
            side,
        ),
        (
            [(x1, y0, BOTTOM_Z), (x1, y1, BOTTOM_Z), (x1, y1, RIM_Z), (x1, y0, RIM_Z)],
            side,
        ),
        (
            [
                (ix0, iy0, FLOOR_Z),
                (ix0, iy1, FLOOR_Z),
                (ix0, iy1, RIM_Z),
                (ix0, iy0, RIM_Z),
            ],
            dark,
        ),
        (
            [
                (ix1, iy1, FLOOR_Z),
                (ix1, iy0, FLOOR_Z),
                (ix1, iy0, RIM_Z),
                (ix1, iy1, RIM_Z),
            ],
            dark,
        ),
        (
            [
                (ix1, iy0, FLOOR_Z),
                (ix0, iy0, FLOOR_Z),
                (ix0, iy0, RIM_Z),
                (ix1, iy0, RIM_Z),
            ],
            dark,
        ),
        (
            [
                (ix0, iy1, FLOOR_Z),
                (ix1, iy1, FLOOR_Z),
                (ix1, iy1, RIM_Z),
                (ix0, iy1, RIM_Z),
            ],
            dark,
        ),
    ):
        if mat == side and (all(p[0] == x0 for p in pts) or all(p[1] == y0 for p in pts)):
            # The original ISO only exposes two apron faces. Use the opposite board for each hidden face.
            surface_uv = [_project_uv((x0 + x1 - x, y0 + y1 - y, z)) for x, y, z in pts]
        else:
            surface_uv = [_project_uv(p) for p in pts]
        mesh.face(pts, mat, surface_uv)
    mesh.face(
        [
            (x0, y1, BOTTOM_Z),
            (x1, y1, BOTTOM_Z),
            (x1, y0, BOTTOM_Z),
            (x0, y0, BOTTOM_Z),
        ],
        dark,
    )
    mesh.face(
        [
            (ix0, iy0, FLOOR_Z),
            (ix1, iy0, FLOOR_Z),
            (ix1, iy1, FLOOR_Z),
            (ix0, iy1, FLOOR_Z),
        ],
        dark,
    )
    mesh.face(
        [(x0, y0, RIM_Z), (x1, y0, RIM_Z), (ix1, iy0, RIM_Z), (ix0, iy0, RIM_Z)],
        wood,
        [
            _project_uv(p)
            for p in [
                (x0, y0, RIM_Z),
                (x1, y0, RIM_Z),
                (ix1, iy0, RIM_Z),
                (ix0, iy0, RIM_Z),
            ]
        ],
    )
    mesh.face(
        [(x1, y1, RIM_Z), (x0, y1, RIM_Z), (ix0, iy1, RIM_Z), (ix1, iy1, RIM_Z)],
        wood,
        [
            _project_uv(p)
            for p in [
                (x1, y1, RIM_Z),
                (x0, y1, RIM_Z),
                (ix0, iy1, RIM_Z),
                (ix1, iy1, RIM_Z),
            ]
        ],
    )
    mesh.face(
        [(x0, y1, RIM_Z), (x0, y0, RIM_Z), (ix0, iy0, RIM_Z), (ix0, iy1, RIM_Z)],
        wood,
        [
            _project_uv(p)
            for p in [
                (x0, y1, RIM_Z),
                (x0, y0, RIM_Z),
                (ix0, iy0, RIM_Z),
                (ix0, iy1, RIM_Z),
            ]
        ],
    )
    mesh.face(
        [(x1, y0, RIM_Z), (x1, y1, RIM_Z), (ix1, iy1, RIM_Z), (ix1, iy0, RIM_Z)],
        wood,
        [
            _project_uv(p)
            for p in [
                (x1, y0, RIM_Z),
                (x1, y1, RIM_Z),
                (ix1, iy1, RIM_Z),
                (ix1, iy0, RIM_Z),
            ]
        ],
    )

    # Source mosaic and floating petals are a thin closed water volume over the actual basin.
    water_bottom = WATER_Z - 0.02
    corners = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]

    def uv_for(x, y, z):
        across = (x - ix0) / (ix1 - ix0)
        along = (y - iy0) / (iy1 - iy0)
        u = 191 + 90 * across - 153 * along
        v = 209 + 43 * across + 74 * along + across * along
        return (u / (SOURCE_SIZE[0] - 1), v / (SOURCE_SIZE[1] - 1))

    top = [(x, y, WATER_Z) for x, y in corners]
    uv = [uv_for(x, y, WATER_Z) for x, y in corners]
    mesh.face(top, water_key, uv)
    mesh.face([(x, y, water_bottom) for x, y in corners[::-1]], water)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [
                (corners[i][0], corners[i][1], water_bottom),
                (corners[j][0], corners[j][1], water_bottom),
                top[j],
                top[i],
            ],
            water,
        )

    _fixture(
        mesh, wood, side, ceramic, teal, navy, gold, purple, towel, dark, steel, cascade
    )
    return mesh


def _orient_closed(mesh):
    incidence = {}
    for fi, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            edge = tuple(sorted((a, b)))
            incidence.setdefault(edge, []).append((fi, 1 if (a, b) == edge else -1))
    bad = {edge: uses for edge, uses in incidence.items() if len(uses) != 2}
    if bad:
        raise ValueError(
            f"Whole bath has {len(bad)} open/nonmanifold edges: {list(bad.items())[:3]}"
        )
    graph = {i: [] for i in range(len(mesh.faces))}
    for uses in incidence.values():
        (a, da), (b, db) = uses
        same = da == db
        graph[a].append((b, same))
        graph[b].append((a, same))
    flips = {}
    components = []
    for start in graph:
        if start in flips:
            continue
        flips[start] = False
        stack = [start]
        component = []
        while stack:
            a = stack.pop()
            component.append(a)
            for b, needs_flip in graph[a]:
                expected = flips[a] ^ needs_flip
                if b not in flips:
                    flips[b] = expected
                    stack.append(b)
                elif flips[b] != expected:
                    raise ValueError("Non-orientable bath component")
        components.append(component)
    for fi, flip in flips.items():
        if flip:
            points, mat, uv = mesh.faces[fi]
            mesh.faces[fi] = (points[::-1], mat, uv[::-1])
    for component in components:
        volume = 0.0
        for fi in component:
            points = mesh.faces[fi][0]
            for j in range(1, len(points) - 1):
                a, b, c = points[0], points[j], points[j + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if volume < 0:
            for fi in component:
                points, mat, uv = mesh.faces[fi]
                mesh.faces[fi] = (points[::-1], mat, uv[::-1])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("The complete six-section source bath is required")
    expected, digest = EXPECTED[name]
    if tuple(values) != expected or _hash(values, image) != digest:
        raise ValueError(f"Source art drift for {name}")
    if (
        props.get("GroupName") != "Ro-Miku SPA-HS"
        or props.get("CustomName") != "Bath"
        or props.get("Facing") != "S"
    ):
        raise ValueError(f"Unexpected bath source identity for {name}: {props}")
    for other in NAMES:
        ov, oi = source_art[other]
        ev, eh = EXPECTED[other]
        if tuple(ov) != ev or _hash(ov, oi) != eh:
            raise ValueError(f"Source section drift for {other}")
    source = _source_canvas(source_art)
    whole = _build_whole(source, images)
    _orient_closed(whole)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    local = whole.transformed(dx=-gx, dy=-gy)
    section = partition(local, dict(props, _GridCells=GRID))
    if section.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {section.triangles()}")
    return (
        section,
        "Six-cell timber spa tub with a recessed mosaic basin, water surface, rim-mounted shelves, towels, toiletries and waterfall control fixture",
    )
