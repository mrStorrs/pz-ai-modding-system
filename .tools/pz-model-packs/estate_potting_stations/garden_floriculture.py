"""Source-shaped Estate floriculture stock and potted displays."""

import math
import random

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
PREFIX = "estate_floriculture_"
NAMES = {f"robin_garden01_{n}" for n in (*range(24, 31), *range(56, 62))}
K = 78.383666


def _canvas(image, values):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _median_color(image, category, region=None):
    x0, y0, x1, y1 = region or (0, 0, *image.size)
    pixels = []
    for y in range(max(0, y0), min(image.height, y1)):
        for x in range(max(0, x0), min(image.width, x1)):
            r, g, b, a = image.getpixel((x, y))
            if a < 180:
                continue
            if (
                category == "white"
                and min(r, g, b) > 125
                and max(r, g, b) - min(r, g, b) < 60
            ):
                pixels.append((r, g, b))
            elif (
                category == "gray"
                and 45 < min(r, g, b)
                and max(r, g, b) - min(r, g, b) < 26
            ):
                pixels.append((r, g, b))
            elif category == "wood" and r > g * 1.11 and g > b * 1.06 and 45 < r < 225:
                pixels.append((r, g, b))
            elif (
                category == "terracotta"
                and r > g * 1.13
                and g > b * 1.07
                and 55 < r < 220
            ):
                pixels.append((r, g, b))
            elif category == "tan" and r > g * 1.03 and g > b * 1.08 and 85 < r < 235:
                pixels.append((r, g, b))
            elif category == "soil" and max(r, g, b) < 112 and r >= g * 0.90:
                pixels.append((r, g, b))
            elif category == "green" and g > r * 1.04 and g > b * 1.06 and 35 < g < 200:
                pixels.append((r, g, b))
            elif category == "pink" and r > g * 1.22 and b > g * 1.13 and r > 95:
                pixels.append((r, g, b))
            elif (
                category == "yellow"
                and r > 145
                and g > 85
                and r > g * 1.13
                and g > b * 1.28
            ):
                pixels.append((r, g, b))
            elif (
                category == "orange"
                and r > 145
                and g > b * 1.12
                and r > g * 1.18
                and 60 < g < 160
            ):
                pixels.append((r, g, b))
            elif category == "purple" and r > g * 1.17 and b > g * 1.23 and b > 65:
                pixels.append((r, g, b))
            elif category == "blue" and b > r * 1.08 and b > g * 1.04 and b > 75:
                pixels.append((r, g, b))
    fallback = {
        "white": (210, 208, 198),
        "gray": (88, 86, 82),
        "wood": (137, 91, 53),
        "terracotta": (142, 79, 52),
        "orange": (196, 96, 40),
        "tan": (177, 145, 102),
        "soil": (58, 46, 32),
        "green": (72, 107, 49),
        "pink": (184, 99, 147),
        "yellow": (216, 173, 48),
        "purple": (120, 81, 136),
        "blue": (77, 134, 164),
    }[category]
    if not pixels:
        return fallback, fallback
    pixels.sort(key=lambda p: sum(p))
    return pixels[len(pixels) // 2], pixels[int(len(pixels) * 0.82)]


def _materials(images, name, source):
    regions = {
        "wood": (0, 170, 128, 256),
        "terracotta": (0, 90, 128, 235),
        "orange": (0, 65, 128, 230),
        "tan": (0, 160, 128, 256),
        "soil": (0, 125, 128, 245),
        "white": (0, 105, 128, 245),
        "gray": (0, 130, 128, 250),
        "green": (0, 70, 128, 245),
        "pink": (0, 65, 128, 230),
        "yellow": (0, 65, 128, 230),
        "purple": (0, 65, 128, 230),
        "blue": (0, 65, 128, 230),
    }
    mats = {}
    for category, region in regions.items():
        dark, light = _median_color(source, category, region)
        key = PREFIX + name + "_" + category
        image = Image.new(
            "RGBA", (1, 1), tuple(min(255, round(c * 1.16)) for c in dark) + (255,)
        )
        images[key] = image
        mats[category] = key
    mats["darkgreen"] = _solid(
        images,
        name + "_darkgreen",
        tuple(
            max(0, c - 25) for c in _median_color(source, "green", regions["green"])[0]
        ),
    )
    mats["lightgreen"] = _solid(
        images,
        name + "_lightgreen",
        tuple(
            min(255, c + 18)
            for c in _median_color(source, "green", regions["green"])[1]
        ),
    )
    mats["darkpink"] = _solid(
        images,
        name + "_darkpink",
        tuple(
            max(0, c - 22) for c in _median_color(source, "pink", regions["pink"])[0]
        ),
    )
    mats["lightyellow"] = _solid(
        images,
        name + "_lightyellow",
        tuple(
            min(255, c + 18)
            for c in _median_color(source, "yellow", regions["yellow"])[1]
        ),
    )
    mats["metal"] = _solid(images, name + "_metal", (142, 138, 126))
    mats["darkwood"] = _solid(
        images,
        name + "_darkwood",
        tuple(
            round(c * 0.55) for c in _median_color(source, "wood", regions["wood"])[0]
        ),
    )
    mats["black"] = _solid(images, name + "_black", (35, 35, 31))
    mats["water"] = _solid(images, name + "_water", (59, 142, 166))
    if name.endswith(("24", "25", "27", "28")):
        images[mats["white"]] = Image.new("RGBA", (4, 4), (211, 211, 202, 255))
        seed = random.Random(name)
        soil = Image.new("RGBA", (16, 16))
        soil.putdata(
            [
                tuple(c + n for c in (63, 56, 43)) + (255,)
                for n in (seed.randint(-14, 15) for _ in range(256))
            ]
        )
        images[mats["soil"]] = soil
    if name.endswith(("56", "58")):
        shade = (116, 81, 87, 255) if name.endswith("56") else (156, 94, 106, 255)
        images[mats["darkpink"]] = Image.new("RGBA", (2, 2), shade)
    if name.endswith(("24", "25")):
        wood = Image.new("RGBA", (32, 32))
        base = images[mats["wood"]].getpixel((0, 0))[:3]
        for y in range(32):
            for x in range(32):
                grain = round(8 * math.sin(1.9 * x + 0.3 * math.sin(y / 5)))
                wood.putpixel(
                    (x, y), tuple(max(0, min(255, c + grain)) for c in base) + (255,)
                )
        images[mats["wood"]] = wood
        if name.endswith("25"):
            images[mats["terracotta"]] = Image.new("RGBA",(1,1),(153,94,57,255))
            images[mats["gray"]] = Image.new("RGBA",(1,1),(104,106,103,255))
    return mats


def _solid(images, label, rgb):
    key = PREFIX + label
    images[key] = Image.new("RGBA", (1, 1), tuple(rgb) + (255,))
    return key


def _screen_xy(px, py, z):
    horizontal = (px - 64) / 64
    vertical = (py - 224 + K * z) / 32
    return ((horizontal + vertical) / 2, (vertical - horizontal) / 2, z)


def _box(mesh, center, dims, mat):
    x, y, z = center
    dx, dy, dz = dims
    mesh.box(x - dx / 2, x + dx / 2, y - dy / 2, y + dy / 2, z, z + dz, mat)


def _rod(mesh, a, b, radius, mat, sides=7):
    if math.dist(a, b) > 1e-6:
        mesh.segment(a, b, radius, mat, sides)


def _lathe_pot(mesh, center, z0, height, radius, mat, soil_mat, sides=12, shape="pot", fill=None):
    x, y = center
    sides = sides if radius > 0.115 else min(8, sides)
    if shape == "bowl":
        profile = [
            (0.0, 0.76),
            (0.12, 0.90),
            (0.32, 0.97),
            (0.86, 0.98),
            (0.94, 1.04),
            (1.0, 1.02),
        ]
        thickness = 0.10
    elif shape == "urn":
        profile = [
            (0.0, 0.67),
            (0.08, 0.90),
            (0.28, 1.05),
            (0.62, 0.93),
            (0.86, 0.74),
            (1.0, 0.71),
        ]
        thickness = 0.075
    else:
        profile = [
            (0.0, 0.70),
            (0.08, 0.81),
            (0.48, 0.89),
            (0.83, 0.94),
            (0.91, 1.04),
            (1.0, 1.02),
        ]
        thickness = 0.085
        if shape == "stock_stack":
            profile = [(0,0.67),(0.09,0.82),(0.24,0.85),(0.28,0.96),(0.36,0.96),
                       (0.38,0.84),(0.51,0.88),(0.55,1.0),(0.63,1.0),(0.65,0.89),
                       (0.82,0.94),(0.87,1.04),(1,1.02)]
        if shape == "stack":
            profile[3:4] = [(0.55, 0.97), (0.63, 1.02), (0.68, 0.92), (0.83, 0.94)]
    outer = []
    for t, scale in profile:
        outer.append(
            [
                (
                    x + radius * scale * math.cos(i * math.tau / sides),
                    y + radius * scale * math.sin(i * math.tau / sides),
                    z0 + height * t,
                )
                for i in range(sides)
            ]
        )
    inner_top_radius = radius * (profile[-1][1] - thickness)
    inner_bottom_radius = max(radius * 0.44, inner_top_radius * 0.70)
    soil_z = z0 + height * (fill if fill is not None else (0.63 if shape == "urn" else 0.73))
    inner_bottom = [
        (
            x + inner_bottom_radius * math.cos(i * math.tau / sides),
            y + inner_bottom_radius * math.sin(i * math.tau / sides),
            soil_z,
        )
        for i in range(sides)
    ]
    inner_top = [
        (
            x + inner_top_radius * math.cos(i * math.tau / sides),
            y + inner_top_radius * math.sin(i * math.tau / sides),
            z0 + height * 0.985,
        )
        for i in range(sides)
    ]
    first = len(mesh.faces)
    bottom = outer[0]
    mesh.face(list(reversed(bottom)), mat)
    for low, high in zip(outer, outer[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], mat)
    outer_rim = outer[-1]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer_rim[i], outer_rim[j], inner_top[j], inner_top[i]], mat)
        mesh.face([inner_top[i], inner_top[j], inner_bottom[j], inner_bottom[i]], mat)
    part = Mesh()
    part.faces = mesh.faces[first:]
    part.smooth({mat})
    mesh.face_normals.update(
        {first + i: normal for i, normal in part.face_normals.items()}
    )
    mesh.face(inner_bottom, soil_mat)
    return (x, y, z0 + height), (x, y, soil_z)


