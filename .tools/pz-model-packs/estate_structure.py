"""Physical roof pieces and stair flights for Estate 39's placed tiles."""

from pathlib import Path
import math
from statistics import median

from PIL import Image
from estate_corner_bookcase_contents import make as corner_bookcase_contents
from estate_bookcase_contents import make as bookcase_contents
from estate_wardrobe_contents import make as wardrobe_contents
from estate_singer_contents import make as singer_contents
from estate_fsbl_contents import make as fsbl_contents
from estate_sgt_costumes import make as sgt_costumes
from estate_shoe_contents import make as shoe_contents
from estate_dresser_contents import make as dresser_contents
from estate_locker_contents import INDICES as LOCKER_CONTENT_INDICES, make as locker_contents
from estate_vending_stock import make as vending_stock
from estate_home_stock import make as home_stock
from estate_pub_stock import make as pub_stock
from estate_high_counter import make as high_counter
from estate_fv04_planters import make as fv04_planters
from estate_target_board_alternate import make as target_board_alternate
from estate_garden_bench_supplies import make as garden_bench_supplies
from estate_garden_vessels.decoration01_36 import make as sakura_curtain
from estate_wall_counter import make as wall_counter
from estate_lattice_end_post import make as lattice_end_post
from estate_cpw_contents import make as cpw_contents
from estate_alloy_wheels import make as alloy_wheels
from estate_workbench_contents import make as workshop_contents
from estate_skirting import INDICES as SKIRTING_INDICES, make as skirting
from estate_cornice import INDICES as CORNICE_INDICES, make as cornice
from estate_timber_border import INDICES as BORDER_INDICES, make as timber_border
from estate_awnings import FACINGS as AWNING_FACINGS, make as awning
from map_door_models import K, profile_mesh, rectify
from model_geometry import Mesh
from source_assets import tiledefs

OWNER = "Estate 39"
GROUPS = {
    "robin_wall01": (3, 7, 19, 23, 35, 51, 55),
    "robin_garden01": (1, 3, 5, 7, 54, 55),
    "robin_furniture02": (25, 27, 29, 33, 35, 37, 62),
    "robin_furniture03": (9, 11, 17, 19, 21, 23, 25, 27, 29, 31, 37, 39, 41, 43, 45, 49, 51, 53, 57, 59, 61, 63),
    "robin_light": (23,),
    "robin_furniture_light01": (1, 3, 13, 15),
    "robin_cooking01": tuple(range(28, 40)),
    "robin_furniture01": (9, 11, 13, 15, 17, 19, 43, 45, 49, 51, 53, 55, *LOCKER_CONTENT_INDICES),
    "robin_roof01": (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 19, 22, 23, 26, 27, 28, 29, 33, 43, 44),
    "robin_roof_01a": (
        2, 3, 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 22,
        24, 25, 26, 27, 30, 31, 32, 33, 34, 35, 38, 40, 41, 42, 43,
        46, 47, 50, 51, 52, 53, 54, 58, 59, 60, 61, 62, 63, 65, 73,
        83, 84, 91, 92,
    ),
    "robin_decoration01": (32, 33, 34, 35, *AWNING_FACINGS),
    "robin_wallspecial01": (3, *CORNICE_INDICES, *BORDER_INDICES, *SKIRTING_INDICES),
    "robin_stair01": (*range(6), *range(8, 14)),
}
# These roof pieces use the same metalwork at different packed elevations.
ROOF_ELEVATIONS = {
    "robin_roof01": {
        2: (0, 1),
        11: (12, 13),
        19: (20, 21),
        26: (24, 25),
        33: (32, 34, 35, 36, 37),
        43: (40, 41, 42, 45),
    },
    "robin_roof_01a": {
        2: (0, 1),
        10: (8, 9),
        19: (20, 21),
        27: (28, 29),
        35: (36, 37),
        43: (44, 45),
        50: (48, 49),
        58: (56, 57),
        65: (64, 66, 67, 68, 69),
        73: (72, 74, 75, 76, 77),
        83: (80, 81, 82, 85),
        92: (88, 89, 90, 93),
    },
}
ROOF_DONORS = {
    f"{sheet}_{variant}": f"{sheet}_{donor}"
    for sheet, groups in ROOF_ELEVATIONS.items()
    for donor, variants in groups.items()
    for variant in variants
}
NAMES = {
    f"{sheet}_{i}" for sheet, group in GROUPS.items() for i in group
} | ROOF_DONORS.keys()
SKYLIGHTS = {6: 96, 7: 128, 22: 128, 23: 96}


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    (source,) = (Path(f["path"]) for f in report["tilefiles"] if f["mod"] == OWNER)
    definitions = tiledefs(source)
    return {
        name: {"owner": owner, "properties": definitions[name], "tiledef": str(source)}
        for name in NAMES
    }


