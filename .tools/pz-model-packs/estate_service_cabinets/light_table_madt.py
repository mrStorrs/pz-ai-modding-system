"""Source-shaped, two-cell Estate 39 medical light table."""

import math
import random
from statistics import median

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh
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
    "light_table_glass": (158, 185, 181),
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

    # Keep only the measured neutral deck paint. Sampling the whole projected
    # top also captures foreground rails and grille pixels as false texture.
    pixels = [
        rgb
        for rgb in source.getdata()
        if rgb[3] >= 128
        and min(rgb[:3]) > 112
        and max(rgb[:3]) - min(rgb[:3]) < 18
        and sum(rgb[:3]) < 640
    ]
    if not pixels:
        raise ValueError("No neutral source deck pixels found")
    color = tuple(int(median(rgb[c] for rgb in pixels)) for c in range(3))
    result = Image.new("RGBA", (64, 32))
    rng = random.Random(key)
    for y in range(32):
        for x in range(64):
            scuffs = 9 * math.exp(-(((x - 10) / 8) ** 2) - ((y - 13) / 10) ** 2)
            scuffs += 12 * math.exp(-(((x - 31) / 11) ** 2) - ((y - 18) / 5) ** 2)
            noise = rng.choice((-2, -1, 0, 0, 0, 1, 2)) - round(scuffs)
            result.putpixel(
                (x, y), tuple(max(0, min(255, c + noise)) for c in color) + (255,)
            )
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
    hole_u0, hole_u1 = -0.18, 0.10
    hole_v0, hole_v1 = -0.105, 0.105
    us = (u0, ui0, hole_u0, hole_u1, ui1, u1)
    vs = (v0, vi0, hole_v0, hole_v1, vi1, v1)
    lip_top = top + 0.026

    # Conforming grid edges keep the enamel rim, deck field and well manifold.
    for ua, ub in zip(us, us[1:]):
        for va, vb in zip(vs, vs[1:]):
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
    for ua, ub in zip(us, us[1:]):
        for va, vb in zip(vs, vs[1:]):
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
    for ua, ub in zip(us, us[1:]):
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
    for va, vb in zip(vs, vs[1:]):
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
    u0, u1, v0, v1 = 0.70, 1.36, -0.24, 0.23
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
        "light_table_white_panel",
        facing,
    )
    for v in (-0.115, 0.105):
        _box(
            mesh,
            u0 + 0.12,
            u1 - 0.12,
            v - 0.012,
            v + 0.012,
            TOP_Z + 0.068,
            TOP_Z + 0.084,
            "light_table_steel",
            facing,
            "light_table_mid_gray",
        )
    for u in (1.16, 1.24, 1.30):
        _cylinder(
            mesh,
            u,
            0.0,
            TOP_Z + 0.068,
            TOP_Z + 0.077,
            0.018,
            "light_table_red" if u > 1.25 else "light_table_gold",
            facing,
            8,
        )
    # A small luminous lens and its physical bezel.
    _box(
        mesh,
        0.79,
        0.91,
        -0.035,
        0.035,
        TOP_Z + 0.068,
        TOP_Z + 0.073,
        "light_table_glass",
        facing,
    )


def _grille(mesh, facing):
    # Eight bars sit above the dark, recessed floor; the gaps remain open.
    for i in range(8):
        u = -0.15 + i * 0.034
        _box(
            mesh,
            u,
            u + 0.012,
            -0.080,
            0.080,
            RECESS_Z,
            TOP_Z - 0.006,
            "light_table_dark_gray",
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
    base = (0.22, 0.78, -0.22, 0.22)
    shaft = (0.34, 0.66, -0.18, 0.18)

    def top_ring(outer, inner, z, material):
        a, b, c, d = outer
        e, f, g, h = inner
        us, vs = tuple(sorted({a, e, f, b})), tuple(sorted({c, g, h, d}))
        for ua, ub in zip(us, us[1:]):
            for va, vb in zip(vs, vs[1:]):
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
        for ua, ub in zip(ucuts, ucuts[1:]):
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
        for va, vb in zip(vcuts, vcuts[1:]):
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
    for ua, ub in zip(base_ucuts, base_ucuts[1:]):
        for va, vb in zip(base_vcuts, base_vcuts[1:]):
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
            0.176,
            0.184,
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
        0.173,
        0.192,
        0.22,
        0.43,
        "light_table_black",
        facing,
        "light_table_dark_gray",
    )
    _box(
        mesh, 0.332, 0.668, -0.187, 0.187, 0.110, 0.131, "light_table_teal_dark", facing
    )
    for u in (0.46, 0.53, 0.60):
        _cylinder(
            mesh, u, 0.194, 0.31, 0.325, 0.009, "light_table_white_enamel", facing, 6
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
            (0.222 + offset, 0.416, 0.824),
            (0.222 + offset, 0.452, 0.714),
            (0.216 + offset, 0.463, 0.420),
            (0.233 + offset, 0.445, 0.217),
            (0.304 + offset, 0.392, 0.182),
            (0.396 + offset, 0.307, 0.208),
            (0.465 + offset, 0.232, 0.277),
            (0.469 + offset, 0.189, 0.326),
        )
        tube(mesh, [_p(*point, facing) for point in path], 0.012, "light_table_cable")


def _handles(mesh, facing):
    # The original shows two short pale fittings at one end, not raised perimeter rails.
    for u in (-0.29, -0.20):
        _box(
            mesh,
            u,
            u + 0.035,
            -0.035,
            0.035,
            TOP_Z,
            TOP_Z + 0.045,
            "light_table_steel",
            facing,
            "light_table_mid_gray",
        )


def _whole(facing, images, source_art):
    for key in PALETTE:
        _texture(images, key)
    mesh = Mesh()
    deck_material = _source_deck_texture(facing, source_art, images)
    _deck(mesh, facing, deck_material)
    _pedestal(mesh, facing)
    _rounded_tray(mesh, facing)
    _grille(mesh, facing)
    _controls(mesh, facing)
    _side_console(mesh, facing, images)
    _cables(mesh, facing)
    _handles(mesh, facing)
    return mesh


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
    cells = ((0, 0), (1, 0)) if facing == "E" else ((0, 0), (0, 1))
    gx, gy = grid
    full = _whole(facing, images, source_art)
    local = full.transformed(dx=-gx, dy=-gy)
    part = partition(local, dict(props, _GridCells=cells))
    descriptions = {
        "E": "source-finished two-cell east-facing medical light table with recessed vent, instrument pad, side console, pedestal and floor cables",
        "S": "source-finished two-cell south-facing medical light table with recessed vent, instrument pad, side console, pedestal and floor cables",
    }
    return part, descriptions[facing]