def _crate(mesh, center, width, depth, height, wood, dark, slats=4):
    x, y = center
    board = 0.045
    _box(mesh, (x, y, 0), (width, depth, 0.065), dark)
    post = 0.065
    for sx in (-1, 1):
        for sy in (-1, 1):
            _box(
                mesh,
                (
                    x + sx * (width / 2 - post / 2),
                    y + sy * (depth / 2 - post / 2),
                    0.035,
                ),
                (post, post, height),
                wood,
            )
    wall_height = height - 0.077
    for i in range(slats):
        plank_w = (width - post * 1.4) / slats
        px = x - width / 2 + post * 0.7 + (i + 0.5) * plank_w
        py = y - depth / 2 + post * 0.7 + (i + 0.5) * plank_w
        z = 0.057
        _box(
            mesh,
            (px, y + depth / 2 - board / 2, z),
            (plank_w - 0.014, board, wall_height),
            wood,
        )
        _box(
            mesh,
            (px, y - depth / 2 + board / 2, z),
            (plank_w - 0.014, board, wall_height),
            wood,
        )
        _box(
            mesh,
            (x + width / 2 - board / 2, py, z),
            (board, plank_w - 0.014, wall_height),
            wood,
        )
        _box(
            mesh,
            (x - width / 2 + board / 2, py, z),
            (board, plank_w - 0.014, wall_height),
            wood,
        )
    for sy in (-1, 1):
        _box(
            mesh,
            (x, y + sy * (depth / 2 - board / 2), height - 0.06),
            (width, board * 1.4, 0.085),
            wood,
        )
    for sx in (-1, 1):
        _box(
            mesh,
            (x + sx * (width / 2 - board / 2), y, height - 0.06),
            (board * 1.4, depth, 0.085),
            wood,
        )
    # Small dark fasteners are source-visible at the timber joints.
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.12, height - 0.10):
                _box(
                    mesh,
                    (x + sx * (width / 2 - 0.022), y + sy * (depth / 2 + 0.001), z),
                    (0.018, 0.007, 0.018),
                    dark,
                )


def _apply_finishes(mesh, source, mats, images, name):
    used = set(m for _, m, _ in mesh.faces)
    colors = {}
    for category in (
        "wood",
        "darkwood",
        "white",
        "gray",
        "tan",
        "terracotta",
        "green",
        "pink",
        "blue",
        "purple",
    ):
        if name.rsplit("_", 1)[1] in {"24", "25", "26", "27", "28"} and category in {
            "white",
            "gray",
            "terracotta",
            "green",
            "blue",
            "purple",
        }:
            continue
        mat = mats[category]
        if mat not in used:
            continue
        base = images[mat].getpixel((0, 0))[:3]
        texture = Image.new("RGBA", source.size)
        data = []
        for i, (r, g, b, a) in enumerate(source.getdata()):
            rgb = (r, g, b)
            error = sum((c * 1.15 - p) ** 2 for c, p in zip(rgb, base))
            cutoff = 105 if category in ("wood", "darkwood", "terracotta") else 87
            sample = a > 164 and error < cutoff**2
            if sample:
                blend = 0.83 if category not in ("green", "pink", "purple") else 0.64
                rgb = tuple(
                    min(255, round(c * 1.21 * blend + p * (1 - blend)))
                    for c, p in zip(rgb, base)
                )
            else:
                level = 0.965 if i // 128 % 5 == 2 else 1
                rgb = tuple(round(c * level) for c in base)
            data.append((*rgb, 255))
        texture.putdata(data)
        key = f"{PREFIX}{name}_{category}_fitted"
        images[key] = texture
        colors[mat] = key
    if name.endswith(("_26","_27")):
        colors.pop(mats["tan"],None)
    faces_by_finish = {key: [] for key in colors.values()}
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material not in colors:
            continue
        a, b, c = points[:3]
        nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if name.endswith(("_24","_25")) and material == mats["darkwood"] and abs(nz) > abs(nx)+abs(ny):
            continue
        rear_stock = name.endswith(("_24","_25")) and material in (mats["wood"],mats["darkwood"]) and nx+ny < 0 and abs(nz) < 0.001
        projected = points
        if rear_stock:
            cx,cy,_ = _screen_xy(63,224,0)
            projected = [(2*cx-x,2*cy-y,z) for x,y,z in points]
        if (nx + ny + 0.81 * nz > 0 or rear_stock) and i not in mesh.face_normals:
            uv = [
                (
                    max(0, min(1, (63.5 + 64 * (x - y)) / 127)),
                    max(0, min(1, (223.5 + 32 * (x + y) - K * z) / 255)),
                )
                for x, y, z in projected
            ]
            finish = colors[material]
            mesh.faces[i] = (points, finish, uv)
            faces_by_finish[finish].append(i)
    for finish, ids in faces_by_finish.items():
        if not ids:
            continue
        uvs = [pair for i in ids for pair in mesh.faces[i][2]]
        x0 = max(0, min(126, math.floor(min(u for u, _ in uvs) * 127)))
        y0 = max(0, min(254, math.floor(min(v for _, v in uvs) * 255)))
        x1 = max(x0 + 2, min(128, math.ceil(max(u for u, _ in uvs) * 127) + 1))
        y1 = max(y0 + 2, min(256, math.ceil(max(v for _, v in uvs) * 255) + 1))
        images[finish] = images[finish].crop((x0, y0, x1, y1))
        for i in ids:
            points, material, uv = mesh.faces[i]
            mesh.faces[i] = (
                points,
                material,
                [
                    ((u * 127 - x0) / (x1 - x0 - 1), (v * 255 - y0) / (y1 - y0 - 1))
                    for u, v in uv
                ],
            )


