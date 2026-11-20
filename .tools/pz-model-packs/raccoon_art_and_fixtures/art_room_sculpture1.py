"""Bounded, freestanding marble statue with robe, book and lit taper."""

from __future__ import annotations
import math
import random
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd7_{i}" for i in range(20, 24))
PREFIX = "art_room_sculpture1"


def _sample(images, art, key, sprite, box, size, factor=1.0):
    name = f"{PREFIX}_{key}"
    if name in images:
        return name
    image = art[sprite][1].crop(box).convert("RGBA")
    pixels = image.load()
    opaque = [
        pixels[x, y][:3]
        for y in range(image.height)
        for x in range(image.width)
        if pixels[x, y][3] > 210
    ]
    avg = tuple(sum(p[i] for p in opaque) // len(opaque) for i in range(3))
    rng = random.Random(f"{PREFIX}:{key}")
    tile = Image.new("RGBA", (16, 16))
    for y in range(tile.height):
        for x in range(tile.width):
            delta = rng.randrange(-3, 4)
            tile.putpixel(
                (x, y),
                tuple(max(0, min(255, int(c * factor) + delta)) for c in avg) + (255,),
            )
    images[name] = tile.resize(size, Image.Resampling.NEAREST)
    return name


def _source_texture(images, art, key, sprite, box, size):
    name = f"{PREFIX}_{key}"
    if name in images:
        return name
    patch = art[sprite][1].crop(box).convert("RGBA")
    colors = [p[:3] for p in patch.getdata() if p[3] > 210]
    avg = tuple(sum(p[c] for p in colors) // len(colors) for c in range(3))
    px = patch.load()
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = px[x, y]
            if a < 255:
                px[x, y] = (*avg, 255)
            else:
                px[x, y] = (
                    min(255, int(r * 1.08)),
                    min(255, int(g * 1.08)),
                    min(255, int(b * 1.08)),
                    255,
                )
    images[name] = patch.resize(size, Image.Resampling.BILINEAR)
    return name


def _projected_robe(images, art, sprite):
    key = f"{PREFIX}_projected_robe_{sprite}"
    if key in images:
        return key
    values, trim = art[sprite]
    full = Image.new("RGBA", (128, 256), (145, 142, 130, 255))
    full.alpha_composite(trim, (values[4], values[5]))
    patch = full.crop((20, 80, 88, 176)).convert("RGBA")
    px = patch.load()
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = px[x, y]
            if a < 255:
                px[x, y] = (145, 142, 130, 255)
    images[key] = patch
    return key


def _solid(images, key, rgb, size=(16, 16)):
    name = f"{PREFIX}_{key}"
    if name not in images:
        images[name] = Image.new("RGBA", size, (*rgb, 255))
    return name


def _mats(images, art):
    return {
        "robe": _sample(
            images,
            art,
            "marble_robe",
            "shisan_rpd7_20",
            (37, 82, 68, 147),
            (64, 64),
            1.62,
        ),
        "fold": _sample(
            images,
            art,
            "marble_fold",
            "shisan_rpd7_21",
            (34, 53, 62, 128),
            (64, 64),
            1.20,
        ),
        "face": _sample(
            images,
            art,
            "marble_face",
            "shisan_rpd7_20",
            (38, 10, 61, 36),
            (32, 32),
            1.40,
        ),
        "stone": _source_texture(
            images,
            art,
            "marble_pedestal",
            "shisan_rpd7_20",
            (54, 201, 71, 216),
            (32, 32),
        ),
        "band": _solid(images, "pedestal_band", (72, 83, 91)),
        "shadow": _solid(images, "recess", (72, 74, 72)),
        "book": _sample(
            images,
            art,
            "book_leather",
            "shisan_rpd7_20",
            (33, 67, 47, 78),
            (32, 32),
            1.0,
        ),
        "page": _solid(images, "book_pages", (196, 184, 151)),
        "metal": _solid(images, "candle_metal", (73, 68, 52)),
        "wax": _solid(images, "candle_wax", (186, 144, 92)),
        "flame": _solid(images, "flame", (208, 68, 24)),
        "highlight": _solid(images, "flame_core", (251, 188, 58)),
    }


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _loft(
    mesh, cx, cy, rings, material, n=16, phase=0.0, pleat=0.035, surface_slices=()
):
    rows = []
    for index, (z, rx, ry, offx, offy) in enumerate(rings):
        row = []
        for i in range(n):
            a = math.tau * i / n + phase
            irregular = (
                1.0
                if index in (0, len(rings) - 1)
                else 1 + pleat * math.sin(5 * a + index * 0.12)
            )
            row.append(
                (
                    cx + offx + rx * irregular * math.cos(a),
                    cy + offy + ry * irregular * math.sin(a),
                    z,
                )
            )
        rows.append(row)
    mesh.face(rows[0][::-1], material)
    for level, (r0, r1) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            j = (i + 1) % n
            level_v0 = 1 - level / (len(rows) - 1)
            level_v1 = 1 - (level + 1) / (len(rows) - 1)
            a0 = math.tau * i / n + phase
            a1 = math.tau * (i + 1) / n + phase
            amid = (a0 + a1) / 2
            f = (amid % math.tau) / math.tau
            face_material = next(
                (
                    slice_material
                    for start, end, slice_material in surface_slices
                    if start <= f < end
                ),
                material,
            )
            mesh.face(
                [r0[i], r0[j], r1[j], r1[i]],
                face_material,
                [
                    (i / n, level_v0),
                    ((i + 1) / n, level_v0),
                    ((i + 1) / n, level_v1),
                    (i / n, level_v1),
                ],
            )
    mesh.face(rows[-1], material)


def _ellipsoid(mesh, c, rad, mat, n=12, rings=6):
    mesh.ellipsoid(*c, *rad, mat, n, rings)


def _segment(mesh, a, b, radius, mat, sides=10):
    mesh.segment(a, b, radius, mat, sides)


def _drape_fold(mesh, points, radius, material):
    for a, b in zip(points, points[1:]):
        _segment(mesh, a, b, radius, material, 7)


def _book(mesh, m):
    # The forearm supports the lower board; the pages and leather cover are distinct volumes.
    _box(mesh, (0.35, 0.65, 0.682, 0.79, 1.31, 1.38), m["book"])
    _box(mesh, (0.365, 0.635, 0.792, 0.814, 1.318, 1.371), m["page"])
    _box(mesh, (0.35, 0.65, 0.79, 0.82, 1.376, 1.39), m["book"])
    _box(mesh, (0.35, 0.65, 0.682, 0.79, 1.30, 1.314), m["book"])
    _box(mesh, (0.35, 0.374, 0.682, 0.814, 1.314, 1.376), m["book"])


def _candlestick(mesh, m):
    x, y, _z = 0.01, 0.70, 1.245
    _segment(mesh, (x, y, 1.07), (x, y, 1.08), 0.012, m["metal"], 8)
    _ellipsoid(mesh, (x, y, 1.08), (0.045, 0.035, 0.018), m["metal"], 10, 4)
    _segment(mesh, (x, y, 1.085), (x, y, 1.27), 0.014, m["wax"], 8)
    _ellipsoid(mesh, (x, y, 1.304), (0.027, 0.023, 0.053), m["flame"], 10, 4)
    _ellipsoid(mesh, (x, y + 0.018, 1.31), (0.012, 0.010, 0.032), m["highlight"], 8, 3)


def _statue(art, images, facing):
    m = _mats(images, art)
    projection_sprite = {
        "S": "shisan_rpd7_20",
        "E": "shisan_rpd7_21",
        "N": "shisan_rpd7_22",
        "W": "shisan_rpd7_23",
    }[facing]
    projection = _projected_robe(images, art, projection_sprite)
    m["projected_robe"] = projection
    mesh = Mesh()
    cx = cy = 0.5
    # Marble pedestal with a raised dark seam and chamfer-like upper course.
    _box(mesh, (0.11, 0.89, 0.11, 0.89, 0, 0.27), m["stone"])
    _box(mesh, (0.12, 0.88, 0.12, 0.88, 0.27, 0.315), m["band"])
    _box(mesh, (0.13, 0.87, 0.13, 0.87, 0.315, 0.355), m["stone"])
    _box(mesh, (0.12, 0.88, 0.12, 0.88, 0.348, 0.365), m["band"])
    # Heavy ankle-length robe: broad pleated skirt, tapering torso, high wrapped shoulders.
    projection_slices = (
        ((0, 0.25, projection), (0.875, 1, projection))
        if facing in ("S", "E")
        else ((0.375, 0.875, projection),)
    )
    _loft(
        mesh,
        cx,
        0.51,
        [
            (0.36, 0.36, 0.315, 0, 0),
            (0.42, 0.37, 0.32, 0, 0),
            (0.55, 0.34, 0.29, 0, 0.005),
            (0.72, 0.28, 0.245, 0, 0.005),
            (0.91, 0.24, 0.21, 0, 0.012),
            (1.08, 0.23, 0.19, 0, 0.018),
            (1.23, 0.24, 0.17, 0, 0.018),
            (1.36, 0.21, 0.15, 0, 0.025),
        ],
        m["robe"],
        32,
        pleat=0.18,
        surface_slices=projection_slices,
    )
    # Tall mantle and overlapping front stole, volumetric and joined to shoulders/hem.
    # Raised carved pleats follow the skirt silhouette from waist to hem.
    for i in range(8):
        a = math.tau * i / 8
        x = 0.5 + 0.34 * math.cos(a)
        y = 0.51 + 0.29 * math.sin(a)
        xm = 0.5 + 0.29 * math.cos(a + 0.025)
        ym = 0.51 + 0.25 * math.sin(a + 0.025)
        xt = 0.5 + 0.22 * math.cos(a + 0.05)
        yt = 0.52 + 0.17 * math.sin(a + 0.05)
        _drape_fold(
            mesh,
            [
                (x, y, 0.405),
                (x * 0.42 + xm * 0.58, y * 0.42 + ym * 0.58, 0.57),
                (xm, ym, 0.76),
                (xm * 0.38 + xt * 0.62, ym * 0.38 + yt * 0.62, 0.97),
                (xt, yt, 1.18),
            ],
            0.016,
            m["fold"],
        )
    # Cowl, neck, shoulders and a layered diagonal sash across the chest.
    _ellipsoid(mesh, (0.5, 0.515, 1.40), (0.24, 0.19, 0.14), m["robe"], 16, 6)
    _loft(
        mesh,
        0.5,
        0.54,
        [
            (1.34, 0.105, 0.105, 0, 0),
            (1.43, 0.12, 0.115, 0, 0),
            (1.53, 0.09, 0.09, 0, 0),
        ],
        m["fold"],
        12,
    )
    _drape_fold(
        mesh,
        [
            (0.36, 0.66, 1.40),
            (0.42, 0.705, 1.29),
            (0.53, 0.715, 1.17),
            (0.64, 0.68, 1.08),
        ],
        0.042,
        m["fold"],
    )
    _drape_fold(
        mesh,
        [
            (0.64, 0.67, 1.39),
            (0.58, 0.70, 1.28),
            (0.48, 0.71, 1.17),
            (0.39, 0.68, 1.09),
        ],
        0.026,
        m["robe"],
    )
    # Arm at the book: sleeve drapes from shoulder to bent elbow, hand supports book.
    _segment(mesh, (0.65, 0.51, 1.36), (0.58, 0.62, 1.50), 0.12, m["robe"], 12)
    _segment(mesh, (0.58, 0.62, 1.50), (0.52, 0.74, 1.395), 0.085, m["fold"], 12)
    _ellipsoid(mesh, (0.51, 0.755, 1.375), (0.052, 0.045, 0.042), m["face"], 12, 5)
    # Other arm extends outward and slightly down to hold the candle branch.
    _segment(mesh, (0.34, 0.51, 1.35), (0.22, 0.60, 1.40), 0.105, m["robe"], 12)
    _segment(mesh, (0.22, 0.60, 1.40), (0.08, 0.69, 1.285), 0.072, m["fold"], 12)
    _ellipsoid(mesh, (0.065, 0.70, 1.265), (0.055, 0.048, 0.040), m["face"], 12, 5)
    # Hands and tool contacts deliberately overlap each held object.
    _book(mesh, m)
    _candlestick(mesh, m)
    # Head: hair cap, ears, brow, nose and full sculpted beard.
    _ellipsoid(mesh, (0.5, 0.54, 1.59), (0.125, 0.135, 0.18), m["face"], 16, 8)
    _ellipsoid(mesh, (0.5, 0.505, 1.64), (0.13, 0.13, 0.135), m["fold"], 16, 6)
    _ellipsoid(mesh, (0.5, 0.705, 1.584), (0.030, 0.045, 0.060), m["face"], 12, 5)
    _ellipsoid(mesh, (0.5, 0.648, 1.47), (0.085, 0.07, 0.12), m["fold"], 14, 6)
    _ellipsoid(mesh, (0.5, 0.70, 1.55), (0.018, 0.016, 0.015), m["shadow"], 8, 3)
    for x in (0.45, 0.55):
        _ellipsoid(mesh, (x, 0.662, 1.625), (0.012, 0.012, 0.011), m["shadow"], 8, 3)
        _drape_fold(
            mesh,
            [(x - 0.022, 0.651, 1.652), (x, 0.668, 1.648), (x + 0.022, 0.651, 1.652)],
            0.008,
            m["fold"],
        )
    # Carved curls crown the hair; all curls are stone, not foliage.
    for i in range(11):
        a = math.tau * i / 11
        _ellipsoid(
            mesh,
            (
                0.5 + 0.093 * math.cos(a),
                0.526 + 0.091 * math.sin(a),
                1.724 + 0.008 * math.sin(3 * a),
            ),
            (0.035, 0.032, 0.032),
            m["fold"],
            8,
            4,
        )
    # Hanging cloak panels on the back give the other two facings real drapery too.
    for x in (0.38, 0.44, 0.50, 0.56, 0.62):
        path = []
        for z, rx, ry, cy in (
            (1.36, 0.21, 0.15, 0.535),
            (1.18, 0.23, 0.17, 0.529),
            (0.89, 0.24, 0.21, 0.522),
            (0.55, 0.34, 0.29, 0.515),
            (0.42, 0.37, 0.32, 0.510),
        ):
            xx = x + (x - 0.5) * (1.36 - z) * 0.10
            q = min(0.98, abs(xx - 0.5) / rx)
            path.append((xx, cy - ry * math.sqrt(1 - q * q) - 0.008, z))
        _drape_fold(mesh, path, 0.015, m["fold"])
    # Align the canonical south-facing sculpture with source facing and grid.
    mesh = mesh.transformed(dx=-0.5, dy=-0.5)
    return mesh, m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source_art is required to recover marble finish")
    mesh, m = _statue(source_art, images, props["Facing"])
    mesh.faces = [
        (
            [(x, y, z if z <= 0.365 else 0.365 + (z - 0.365) * 1.5) for x, y, z in ps],
            mat,
            uv,
        )
        for ps, mat, uv in mesh.faces
    ]
    mesh = mesh.transformed({"S": 0, "E": 0, "N": 180, "W": 180}[props["Facing"]])
    for i, (ps, material, uv) in enumerate(mesh.faces):
        if material == m["projected_robe"]:
            projected = []
            for x, y, z in ps:
                sx = 64 + 64 * (x - y)
                sy = 224 + 32 * (x + y) - 78.383666 * z
                projected.append(
                    (max(0, min(1, (sx - 20.5) / 67)), max(0, min(1, (sy - 80.5) / 95)))
                )
            mesh.faces[i] = (ps, material, projected)
    mesh.smooth({m["robe"], m["fold"], m["face"]})
    for i, (points, _, _) in enumerate(mesh.faces):
        if max(p[2] for p in points) - min(p[2] for p in points) < 1e-8:
            mesh.face_normals.pop(i, None)
    return (
        mesh,
        "Freestanding carved marble robed figure holding a leather-bound book and a lit metal taper on a stone pedestal",
    )
