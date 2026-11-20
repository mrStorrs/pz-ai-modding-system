"""Ornate Library Table2 with its source-authored inlay and banker lamp."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "library_table2_"
NAMES = {f"shisan_rpd6_{i}" for i in range(32, 40)}
K = 78.383666
TABLE_TOP = 1.08
TABLE_BOTTOM = 1.02
U_MIN, U_MID, U_MAX = 0.20, 1.0, 1.80
V_CENTER = 0.75
V_HALF = 0.33
FACING_SHIFT = {
    "S": (-0.031, -0.062),
    "E": (-0.109, 0.016),
    "N": (-0.008, -0.461),
    "W": (-0.492, -0.039),
}


def world(facing, u, v, z):
    v += V_CENTER
    if facing == "S":
        x, y = u, v
    elif facing == "E":
        x, y = v, 2 - u
    elif facing == "N":
        x, y = 2 - u, 1.5 - v
    elif facing == "W":
        x, y = 1.5 - v, u
    else:
        raise ValueError("Unexpected library table facing " + facing)
    dx, dy = FACING_SHIFT[facing]
    return x + dx, y + dy, z


def project(point):
    x, y, z = point
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def _source_names(facing):
    return {
        "S": ("shisan_rpd6_32", "shisan_rpd6_33"),
        "E": ("shisan_rpd6_35", "shisan_rpd6_34"),
        "N": ("shisan_rpd6_36", "shisan_rpd6_37"),
        "W": ("shisan_rpd6_39", "shisan_rpd6_38"),
    }[facing]


def _grid(name):
    return {
        "shisan_rpd6_32": (0, 0),
        "shisan_rpd6_33": (1, 0),
        "shisan_rpd6_34": (0, 1),
        "shisan_rpd6_35": (0, 0),
        "shisan_rpd6_36": (0, 0),
        "shisan_rpd6_37": (1, 0),
        "shisan_rpd6_38": (0, 1),
        "shisan_rpd6_39": (0, 0),
    }[name]


def _colors(artwork):
    wood, gold, green, brass = [], [], [], []
    for values, source in artwork.values():
        image = source.convert("RGBA")
        for r, g, b, a in image.getdata():
            if a == 0:
                continue
            if r > g * 1.22 and g > b * 1.12 and 20 < r < 180:
                wood.append((r, g, b))
            if r > 105 and g > 60 and g > b * 1.2 and r < 250:
                gold.append((r, g, b))
            if g > r * 1.12 and g > b * 1.04 and g > 45:
                green.append((r, g, b))
            if r > g * 1.05 and g > b * 1.15 and r > 100:
                brass.append((r, g, b))

    def median(pixels, default):
        if not pixels:
            return default
        return tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))

    return {
        "wood": median(wood, (90, 45, 30)),
        "gold": median(gold, (193, 148, 64)),
        "green": median(green, (92, 91, 41)),
        "brass": median(brass, (158, 100, 43)),
    }


def _material_images(artwork, images):
    keys = {
        name: PREFIX + name
        for name in ("wood", "gold", "green", "greenlight", "brass", "darkwood")
    }
    if all(key in images for key in keys.values()):
        return keys
    colors = _colors(artwork)
    colors["darkwood"] = tuple(max(0, int(c * 0.65)) for c in colors["wood"])
    colors["greenlight"] = tuple(min(255, int(c * 1.3 + 18)) for c in colors["green"])
    for name, key in keys.items():
        size = (16, 16) if name == "wood" else (8, 8)
        image = Image.new("RGBA", size, colors[name] + (255,))
        images[key] = image
    best_score, best_crop = 0, None
    for name in sorted(artwork):
        source = artwork[name][1].convert("RGBA")
        if source.width < 8 or source.height < 8:
            continue
        data = source.load()
        for y0 in range(0, source.height - 7, 8):
            for x0 in range(0, source.width - 7, 8):
                score = 0
                for y in range(y0, y0 + 8):
                    for x in range(x0, x0 + 8):
                        r, g, b, a = data[x, y]
                        if (
                            a > 160
                            and r > g * 1.18
                            and g > b * 1.05
                            and 30 < r < 160
                            and g < 130
                        ):
                            score += 1
                if score > best_score:
                    best_score = score
                    best_crop = source.crop((x0, y0, x0 + 8, y0 + 8))
    if best_crop is not None and best_score >= 48:
        wood = images[keys["wood"]]
        sample = best_crop.load()
        target = wood.load()
        for y in range(16):
            for x in range(16):
                r, g, b, a = sample[x // 2, y // 2]
                target[x, y] = (
                    (r, g, b, 255)
                    if a > 160 and r > g * 1.18 and g > b * 1.05
                    else colors["wood"] + (255,)
                )
    return keys


def _top_texture(facing, artwork, images, bounds, materials):
    key = PREFIX + "top_" + facing
    left, upper, right, lower = bounds
    crop_bounds = (
        math.floor(left) - 2,
        math.floor(upper) - 2,
        math.ceil(right) + 2,
        math.ceil(lower) + 2,
    )
    if key in images:
        return key, crop_bounds
    x0, y0, x1, y1 = crop_bounds
    wood = images[materials["wood"]].getpixel((0, 0))[:3]
    texture = Image.new("RGBA", (x1 - x0 + 1, y1 - y0 + 1), wood + (255,))
    canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    offset = 192
    green_points = []
    for name in _source_names(facing):
        if name not in artwork:
            continue
        values, image = artwork[name]
        gx, gy = _grid(name)
        px, py = (
            offset + 64 * (gx - gy) + values[4],
            offset + 32 * (gx + gy) + values[5],
        )
        rgba = image.convert("RGBA")
        canvas.alpha_composite(rgba, (px, py))
        for iy in range(rgba.height):
            for ix in range(rgba.width):
                r, g, b, a = rgba.getpixel((ix, iy))
                if a and g > r * 1.12 and g > b * 1.04 and g > 45:
                    green_points.append((px + ix, py + iy))
    crop = canvas.crop(
        (x0 + offset, y0 + offset, x1 + offset + 1, y1 + offset + 1)
    ).convert("RGBA")
    lamp_region = None
    if green_points:
        gx0 = min(p[0] for p in green_points) - 10
        gx1 = max(p[0] for p in green_points) + 11
        gy0 = min(p[1] for p in green_points) - 8
        gy1 = max(p[1] for p in green_points) + 34
        lamp_region = (gx0, gy0, gx1, gy1)
    for iy in range(crop.height):
        for ix in range(crop.width):
            x, y = x0 + ix, y0 + iy
            r, g, b, a = crop.getpixel((ix, iy))
            if not a:
                continue
            in_lamp = (
                lamp_region
                and lamp_region[0] <= x < lamp_region[2]
                and lamp_region[1] <= y < lamp_region[3]
            )
            warm = r > g * 1.17 and g > b * 1.08 and r > 20
            gold = r > 150 and g > 110 and b > 40 and r > g * 1.03 and g > b * 1.08
            if in_lamp or not (warm or gold):
                crop.putpixel((ix, iy), (wood[0], wood[1], wood[2], 0))
    texture.alpha_composite(crop)
    images[key] = texture
    return key, crop_bounds


def _face_uv(points, bounds):
    x0, y0, x1, y1 = bounds
    return [
        ((project(p)[0] - x0) / max(1, x1 - x0), (project(p)[1] - y0) / max(1, y1 - y0))
        for p in points
    ]


def _area(poly):
    return sum(
        poly[i - 1][0] * p[1] - p[0] * poly[i - 1][1] for i, p in enumerate(poly)
    )


def _extrude(poly, z0, z1, edge_key, top_key, top_bounds):
    if _area(poly) < 0:
        poly = list(reversed(poly))
    mesh = Mesh()
    low = [(*p, z0) for p in poly]
    high = [(*p, z1) for p in poly]
    mesh.face(list(reversed(low)), edge_key)
    mesh.face(high, top_key, _face_uv(high, top_bounds))
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        if math.dist(poly[i], poly[j]) > 1e-8:
            mesh.face([low[i], low[j], high[j], high[i]], edge_key)
    return mesh


def _top_profile(facing, u0, u1):
    v0, v1 = -V_HALF, V_HALF
    bevel = 0.035
    left = bevel if u0 <= U_MIN + 1e-6 else 0
    right = bevel if u1 >= U_MAX - 1e-6 else 0
    if left and right:
        local = [
            (u0 + left, v0),
            (u1 - right, v0),
            (u1, v0 + right),
            (u1, v1 - right),
            (u1 - right, v1),
            (u0 + left, v1),
            (u0, v1 - left),
            (u0, v0 + left),
        ]
    elif left:
        local = [
            (u0 + left, v0),
            (u1, v0),
            (u1, v1),
            (u0 + left, v1),
            (u0, v1 - left),
            (u0, v0 + left),
        ]
    elif right:
        local = [
            (u0, v0),
            (u1 - right, v0),
            (u1, v0 + right),
            (u1, v1 - right),
            (u1 - right, v1),
            (u0, v1),
        ]
    else:
        local = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    points = [world(facing, u, v, 0)[:2] for u, v in local]
    return points


def _swept_carved_leg(facing, end, side, materials):
    outward = -1 if end < 1 else 1
    knots = [
        (end, side * 0.23, 0.985, 0.052),
        (end + outward * 0.015, side * 0.245, 0.82, 0.047),
        (end + outward * 0.055, side * 0.26, 0.64, 0.043),
        (end - outward * 0.035, side * 0.27, 0.47, 0.031),
        (end - outward * 0.005, side * 0.29, 0.31, 0.035),
        (end + outward * 0.095, side * 0.31, 0.13, 0.044),
        (end + outward * 0.115, side * 0.31, 0.035, 0.042),
    ]
    path = []
    for i in range(len(knots) - 1):
        p0, p1 = knots[max(0, i - 1)], knots[i]
        p2, p3 = knots[i + 1], knots[min(len(knots) - 1, i + 2)]
        for step in range(2):
            t = step / 2
            vals = []
            for j in range(4):
                vals.append(
                    0.5
                    * (
                        (2 * p1[j])
                        + (-p0[j] + p2[j]) * t
                        + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t
                    )
                )
            path.append(tuple(vals))
    path.append(knots[-1])
    rings = []
    for i, (u, v, z, radius) in enumerate(path):
        radius *= 1.28
        before, after = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        tangent = (after[0] - before[0], after[1] - before[1], after[2] - before[2])
        length = math.sqrt(sum(c * c for c in tangent))
        tangent = tuple(c / length for c in tangent)
        # The swept plane stays across the trestle, so the carved profile remains upright after rotation.
        b2 = (-tangent[2], 0, tangent[0])
        ring = []
        for side_index in range(10):
            angle = side_index * math.tau / 10
            pu = u + radius * math.sin(angle) * b2[0]
            pv = v + radius * math.cos(angle)
            pz = z + radius * math.sin(angle) * b2[2]
            ring.append(world(facing, pu, pv, pz))
        rings.append(ring)
    mesh = Mesh()
    mesh.face(list(reversed(rings[0])), materials["wood"])
    mesh.face(rings[-1], materials["wood"])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh.face([a[i], a[j], b[j], b[i]], materials["wood"])
    mesh.smooth({materials["wood"]})
    x, y, _ = world(facing, *knots[-1][:3])
    mesh.box(x - 0.038, x + 0.038, y - 0.039, y + 0.039, 0, 0.048, materials["wood"])
    x, y, _ = world(facing, end, side * 0.23, TABLE_BOTTOM)
    mesh.box(
        x - 0.05,
        x + 0.05,
        y - 0.05,
        y + 0.05,
        0.947,
        TABLE_BOTTOM + 0.012,
        materials["wood"],
    )
    return mesh


def _lathe(cx, cy, profile, material, sides=16):
    mesh = Mesh()
    rings = [
        [
            (
                cx + radius * math.cos(i * math.tau / sides),
                cy + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in profile
    ]
    mesh.face(list(reversed(rings[0])), material)
    mesh.face(rings[-1], material)
    for low, high in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], material)
    return mesh


def _lamp_mesh(facing, materials):
    mesh = Mesh()
    u, v = 0.31, 0
    x, y, _ = world(facing, u, v, TABLE_TOP)
    profile = [
        (TABLE_TOP - 0.008, 0.052),
        (TABLE_TOP + 0.018, 0.064),
        (TABLE_TOP + 0.045, 0.053),
        (TABLE_TOP + 0.058, 0.035),
        (TABLE_TOP + 0.074, 0.027),
        (TABLE_TOP + 0.095, 0.022),
    ]
    mesh.add(_lathe(x, y, profile, materials["brass"], 20))
    mesh.add(
        _lathe(
            x,
            y,
            [(TABLE_TOP + 0.092, 0.023), (TABLE_TOP + 0.398, 0.018)],
            materials["brass"],
            10,
        )
    )
    # A shallow ellipsoid gives the banker shade its rounded enamel canopy.
    center_u, center_v = u + 0.04, v
    cx, cy, _ = world(facing, center_u, center_v, TABLE_TOP + 0.405)
    shade = Mesh()
    rx, ry = (0.13, 0.064) if facing in ("S", "N") else (0.064, 0.13)
    shade.ellipsoid(
        cx, cy, TABLE_TOP + 0.405, rx, ry, 0.037, materials["green"], sides=16, rings=4
    )
    mesh.add(shade)
    outline = [
        (0.107 * math.cos(i * math.tau / 16), 0.052 * math.sin(i * math.tau / 16))
        for i in range(16)
    ]
    rim = [
        world(facing, center_u + du, center_v + dv, TABLE_TOP + 0.395)
        for du, dv in outline
    ]
    for i in range(16):
        _segment_world(mesh, rim[i], rim[(i + 1) % 16], 0.004, materials["brass"])
    highlight = [
        world(facing, center_u + du, center_v + dv, TABLE_TOP + 0.411)
        for du, dv in ((-0.10, 0.012), (-0.07, 0.012))
    ]
    _segment_world(mesh, highlight[0], highlight[1], 0.003, materials["greenlight"])
    # A brass hinge and side frame support the thin glass shade.
    hinge = world(facing, center_u - 0.07, center_v, TABLE_TOP + 0.37)
    _segment_world(
        mesh,
        world(facing, u, center_v, TABLE_TOP + 0.341),
        hinge,
        0.012,
        materials["brass"],
    )
    for dv in (-0.038, 0.038):
        _segment_world(
            mesh,
            world(facing, center_u - 0.07, center_v + dv, TABLE_TOP + 0.38),
            world(facing, center_u - 0.07, center_v + dv, TABLE_TOP + 0.435),
            0.008,
            materials["brass"],
        )
    return mesh


def _segment_world(mesh, a, b, radius, material):
    mesh.segment(a, b, radius, material, sides=8)


def _beam(facing, a, b, radius, materials):
    mesh = Mesh()
    _segment_world(
        mesh, world(facing, *a), world(facing, *b), radius, materials["darkwood"]
    )
    return mesh


def _canonical_cell(facing, props):
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    return {"S": gx, "E": 1 - gy, "N": 1 - gx, "W": gy}[facing]


def _assemble_section(facing, cell, materials, top_key, top_bounds):
    mesh = Mesh()
    if cell == 0:
        u0, u1 = U_MIN, U_MID - 0.001
    else:
        u0, u1 = U_MID + 0.001, U_MAX
    poly = _top_profile(facing, u0, u1)
    mesh.add(
        _extrude(poly, TABLE_BOTTOM, TABLE_TOP, materials["wood"], top_key, top_bounds)
    )
    # Apron rails terminate at the cell seam; no duplicated shared cap is exposed.
    for side in (-1, 1):
        v = side * (V_HALF - 0.07)
        mesh.add(
            _beam(facing, (u0 + 0.04, v, 0.93), (u1 - 0.04, v, 0.93), 0.035, materials)
        )
    end = 0.34 if cell == 0 else 1.66
    for side in (-1, 1):
        mesh.add(_swept_carved_leg(facing, end, side, materials))
    # Carved end stretcher joins the two scroll legs and keeps each trestle rigid.
    mesh.add(
        _beam(
            facing,
            (end + (-0.08 if end < 1 else 0.08), -0.31, 0.16),
            (end + (-0.08 if end < 1 else 0.08), 0.31, 0.16),
            0.035,
            materials,
        )
    )
    # A narrow foot rail follows the curled feet across the end frame.
    if cell == 0:
        mesh.add(_lamp_mesh(facing, materials))
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    artwork = source_art or {name: (values, image)}
    facing = props.get("Facing", "S")
    if facing not in ("S", "E", "N", "W"):
        raise ValueError("Unexpected library table facing " + facing)
    materials = _material_images(artwork, images)
    corners = [
        world(facing, u, v, TABLE_TOP)
        for u in (U_MIN, U_MAX)
        for v in (-V_HALF, V_HALF)
    ]
    projected = [project(point) for point in corners]
    bounds = (
        min(p[0] for p in projected),
        min(p[1] for p in projected),
        max(p[0] for p in projected),
        max(p[1] for p in projected),
    )
    top_key, top_bounds = _top_texture(facing, artwork, images, bounds, materials)
    cell = _canonical_cell(facing, props)
    mesh = _assemble_section(facing, cell, materials, top_key, top_bounds)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "two-cell carved library table with source floral inlay and a banker lamp at the original facing-specific end",
    )