def _carton(mesh, center, dims, tan, dark, opening=False, label=None, folded=False):
    x, y = center
    dx, dy, h = dims
    if not opening:
        _box(mesh, (x, y, 0), (dx, dy, h), tan)
        _box(mesh, (x, y - dy * 0.08, h - 0.002), (dx * 0.58, 0.014, 0.008), dark)
        if label:
            _box(
                mesh,
                (x, y + dy / 2 + 0.002, h * 0.56),
                (dx * 0.30, 0.008, h * 0.20),
                label,
            )
        return
    outer_bottom = [
        (x - dx / 2, y - dy / 2, 0),
        (x + dx / 2, y - dy / 2, 0),
        (x + dx / 2, y + dy / 2, 0),
        (x - dx / 2, y + dy / 2, 0),
    ]
    outer_top = [(px, py, h) for px, py, _z in outer_bottom]
    inset = 0.026
    inner_top = [
        (x - dx / 2 + inset, y - dy / 2 + inset, h),
        (x + dx / 2 - inset, y - dy / 2 + inset, h),
        (x + dx / 2 - inset, y + dy / 2 - inset, h),
        (x - dx / 2 + inset, y + dy / 2 - inset, h),
    ]
    soil_z = h - 0.045
    inner_bottom = [(px, py, soil_z) for px, py, _z in inner_top]
    mesh.face(list(reversed(outer_bottom)), dark)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]], tan)
        mesh.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], tan)
        mesh.face([inner_top[i], inner_top[j], inner_bottom[j], inner_bottom[i]], dark)
    mesh.face(inner_bottom, dark)
    # Two open flaps are separate finite sheets along the rear and right rim.
    _box(mesh, (x, y - dy * 0.34, h - 0.015), (dx * 0.92, dy * 0.32, 0.025), tan)
    if folded:
        flap = Mesh()
        flap.box(-dx*0.15,dx*0.15,-dy*0.46,dy*0.46,-0.009,0.009,tan)
        for points,material,uv in flap.faces:
            mesh.face([(x+dx*0.50+(u+dx*0.15)*0.72,y+v,h-(u+dx*0.15)*0.69+w) for u,v,w in points],material,uv)
    else:
        _box(mesh, (x + dx * 0.32, y, h - 0.015), (dx * 0.32, dy * 0.92, 0.025), tan)
    if label:
        _box(
            mesh, (x, y + dy / 2 + 0.002, h * 0.56), (dx * 0.30, 0.008, h * 0.20), label
        )


def _shelf_table(mesh, center, width, depth, top_z, wood):
    x, y = center
    leg = 0.045
    _box(mesh, (x, y, top_z - 0.035), (width, depth, 0.07), wood)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _box(
                mesh,
                (x + sx * (width / 2 - leg / 2), y + sy * (depth / 2 - leg / 2), 0.03),
                (leg, leg, top_z - 0.01),
                wood,
            )
    _box(mesh, (x, y, 0.22), (width * 0.86, depth * 0.84, 0.05), wood)


def _bottle(mesh, center, z, height, radius, glass, cap):
    x, y = center
    outline = ((-0.02, 0.85), (0.68, 1), (0.86, 0.45), (0.98, 0.43), (1, 0.43))
    rings = [
        [
            (
                x + radius * r * math.cos(i * math.tau / 6),
                y + radius * r * math.sin(i * math.tau / 6),
                z + height * t,
            )
            for i in range(6)
        ]
        for t, r in outline
    ]
    mesh.face(list(reversed(rings[0])), glass)
    for row, (low, high) in enumerate(zip(rings, rings[1:])):
        for i in range(6):
            j = (i + 1) % 6
            mesh.face([low[i], low[j], high[j], high[i]], cap if row == 3 else glass)
    mesh.face(rings[-1], cap)


def _shears(mesh, center, z, metal, handle):
    x, y = center
    z -= 0.003
    hinge = (x + 0.018, y, z)
    for direction in (-1, 1):
        lx = x - 0.051
        ly = y + direction * 0.031
        level = z + direction * 0.002
        mesh.torus(lx, ly, level, 0.025, 0.007, handle, sides=5, rings=3)
        _rod(mesh, (lx + 0.023, ly, level), hinge, 0.008, handle, 4)
        _rod(
            mesh,
            hinge,
            (x + 0.121, y - direction * 0.027, z + direction * 0.006),
            0.0065,
            metal,
            4,
        )


def _leaf(mesh, center, length, width, angle, mat, thickness=0.008):
    x, y, z = center
    ux, uy = math.cos(angle), math.sin(angle)
    vx, vy = -uy, ux
    rows = []
    sides, rings = 4, 2
    for j in range(1, rings):
        phi = -math.pi / 2 + j * math.pi / rings
        row = []
        for i in range(sides):
            theta = i * math.tau / sides
            major = math.cos(phi) * math.cos(theta) * length * 0.5
            across = math.cos(phi) * math.sin(theta) * width * 0.5
            depth = math.sin(phi) * thickness * 0.5
            row.append(
                (x + ux * major + vx * across, y + uy * major + vy * across, z + depth)
            )
        rows.append(row)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([(x, y, z - thickness / 2), rows[0][j], rows[0][i]], mat)
        mesh.face([rows[-1][i], rows[-1][j], (x, y, z + thickness / 2)], mat)
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], mat)


def _flower(
    mesh,
    center,
    radius,
    yellow,
    center_mat,
    petals=10,
    petal_scale=0.32,
    upright=False,
    heading=0.0,
):
    x, y, z = center
    blossom = Mesh()
    petals = min(petals, 12 if upright else 8)
    for i in range(petals):
        angle = math.tau * i / petals
        dx, dy = math.cos(angle), math.sin(angle)
        base = (x + dx * radius * 0.30, y + dy * radius * 0.30, z)
        tip = (x + dx * radius * 1.12, y + dy * radius * 1.12, z - 0.012)
        mid = (x + dx * radius * 0.76, y + dy * radius * 0.76, z)
        width = radius * petal_scale * 0.73
        side = (mid[0] + dy * width, mid[1] - dx * width, z)
        far = (mid[0] - dy * width, mid[1] + dx * width, z)
        ring = (base, side, tip, far)
        top = (mid[0], mid[1], z + 0.012)
        bottom = (mid[0], mid[1], z - 0.011)
        for j in range(4):
            k = (j + 1) % 4
            blossom.face([ring[j], ring[k], top], yellow)
            blossom.face([ring[k], ring[j], bottom], yellow)
    blossom.ellipsoid(
        x, y, z + 0.004, radius * 0.56, radius * 0.56, 0.025, center_mat, 8, 2
    )
    for points, material, uv in blossom.faces:
        # Lean the disc toward the source view while the centre stays on its stem.
        if upright:
            bent = []
            for px, py, pz in points:
                u = (px - x - (py - y)) * 0.7071
                depth = (px - x + py - y) * 0.7071
                offset = depth * 0.40 + (pz - z) * 0.9165
                dx, dy = (u + offset) * 0.7071, (offset - u) * 0.7071
                bent.append(
                    (
                        x + dx * math.cos(heading) - dy * math.sin(heading),
                        y + dx * math.sin(heading) + dy * math.cos(heading),
                        z - depth * 0.9165 + (pz - z) * 0.40,
                    )
                )
        else:
            bent = [
                (px, py, pz - 0.40 * ((px - x) + (py - y))) for px, py, pz in points
            ]
        mesh.face(bent, material, uv)


def _flower_target(
    mesh, root, ground_sy, sx, sy, size, materials, color="yellow", petals=10, upright=False
):
    height = max(0.08, (ground_sy - sy) / K)
    p = _screen_xy(sx, sy, height)
    _rod(mesh, root, (p[0], p[1], p[2] + 0.004), 0.006, materials["green"], 6)
    _flower(
        mesh,
        p,
        size,
        materials[color],
        materials["wood"] if color == "yellow" else materials["soil"],
        petals,
        upright=upright,
    )
    return p


