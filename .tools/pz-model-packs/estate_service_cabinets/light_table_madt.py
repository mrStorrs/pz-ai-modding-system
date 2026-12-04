"""Source-shaped, two-cell Estate 39 medical light table."""

import itertools
import random
from collections import defaultdict

from mesh_clip import clip_polygon
from model_geometry import Mesh
from PIL import Image
from raccoon_reception_room_sundries import tube

NAMES = {
    "robin_furniture_light01_48": ("E", (0, 0)),
    "robin_furniture_light01_49": ("E", (1, 0)),
    "robin_furniture_light01_50": ("S", (0, 1)),
    "robin_furniture_light01_51": ("S", (0, 0)),
}
TOP_Z = 0.894
DECK_U = (-0.35, 1.35)
DECK_V = (-0.42, 0.42)
TOP_INSET = 0.034
RECESS_Z = TOP_Z - 0.028
PALETTE = {
    "light_table_deck": (190, 190, 188),
    "light_table_white_enamel": (255, 255, 252),
    "light_table_side_gray": (126, 123, 122),
    "light_table_mid_gray": (161, 158, 157),
    "light_table_dark_gray": (88, 87, 86),
    "light_table_steel": (225, 222, 216),
    "light_table_teal": (70, 164, 158),
    "light_table_teal_dark": (38, 108, 103),
    "light_table_black": (48, 51, 50),
    "light_table_gold": (202, 143, 59),
    "light_table_red": (173, 47, 39),
    "light_table_white_panel": (249, 247, 242),
    "light_table_cable": (52, 146, 139),
    "light_table_tray": (210, 204, 197),
}


def _texture(images, key):
    if key in images:
        return
    rgb = PALETTE[key]
    image = Image.new("RGBA", (16, 16))
    rng = random.Random(key)
    pixels = image.load()
    for y in range(16):
        for x in range(16):
            noise = rng.choice((-3, -2, -1, 0, 0, 1, 2, 3))
            pixels[x, y] = tuple(max(0, min(255, c + noise)) for c in rgb) + (255,)
    images[key] = image


def _p(u, v, z, facing):
    if facing == "E":
        return (u, v, z)
    return (v, u, z)


def _face(mesh, points, material, facing, uv=None):
    if uv is None:
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    points = [_p(*point, facing) for point in points]
    if facing == "S":
        points, uv = points[::-1], uv[::-1]
    mesh.face(points, material, uv)


