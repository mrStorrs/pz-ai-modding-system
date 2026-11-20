"""Source-measured, closed geometry for the four Constown grey floor lamps."""

import math
from PIL import Image
from model_geometry import Mesh


FAMILY = "constown_grey_floor_lamp"
NAMES = tuple(f"pineville_tiles_03_{index}" for index in (25, 27, 29, 31))
TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}
SIDES = 18
FIXED_SOURCE_SHIFTS = {25: (2, 0), 27: (-1, 3), 29: (0, 0), 31: (4, 1)}


def sampled_finish(
    images, key, source_art, source_box, fallback, lift=1.0, red_only=False
):
    if key in images:
        return key
    colors = []
    for name in NAMES:
        values, image = source_art[name]
        ox, oy = values[4:6]
        center_x = values[4] + values[2] / 2
        shift_x, shift_y = center_x - 45, values[5] - 72
        crop = (
            source_box[0] + shift_x - ox,
            source_box[1] + shift_y - oy,
            source_box[2] + shift_x - ox,
            source_box[3] + shift_y - oy,
        )
        clipped = image.crop(crop).convert("RGBA")
        colors.extend(
            (r, g, b)
            for r, g, b, a in clipped.getdata()
            if a >= 250
            and max(r, g, b) > 8
            and (not red_only or (r > g * 1.25 and r > b * 1.15))
        )
    if colors:
        rgb = tuple(round(sum(c[i] for c in colors) / len(colors)) for i in range(3))
    else:
        rgb = fallback
    rgb = tuple(min(255, round(channel * lift)) for channel in rgb)
    image = Image.new("RGBA", (16, 16), rgb + (255,))
    images[key] = image
    return key