def _small_bloom_cluster(mesh, root, ground_sy, centers, mat, seed, size_scale=1):
    rng = random.Random(seed)
    for sx, sy in centers:
        z = max(0.12, (ground_sy - sy) / K)
        point = _screen_xy(sx, sy, z)
        _rod(mesh, root, (point[0], point[1], point[2] + 0.003), 0.004, mat, 5)
        r = rng.uniform(0.018, 0.026)*size_scale
        mesh.ellipsoid(
            point[0], point[1], point[2], r, r * 0.78, r * 0.60, mat, sides=5, rings=2
        )


def _greenery(
    mesh,
    root,
    ground_sy,
    bounds,
    materials,
    count,
    seed,
    size_range=(0.09, 0.18),
    flower_color=None,
    dense=False,
):
    rng = random.Random(seed)
    x0, y0, x1, y1 = bounds
    tips = []
    for i in range(min(count, 49 if dense else 18)):
        sx = rng.uniform(x0, x1)
        sy = rng.uniform(y0, y1)
        depth = rng.uniform(-0.20, 0.23) if dense else rng.uniform(-0.056, 0.112)
        height = max(root[2] + 0.035, (ground_sy - sy) / K + depth * 0.81)
        leaf_center = _screen_xy(sx, sy, height)
        length = rng.uniform(*size_range)
        angle = rng.uniform(0, math.tau)
        mat = materials["green"] if i % 4 else materials["lightgreen"]
        _leaf(
            mesh,
            leaf_center,
            length,
            length * rng.uniform(0.50, 0.72),
            angle,
            mat,
            0.012,
        )
        _rod(
            mesh,
            (root[0], root[1], root[2] - 0.014),
            leaf_center,
            0.0053,
            materials["darkgreen"],
            4,
        )
        tips.append(leaf_center)
    if flower_color:
        # Sparse blooms sit at actual canopy tips rather than forming a flat card.
        for i, point in enumerate(tips[::4]):
            mesh.ellipsoid(
                point[0],
                point[1],
                point[2] + 0.006,
                0.027,
                0.026,
                0.016,
                materials[flower_color],
                5,
                2,
            )


def _bud_shrub(
    mesh,
    root,
    ground_sy,
    bounds,
    materials,
    seed,
    pink=True,
    count=32,
    flower_color=None,
    fine=False,
):
    if fine and seed in (5601,5801):
        span = 0.46 if seed == 5601 else 0.41
        tall = 1.14 if seed == 5601 else 1.0
        for i in range(17):
            theta = i*2.399963
            radius = span*math.sqrt((i+0.5)/17)
            h = tall*(1-0.53*(radius/span)**2)
            x,y,z = root
            top = (x+radius*math.cos(theta),y+radius*math.sin(theta),z+h)
            _rod(mesh,root,top,0.009,materials["bark"],4)
            for j in range(5):
                t = 0.23+0.15*j
                anchor = tuple(a+(b-a)*t for a,b in zip(root,top))
                az = theta+j*2.40
                tip = (anchor[0]+0.115*math.cos(az),anchor[1]+0.115*math.sin(az),anchor[2]+0.115)
                _rod(mesh,anchor,tip,0.005,materials["bark"],3)
                if j in (1,2):
                    fork = (anchor[0]-0.097*math.cos(az),anchor[1]-0.097*math.sin(az),anchor[2]+0.087)
                    _rod(mesh,anchor,fork,0.004,materials["bark"],3)
                    _leaf(mesh,fork,0.085,0.034,az+2.8,materials["petal"+str(i%3)],0.010)
                for k in range(2):
                    q = tuple(a+(b-a)*(0.52+0.46*k) for a,b in zip(anchor,tip))
                    _leaf(mesh,q,0.094,0.039,az+k*2.4,materials["petal"+str((i+j+k)%3)],0.009)
                mesh.ellipsoid(*tip,0.037,0.035,0.047,materials["petal"+str(j%3)],4,2)
        return
    rng = random.Random(seed)
    x0, y0, x1, y1 = bounds
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2

    def sample_canopy():
        for _ in range(32):
            sx, sy = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if ((sx - cx) / rx) ** 2 + ((sy - cy) / ry) ** 2 <= 1:
                return sx, sy
        return cx, cy

    # A woody open branch skeleton supports the small flower clusters.
    branch_points = []
    for i in range(12 if fine else 7):
        sx, sy = sample_canopy()
        z = max(
            root[2] + 0.06,
            (ground_sy - sy) / K + (rng.uniform(-0.14, 0.18) if fine else 0),
        )
        tip = _screen_xy(sx, sy, z)
        branch_points.append(tip)
        _rod(
            mesh,
            (root[0], root[1], root[2] - 0.018),
            (tip[0], tip[1], tip[2] + 0.009),
            0.006 if i % 3 else 0.009,
            materials["wood"],
            4,
        )
    flower_mat = materials[flower_color or ("pink" if pink else "yellow")]
    if not fine and root[2] < 0.60:
        for i, (sx, sy) in enumerate(
            (
                (cx - rx * 0.38, cy + ry * 0.12),
                (cx + rx * 0.39, cy + ry * 0.10),
                (cx, cy - ry * 0.33),
            )
        ):
            h = max(root[2] + 0.18, (ground_sy - sy) / K + 0.04 * (i - 1))
            point = _screen_xy(sx, sy, h)
            _rod(
                mesh,
                (root[0], root[1], root[2] - 0.02),
                point,
                0.007,
                materials["wood"],
                4,
            )
            mesh.ellipsoid(*point, 0.124, 0.100, 0.156, flower_mat, 6, 2)
    if fine:
        for i in range(22):
            angle = i * 2.399963
            sx = cx + math.cos(angle) * rx * 0.47
            sy = cy + math.sin(angle) * ry * 0.63
            z = max(root[2] + 0.08, (ground_sy - sy) / K + 0.23 * math.sin(angle * 3))
            point = _screen_xy(sx, sy, z)
            base = branch_points[i % len(branch_points)]
            joint = tuple(0.58 * a + 0.42 * b for a, b in zip(base, root))
            _rod(mesh, joint, point, 0.004, materials["darkwood"], 4)
            size = 0.048 + (i % 4) * 0.008
            mesh.ellipsoid(
                *point, size, size * 0.82, size * 0.67, materials["darkpink"], 5, 2
            )
    limit = 68 if fine else 7 if root[2] > 0.9 else 18
    for i in range(min(count, limit)):
        sx, sy = sample_canopy()
        z = max(
            root[2] + 0.04,
            (ground_sy - sy) / K + rng.uniform(-0.17, 0.19)
            if fine
            else (ground_sy - sy) / K + rng.uniform(-0.064, 0.095),
        )
        point = _screen_xy(sx, sy, z)
        nearest = min(
            branch_points,
            key=lambda b: (
                (b[0] - point[0]) ** 2 + (b[1] - point[1]) ** 2 + (b[2] - point[2]) ** 2
            ),
        )
        if math.dist(nearest, point) > 0.01:
            anchor = tuple(p * 0.975 + q * 0.025 for p, q in zip(nearest, root))
            _rod(mesh, anchor, point, 0.0045, materials["darkgreen"], 4)
        r = rng.uniform(0.042, 0.077) if fine else rng.uniform(0.072, 0.121)
        shade = (
            materials["darkpink"] if fine and (i % 5 != 0 or sy > cy) else flower_mat
        )
        mesh.ellipsoid(*point, r, r * 0.73, r * 0.67, shade, sides=5, rings=2)
        if fine:
            side = (point[0] + r * 0.63, point[1] - r * 0.40, point[2] + r * 0.57)
            mesh.ellipsoid(*side, r * 0.68, r * 0.62, r * 0.71, shade, 5, 2)
        if i % (4 if fine else 2) == 0:
            _leaf(
                mesh,
                point,
                0.091 if fine else 0.14,
                0.041 if fine else 0.073,
                rng.uniform(0, math.tau),
                materials["green"],
                0.014,
            )


