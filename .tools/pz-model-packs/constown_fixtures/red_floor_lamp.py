"""Source-measured, closed geometry for the four Constown red floor lamps."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh


FAMILY = "constown_red_floor_lamp"
NAMES = tuple(f"pineville_tiles_03_{index}" for index in (24, 26, 28, 30))
TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}
SIDES = 18
FIXED_SOURCE_SHIFTS = {24: (-1, 0), 26: (-4, 3), 28: (-3, 0), 30: (1, 1)}
SOURCE_CAMERA = (0.6123724357, 0.6123724357, 0.5)
SOURCE_PIXEL_Z = 78.383666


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


def _component_source_crop(image, component):
    rgba = image.convert("RGBA")
    pixels = list(rgba.getdata())
    width, height = rgba.size

    def is_seed(index, pixel):
        x, y = index % width, index // width
        r, g, b, alpha = pixel
        if alpha < 16:
            return False
        if component == "shade":
            return y < 44 and r > g * 1.55 and r > b * 1.2
        if component == "hem":
            return (
                22 <= y <= 43
                and r > 95
                and g > 65
                and b > 40
                and r - g < 100
                and g - b < 95
            )
        if component == "metal":
            return (
                36 <= y < 138
                and 10 <= x <= 21
                and abs(r - g) < 35
                and abs(g - b) < 40
                and max(r, g, b) > 45
            )
        if component == "foot":
            return y >= 136 and 7 <= x <= 22 and max(r, g, b) > 70
        if component == "dark_metal":
            return (
                38 <= y < 138
                and 17 <= x <= 21
                and abs(r - g) < 35
                and abs(g - b) < 40
                and 35 < max(r, g, b) < 145
            )
        if component == "shade_inner":
            return y < 14 and r > 55 and r > g * 1.5 and r > b * 1.05 and g < 65
        return False

    filled = [None] * len(pixels)
    queue = deque()
    for index, pixel in enumerate(pixels):
        if is_seed(index, pixel):
            filled[index] = (pixel[0], pixel[1], pixel[2], 255)
            queue.append(index)
    if not queue:
        raise ValueError("no source pixels for projected component: " + component)
    while queue:
        index = queue.popleft()
        x, y = index % width, index // width
        for neighbor in (
            (index - 1) if x else -1,
            (index + 1) if x + 1 < width else -1,
            (index - width) if y else -1,
            (index + width) if y + 1 < height else -1,
        ):
            if neighbor >= 0 and filled[neighbor] is None:
                filled[neighbor] = filled[index]
                queue.append(neighbor)
    if any(pixel is None for pixel in filled):
        raise ValueError("source component crop has no seed: " + component)
    out = Image.new("RGBA", rgba.size)
    out.putdata(filled)
    return out


def _apply_source_projection(mesh, images, source_art, name, values, facing):
    if facing not in TURNS:
        raise ValueError("unsupported source facing: " + str(facing))
    component_keys = {}
    for component in ("shade", "hem", "metal", "foot", "dark_metal", "shade_inner"):
        image = _component_source_crop(source_art[name][1], component)
        key = FAMILY + "_projected_" + component
        if key in images and images[key].tobytes() != image.tobytes():
            raise ValueError("source-projected material key collision: " + component)
        images[key] = image
        component_keys[FAMILY + "_" + component] = key
    crop_x, crop_y = values[4:6]
    crop_w, crop_h = values[2:4]
    rewritten = []
    for points, material, uv in mesh.faces:
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        front_material = component_keys.get(material)
        if (
            front_material is None
            or sum(normal[i] * SOURCE_CAMERA[i] for i in range(3)) <= 1e-9
        ):
            rewritten.append((points, material, uv))
            continue
        projected_uv = []
        for x, y, z in points:
            screen_x = 64 + 64 * (x - y)
            screen_y = 224 + 32 * (x + y) - SOURCE_PIXEL_Z * z
            u = max(0.0, min(1.0, (screen_x - crop_x) / crop_w))
            v = max(0.0, min(1.0, (screen_y - crop_y) / crop_h))
            projected_uv.append((u, v))
        rewritten.append((points, front_material, projected_uv))
    mesh.faces = rewritten


def ring_points(cx, cy, radius, z, count=SIDES):
    return [
        (
            cx + radius * math.cos(i * math.tau / count),
            cy + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def hem_ring_points(cx, cy, radius, z, count=SIDES):
    points = []
    for i in range(count):
        angle = i * math.tau / count
        scallop = math.cos(angle * 12)
        r = radius + 0.004 * scallop
        height = z + 0.005 * scallop
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle), height))
    return points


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
        (0.000, 0.073),
        (0.008, 0.083),
        (0.025, 0.092),
        (0.047, 0.094),
        (0.083, 0.094),
        (0.105, 0.089),
        (0.124, 0.074),
        (0.139, 0.052),
        (0.145, 0.044),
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
    shaft = [(z + (0.05 if z >= 1.285 else 0), radius) for z, radius in shaft]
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
            (z0 - 0.145) / (1.565 - 0.145),
            (z1 - 0.145) / (1.565 - 0.145),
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
    profile_scale = (1.77 - 1.46) / (1.72 - 1.45)
    outer_profile = [
        (1.46 + (z - 1.45) * profile_scale, radius) for z, radius in outer_profile
    ]
    inner_profile = [
        (1.46 + (z - 1.45) * profile_scale, radius) for z, radius in inner_profile
    ]
    outer = [
        hem_ring_points(cx, cy, r, z) if k <= 1 else ring_points(cx, cy, r, z)
        for k, (z, r) in enumerate(outer_profile)
    ]
    inner = [
        hem_ring_points(cx, cy, r, z)
        if k >= len(inner_profile) - 2
        else ring_points(cx, cy, r, z)
        for k, (z, r) in enumerate(inner_profile)
    ]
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
            (cx + direction[0] * 0.030, cy + direction[1] * 0.030, 1.500),
            (cx + direction[0] * 0.180, cy + direction[1] * 0.180, 1.500),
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
    _apply_source_projection(placed, images, source_art, name, values, props["Facing"])
    return (
        placed,
        "red floor lamp with round base, slim pole, open tapered red shade, cream hem, and supported shade frame",
    )