def _source_deck_texture(facing, source_art, images):
    key = f"light_table_source_deck_{facing}"
    if key in images:
        return key
    names = (
        ("robin_furniture_light01_48", "robin_furniture_light01_49")
        if facing == "E"
        else ("robin_furniture_light01_51", "robin_furniture_light01_50")
    )
    cells = ((0, 0), (1, 0)) if facing == "E" else ((0, 0), (0, 1))
    offsets = [(64 * (gx - gy), 32 * (gx + gy)) for gx, gy in cells]
    left = min(x for x, _ in offsets)
    top = min(y for _, y in offsets)
    right = max(x + 128 for x, _ in offsets)
    bottom = max(y + 256 for _, y in offsets)
    source = Image.new("RGBA", (right - left, bottom - top))
    for name, (dx, dy) in zip(names, offsets):
        values, crop = source_art[name]
        source.alpha_composite(crop, (values[4] + dx - left, values[5] + dy - top))

    # Rectify the stained enamel, using an adjacent clean patch behind the removable tray.
    result = Image.new("RGBA", (128, 64))
    for y in range(64):
        v = (y + 0.5) / 64
        for x in range(128):
            u = (x + 0.5) / 128
            tu = 0.34 + (u - 0.61) * 0.25 if u > 0.61 else u
            if u < 0.21 and 0.20 < v < 0.83:
                tu = 0.25 + 0.25 * u
            sx = round(69 + 120 * tu - 54 * v)
            sy = round(137 + 60 * tu + 27 * v)
            px = source.getpixel((sx if facing == "E" else 191 - sx, sy))
            if (
                px[3] < 210
                or not 119 < min(px[:3])
                or max(px[:3]) > 205
                or max(px[:3]) - min(px[:3]) > 25
            ):
                cx = 73 + (x % 13)
                px = source.getpixel(
                    (cx if facing == "E" else 191 - cx, 161 + (x % 13) // 2 + (y % 7))
                )
            result.putpixel((x, y), (*px[:3], 255))
    images[key] = result
    return key


def _box(mesh, u0, u1, v0, v1, z0, z1, material, facing, side_material=None):
    if u1 <= u0 or v1 <= v0 or z1 <= z0:
        raise ValueError("Degenerate light-table box")
    side_material = side_material or material
    _face(
        mesh, ((u0, v0, z0), (u0, v1, z0), (u1, v1, z0), (u1, v0, z0)), material, facing
    )
    _face(
        mesh, ((u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1)), material, facing
    )
    _face(
        mesh,
        ((u0, v0, z0), (u1, v0, z0), (u1, v0, z1), (u0, v0, z1)),
        side_material,
        facing,
    )
    _face(
        mesh,
        ((u1, v1, z0), (u0, v1, z0), (u0, v1, z1), (u1, v1, z1)),
        side_material,
        facing,
    )
    _face(
        mesh,
        ((u0, v1, z0), (u0, v0, z0), (u0, v0, z1), (u0, v1, z1)),
        side_material,
        facing,
    )
    _face(
        mesh,
        ((u1, v0, z0), (u1, v1, z0), (u1, v1, z1), (u1, v0, z1)),
        side_material,
        facing,
    )


def _deck(mesh, facing, deck_material):
    u0, u1 = DECK_U
    v0, v1 = DECK_V
    inset = TOP_INSET
    ui0, ui1 = u0 + inset, u1 - inset
    vi0, vi1 = v0 + inset, v1 - inset
    bottom, top = TOP_Z - 0.105, TOP_Z
    hole_u0, hole_u1 = -0.24, -0.11
    hole_v0, hole_v1 = -0.16, 0.16
    us = (u0, ui0, hole_u0, hole_u1, ui1, u1)
    vs = (v0, vi0, hole_v0, hole_v1, vi1, v1)
    lip_top = top + 0.026

    # Conforming grid edges keep the enamel rim, deck field and well manifold.
    for ua, ub in itertools.pairwise(us):
        for va, vb in itertools.pairwise(vs):
            if ua == hole_u0 and ub == hole_u1 and va == hole_v0 and vb == hole_v1:
                continue
            points = tuple(
                (u, v, lip_top if u in (u0, u1) or v in (v0, v1) else top)
                for u, v in ((ua, va), (ub, va), (ub, vb), (ua, vb))
            )
            rim = ua == u0 or ub == u1 or va == v0 or vb == v1
            material = "light_table_white_enamel" if rim else deck_material
            uv = tuple(
                ((u - u0) / (u1 - u0), (v - v0) / (v1 - v0)) for u, v, _ in points
            )
            _face(mesh, points, material, facing, uv)

    # The underside follows the same subdivisions as the perimeter walls.
    for ua, ub in itertools.pairwise(us):
        for va, vb in itertools.pairwise(vs):
            _face(
                mesh,
                (
                    (ua, va, bottom),
                    (ua, vb, bottom),
                    (ub, vb, bottom),
                    (ub, va, bottom),
                ),
                "light_table_side_gray",
                facing,
            )

    # Recess floor and inward-facing well walls leave a real shallow opening.
    floor = RECESS_Z
    _face(
        mesh,
        (
            (hole_u0, hole_v0, floor),
            (hole_u1, hole_v0, floor),
            (hole_u1, hole_v1, floor),
            (hole_u0, hole_v1, floor),
        ),
        "light_table_black",
        facing,
    )
    _face(
        mesh,
        (
            (hole_u0, hole_v0, floor),
            (hole_u0, hole_v1, floor),
            (hole_u0, hole_v1, top),
            (hole_u0, hole_v0, top),
        ),
        "light_table_dark_gray",
        facing,
    )
    _face(
        mesh,
        (
            (hole_u1, hole_v1, floor),
            (hole_u1, hole_v0, floor),
            (hole_u1, hole_v0, top),
            (hole_u1, hole_v1, top),
        ),
        "light_table_dark_gray",
        facing,
    )
    _face(
        mesh,
        (
            (hole_u1, hole_v0, floor),
            (hole_u0, hole_v0, floor),
            (hole_u0, hole_v0, top),
            (hole_u1, hole_v0, top),
        ),
        "light_table_dark_gray",
        facing,
    )
    _face(
        mesh,
        (
            (hole_u0, hole_v1, floor),
            (hole_u1, hole_v1, floor),
            (hole_u1, hole_v1, top),
            (hole_u0, hole_v1, top),
        ),
        "light_table_dark_gray",
        facing,
    )

    # Banded outer sidewalls are split at every top/bottom grid vertex.
    band0, band1 = bottom + 0.025, top - 0.060
    band2, band3 = top - 0.043, top - 0.020
    bands = (
        (bottom, band0, "light_table_dark_gray"),
        (band0, band1, "light_table_side_gray"),
        (band1, band2, "light_table_teal_dark"),
        (band2, band3, "light_table_teal"),
        (band3, lip_top, "light_table_white_enamel"),
    )
    for ua, ub in itertools.pairwise(us):
        for zlo, zhi, mat in bands:
            _face(
                mesh,
                ((ua, v0, zlo), (ub, v0, zlo), (ub, v0, zhi), (ua, v0, zhi)),
                mat,
                facing,
            )
            _face(
                mesh,
                ((ub, v1, zlo), (ua, v1, zlo), (ua, v1, zhi), (ub, v1, zhi)),
                mat,
                facing,
            )
    for va, vb in itertools.pairwise(vs):
        for zlo, zhi, mat in bands:
            _face(
                mesh,
                ((u0, vb, zlo), (u0, va, zlo), (u0, va, zhi), (u0, vb, zhi)),
                mat,
                facing,
            )
            _face(
                mesh,
                ((u1, va, zlo), (u1, vb, zlo), (u1, vb, zhi), (u1, va, zhi)),
                mat,
                facing,
            )


def _cylinder(mesh, u, v, z0, z1, radius, material, facing, sides=8):
    mesh.segment(_p(u, v, z0, facing), _p(u, v, z1, facing), radius, material, sides)


def _rounded_tray(mesh, facing):
    # Low white instrument panel nested on the far half of the deck.
    u0, u1, v0, v1 = 0.78, 1.32, -0.36, 0.35
    _box(mesh, u0, u1, v0, v1, TOP_Z, TOP_Z + 0.025, "light_table_teal_dark", facing)
    _box(
        mesh,
        u0 + 0.012,
        u1 - 0.012,
        v0 + 0.012,
        v1 - 0.012,
        TOP_Z + 0.025,
        TOP_Z + 0.060,
        "light_table_white_enamel",
        facing,
        "light_table_side_gray",
    )
    _box(
        mesh,
        u0 + 0.045,
        u1 - 0.045,
        v0 + 0.045,
        v1 - 0.045,
        TOP_Z + 0.060,
        TOP_Z + 0.068,
        "light_table_tray",
        facing,
    )
    for edge in (v0 + 0.032, v1 - 0.05):
        _box(
            mesh,
            u0 + 0.025,
            u1 - 0.025,
            edge,
            edge + 0.018,
            TOP_Z + 0.059,
            TOP_Z + 0.078,
            "light_table_steel",
            facing,
        )
    for edge in (u0 + 0.025, u1 - 0.043):
        _box(
            mesh,
            edge,
            edge + 0.018,
            v0 + 0.032,
            v1 - 0.032,
            TOP_Z + 0.059,
            TOP_Z + 0.078,
            "light_table_steel",
            facing,
        )
    z = TOP_Z + 0.074
    for offset in (-0.085, 0.085):
        u = 1.04 + offset
        mesh.segment(
            _p(u, -0.189, z, facing),
            _p(u + 0.008, 0.102, z + 0.012, facing),
            0.014,
            "light_table_steel",
            8,
        )
        mesh.segment(
            _p(u + 0.008, 0.102, z + 0.012, facing),
            _p(u + 0.023, 0.17, z + 0.024, facing),
            0.009,
            "light_table_mid_gray",
            8,
        )
        mesh.segment(
            _p(u + 0.024, -0.188, z, facing),
            _p(u + 0.008, 0.082, z + 0.012, facing),
            0.008,
            "light_table_steel",
            8,
        )
        mesh.segment(
            _p(u + 0.020, 0.156, z + 0.022, facing),
            _p(u + 0.023, 0.176, z + 0.025, facing),
            0.011,
            "light_table_red",
            8,
        )


def _grille(mesh, facing):
    # Eight bars sit above the dark, recessed floor; the gaps remain open.
    for i in range(8):
        v = -0.149 + i * 0.039
        _box(
            mesh,
            -0.239,
            -0.111,
            v,
            v + 0.015,
            RECESS_Z,
            TOP_Z - 0.003,
            "light_table_side_gray",
            facing,
        )


def _controls(mesh, facing):
    _box(
        mesh,
        -0.03,
        0.30,
        0.335,
        0.395,
        TOP_Z,
        TOP_Z + 0.012,
        "light_table_dark_gray",
        facing,
    )
    _box(
        mesh,
        -0.115,
        -0.025,
        0.342,
        0.39,
        TOP_Z,
        TOP_Z + 0.018,
        "light_table_teal_dark",
        facing,
    )
    for i in range(4):
        u = 0.00 + i * 0.066
        _box(
            mesh,
            u,
            u + 0.052,
            0.347,
            0.383,
            TOP_Z + 0.012,
            TOP_Z + 0.022,
            "light_table_gold",
            facing,
        )


def _pedestal(mesh, facing):
    # Single central pedestal and broad floor plate, with the source teal trim.
    z0, z1 = 0.055, TOP_Z - 0.105
    base = (0.08, 0.86, -0.35, 0.15)
    shaft = (0.20, 0.66, -0.21, 0.135)

    def top_ring(outer, inner, z, material):
        a, b, c, d = outer
        e, f, g, h = inner
        us, vs = tuple(sorted({a, e, f, b})), tuple(sorted({c, g, h, d}))
        for ua, ub in itertools.pairwise(us):
            for va, vb in itertools.pairwise(vs):
                if ua >= e and ub <= f and va >= g and vb <= h:
                    continue
                _face(
                    mesh,
                    ((ua, va, z), (ub, va, z), (ub, vb, z), (ua, vb, z)),
                    material,
                    facing,
                )

    def walls(shape, low, high, material, ucuts, vcuts):
        a, b, c, d = shape
        for ua, ub in itertools.pairwise(ucuts):
            _face(
                mesh,
                ((ua, c, low), (ub, c, low), (ub, c, high), (ua, c, high)),
                material,
                facing,
            )
            _face(
                mesh,
                ((ub, d, low), (ua, d, low), (ua, d, high), (ub, d, high)),
                material,
                facing,
            )
        for va, vb in itertools.pairwise(vcuts):
            _face(
                mesh,
                ((a, vb, low), (a, va, low), (a, va, high), (a, vb, high)),
                material,
                facing,
            )
            _face(
                mesh,
                ((b, va, low), (b, vb, low), (b, vb, high), (b, va, high)),
                material,
                facing,
            )

    a, b, c, d = base
    base_ucuts = (base[0], shaft[0], shaft[1], base[1])
    base_vcuts = (base[2], shaft[2], shaft[3], base[3])
    for ua, ub in itertools.pairwise(base_ucuts):
        for va, vb in itertools.pairwise(base_vcuts):
            _face(
                mesh,
                ((ua, va, 0), (ua, vb, 0), (ub, vb, 0), (ub, va, 0)),
                "light_table_dark_gray",
                facing,
            )
    walls(base, 0, z0, "light_table_side_gray", base_ucuts, base_vcuts)
    top_ring(base, shaft, z0, "light_table_mid_gray")
    walls(
        shaft,
        z0,
        z1,
        "light_table_side_gray",
        (shaft[0], shaft[1]),
        (shaft[2], shaft[3]),
    )
    a, b, c, d = shaft
    _face(
        mesh,
        ((a, c, z1), (b, c, z1), (b, d, z1), (a, d, z1)),
        "light_table_dark_gray",
        facing,
    )
    for u in (0.35, 0.64):
        _box(
            mesh,
            u,
            u + 0.012,
            -0.184,
            -0.176,
            z0 + 0.04,
            z1 - 0.015,
            "light_table_teal",
            facing,
        )
        _box(
            mesh,
            u,
            u + 0.012,
            0.13,
            0.14,
            z0 + 0.04,
            z1 - 0.015,
            "light_table_teal",
            facing,
        )
    # A dark service panel is fitted to the near pedestal face.
    _box(
        mesh,
        0.424,
        0.619,
        0.13,
        0.152,
        0.22,
        0.43,
        "light_table_black",
        facing,
        "light_table_dark_gray",
    )
    _box(
        mesh, 0.194, 0.668, -0.216, 0.141, 0.110, 0.131, "light_table_teal_dark", facing
    )
    for u in (0.46, 0.53, 0.60):
        _cylinder(
            mesh, u, 0.153, 0.31, 0.325, 0.009, "light_table_white_enamel", facing, 6
        )


def _side_console(mesh, facing, images):
    # Teal-framed slotted control box hangs from the near edge but is bracketed to the deck.
    u0, u1, v0, v1 = -0.20, 0.19, 0.405, 0.440
    z0, z1 = 0.30, TOP_Z - 0.13
    panel_key = "light_table_console_grille"
    if panel_key not in images:
        panel = Image.new("RGBA", (64, 64), (35, 39, 38, 255))
        from PIL import ImageDraw

        draw = ImageDraw.Draw(panel)
        for x in range(-64, 96, 10):
            draw.line((x, 64, x + 42, 0), fill=(57, 61, 60, 255), width=3)
        images[panel_key] = panel
    ua, ub = u0 + 0.025, u1 - 0.025
    za, zb = z0 + 0.022, z1 - 0.022

    # One closed cabinet shell; its front is conformingly tiled into frame and grille.
    for ua0, ua1 in ((u0, ua), (ua, ub), (ub, u1)):
        for za0, za1 in ((z0, za), (za, zb), (zb, z1)):
            material = (
                panel_key
                if ua0 == ua and ua1 == ub and za0 == za and za1 == zb
                else "light_table_teal"
            )
            points = ((ua1, v1, za0), (ua0, v1, za0), (ua0, v1, za1), (ua1, v1, za1))
            uv = ((0, 0), (1, 0), (1, 1), (0, 1))
            _face(mesh, points, material, facing, uv)
    u_segments = ((u0, ua), (ua, ub), (ub, u1))
    z_segments = ((z0, za), (za, zb), (zb, z1))
    for a, b in u_segments:
        for low, high in z_segments:
            _face(
                mesh,
                ((a, v0, low), (b, v0, low), (b, v0, high), (a, v0, high)),
                "light_table_teal_dark",
                facing,
            )
        _face(
            mesh,
            ((a, v1, z0), (b, v1, z0), (b, v0, z0), (a, v0, z0)),
            "light_table_teal_dark",
            facing,
        )
        _face(
            mesh,
            ((a, v0, z1), (b, v0, z1), (b, v1, z1), (a, v1, z1)),
            "light_table_teal_dark",
            facing,
        )
    for low, high in z_segments:
        _face(
            mesh,
            ((u0, v1, low), (u0, v0, low), (u0, v0, high), (u0, v1, high)),
            "light_table_teal_dark",
            facing,
        )
        _face(
            mesh,
            ((u1, v0, low), (u1, v1, low), (u1, v1, high), (u1, v0, high)),
            "light_table_teal_dark",
            facing,
        )
    _box(
        mesh,
        u0 + 0.02,
        u1 - 0.02,
        v0 - 0.060,
        v0 + 0.003,
        z0 + 0.04,
        z1 - 0.038,
        "light_table_teal_dark",
        facing,
    )
    # Pale paddle/connector and the upper mounting brackets are joined to the console.
    _box(
        mesh,
        -0.07,
        0.045,
        v1 - 0.004,
        v1 + 0.052,
        0.40,
        0.52,
        "light_table_dark_gray",
        facing,
        "light_table_teal",
    )
    for offset in (-0.050, 0.041):
        mesh.segment(
            _p(offset, v1 + 0.031, 0.472, facing),
            _p(offset, v1 + 0.066, 0.472, facing),
            0.046,
            "light_table_white_panel",
            10,
        )
    mesh.segment(
        _p(0, v1 + 0.072, 0.387, facing),
        _p(0.008, v1 + 0.072, 0.561, facing),
        0.022,
        "light_table_teal",
        8,
    )
    _box(
        mesh,
        -0.11,
        -0.07,
        v1 - 0.003,
        v1 + 0.055,
        0.50,
        0.63,
        "light_table_teal",
        facing,
    )
    for u in (u0 + 0.035, u1 - 0.06):
        _box(
            mesh,
            u,
            u + 0.024,
            0.34,
            0.41,
            z1,
            z1 + 0.10,
            "light_table_teal_dark",
            facing,
        )
        _box(
            mesh,
            u,
            u + 0.024,
            0.34,
            0.41,
            z1 + 0.075,
            z1 + 0.105,
            "light_table_teal",
            facing,
        )


def _cables(mesh, facing):
    for offset in (0, 0.041):
        path = (
            (0.321 + offset, 0.413, 0.824),
            (0.323 + offset, 0.452, 0.714),
            (0.318 + offset, 0.463, 0.420),
            (0.334 + offset, 0.445, 0.241),
            (0.378 + offset, 0.392, 0.208),
            (0.424 + offset, 0.307, 0.230),
            (0.465 + offset, 0.232, 0.277),
            (0.478 + offset, 0.146, 0.326),
        )
        mesh.segment(
            _p(0.478 + offset, 0.143, 0.326, facing),
            _p(0.478 + offset, 0.166, 0.322, facing),
            0.023,
            "light_table_dark_gray",
            10,
        )
        tube(mesh, [_p(*point, facing) for point in path], 0.012, "light_table_cable")


def _handles(mesh, facing):
    for v in (-0.19, -0.03):
        # Separate enamel grips project past the end of the steel deck.
        _box(
            mesh,
            -0.381,
            -0.346,
            v - 0.020,
            v + 0.020,
            TOP_Z - 0.045,
            TOP_Z + 0.052,
            "light_table_teal_dark",
            facing,
        )
        _box(
            mesh,
            -0.464,
            -0.327,
            v - 0.017,
            v + 0.017,
            TOP_Z + 0.047,
            TOP_Z + 0.081,
            "light_table_steel",
            facing,
        )


def _whole(facing, images, source_art):
    for key in PALETTE:
        _texture(images, key)
    mesh = Mesh()
    deck_material = _source_deck_texture(facing, source_art, images)
    _deck(mesh, facing, deck_material)
    _pedestal(mesh, facing)
    start = len(mesh.faces)
    _rounded_tray(mesh, facing)
    for i in range(start, len(mesh.faces)):
        points, mat, uv = mesh.faces[i]
        mesh.faces[i] = (
            [(x, y, TOP_Z + (z - TOP_Z) * 1.58) for x, y, z in points],
            mat,
            uv,
        )
    _grille(mesh, facing)
    _controls(mesh, facing)
    start = len(mesh.faces)
    _side_console(mesh, facing, images)
    for i in range(start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        pts = []
        for x, y, z in ps:
            u, v = (x, y) if facing == "E" else (y, x)
            pts.append(
                _p(
                    u * 1.34 + 0.112,
                    v - 0.014,
                    z + 0.07 * max(0, (TOP_Z - z) / (TOP_Z - 0.30)),
                    facing,
                )
            )
        mesh.faces[i] = (pts, key, uv)
    _cables(mesh, facing)
    _handles(mesh, facing)
    return mesh


def _cap(mesh, ring, axis, direction):
    # A triangular fan overlaps the raised lip where the enamel turns inward.
    def turn(a, b, c):
        k = 1 - axis
        return (
            direction
            * (1 - 2 * axis)
            * ((b[k] - a[k]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[k] - a[k]))
        )

    while len(ring) > 3:
        for i, b in enumerate(ring):
            a, c = ring[i - 1], ring[(i + 1) % len(ring)]
            if turn(a, b, c) <= 1e-10:
                continue
            if any(
                min(turn(a, b, q), turn(b, c, q), turn(c, a, q)) >= -1e-10
                for q in ring
                if q not in (a, b, c)
            ):
                continue
            mesh.face([a, b, c], "light_table_side_gray")
            del ring[i]
            break
        else:
            raise ValueError("Invalid light-table cut outline")
    mesh.face(ring, "light_table_side_gray")


def _cut_section(mesh, facing, index):
    axis = int(facing == "S")
    direction = 1 if index == 0 else -1
    cut = 0.68 - direction * 0.0001
    out = Mesh()
    border = defaultdict(list)
    for points, mat, uv in mesh.faces:
        vertices = clip_polygon(
            list(zip(points, uv)),
            direction * (axis == 0),
            direction * (axis == 1),
            direction * cut,
        )
        if len(vertices) < 3:
            continue
        polygon = [tuple(round(v, 7) for v in pt) for pt, _ in vertices]
        if len(set(polygon)) < 3:
            continue
        out.face(polygon, mat, [tex for _, tex in vertices])
        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
            if a != b and abs(a[axis] - cut) < 1e-6 and abs(b[axis] - cut) < 1e-6:
                border[b].append(a)
    while border:
        first = next(iter(border))
        ring = [first]
        end = first
        while True:
            edges = border[end]
            end = edges.pop()
            if not edges:
                del border[ring[-1]]
            if end == first:
                break
            ring.append(end)
        _cap(out, ring, axis, direction)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, grid = NAMES[name]
    if (
        props.get("Facing") != facing
        or tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid
    ):
        raise ValueError(f"Facing/grid metadata drifted for {name}")
    if (
        props.get("Surface") != "34"
        or tuple(values[-2:]) != (128, 256)
        or image.size != (values[2], values[3])
    ):
        raise ValueError(f"Source or support metadata drifted for {name}")
    gx, gy = grid
    full = _whole(facing, images, source_art)
    part = _cut_section(full, facing, gx + gy)
    for i, (points, mat, uv) in enumerate(part.faces):
        fitted = []
        for x, y, z in points:
            u, v = (x, y) if facing == "E" else (y, x)
            u = u * 1.10 + 0.115
            v = v * 1.02 + 0.08
            z *= 34 * 2.4494896 / 96 / TOP_Z
            wx, wy, _ = _p(u, v, z, facing)
            fitted.append((wx - gx, wy - gy, z))
        part.faces[i] = (fitted, mat, uv)
    descriptions = {
        "E": "source-finished two-cell east-facing medical light table with recessed vent, instrument pad, side console, pedestal and floor cables",
        "S": "source-finished two-cell south-facing medical light table with recessed vent, instrument pad, side console, pedestal and floor cables",
    }
    return part, descriptions[facing]