def _sunflower_plant(
    mesh, root, pot_top, ground_sy, centers, leaf_bounds, materials, seed, leaf_count=44
):
    rng = random.Random(seed)
    for i, (sx, sy, size) in enumerate(centers):
        h = max(0.12, (ground_sy - sy) / K)
        flower = _screen_xy(sx, sy, h)
        _rod(
            mesh,
            root,
            (flower[0], flower[1], flower[2] + 0.004),
            0.009,
            materials["darkgreen"],
            7,
        )
        _flower(
            mesh,
            flower,
            size * (1.08 if size > 0.1 else 1),
            materials["yellow"],
            materials["wood"],
            petals=14,
            petal_scale=0.48,
            upright=True,
            heading=(-0.43, 0.33, -0.10)[i % 3],
        )
        # Petal lights are separate source-sampled petals; the darker outer edge
        # retains the painted ring seen on the three individual source heads.
    x0, y0, x1, y1 = leaf_bounds
    small = all(size < 0.05 for _, _, size in centers)
    for i in range(min(leaf_count, 9 if small else 25)):
        sx = rng.uniform(x0, x1)
        sy = rng.uniform(y0, ground_sy - 22)
        depth = rng.uniform(-0.12, 0.16) if not small else 0
        height = max(root[2] + 0.045, (ground_sy - sy) / K + depth)
        leaf_center = _screen_xy(sx, sy, height)
        length = rng.uniform(0.084, 0.135) if small else rng.uniform(0.21, 0.34)
        angle = rng.uniform(0, math.tau)
        _leaf(
            mesh,
            leaf_center,
            length,
            length * 0.62,
            angle,
            materials["green"] if i % 3 else materials["lightgreen"],
            0.026,
        )
        _rod(
            mesh,
            (root[0], root[1], root[2] - 0.015),
            leaf_center,
            0.006,
            materials["darkgreen"],
            4,
        )


def _add_crate_stock(mesh, name, mats):
    root = _screen_xy(63, 224, 0)
    width, depth, height = 0.88, 0.84, 0.68
    _crate(mesh, root[:2], width, depth, height, mats["wood"], mats["darkwood"])
    _box(
        mesh,
        (root[0], root[1], height - 0.122),
        (width - 0.009, depth - 0.009, 0.046),
        mats["darkwood"],
    )
    if name.endswith("24"):
        data = [
            (-0.244, -0.064, 0.128, 0.31, "terracotta", "stack"),
            (0.01, -0.26, 0.128, 0.31, "terracotta", "stack"),
            (-0.215, 0.244, 0.155, 0.24, "white", "bowl"),
            (0.127, 0.228, 0.154, 0.23, "white", "bowl"),
            (0.271, -0.079, 0.133, 0.26, "white", "pot"),
        ]
    else:
        data = [
            (-0.206, 0.037, 0.165, 0.38, "white", "urn"),
            (-0.128, -0.254, 0.123, 0.30, "terracotta", "stack"),
            (0.151, -0.254, 0.120, 0.30, "terracotta", "stack"),
            (0.002, 0.250, 0.161, 0.22, "gray", "bowl"),
            (0.267, -0.009, 0.132, 0.26, "white", "pot"),
        ]
    for dx, dy, radius, h, category, shape in data:
        z0 = height - 0.076
        _lathe_pot(
            mesh,
            (root[0] + dx, root[1] + dy),
            z0,
            h,
            radius,
            mats[category],
            mats["soil"],
            sides=12,
            fill=0.30 if shape == "urn" else 0.87,
            shape="stock_stack" if shape in ("stack","pot") else shape,
        )


def _add_boxed_supplies(mesh, name, mats):
    if name.endswith("27"):
        opened = _screen_xy(32,228,0)
        sealed = _screen_xy(62,215,0)
        _carton(mesh,opened[:2],(0.34,0.33,0.27),mats["tan"],mats["soil"],opening=True,folded=True)
        _carton(mesh,sealed[:2],(0.48,0.48,0.48),mats["tan"],mats["soil"])
        for center,width,height in ((sealed,0.48,0.48),):
            x,y,_ = center
            _box(mesh,(x+width/2,y,height*0.47),(0.006,width*0.30,0.077),mats["label"])
        _box(mesh,(opened[0],opened[1]+0.165,0.12),(0.13,0.006,0.078),mats["label"])
        for sx,sy,r,h,c in ((94,226,0.162,0.34,"white"),(75,235,0.101,0.22,"terracotta")):
            x,y,_ = _screen_xy(sx,sy,0)
            _lathe_pot(mesh,(x,y),0,h,r,mats[c],mats["soil"],sides=14,fill=0.85)
    elif name.endswith("28"):
        opened = _screen_xy(45,229,0)
        sealed = _screen_xy(57,211,0)
        pedestal = _screen_xy(90,228,0)
        stacked = _screen_xy(68,242,0)
        x,y,_ = opened
        for direction in (-1,1):
            _box(mesh,(x+direction*0.148,y,0),(0.016,0.30,0.30),mats["pale_kraft"])
            _box(mesh,(x,y+direction*0.142,0),(0.28,0.016,0.30),mats["pale_kraft"])
        _box(mesh,(x,y,0.002),(0.28,0.268,0.258),mats["soil"])
        _carton(mesh,sealed[:2],(0.34,0.32,0.39),mats["brown_kraft"],mats["soil"])
        _lathe_pot(mesh,stacked[:2],0,0.47,0.157,mats["terracotta"],mats["soil"],shape="stock_stack",fill=0.85)
        for i,(points,material,uv) in enumerate(mesh.faces):
            if material in (mats["pale_kraft"],mats["brown_kraft"]) and max(v[2] for v in points)>min(v[2] for v in points):
                axis = 0 if max(v[0] for v in points)-min(v[0] for v in points)>0.001 else 1
                start = min(v[axis] for v in points)
                span = max(v[axis] for v in points)-start
                wall_height = 0.30 if material == mats["pale_kraft"] else 0.39
                uv = [((v[axis]-start)/span,1-v[2]/wall_height) for v in points]
            elif material == mats["terracotta"]:
                uv = [((math.atan2(v[1]-stacked[1],v[0]-stacked[0])/math.tau)%1,1-v[2]/0.47) for v in points]
                if max(u for u,_ in uv)-min(u for u,_ in uv)>0.5:
                    uv = [(1 if u<0.001 else u,v) for u,v in uv]
            mesh.faces[i] = (points,material,uv)
        px,py,_ = pedestal
        _box(mesh,(px,py,0),(0.43,0.42,0.56),mats["charcoal"])
        _, soil = _lathe_pot(mesh,(px,py),0.56,0.33,0.15,mats["white"],mats["soil"],sides=16,fill=0.88)
        x,y,z = soil
        tip = (x+0.006,y-0.004,z+0.40)
        _rod(mesh,soil,tip,0.009,mats["green"],5)
        for j in range(7):
            theta = j*2.399963
            dx,dy = math.cos(theta),math.sin(theta)
            length = 0.122+0.029*(j%2)
            mid = (x+0.48*length*dx,y+0.48*length*dy,z+0.15)
            ring = [soil,(mid[0]-0.023*dy,mid[1]+0.023*dx,mid[2]),
                    (x+length*dx,y+length*dy,z+0.26+0.025*(j%3)),
                    (mid[0]+0.023*dy,mid[1]-0.023*dx,mid[2])]
            for i in range(4):
                for d,lo,hi in ((0.006,i,(i+1)%4),(-0.006,(i+1)%4,i)):
                    mesh.face([ring[lo],ring[hi],(mid[0],mid[1],mid[2]+d)],mats["green"])
        mesh.ellipsoid(*tip,0.050,0.046,0.047,mats["purple"],8,3)
        for j in range(13):
            az=j*2.399963
            level=(j+0.5)/13
            radius=0.044*math.sqrt(1-level**2)
            mesh.ellipsoid(tip[0]+radius*math.cos(az),tip[1]+radius*math.sin(az),tip[2]+0.042*level,
                           0.016,0.015,0.017,mats["lilac"],5,2)