def projection(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def source_uv(point, values, size):
    u, v = projection(point)
    return tuple(
        min(1, max(0, (coordinate - offset - 0.5) / (extent - 1)))
        for coordinate, offset, extent in zip((u, v), values[4:6], size)
    )


def slab(mesh, corners, material, uv):
    mesh.face(corners, material, uv)
    bottom = [(x, y, z - 0.035) for x, y, z in corners]
    mesh.face(bottom[::-1], material, uv[::-1])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face((corners[j], corners[i], bottom[i], bottom[j]),
                  material, (uv[j], uv[i], uv[i], uv[j]))


def folded_roof(index, values, image, key, images):
    from nearest_pixels import nearest_pixels

    w, h = image.size
    opaque = [
        (x, y) for y in range(h) for x in range(w) if image.getpixel((x, y))[3] == 255
    ]
    nearest = nearest_pixels(opaque, w, h)
    coating = Image.new("RGBA", (w, h))
    coating.putdata([image.getpixel(p) for p in nearest])
    images[key] = coating
    lining = key + "_folded_return"
    swatch = Image.new("RGBA", (16, 8))
    for y in range(8):
        for x in range(16):
            # A continuous weathered patch from the painted slope supplies the return finish.
            sx = w // 2 - 5 + x // 2
            sy = h // 4 + 1 + y // 2
            rgb = coating.getpixel((sx, sy))
            swatch.putpixel((x, y), tuple(round(c * 0.71) for c in rgb[:3]) + (255,))
    images[lining] = swatch
    mesh = Mesh()
    base = (192 - values[5]) / K
    ridge = index >= 32
    cross_x = index == 33 or index < 16
    grade = (1 if index in range(8, 16) or index in range(24, 32) else -1) * 32 / K

    def point(cross, along, offset):
        x, y = (cross, along) if cross_x else (-along, cross)
        pitch = (0.5 - abs(cross)) * 32 / K if ridge else (cross + 0.5) * grade
        return (x, y, base + pitch + offset)

    def uv(p):
        return source_uv(p, values, image.size)

    if ridge:
        profile = [
            (-0.5, 0),
            (-0.036, 0),
            (-0.032, 0.009),
            (0, 0.009),
            (0.032, 0.009),
            (0.036, 0),
            (0.5, 0),
        ]
    else:
        # Each of the four source courses has a dark overlap at its downhill edge.
        profile = [(-0.5, 0)]
        for joint in (-0.25, 0, 0.25):
            profile.extend(
                [
                    (joint - 0.024, 0),
                    (joint - 0.008, 0.012),
                    (joint + 0.008, 0.012),
                    (joint + 0.024, 0),
                ]
            )
        profile.append((0.5, 0))
    rings = []
    for cross, rise in profile:
        rings.append(
            [
                point(cross, along, offset)
                for along, offset in (
                    (-0.5, rise),
                    (0.5, rise),
                    (0.5, -0.035),
                    (-0.5, -0.035),
                )
            ]
        )

    def folded(points):
        mesh.face(points, lining, [(0, 0), (1, 0), (1, 1), (0, 1)])

    for a, b in zip(rings, rings[1:]):
        top = [a[0], b[0], b[1], a[1]]
        mesh.face(top, key, [uv(p) for p in top])
        for j in (1, 2, 3):
            k = (j + 1) % 4
            folded([a[j], b[j], b[k], a[k]])
    folded(rings[0])
    folded(rings[-1][::-1])
    if not ridge:
        return (
            mesh,
            "Four overlapping cyan roof courses with original weathering, sealed edges and a continuous metal underside",
        )
    return (
        mesh,
        "Folded cyan roof ridge with a raised crest, source-painted metal slopes and continuous closed underside",
    )


def roof_panel(index, values, image, key, images):
    if index not in SKYLIGHTS:
        return folded_roof(index, values, image, key, images)
    from nearest_pixels import nearest_pixels

    mesh = Mesh()
    base = (192 - SKYLIGHTS[index]) / K
    axis = 0 if index in (6, 7) else 1
    open_high = index in (6, 23)

    def height(x, y):
        return base - ((x, y)[axis] + 0.5) * 32 / K

    pane_rise = 0.06
    pane_points = []
    pane_colors = []
    roof_pixels = []
    metal_pixels = []
    w, h = image.size
    for v in range(h):
        for u in range(w):
            red, green, blue, alpha = image.getpixel((u, v))
            if alpha == 127:
                across = (u + values[4] + 0.5 - 64) / 64
                distance = (v + values[5] + 0.5 - 240 + K * (base + pane_rise)) / 32
                y = (distance - across * (2 if axis == 0 else 1)) / 3
                pane_points.append((y + across, y))
                pane_colors.append((red, green, blue))
            elif alpha == 255:
                if min(green, blue) > red + 20:
                    roof_pixels.append((u, v))
                elif (
                    max(red, green, blue) - min(red, green, blue) < 15
                    and 54 < green < 168
                ):
                    metal_pixels.append((u, v))
    xs, ys = zip(*pane_points)
    bounds = [min(xs), max(xs), min(ys), max(ys)]
    seam = axis * 2 + int(open_high)
    bounds[seam] = 0.5 if open_high else -0.5
    x0, x1, y0, y1 = bounds
    clean = Image.new("RGBA", image.size)
    clean.putdata([image.getpixel(p) for p in nearest_pixels(roof_pixels, w, h)])
    images[key] = clean
    glass = key + "_pane"
    trim = key + "_metal"
    side = key + "_jamb"
    images[glass] = Image.new(
        "RGBA", (2, 2), (*map(round, map(median, zip(*pane_colors))), 127)
    )
    metal_field = nearest_pixels(metal_pixels, w, h)
    for material, gain in ((trim, 1.0), (side, 0.76)):
        center = min(
            metal_pixels,
            key=lambda xy: abs(
                image.getpixel(xy)[1] - (98 if material == trim else 72)
            ),
        )
        field = Image.new("RGBA", (12, 4))
        for v in range(field.height):
            for u in range(field.width):
                sx = min(w - 1, max(0, center[0] + u - 6))
                sy = min(h - 1, max(0, center[1] + v - 2))
                pixel = image.getpixel(metal_field[sy * w + sx])
                field.putpixel(
                    (u, v), tuple(round(c * gain) for c in pixel[:3]) + (255,)
                )
        images[material] = field

    def ring(box, rise):
        a, b, c, d = box
        return [
            (x, y, height(x, y) + rise) for x, y in ((a, c), (b, c), (b, d), (a, d))
        ]

    for box in (
        (-0.5, x0, -0.5, 0.5),
        (x1, 0.5, -0.5, 0.5),
        (x0, x1, -0.5, y0),
        (x0, x1, y1, 0.5),
    ):
        if box[1] - box[0] > 1e-7 and box[3] - box[2] > 1e-7:
            points = ring(box, 0)
            slab(mesh, points, key, [source_uv(p, values, image.size) for p in points])
    outside = [
        v + (-0.042 if j % 2 == 0 else 0.042) if j != seam else v
        for j, v in enumerate(bounds)
    ]
    inner = ring(bounds, 0.155)
    outer = ring(outside, 0.155)
    foot = ring(outside, -0.018)
    bottom = ring(bounds, -0.018)
    leave_open = (3, 1, 0, 2)[seam]
    for i in range(4):
        j = (i + 1) % 4
        if i == leave_open:
            mesh.face([foot[i], bottom[i], inner[i], outer[i]], side)
            mesh.face([bottom[j], foot[j], outer[j], inner[j]], side)
            continue
        mesh.face([outer[i], outer[j], inner[j], inner[i]], trim)
        mesh.face([foot[i], foot[j], outer[j], outer[i]], side)
        mesh.face([bottom[j], bottom[i], inner[i], inner[j]], trim)
        mesh.face([foot[j], foot[i], bottom[i], bottom[j]], side)
    pane = ring(bounds, pane_rise)
    mesh.face(pane, glass)
    lower = ring(bounds, pane_rise - 0.004)
    mesh.face(lower[::-1], glass)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face((pane[j], pane[i], lower[i], lower[j]), glass)
    return (
        mesh,
        "One half of a paired cyan roof skylight with uninterrupted glazing and a source-textured three-sided metal frame",
    )


def trim_plane(index, props):
    if "attachedW" in props:
        return -1, -0.5, -0.5
    if "attachedN" in props:
        return 1, -0.5, 0.5
    if "attachedE" in props:
        return -1, 0.5, 0
    if "attachedS" in props:
        return 1, 0.5, 0
    sign = 1 if index < 32 or 64 <= index < 80 else -1
    edge = 0.5 if index // 8 % 2 else -0.5
    if 64 <= index:
        slope = sign * 0.5
    elif index < 16 or 32 <= index < 48:
        slope = sign
    else:
        slope = 0
    return sign, edge, slope


FULL_BARGEBOARD = {
    2: 2,
    3: 3,
    4: 4,
    5: 5,
    10: 2,
    11: 3,
    12: 4,
    13: 5,
    16: 8,
    17: 9,
    18: 10,
    19: 11,
    24: 8,
    25: 9,
    26: 10,
    27: 11,
    32: 16,
    33: 17,
    34: 18,
    35: 19,
    40: 16,
    41: 17,
    42: 18,
    43: 19,
    50: 26,
    51: 27,
    52: 28,
    53: 29,
    58: 26,
    59: 27,
    60: 28,
    61: 29,
}


BARGEBOARD_RETURNS = {14, 15, 30, 31, 46, 47, 62, 63}


def folded_bargeboard(index, values, image, key, images):
    from nearest_pixels import nearest_pixels

    w, h = image.size
    m = Mesh()
    short = index in BARGEBOARD_RETURNS
    ridge = index >= 64
    cross_x = index in (65, 73) if ridge else index < 32
    low_end = index in (65, 83, 84) if ridge else index // 8 % 2 == 0
    if short:
        low_end = index % 2 == 0
    along0, along1 = (-0.5, -0.25) if low_end else (0.25, 0.5)
    if short:
        toward_positive = index in (14, 15, 46, 47)
        limits = (-0.5, -0.25) if toward_positive else (0.25, 0.5)
        grade = (-1 if toward_positive else 1) * 32 / K
        base = (192 if toward_positive else 160) / K
    elif ridge:
        base = (192 - (96 if index in (83, 91) else 64)) / K
    else:
        base = (192 - values[5] + (0 if low_end else 24)) / K
        grade = (1 if FULL_BARGEBOARD[index] // 8 % 2 else -1) * 32 / K

    def point(cross, along, rise):
        x, y = (cross, along) if cross_x else (along, cross)
        pitch = (0.5 - abs(cross)) * 32 / K if ridge else (cross + 0.5) * grade
        return x, y, base + pitch + rise

    for role in ("roof", "board"):
        seeds = []
        for y in range(h):
            for x in range(w):
                red, green, blue, alpha = image.getpixel((x, y))
                if alpha == 255 and (
                    (min(green, blue) > red + 17)
                    if role == "roof"
                    else (
                        min(red, green, blue) > 98
                        and max(red, green, blue) - min(red, green, blue) < 28
                    )
                ):
                    seeds.append((x, y))
        nearest = nearest_pixels(seeds, w, h)
        field = Image.new("RGBA", image.size)
        field.putdata([image.getpixel(p) for p in nearest])
        images[key + role] = field

    def face(points, role):
        if not cross_x:
            points = points[::-1]
        m.face(points, key + role, [source_uv(p, values, image.size) for p in points])

    rings = []
    if short:
        profile = [(c, 0) for c in limits]
    elif ridge:
        profile = [
            (-0.5, 0),
            (-0.036, 0),
            (-0.032, 0.009),
            (0, 0.009),
            (0.032, 0.009),
            (0.036, 0),
            (0.5, 0),
        ]
    else:
        profile = [(-0.5, 0)]
        for joint in (-0.25, 0, 0.25):
            profile.extend(
                [
                    (joint - 0.024, 0),
                    (joint - 0.008, 0.012),
                    (joint + 0.008, 0.012),
                    (joint + 0.024, 0),
                ]
            )
        profile.append((0.5, 0))
    for cross, rise in profile:
        rings.append(
            [
                point(cross, along, z)
                for along, z in (
                    (along0, rise),
                    (along1, rise),
                    (along1, -0.026),
                    (along0, -0.026),
                )
            ]
        )
    for left, right in zip(rings, rings[1:]):
        for j in range(4):
            k = (j + 1) % 4
            face([left[j], right[j], right[k], left[k]], "roof" if j != 2 else "board")
    face(rings[0], "roof")
    face(rings[-1][::-1], "roof")
    # The white bargeboard is set back from the drip edge on the source tile.
    back = along1 - 0.079 if low_end else along0 + 0.079
    lip = back - 0.053 if low_end else back + 0.053
    start, end = sorted((back, lip))
    sections = []
    for cross in limits if short else ((-0.5, 0, 0.5) if ridge else (-0.5, 0.5)):
        sections.append(
            [
                point(cross, along, z)
                for along, z in (
                    (start, -0.026),
                    (end, -0.026),
                    (end, -0.209),
                    (start, -0.209),
                )
            ]
        )
    for left, right in zip(sections, sections[1:]):
        for j in range(4):
            k = (j + 1) % 4
            face([left[j], right[j], right[k], left[k]], "board")
    face(sections[0], "board")
    face(sections[-1][::-1], "board")
    if short:
        return (
            m,
            "Short cyan bargeboard return at the eave corner, meeting the upper roof trim and gutter",
        )
    if not ridge:
        return (
            m,
            "Cyan sloping gable trim with four folded metal courses and a recessed pale bargeboard",
        )
    return (
        m,
        "Cyan gable ridge end with a folded metal cap and recessed pale bargeboard joined to the roof crest",
    )


def eave_gutter(index, values, image, key, images):
    from nearest_pixels import nearest_pixels

    m = Mesh()
    cross_x = index in (6, 22)
    direction = 1 if index in (6, 38) else -1
    w, h = image.size
    roles = ("roof", "trough", "lip")
    seeds = {role: [] for role in roles}
    for y in range(h):
        for x in range(w):
            red, green, blue, alpha = image.getpixel((x, y))
            if alpha != 255:
                continue
            if min(green, blue) > red + 16:
                seeds["roof"].append((x, y))
            elif max(red, green, blue) - min(red, green, blue) < 30:
                if min(red, green, blue) >= 110:
                    seeds["lip"].append((x, y))
                elif green > 32:
                    seeds["trough"].append((x, y))
    for role in roles:
        tex = Image.new("RGBA", image.size)
        tex.putdata([image.getpixel(p) for p in nearest_pixels(seeds[role], w, h)])
        images[key + role] = tex

    def point(t, along, z):
        cross = direction * (t - 0.5)
        return (cross, along, z) if cross_x else (along, cross, z)

    def face(points, role):
        if (cross_x and direction < 0) or (not cross_x and direction > 0):
            points = points[::-1]
        m.face(points, key + role, [source_uv(p, values, image.size) for p in points])

    def strip(profile, top_roles, underside, cut, span=(-0.5, 0.5)):
        rings = [
            [
                point(t, a, z)
                for a, z in (
                    (span[0], top),
                    (span[1], top),
                    (span[1], bottom),
                    (span[0], bottom),
                )
            ]
            for t, top, bottom in profile
        ]
        for i, (left, right) in enumerate(zip(rings, rings[1:])):
            for j, role in enumerate((top_roles[i], cut, underside, cut)):
                k = (j + 1) % 4
                face([left[j], right[j], right[k], left[k]], role)
        face(rings[0], cut)
        face(rings[-1][::-1], cut)

    storey = 192 / K
    edge = storey - 0.25 * 32 / K
    strip(
        [(0, storey, storey - 0.032), (0.25, edge, edge - 0.032)],
        ["roof"],
        "trough",
        "roof",
    )
    # The gutter has two rolled lips and an open trough beneath the drip edge.
    gutter = [
        (0.205, -0.042, -0.055),
        (0.217, -0.042, -0.071),
        (0.247, -0.107, -0.124),
        (0.334, -0.107, -0.124),
        (0.358, -0.042, -0.071),
        (0.371, -0.042, -0.055),
    ]
    strip(
        [(t, edge + top, edge + bottom) for t, top, bottom in gutter],
        ["lip", "trough", "trough", "trough", "lip"],
        "lip",
        "lip",
    )
    for along in (-0.315, 0.315):
        hanger = [
            (t, storey - t * 32 / K - 0.031, edge - 0.047) for t in (0.206, 0.216)
        ]
        strip(hanger, ["trough"], "trough", "trough", (along - 0.012, along + 0.012))
    return (
        m,
        "Cyan eave sheet and open metal rain gutter with folded lips, a dark trough and pale exterior",
    )


def roof_trim(index, props, values, image, key, images):
    if index in (6, 22, 38, 54):
        return eave_gutter(index, values, image, key, images)
    if index in BARGEBOARD_RETURNS or index in FULL_BARGEBOARD or index in (65, 73, 83, 84, 91, 92):
        return folded_bargeboard(index, values, image, key, images)
    sign, edge, slope = trim_plane(index, props)
    u0, v0 = values[4:6]
    texture, occupied, row0 = rectify(image, u0, v0, slope, 150)
    images[key] = texture
    intercept = (192 if sign > 0 else 256) + 64 * edge

    def point(x, y, depth):
        screen_x = u0 + x
        across = (screen_x - 64) / 64
        z = (intercept + (sign * 0.5 - slope) * screen_x - row0 - y) / K
        if sign > 0:
            return across + edge, edge + depth, z
        return edge + depth, edge - across, z

    return (
        profile_mesh(texture, occupied, key, point, 0.12),
        "Source-painted roof fascia and trim with depth at the roof edge",
    )


def stair(props, image, key, images):
    (role,) = (flag for flag in props if flag.startswith("stairs"))
    section = "BMT".index(role[-2])
    edge = key + "_edge"
    if key not in images:
        # The west-facing reference tread spans a parallelogram in source art.
        # Sample along its length and depth to keep grooves and grain straight.
        width, depth = 64, 10
        pixels = []
        for j in range(depth):
            for i in range(width):
                s, t = i / (width - 1), j / (depth - 1)
                pixels.append(image.getpixel((round(30 + 50 * s + 8 * t), round(49 - 25 * s + 4 * t))))
        color = tuple(round(median(c)) for c in zip(*(p[:3] for p in pixels if p[3] >= 250)))
        texture = Image.new("RGBA", (width, depth))
        texture.putdata([(*p[:3], 255) if p[3] >= 250 else (*color, 255) for p in pixels])
        images[key] = texture
        # The front edge occupies four scanlines below the top in the donor sprite.
        edge_texture = Image.new("RGBA", (48, 4))
        for x in range(edge_texture.width):
            for y in range(edge_texture.height):
                sample_x = 30 + x
                sample_y = round(62 - 0.5 * (sample_x - 35)) + y
                pixel = image.getpixel((sample_x, sample_y))
                edge_texture.putpixel((x, y), (*pixel[:3], 255) if pixel[3] >= 240 else (*color, 255))
        images[edge] = edge_texture

    mesh = Mesh()
    storey = math.sqrt(6)
    for i in range(5):
        y0 = 0.3 - i * 0.2
        z = (section + (i + 1) / 5) * storey / 3
        mesh.box(-0.495, 0.495, y0, y0 + 0.2, z - 0.089, z, edge)
        for offset in range(6):
            points, _, _ = mesh.faces[-6 + offset]
            if offset < 2:
                mat = key
                uv = [((x + 0.495) / 0.99, (y - y0) / 0.2) for x, y, _ in points]
            elif offset < 4:
                mat = edge
                uv = [((x + 0.495) / 0.99, (z - height) / 0.089) for x, _, height in points]
            else:
                mat = edge
                uv = [((y - y0) / 0.99, (z - height) / 0.089) for _, y, height in points]
            mesh.faces[-6 + offset] = points, mat, [(max(0,min(1,u)),max(0,min(1,v))) for u,v in uv]
    if role.endswith("W"):
        mesh = mesh.transformed(degrees=-90)
    return mesh, "Five full-width treads with rectified source grain and native stair rise"


def make(owner, name, props, values, image, images, source_art):
    if owner != OWNER or name not in NAMES:
        return None
    sheet, raw_index = name.rsplit("_", 1)
    index = int(raw_index)
    if sheet == "robin_garden01" and index in (1, 3, 5, 7):
        return garden_bench_supplies(owner, name, props, values, image, images)
    if sheet == "robin_garden01" and index in (54, 55):
        return fv04_planters(owner, name, props, values, image, images)
    if sheet == "robin_furniture02" and index == 62:
        return target_board_alternate(owner, name, props, values, image, images)
    if sheet == "robin_decoration01" and index in (32, 33, 34, 35):
        return sakura_curtain(owner, name, props, values, image, images)
    if sheet == "robin_wall01":
        return lattice_end_post(owner, name, props, values, image, images)
    if sheet == "robin_light":
        return home_stock(owner, name, props, values, image, images)
    if sheet == "robin_furniture_light01":
        return vending_stock(owner, name, props, values, image, images)
    if sheet == "robin_cooking01" and index in (28, 29):
        return high_counter(owner, name, props, values, image, images)
    if sheet == "robin_cooking01" and index in (30, 31):
        return pub_stock(owner, name, props, values, image, images)
    if sheet == "robin_cooking01":
        return wall_counter(owner, name, props, values, image, images)
    if sheet == "robin_furniture03":
        if index in (25, 27, 29, 31):
            return workshop_contents(owner, name, props, values, image, images, source_art)
        if index in (17, 19, 21, 23):
            return alloy_wheels(owner, name, props, values, image, images, source_art)
        if index in (37, 39, 57, 59, 61, 63):
            return singer_contents(owner, name, props, values, image, images, source_art)
        if index >= 41:
            return fsbl_contents(owner, name, props, values, image, images, source_art)
        return sgt_costumes(owner, name, props, values, image, images, source_art)
    if sheet == "robin_furniture02":
        return cpw_contents(owner, name, props, values, image, images, source_art)
    if name in ROOF_DONORS:
        donor = ROOF_DONORS[name]
        donor_values, donor_image = source_art[donor]
        # Two sprites end at the canvas boundary, clipping the matching bargeboard.
        if (
            values[4] != donor_values[4]
            or image.tobytes() != donor_image.crop((0, 0, *image.size)).tobytes()
        ):
            raise ValueError(f"Roof artwork differs from elevation donor for {name}")
        donor_index = int(donor.rsplit("_", 1)[1])
        if sheet == "robin_roof01":
            mesh, description = roof_panel(
                donor_index, donor_values, donor_image, donor, images
            )
        else:
            mesh, description = roof_trim(
                donor_index, props, donor_values, donor_image, donor, images
            )
        return mesh.transformed(dz=(donor_values[5] - values[5]) / K), description
    if sheet == "robin_furniture01":
        if index in (9, 11, 13, 15):
            return dresser_contents(index, values, image, images)
        if index in (17, 19):
            return wardrobe_contents(index, values, image, images)
        if index in (43, 45):
            return shoe_contents(index, values, image, images)
        if index in (49, 51, 55):
            return bookcase_contents(index, values, image, images)
        if index == 53:
            return corner_bookcase_contents(index, values, image, images)
        return locker_contents(index, values, image, images)
    if sheet == "robin_wallspecial01":
        if index == 3:
            return lattice_end_post(owner, name, props, values, image, images, source_art)
        if index in SKIRTING_INDICES:
            finish = "Timber" if index < 40 else "Painted"
            return skirting(index, source_art, images), f"{finish} skirting with molded profile, mitered return and interrupted doorway pieces"
        if index in CORNICE_INDICES:
            return cornice(index, source_art, images), "Wall-mounted colored cornice with directional source finish and flush corner returns"
        return timber_border(index, source_art, images), "Low timber landscaping border with ground-set post and directional rail or end"
    if sheet == "robin_decoration01":
        return awning(index, source_art, images, source_uv), "Striped shop awning with a scalloped fabric valance and wall brackets"
    if sheet == "robin_roof01":
        return roof_panel(index, values, image, name, images)
    if sheet == "robin_roof_01a":
        return roof_trim(index, props, values, image, name, images)
    metal = index in (0, 1, 2, 8, 9, 10)
    finish = "estate_stair_metal" if metal else "estate_stair_wood"
    sample = source_art["robin_stair01_2" if metal else "robin_stair01_5"][1]
    return stair(props, sample, finish, images)
