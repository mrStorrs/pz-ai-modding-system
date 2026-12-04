"""Sectional car shells from the Diederik junkyard tile sheets."""

import math
from pathlib import Path
from PIL import Image
from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from source_assets import tiledefs

OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "junkyard_singles_ddd_tk_"
# These six distinct assemblies occur alongside the Cathaya junkyard lawn chairs.
GROUPS = (("01", 0), ("01", 24), ("01", 32), ("02", 16), ("02", 32), ("02", 40))
NAMES = {f"{PREFIX}{sheet}_{base + i}" for sheet, base in GROUPS for i in range(5)}


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    out = {}
    for entry in report["tilefiles"]:
        if entry["mod"] == owner:
            path = Path(entry["path"])
            for name, props in tiledefs(path).items():
                if name in NAMES:
                    out[name] = dict(owner=owner, properties=props, tiledef=str(path))
    if out.keys() != NAMES:
        raise ValueError("Incomplete junkyard shell tile definitions")
    return out


def clipped(vertices, limit, direction):
    result = []
    for a, b in zip(vertices[-1:] + vertices[:-1], vertices):
        da, db = direction * (a[0] - limit), direction * (b[0] - limit)
        if (da < 0) != (db < 0):
            f = da / (da - db)
            result.append(tuple(x + (y - x) * f for x, y in zip(a, b)))
        if db >= 0:
            result.append(b)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    sheet, number = name.removeprefix(PREFIX).split("_")
    base, i = divmod(int(number), 8)
    base *= 8
    east = bool(base % 16)
    group = f"{PREFIX}{sheet}_{base}"
    key = group + "_finish"
    # Assemble the authored grid before sampling individual body panels. The source
    # art is sliced on screen-space columns, not where the physical squares meet.
    canvas = Image.new("RGBA", (440, 530))
    for j in range(5):
        v, im = source_art[f"{PREFIX}{sheet}_{base + j}"]
        canvas.alpha_composite(
            im, (64 * j + v[4], 100 + (32 if east else -32) * j + v[5])
        )
    if east:
        canvas = canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    # Omit the translucent cast shadow from the bounds of the painted shell.
    bounds = canvas.getchannel("A").point(lambda a: 255 if a > 210 else 0).getbbox()
    crop = canvas.crop(bounds)
    if key not in images:
        bg = crop.resize((192, 108), Image.Resampling.LANCZOS)
        pixels = list(bg.getdata())
        opaque = [
            (k % bg.width, k // bg.width) for k, p in enumerate(pixels) if p[3] > 220
        ]
        nearest = nearest_pixels(opaque, *bg.size)
        bg.putdata([pixels[y * bg.width + x][:3] + (255,) for x, y in nearest])
        images[key] = bg
    mesh = Mesh()
    section = 4 - i if east else i

    # Coordinates in the reference coupe, measured from the top-left opaque pixel.
    def uv(pt):
        return (min(1, max(0, pt[0] / 370)), min(1, max(0, pt[1] / 200)))

    # Cathaya replaces the central wagon square with fencing. Carry the middle
    # body on the adjacent section and leave its detachable trim on the center.
    wagon_grid = sheet == "01" and base == 24
    clip_min = section - 0.5
    clip_max = section + (0.5 if not wagon_grid or section != 1 else 1.5)

    def face(points, art=None, material="darkmetal", reverse=False):
        coords = [uv(p) for p in art] if art else [(0.5, 0.5)] * len(points)
        polygon = [(*p, *c) for p, c in zip(points, coords)]
        polygon = clipped(polygon, clip_min, 1)
        if polygon:
            polygon = clipped(polygon, clip_max, -1)
        clean = []
        for p in polygon:
            if not clean or math.dist(p[:3], clean[-1][:3]) > 1e-7:
                clean.append(p)
        if len(clean) > 1 and math.dist(clean[0][:3], clean[-1][:3]) < 1e-7:
            clean.pop()
        if len(clean) < 3:
            return
        # Local t increases from tail to hood. Positive width faces the near side.
        world = [
            ((section - t if east else w), (w if east else section - t), z)
            for t, w, z, u, v in clean
        ]
        coords = [p[3:] for p in clean]
        if east != reverse:
            world.reverse()
            coords.reverse()
        for j in range(1, len(world) - 1):
            indices = (0, j, j + 1)
            a, b, c = [world[k] for k in indices]
            ab = [v - u for u, v in zip(a, b)]
            ac = [v - u for u, v in zip(a, c)]
            cross = [ab[k - 2] * ac[k - 1] - ab[k - 1] * ac[k - 2] for k in range(3)]
            if math.hypot(*cross) > 1e-7:
                mesh.face(
                    [a, b, c], key if art else material, [coords[k] for k in indices]
                )

    if wagon_grid and section == 2:
        face(
            [
                (1.91, 0.783, 0.55),
                (2.08, 0.783, 0.55),
                (2.08, 0.783, 0.58),
                (1.91, 0.783, 0.58),
            ],
            material="metal",
            reverse=True,
        )
        return mesh, "Optional central door trim on the fenced scrap wagon square."
    # Body stations retain the open wheel arches, narrowed nose and recessed wells.
    stations = [
        (-0.47, 0.61, 0.16, 0.38),
        (-0.30, 0.76, 0.09, 0.44),
        (0.04, 0.78, 0.08, 0.47),
        (0.13, 0.78, 0.30, 0.48),
        (0.28, 0.79, 0.41, 0.50),
        (0.53, 0.79, 0.41, 0.51),
        (0.70, 0.79, 0.30, 0.52),
        (0.78, 0.78, 0.08, 0.53),
        (2.94, 0.79, 0.075, 0.55),
        (3.04, 0.79, 0.30, 0.56),
        (3.20, 0.79, 0.42, 0.56),
        (3.46, 0.79, 0.42, 0.55),
        (3.63, 0.78, 0.30, 0.54),
        (3.70, 0.77, 0.09, 0.53),
        (4.23, 0.74, 0.11, 0.48),
        (4.47, 0.62, 0.16, 0.40),
    ]

    def sample(t, w, z):
        # Orthographic reference projection calibrated to the tail and front bumper.
        return (
            50 + (t + 0.47) * 55.7 + w * 64,
            203 - (t + 0.47) * 27.85 + (w - 0.76) * 32 - z * 78.38,
        )

    for a, b in zip(stations, stations[1:]):
        ta, wa, la, ha = a
        tb, wb, lb, hb = b
        for sign in (-1, 1):
            ps = [
                (ta, sign * wa, la),
                (tb, sign * wb, lb),
                (tb, sign * wb, hb),
                (ta, sign * wa, ha),
            ]
            face(ps, [sample(t, abs(w), z) for t, w, z in ps], reverse=sign == 1)
            ps = [
                (ta, sign * wa, la),
                (ta, sign * 0.52, la),
                (tb, sign * 0.52, lb),
                (tb, sign * wb, lb),
            ]
            face(ps, reverse=sign == 1)
            face(
                [
                    (ta, sign * 0.52, 0.04),
                    (tb, sign * 0.52, 0.04),
                    (tb, sign * 0.52, lb),
                    (ta, sign * 0.52, la),
                ],
                reverse=sign == 1,
            )
        face(
            [(ta, -0.53, 0.04), (tb, -0.53, 0.04), (tb, 0.53, 0.04), (ta, 0.53, 0.04)],
            reverse=True,
        )
    for end, (t, w, lo, hi) in enumerate((stations[0], stations[-1])):
        ps = [(t, -w, lo), (t, w, lo), (t, w, hi), (t, -w, hi)]
        # The frontal grille is hidden in the isometric artwork.
        face(ps, [sample(*p) for p in ps] if not end else None, reverse=not end)
    # Hood, deck lid, glazing and roof are separate surfaces at their measured slopes.
    wagon = sheet == "01" and base == 24
    bands = [
        (-0.47, 0.61, 0.38),
        (-0.30, 0.76, 0.44),
        (0.48 if wagon else 0.74, 0.76, 0.48),
        (0.76 if wagon else 1.34, 0.62, 0.94),
        (2.30, 0.61, 1.02),
        (2.88, 0.75, 0.55),
        (4.22, 0.74, 0.48),
        (4.47, 0.62, 0.40),
    ]
    roof_art = [
        ((7, 136), (93, 177)),
        ((13, 128), (100, 169)),
        ((67, 94), (147, 132)),
        ((107, 64), (180, 102)),
        ((165, 40), (233, 73)),
        ((181, 39), (257, 82)),
        ((286, 8), (360, 48)),
        ((298, 14), (367, 53)),
    ]
    for j, (a, b) in enumerate(zip(bands, bands[1:])):
        ta, wa, ha = a
        tb, wb, hb = b
        ps = [(ta, -wa, ha), (ta, wa, ha), (tb, wb, hb), (tb, -wb, hb)]
        face(
            ps,
            [roof_art[j][0], roof_art[j][1], roof_art[j + 1][1], roof_art[j + 1][0]],
            reverse=True,
        )
        if j in (2, 3, 4):
            for sign in (-1, 1):
                ps = [
                    (ta, sign * 0.78, 0.48),
                    (tb, sign * 0.78, 0.51),
                    (tb, sign * wb, hb),
                    (ta, sign * wa, ha),
                ]
                face(ps, [sample(t, abs(w), z) for t, w, z in ps], reverse=sign == 1)
    return (
        mesh,
        "Wheel-less rusted car shell with open wheel arches, recessed wells and sloped cabin, split at placed tile boundaries.",
    )