def _add_florist_bench(mesh, name, mats):
    sx = 34 if name.endswith("29") else 35
    root = _screen_xy(sx, 221, 0)
    _box(mesh, (*root[:2], 0), (0.46, 0.44, 0.471), mats["gray"])
    _box(mesh, (*root[:2], 0.465), (0.54, 0.49, 0.062), mats["gray"])
    bowl_center = root
    top, soil = _lathe_pot(
        mesh,
        bowl_center[:2],
        0.522,
        0.178,
        0.233,
        mats["black" if name.endswith("29") else "white"],
        mats["water"],
        sides=14,
        shape="bowl",
    )
    _flower_target(
        mesh,
        soil,
        224,
        32,
        150,
        0.086,
        mats,
        color="yellow" if name.endswith("29") else "orange",
        petals=8,
        upright=True,
    )
    _flower_target(
        mesh,
        soil,
        224,
        38,
        158,
        0.072,
        mats,
        color="yellow" if name.endswith("29") else "orange",
        petals=8,
        upright=True,
    )
    _small_bloom_cluster(
        mesh,
        soil,
        224,
        ((25, 117), (28, 126), (29, 119), (37, 123)),
        mats["white"],
        2902,
        size_scale=1.85,
    )
    sprays = (
        (
            ((50, 102), (66, 66), (46, 117), (60, 90), (54, 97), (67, 78), (64, 86)),
            (
                (49, 137),
                (100, 142),
                (65, 152),
                (77, 146),
                (88, 146),
                (59, 138),
                (72, 132),
            ),
        )
        if name.endswith("29")
        else (
            ((40, 112), (43, 86), (27, 96), (42, 101), (49, 111), (33, 108), (49, 121)),
            (
                (53, 137),
                (83, 109),
                (60, 124),
                (64, 117),
                (70, 111),
                (77, 122),
                (58, 141),
            ),
        )
    )
    color = mats["pink" if name.endswith("29") else "purple"]
    for i, (joint, tip, *buds) in enumerate(sprays):
        a = _screen_xy(*joint, (224 - joint[1]) / K + 0.06 * i)
        b = _screen_xy(*tip, (224 - tip[1]) / K - 0.045 * i)
        _rod(mesh, soil, a, 0.012, mats["darkgreen"], 6)
        _rod(mesh, a, b, 0.007, mats["darkgreen"], 5)
        if name.endswith("_30"):
            for k in range(6):
                t = 0.40+k*0.115
                base = tuple(p+(q-p)*t for p,q in zip(a,b))
                _leaf(mesh,base,0.16,0.065,2.399*k+i,mats["green"])
        for j, (u, v) in enumerate(buds + [tip]):
            center = _screen_xy(u, v, (224 - v) / K + 0.06 * math.sin(j * 1.1))
            origin = tuple(x + (y - x) * min(1, 0.39 + j * 0.096) for x, y in zip(a, b))
            _rod(mesh, origin, center, 0.005, mats["green"], 5)
            mesh.ellipsoid(*center, 0.029, 0.024, 0.072, color, 6, 2)
            _leaf(mesh, origin, 0.088, 0.042, j * 2.4, mats["green"], 0.012)

    table_center = _screen_xy(88,216,0)
    x,y,_ = table_center
    width,depth = 0.79,0.31
    for z in (0.02,0.56):
        _box(mesh,(x,y,z),(width,depth,0.045),mats["bench_wood"])
    for side in (-1,1):
        _box(mesh,(x+side*0.33,y,0),(0.056,0.245,0.56),mats["gray"])
    for j,(dx,cap) in enumerate(((-0.27,"gray"),(-0.14,"blue"),(-0.01,"gray"))):
        h = (0.135,0.108,0.158)[j]
        jar = (x+dx,y-0.015)
        mesh.ellipsoid(*jar,0.605+h*0.46,0.055,0.055,h*0.48,mats["white"],10,3)
        _rod(mesh,(*jar,0.605+h*0.87),(*jar,0.605+h),0.053,mats[cap],10)
    if name.endswith("_30"):
        _bottle(mesh,(x+0.11,y-0.06),0.608,0.29,0.086,mats["aqua"],mats["white"])
    _shears(mesh,(x+0.259,y+0.005),0.606,mats["metal"],mats["shear_grip"])
    for j,dx in enumerate((-0.136,0.125)):
        _,soil2 = _lathe_pot(mesh,(x+dx,y),0.065,0.15,0.102,mats["white"],mats["soil"],fill=0.85)
        for i in range(12):
            angle = i*2.399963
            tip = (soil2[0]+0.088*math.cos(angle),soil2[1]+0.085*math.sin(angle),soil2[2]+0.07+0.045*math.cos(i))
            _rod(mesh,soil2,tip,0.004,mats["darkgreen"],3)
            _leaf(mesh,tip,0.055,0.022,angle,mats["green"])
            if j:
                mesh.ellipsoid(*tip,0.021,0.020,0.018,mats["yellow" if name.endswith("_29") else "orange"],5,2)
    for j,(dx,dy,z) in enumerate(((0,0,0),(0,0,0.177),(0.23,0,0))):
        cx,cy=x+dx-0.13,y+0.284+dy
        _box(mesh,(cx,cy,z),(0.222,0.222,0.177),mats["kraft"])
        _box(mesh,(cx,cy,z+0.177),(0.21,0.009,0.002),mats["soil"])
        _box(mesh,(cx,cy+0.111,z+0.066),(0.069,0.004,0.052),
             mats["pink" if j==1 else "yellow" if name.endswith("_29") else "orange"])