def ring_points(cx, cy, radius, z, count=SIDES):
    return [
        (
            cx + radius * math.cos(i * math.tau / count),
            cy + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def ring_uv(index, count=SIDES):
    return (index / count, 0.5)


def lathe_band(mesh, lower, upper, material, v0, v1, reverse=False):
    for i in range(SIDES):
        j = (i + 1) % SIDES
        a, b, c, d = lower[i], lower[j], upper[j], upper[i]
        uv = [(i / SIDES, v0), (j / SIDES, v0), (j / SIDES, v1), (i / SIDES, v1)]
        if reverse:
            mesh.face([a, d, c, b], material, [uv[0], uv[3], uv[2], uv[1]])
        else:
            mesh.face([a, b, c, d], material, uv)


def radial_cap(mesh, ring, z, material, down):
    points = ring[::-1] if down else ring
    cx = sum(point[0] for point in ring) / len(ring)
    cy = sum(point[1] for point in ring) / len(ring)
    radius = max(math.hypot(point[0] - cx, point[1] - cy) for point in ring)
    uv = [
        (0.5 + 0.48 * (p[0] - cx) / radius, 0.5 + 0.48 * (p[1] - cy) / radius)
        for p in points
    ]
    mesh.face([(p[0], p[1], z) for p in points], material, uv)


def foot_and_pole(mesh, foot, darkmetal, shaftmat):
    cx, cy = 0.0, -0.33
    profile = [
        (0.000, 0.086),
        (0.008, 0.099),
        (0.025, 0.109),
        (0.047, 0.112),
        (0.083, 0.112),
        (0.105, 0.106),
        (0.124, 0.088),
        (0.139, 0.062),
        (0.145, 0.052),
    ]
    rings = [ring_points(cx, cy, radius, z) for z, radius in profile]
    radial_cap(mesh, rings[0], profile[0][0], foot, down=True)
    for k, ((z0, r0), (z1, r1)) in enumerate(zip(profile, profile[1:])):
        mat = foot if k not in (3, 4) else darkmetal
        lathe_band(
            mesh,
            rings[k],
            rings[k + 1],
            mat,
            k / (len(profile) - 1),
            (k + 1) / (len(profile) - 1),
        )
    shaft = [
        (0.145, 0.052),
        (0.172, 0.034),
        (1.285, 0.034),
        (1.317, 0.043),
        (1.345, 0.043),
        (1.375, 0.034),
        (1.495, 0.034),
        (1.515, 0.030),
    ]
    shaft_rings = [rings[-1]] + [
        ring_points(cx, cy, radius, z) for z, radius in shaft[1:]
    ]
    shaft = [profile[-1]] + shaft[1:]
    for i, ((z0, r0), (z1, r1)) in enumerate(zip(shaft, shaft[1:])):
        mat = darkmetal if i in (2, 3) else shaftmat
        lathe_band(
            mesh,
            shaft_rings[i],
            shaft_rings[i + 1],
            mat,
            (z0 - 0.145) / (1.515 - 0.145),
            (z1 - 0.145) / (1.515 - 0.145),
        )
    radial_cap(mesh, shaft_rings[-1], shaft[-1][0], darkmetal, down=False)
    mesh.smooth({foot, darkmetal, shaftmat})


def shade_shell(mesh, fabric, hem, inside):
    cx, cy = 0.0, -0.33
    outer_profile = [
        (1.450, 0.200),
        (1.465, 0.205),
        (1.485, 0.200),
        (1.510, 0.188),
        (1.535, 0.171),
        (1.560, 0.152),
        (1.595, 0.130),
        (1.640, 0.112),
        (1.685, 0.100),
        (1.720, 0.096),
    ]
    inner_profile = [
        (1.720, 0.060),
        (1.685, 0.068),
        (1.640, 0.080),
        (1.595, 0.098),
        (1.560, 0.118),
        (1.535, 0.137),
        (1.510, 0.154),
        (1.485, 0.169),
        (1.465, 0.177),
        (1.450, 0.175),
    ]
    outer = [ring_points(cx, cy, r, z) for z, r in outer_profile]
    inner = [ring_points(cx, cy, r, z) for z, r in inner_profile]
    for k in range(len(outer) - 1):
        mat = hem if k <= 1 else (hem if k == len(outer) - 2 else fabric)
        lathe_band(
            mesh,
            outer[k],
            outer[k + 1],
            mat,
            k / (len(outer) - 1),
            (k + 1) / (len(outer) - 1),
        )
    for k in range(len(inner) - 1):
        lathe_band(
            mesh,
            inner[k],
            inner[k + 1],
            inside,
            k / (len(inner) - 1),
            (k + 1) / (len(inner) - 1),
        )
    # Annular lower and upper rims leave the actual bottom and top openings clear.
    for i in range(SIDES):
        j = (i + 1) % SIDES
        mesh.face(
            [outer[0][i], inner[-1][i], inner[-1][j], outer[0][j]],
            hem,
            [(i / SIDES, 0), (i / SIDES, 1), (j / SIDES, 1), (j / SIDES, 0)],
        )
        mesh.face(
            [outer[-1][i], outer[-1][j], inner[0][j], inner[0][i]],
            hem,
            [(i / SIDES, 0), (j / SIDES, 0), (j / SIDES, 1), (i / SIDES, 1)],
        )
    mesh.smooth({fabric, inside})


def hardware(mesh, metal, brightmetal):
    cx, cy = 0.0, -0.33
    # Two short upright brackets flank the shaft and sit on the foot collar.
    for x in (-0.037, 0.037):
        mesh.segment((cx + x, cy, 0.130), (cx + x, cy, 0.295), 0.008, brightmetal, 8)
    # Hidden radial stays connect the pole to the inner lower shade rim.
    for angle in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        direction = (math.cos(angle), math.sin(angle), 0)
        mesh.segment(
            (cx + direction[0] * 0.030, cy + direction[1] * 0.030, 1.485),
            (cx + direction[0] * 0.180, cy + direction[1] * 0.180, 1.485),
            0.007,
            metal,
            8,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source_art is required for verified original finish sampling")
    shade = sampled_finish(
        images, FAMILY + "_shade", source_art, (33, 84, 57, 104), (70, 61, 64)
    )
    metal = sampled_finish(
        images, FAMILY + "_metal", source_art, (43, 154, 48, 195), (74, 74, 74)
    )
    foot = sampled_finish(
        images, FAMILY + "_foot", source_art, (37, 207, 55, 217), (103, 103, 104)
    )
    dark = sampled_finish(
        images, FAMILY + "_dark_metal", source_art, (43, 183, 50, 201), (49, 47, 48)
    )
    hem = sampled_finish(
        images,
        FAMILY + "_hem",
        source_art,
        (20, 101, 112, 113),
        (69, 35, 45),
        red_only=True,
    )
    inner = sampled_finish(
        images, FAMILY + "_shade_inner", source_art, (35, 79, 56, 91), (53, 40, 43)
    )
    m = Mesh()
    foot_and_pole(m, foot, dark, metal)
    shade_shell(m, shade, hem, inner)
    hardware(m, metal, foot)
    m.smooth({metal})
    turns = TURNS.get(props.get("Facing", "S"), 0)
    screen_dx, screen_dy = FIXED_SOURCE_SHIFTS[int(name.rsplit("_", 1)[1])]
    world_dx = (screen_dx / 64 + screen_dy / 32) / 2
    world_dy = (screen_dy / 32 - screen_dx / 64) / 2
    oriented = m.transformed(degrees=turns)
    placed = oriented.transformed(dx=world_dx, dy=world_dy)
    return (
        placed,
        "rounded floor lamp: disk base, slim pole, open tapered shade, paired supports",
    )