def _pot_plant_group(mesh, name, mats):
    if name.endswith("56"):
        main = _screen_xy(57, 227, 0)
        top, soil = _lathe_pot(
            mesh,
            main[:2],
            0,
            0.55,
            0.22,
            mats["white"],
            mats["soil"],
            sides=14,
            shape="pot",
        )
        _bud_shrub(
            mesh,
            soil,
            227,
            (22, 106, 106, 191),
            mats,
            5601,
            pink=True,
            count=65,
            fine=True,
        )
        small = _screen_xy(86, 235, 0)
        top2, soil2 = _lathe_pot(
            mesh, small[:2], 0, 0.26, 0.12, mats["wood"], mats["soil"], sides=12
        )
        x,y,z = soil2
        for i in range(3):
            theta=i*2.399963
            h=0.19+0.036*(i%3)
            tip=(x+0.09*math.cos(theta),y+0.09*math.sin(theta),z+h)
            _rod(mesh,soil2,tip,0.006,mats["darkgreen"],4)
            for j in range(3):
                attach=tuple(a+(b-a)*(0.27+0.19*j) for a,b in zip(soil2,tip))
                _leaf(mesh,attach,0.067,0.025,theta+j*2,mats["green"])
            _flower(mesh,tip,0.066,mats["yellow"],mats["bark"],petals=8,upright=True,heading=0.50*math.sin(theta))
    elif name.endswith("57"):
        left = _screen_xy(35, 238, 0)
        top1, soil1 = _lathe_pot(
            mesh, left[:2], 0, 0.35, 0.105, mats["white"], mats["soil"], sides=11
        )
        x, y, z = soil1
        mesh.ellipsoid(x, y, z + 0.22, 0.039, 0.032, 0.235, mats["green"], 8, 4)
        for dz, dx, dy, height in (
            (0.12, -0.064, -0.012, 0.14),
            (0.24, 0.054, 0.035, 0.17),
            (0.33, -0.048, 0.017, 0.12),
            (0.14, 0.081, 0.029, 0.115),
        ):
            mesh.segment(
                (x, y, z + dz - 0.02),
                (x + dx, y + dy, z + dz + 0.036),
                0.023,
                mats["darkgreen"],
                6,
            )
            mesh.ellipsoid(
                x + dx,
                y + dy,
                z + dz + 0.06,
                0.026,
                0.029,
                height * 0.55,
                mats["lightgreen"],
                7,
                3,
            )
        center = _screen_xy(64, 235, 0)
        top2, soil2 = _lathe_pot(
            mesh, center[:2], 0, 0.32, 0.17, mats["wood"], mats["soil"], sides=13
        )
        x,y,z=soil2
        for i in range(19):
            az = i*2.399963
            radius = 0.36*math.sqrt((i+0.5)/19)
            h = 1.06-0.34*(radius/0.36)**2
            tip=(x+radius*math.cos(az),y+radius*math.sin(az),z+h)
            _rod(mesh,soil2,tip,0.009,mats["darkgreen"],4)
            for k in range(7):
                t=0.34+k*0.104
                branch=tuple(a+(b-a)*t for a,b in zip(soil2,tip))
                theta=az+k*2.40
                end=(branch[0]+0.10*math.cos(theta),branch[1]+0.10*math.sin(theta),branch[2]+0.037)
                _rod(mesh,branch,end,0.004,mats["darkgreen"],3)
                _leaf(mesh,end,0.155,0.074,theta,mats["green" if k%3 else "lightgreen"],0.015)
        right = _screen_xy(95, 240, 0)
        top3, soil3 = _lathe_pot(
            mesh, right[:2], 0, 0.29, 0.17, mats["white"], mats["soil"], sides=13
        )
        x,y,z=soil3
        for i in range(24):
            az=i*2.399963
            radius=0.14*math.sqrt((i+0.5)/24)
            tip=(x+radius*math.cos(az),y+radius*math.sin(az),z+0.38-0.15*(radius/0.14)**2)
            _rod(mesh,soil3,tip,0.005,mats["darkgreen"],3)
            for j in range(3):
                point=tuple(a+(b-a)*(0.48+j*0.22) for a,b in zip(soil3,tip))
                _leaf(mesh,point,0.126,0.052,az+j*2.4,mats["indigo"+str(i%2)])
    else:
        main = _screen_xy(52, 234, 0)
        top, soil = _lathe_pot(
            mesh,
            main[:2],
            0,
            0.59,
            0.21,
            mats["wood"],
            mats["soil"],
            sides=14,
            shape="pot",
            fill=0.89,
        )
        _bud_shrub(
            mesh,
            soil,
            234,
            (15, 125, 91, 199),
            mats,
            5801,
            pink=True,
            count=64,
            fine=True,
        )
        small = _screen_xy(83, 238, 0)
        top2, soil2 = _lathe_pot(
            mesh, small[:2], 0, 0.33, 0.13, mats["white"], mats["soil"], sides=11
        )
        x,y,z = soil2
        for i in range(26):
            theta=i*2.399963
            radius=0.126*math.sqrt((i+0.5)/26)
            tip=(x+radius*math.cos(theta),y+radius*math.sin(theta),z+0.32-0.11*(radius/0.126)**2)
            _rod(mesh,soil2,tip,0.004,mats["darkgreen"],3)
            if i%3==0:
                mesh.ellipsoid(*tip,0.010,0.010,0.013,mats["yellow"],4,2)
            for j in range(3):
                anchor=tuple(a+(b-a)*(0.43+0.24*j) for a,b in zip(soil2,tip))
                _leaf(mesh,anchor,0.041,0.016,theta+j*2,mats["green"])


def _sunflower_movedisplay(mesh, name, mats):
    mirrored = name.endswith("_61")
    shift = 17 if name.endswith("_60") else -22 if mirrored else 0
    lift = 0 if name.endswith("_59") else 4
    px,py = 63+shift,229+lift
    base = _screen_xy(px,py,0)
    _,root = _lathe_pot(mesh,base[:2],0,0.54,0.222,mats["white"],mats["soil"],sides=16,shape="urn",fill=0.89)
    for i,(points,material,uv) in enumerate(mesh.faces):
        if material == mats["white"]:
            uv=[((math.atan2(y-base[1],x-base[0])/math.tau)%1,1-z/0.54) for x,y,z in points]
            if max(u for u,v in uv)-min(u for u,v in uv)>0.5:
                uv=[(1 if u<0.001 else u,v) for u,v in uv]
            mesh.faces[i]=(points,material,uv)
    for index,(u,v,radius) in enumerate(((47,110,0.171),(74,100,0.191),(75,136,0.167))):
        u = px+(63-u if mirrored else u-63)
        v += lift
        height=(py-v)/K + (0.065,-0.053,0.021)[index]
        tip = _screen_xy(u,v,height)
        _rod(mesh,root,tip,0.013,mats["stem"],6)
        head_start = len(mesh.faces)
        _flower(mesh,tip,radius,mats["petals"],mats["disk"],petals=12,petal_scale=0.63,
                upright=True,heading=((0.44,-0.37,0.16) if mirrored else (-0.44,0.37,-0.16))[index])
        heading = ((0.44,-0.37,0.16) if mirrored else (-0.44,0.37,-0.16))[index]
        azimuth = math.pi/4+heading
        ax,ay=math.cos(azimuth),math.sin(azimuth)
        tilt=0.48
        for face in range(head_start,len(mesh.faces)):
            points,material,uv=mesh.faces[face]
            pitched=[]
            for x,y,z in points:
                dx,dy,dz=x-tip[0],y-tip[1],z-tip[2]
                d=dx*ax+dy*ay
                e=-dx*ay+dy*ax
                f=d*math.cos(tilt)-dz*math.sin(tilt)
                pitched.append((tip[0]+ax*f-ay*e,tip[1]+ay*f+ax*e,tip[2]+d*math.sin(tilt)+dz*math.cos(tilt)))
            mesh.faces[face]=(pitched,material,uv)
        normal = (0.625*ax,0.625*ay,0.781)
        back = tuple(a-0.049*b for a,b in zip(tip,normal))
        _rod(mesh,back,tip,radius*0.59,mats["leaf1"],12)
        for j in range(10):
            t=0.09+j*0.083
            attach=tuple(a+(b-a)*t for a,b in zip(root,tip))
            az=(j*2.40+index*2.1)*(-1 if mirrored else 1)
            length=0.32-0.094*t
            dx,dy=math.cos(az),math.sin(az)
            x,y,z=attach
            mid=(x+0.5*length*dx,y+0.5*length*dy,z+0.044)
            end=(x+length*dx,y+length*dy,z-0.082)
            width=0.071
            ring=[attach,(mid[0]-width*dy,mid[1]+width*dx,mid[2]),end,(mid[0]+width*dy,mid[1]-width*dx,mid[2])]
            for k in range(4):
                for depth,l,h in ((0.012,k,(k+1)%4),(-0.009,(k+1)%4,k)):
                    mesh.face([ring[l],ring[h],(mid[0],mid[1],mid[2]+depth)],mats["leaf"+str((index+j)%2)])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or set(source_art).intersection(NAMES) != NAMES:
        raise ValueError("all 13 source variants are required")
    expected = {
        "CustomName": "Ro-Floriculture",
        "IsMoveAble": "",
        "BlocksPlacement": "",
    }
    if any(props.get(key) != value for key, value in expected.items()):
        raise ValueError(f"{name} metadata differs from the reviewed inventory")
    source = _canvas(image, values)
    mats = _materials(images, name, source)
    mesh = Mesh()
    if name.endswith(("24", "25")):
        _add_crate_stock(mesh, name, mats)
    elif name.endswith(("26",)):
        for key,rgb in (("gray",(61,56,54)),("blue",(93,186,195)),("tan",(191,159,101)),
                        ("pink",(104,48,64)),("bud",(192,147,68))):
            mats[key] = _solid(images,name+"_station_"+key,rgb)
        root = _screen_xy(37, 223, 0)
        _box(mesh, (root[0], root[1], 0), (0.48, 0.48, 0.66), mats["gray"])
        right = _screen_xy(96, 222, 0)
        _box(mesh, (right[0], right[1], 0), (0.45, 0.44, 0.64), mats["gray"])
        tray = (root[0] - 0.072, root[1] - 0.058)
        _box(mesh, (tray[0], tray[1], 0.66), (0.31, 0.27, 0.045), mats["black"])
        plant = (tray[0], tray[1])
        soil = (plant[0],plant[1],0.707)
        bark = _solid(images,name+"_bonsai_trunk",(97,64,44))
        for j in range(7):
            theta = j*2.399963
            height = 0.14+0.022*j
            reach = 0.13-0.014*j
            top = (soil[0]+reach*math.cos(theta),soil[1]+reach*math.sin(theta),soil[2]+height)
            _rod(mesh,soil,top,0.011,bark,5)
            mesh.ellipsoid(*top,0.072,0.060,0.027,mats["darkgreen"],7,2)
            for k in range(4):
                az = theta+k*1.57
                _leaf(mesh,top,0.070,0.024,az,mats["green"])
        # Two distinct blue liquid bottles and the lidded tool case are source-observed.
        for dx, dy, height in ((0.145, -0.145, 0.38), (0.145, -0.04, 0.34)):
            _bottle(
                mesh,
                (root[0] + dx, root[1] + dy),
                0.66,
                height,
                0.039,
                mats["blue"],
                mats["white"],
            )
        case = (right[0], right[1] + 0.008)
        case_color = _solid(images, name + "_case", (113,55,43))
        lid_color = _solid(images, name + "_case_lid", (138,72,53))
        _box(mesh, (case[0], case[1], 0.638), (0.414, 0.254, 0.153), case_color)
        _box(mesh, (case[0], case[1], 0.788), (0.428, 0.266, 0.051), lid_color)
        _rod(
            mesh,
            (case[0] - 0.20, case[1] + 0.131, 0.787),
            (case[0] + 0.20, case[1] + 0.131, 0.787),
            0.003,
            mats["darkgreen"],
            5,
        )
        for dx in (-0.053, 0.053):
            _box(
                mesh,
                (case[0] + dx, case[1], 0.836),
                (0.018, 0.034, 0.036),
                mats["metal"],
            )
        _box(mesh, (case[0], case[1], 0.865), (0.12, 0.022, 0.013), mats["white"])
        scissors = (root[0] + 0.051, root[1] + 0.128)
        _shears(mesh, scissors[:2], 0.656, mats["metal"], mats["pink"])
        planter = _screen_xy(65, 240, 0)
        _box(mesh, (planter[0], planter[1], 0), (0.33, 0.31, 0.36), mats["tan"])
        cx,cy,_ = planter
        _box(mesh,(cx,cy,0.356),(0.292,0.272,0.009),mats["soil"])
        for i in range(35):
            az = i*2.399963
            radius = 0.14*math.sqrt((i+0.5)/35)
            x,y = cx+radius*math.cos(az),cy+radius*math.sin(az)
            h = 0.35-0.13*(radius/0.14)**2+0.07*math.sin(az)
            tip = (x,y,0.36+h)
            _rod(mesh,(cx+0.5*(x-cx),cy+0.5*(y-cy),0.362),tip,0.004,mats["darkgreen"],3)
            for j in range(4):
                _leaf(mesh,(x,y,tip[2]-j*0.035),0.039,0.014,az+j*2.4,mats["green"])
            if i%3==0:
                mesh.ellipsoid(*tip,0.010,0.010,0.012,mats["bud"],4,2)
    elif name.endswith(("27", "28")):
        if name.endswith("27"):
            paper = Image.new("RGBA",(24,24))
            # Sample the broad uninterrupted kraft panel below the rear lid.
            for yy in range(24):
                for xx in range(24):
                    u,v = xx/23,yy/23
                    px,py = round(44+12*u),round(190+6*u+6*v)
                    paper.putpixel((xx,yy),source.getpixel((px,py))[:3]+(255,))
            images[mats["tan"]] = paper
            images[mats["terracotta"]] = Image.new("RGBA",(1,1),(142,85,56,255))
            images[mats["white"]] = Image.new("RGBA",(1,1),(204,204,195,255))
            mats["label"] = _solid(images,name+"_kraft_label",(174,159,118))
        if name.endswith("_28"):
            for label,rgb in (("pale_kraft",(198,168,117)),("brown_kraft",(150,121,81)),
                              ("charcoal",(59,55,54)),("lilac",(151,118,163))):
                mats[label] = _solid(images,name+"_"+label,rgb)
            for label,origin in (("charcoal",(71,73)),("pale_kraft",(10,83)),("brown_kraft",(23,54))):
                patch = source.crop((28+origin[0],139+origin[1],34+origin[0],145+origin[1])).convert("RGB")
                base = images[mats[label]].getpixel((0,0))[:3]
                tones = [sum(px)/3 for px in patch.getdata()]
                middle = sorted(tones)[len(tones)//2]
                tile = Image.new("RGBA",patch.size)
                limit = 3 if label == "brown_kraft" else 15
                tile.putdata([tuple(max(0,min(255,round(c+max(-limit,min(limit,t-middle))))) for c in base)+(255,) for t in tones])
                images[mats[label]] = tile
            for label,crop,base in (("terracotta",(33,92,46,99),(106,62,48)),
                                    ("pale_kraft",(6,80,14,90),(195,164,112))):
                patch = source.crop((28+crop[0],139+crop[1],28+crop[2],139+crop[3])).convert("RGB")
                light = [sum(px)/3 for px in patch.getdata()]
                middle = sorted(light)[len(light)//2]
                texture = Image.new("RGBA",patch.size)
                texture.putdata([tuple(max(0,min(255,round(c+max(-28,min(28,1.6*(v-middle)))))) for c in base)+(255,) for v in light])
                images[mats[label]] = texture
        _add_boxed_supplies(mesh, name, mats)
    elif name.endswith(("29", "30")):
        for key,rgb in (("kraft",(151,119,79)),("bench_wood",(175,141,97)),
                        ("gray",(76,71,69)),("aqua",(103,189,201)),("shear_grip",(102,44,60))):
            mats[key] = _solid(images,name+"_"+key,rgb)
        sample = source.crop((91,185,98,188)).convert("RGB")
        base = (173,139,93)
        tones = [sum(px)/3 for px in sample.getdata()]
        median = sorted(tones)[len(tones)//2]
        timber = Image.new("RGBA",sample.size)
        timber.putdata([tuple(round(c+max(-14,min(14,v-median))) for c in base)+(255,) for v in tones])
        images[mats["bench_wood"]] = timber
        _add_florist_bench(mesh, name, mats)
    elif name.endswith(("56", "57", "58")):
        if name.endswith(("_56","_58")):
            colors = ((107,76,84),(137,103,110),(158,122,130)) if name.endswith("_56") else ((134,75,90),(169,98,117),(191,124,141))
            for i,c in enumerate(colors):
                mats["petal"+str(i)] = _solid(images,name+"_heather_"+str(i),c)
            mats["bark"] = _solid(images,name+"_woody_stems",(83,61,53))
        if name.endswith("_57"):
            mats["indigo0"]=_solid(images,name+"_violet_leaf",(79,80,112))
            mats["indigo1"]=_solid(images,name+"_indigo_leaf",(99,99,133))
        _pot_plant_group(mesh, name, mats)
    else:
        for label,rgb in (("stem",(113,125,55)),("leaf0",(131,139,65)),("leaf1",(101,115,52)),
                          ("petals",(216,184,66)),("disk",(134,72,34))):
            mats[label]=_solid(images,name+"_"+label,rgb)
        glaze = Image.new("RGBA",(32,24))
        for y in range(24):
            for x in range(32):
                shine = 0.81 + 0.16*math.cos(math.tau*x/32) + 0.18*math.exp(-((x-6)/2.4)**2-((y-15)/8)**2)
                glaze.putpixel((x,y),tuple(round(c*shine) for c in (207,204,201))+(255,))
        images[mats["white"]]=glaze
        _sunflower_movedisplay(mesh, name, mats)
    _apply_finishes(mesh, source, mats, images, name)
    return (
        mesh,
        "Estate floriculture display with independently modeled finite containers, source-visible contents, plant structures and supports",
    )
