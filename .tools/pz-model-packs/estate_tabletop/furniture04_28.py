"""Four source-faithful orientations of the Ro-Miku bathroom counter items."""

import math

from PIL import Image, ImageDraw

from model_geometry import Mesh

PREFIX = "estate_mdphp_dec_"
NAMES = {f"robin_furniture04_{i}" for i in range(28, 32)}
CANVAS = (128, 256)
SURFACE_Z = 70 / 78.383666
ROTATIONS = {
    "robin_furniture04_28": 180,
    "robin_furniture04_29": 0,
    "robin_furniture04_30": 0,
    "robin_furniture04_31": 180,
}
# Anchor pixels identify the same physical point on all four source sprites.
PLACEMENTS = {
    "robin_furniture04_28": (
        (41, 15),
        (46, 27),
        (38, 30),
        (12, 38),
        (16, 33),
        (29, 41),
        (62, 26),
    ),
    "robin_furniture04_29": (
        (31, 15),
        (26, 27),
        (34, 30),
        (60, 38),
        (56, 33),
        (43, 41),
        (10, 26),
    ),
    "robin_furniture04_30": (
        (31, 46),
        (28, 25),
        (20, 29),
        (56, 42),
        (61, 36),
        (8, 44),
        (45, 26),
    ),
    "robin_furniture04_31": (
        (41, 46),
        (44, 25),
        (52, 29),
        (16, 42),
        (11, 36),
        (64, 44),
        (27, 26),
    ),
}
K = 78.383666


def _full(values, crop):
    result = Image.new("RGBA", (values[6], values[7]))
    result.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return result


def _pixels(source_art, sprite, box, size, fallback):
    values, crop = source_art[sprite]
    sample = _full(values, crop).crop(box).resize(size, Image.Resampling.NEAREST)
    out = Image.new("RGBA", sample.size)
    src, dst = sample.load(), out.load()
    for y in range(sample.height):
        for x in range(sample.width):
            color = src[x, y]
            dst[x, y] = (color[:3] if color[3] >= 160 else fallback) + (255,)
    return out


def _make_materials(source_art, images):
    source = "robin_furniture04_29"
    recipes = {
        "towel": ((61, 121, 69, 126), (32, 32), (224, 220, 208)),
        "towel_end": ((78, 131, 87, 144), (32, 32), (197, 193, 183)),
        "soap": ((92, 141, 112, 159), (32, 24), (222, 207, 196)),
        "red_label": ((62, 131, 69, 149), (16, 32), (221, 215, 204)),
        "teal_label": ((70, 134, 76, 151), (16, 32), (221, 215, 204)),
        "package_side": ((61, 129, 67, 132), (16, 32), (215, 214, 206)),
        "jar": ((77, 159, 87, 163), (24, 24), (221, 216, 201)),
        "lid": ((77, 150, 86, 155), (24, 16), (192, 154, 82)),
        "brush_blue": ((45, 117, 50, 125), (16, 16), (94, 161, 168)),
        "brush_wood": ((50, 120, 54, 133), (16, 24), (177, 113, 62)),
        "cup_handle": ((83, 142, 86, 145), (16, 16), (91, 103, 122)),
    }
    for name, (crop, size, fallback) in recipes.items():
        key = PREFIX + name
        if key not in images:
            texture_source = "robin_furniture04_28" if name == "cup_handle" else source
            images[key] = _pixels(source_art, texture_source, crop, size, fallback)

    cup_key = PREFIX + "cup"
    if cup_key not in images:
        sampled = _pixels(
            source_art, source, (42, 145, 58, 164), (32, 20), (218, 205, 197)
        )
        pixels = sampled.load()
        palette = [
            pixels[x, y][:3]
            for y in range(sampled.height)
            for x in range(sampled.width)
        ]
        base = tuple(
            sorted(channel[i] for channel in palette)[len(palette) // 2]
            for i in range(3)
        )
        art = Image.new("RGBA", sampled.size, base + (255,))
        draw = ImageDraw.Draw(art)
        pink = min(
            palette, key=lambda c: abs(c[0] - 174) + abs(c[1] - 64) + abs(c[2] - 129)
        )
        for cx, cy in ((2, 15), (10, 13), (18, 15), (26, 13)):
            for ox, oy in ((0, -3), (2, -1), (2, 1), (0, 3), (-2, 1), (-2, -1)):
                draw.ellipse(
                    (cx + ox - 1, cy + oy - 1, cx + ox + 1, cy + oy + 1),
                    fill=pink + (255,),
                )
        images[cup_key] = art
    return {name: PREFIX + name for name in (*recipes, "cup")}


def _face(mesh, points, material, uv=None):
    mesh.face(points, material, uv)


def _box(mesh, bounds, z0, z1, faces):
    x0, x1, y0, y1 = bounds
    if min(x1 - x0, y1 - y0, z1 - z0) <= 0:
        raise ValueError("Non-positive item dimensions")
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, mat, uv in (
        ((a, d, c, b), faces["bottom"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        ((e, f, g, h), faces["top"], ((0, 0), (1, 0), (1, 1), (0, 1))),
        ((a, b, f, e), faces["front"], ((0, 0), (1, 0), (1, 1), (0, 1))),
        ((d, h, g, c), faces["back"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        ((a, e, h, d), faces["left"], ((0, 0), (0, 1), (1, 1), (1, 0))),
        ((b, c, g, f), faces["right"], ((0, 0), (0, 1), (1, 1), (1, 0))),
    ):
        _face(mesh, points, mat, uv)


def _cylinder_z(mesh, x, y, z0, z1, radius, sides, side_mat, cap_mat=None):
    cap_mat = cap_mat or side_mat
    lower = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    upper = [(px, py, z1) for px, py, _ in lower]
    for i in range(sides):
        j = (i + 1) % sides
        uv = ((i / sides, 0), (j / sides, 0), (j / sides, 1), (i / sides, 1))
        _face(mesh, (lower[i], lower[j], upper[j], upper[i]), side_mat, uv)
    bottom_uv = [
        (
            0.5 + 0.5 * math.cos(i * math.tau / sides),
            0.5 + 0.5 * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    _face(mesh, list(reversed(lower)), cap_mat, list(reversed(bottom_uv)))
    _face(mesh, upper, cap_mat, bottom_uv)


def _rolled_towel(x, y, zc, length, radius, materials):
    mesh = Mesh()
    x0, x1 = x - length / 2, x + length / 2
    rings = (
        (x0, radius * 0.70),
        (x0 + 0.025, radius),
        (x1 - 0.025, radius),
        (x1, radius * 0.70),
    )
    sections = 16
    vertices = [
        [
            (
                xx,
                y + rr * math.cos(i * math.tau / sections),
                zc + rr * math.sin(i * math.tau / sections),
            )
            for i in range(sections)
        ]
        for xx, rr in rings
    ]
    for r in range(len(vertices) - 1):
        for i in range(sections):
            j = (i + 1) % sections
            uv = (
                (i / sections, r / (len(vertices) - 1)),
                ((i + 1) / sections, r / (len(vertices) - 1)),
                ((i + 1) / sections, (r + 1) / (len(vertices) - 1)),
                (i / sections, (r + 1) / (len(vertices) - 1)),
            )
            _face(
                mesh,
                (
                    vertices[r][i],
                    vertices[r][j],
                    vertices[r + 1][j],
                    vertices[r + 1][i],
                ),
                materials["towel"],
                uv,
            )
    first_uv = [
        (
            0.5 + 0.5 * math.cos(i * math.tau / sections),
            0.5 + 0.5 * math.sin(i * math.tau / sections),
        )
        for i in range(sections)
    ]
    _face(
        mesh,
        list(reversed(vertices[0])),
        materials["towel_end"],
        list(reversed(first_uv)),
    )
    _face(mesh, vertices[-1], materials["towel_end"], first_uv)
    mesh.smooth({materials["towel"]})
    return mesh


def _cup(x, y, z, materials):
    mesh = Mesh()
    sides = 16
    rings = (
        (z, 0.057),
        (z + 0.020, 0.066),
        (z + 0.112, 0.076),
        (z + 0.112, 0.055),
        (z + 0.032, 0.045),
    )
    vertices = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                rz,
            )
            for i in range(sides)
        ]
        for rz, r in rings
    ]
    for band in range(2):
        for i in range(sides):
            j = (i + 1) % sides
            uv = (
                (i / sides, band / 2),
                ((i + 1) / sides, band / 2),
                ((i + 1) / sides, (band + 1) / 2),
                (i / sides, (band + 1) / 2),
            )
            _face(
                mesh,
                (
                    vertices[band][i],
                    vertices[band][j],
                    vertices[band + 1][j],
                    vertices[band + 1][i],
                ),
                materials["cup"],
                uv,
            )
    for i in range(sides):
        j = (i + 1) % sides
        uv = (
            (i / sides, 1),
            ((i + 1) / sides, 1),
            ((i + 1) / sides, 0),
            (i / sides, 0),
        )
        _face(
            mesh,
            (vertices[2][i], vertices[2][j], vertices[3][j], vertices[3][i]),
            materials["cup"],
            uv,
        )
    for i in range(sides):
        j = (i + 1) % sides
        uv = (
            (i / sides, 0),
            ((i + 1) / sides, 0),
            ((i + 1) / sides, 1),
            (i / sides, 1),
        )
        _face(
            mesh,
            (vertices[3][i], vertices[3][j], vertices[4][j], vertices[4][i]),
            materials["cup"] + "_inside",
            uv,
        )
    bottom_uv = [
        (
            0.5 + 0.5 * math.cos(i * math.tau / sides),
            0.5 + 0.5 * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    _face(
        mesh,
        list(reversed(vertices[0])),
        materials["cup"] + "_bottom",
        list(reversed(bottom_uv)),
    )
    _face(mesh, vertices[4], materials["cup"] + "_inside", bottom_uv)
    mesh.smooth({materials["cup"], materials["cup"] + "_inside"})
    return mesh


def _cosmetic_tube(x, y, z, height, label, mats):
    mesh = Mesh()
    sections = (
        (0, 0.030, 0.020),
        (0.044, 0.031, 0.021),
        (height * 0.34, 0.042, 0.020),
        (height * 0.83, 0.047, 0.019),
        (height, 0.043, 0.010),
    )
    rings = [
        [
            (
                x + wx * math.cos(i * math.tau / 10),
                y + wy * math.sin(i * math.tau / 10),
                z + h,
            )
            for i in range(10)
        ]
        for h, wx, wy in sections
    ]
    finish = mats["package_side"]
    mesh.face(rings[0][::-1], finish)
    for band,(lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(10):
            j = (i + 1) % 10
            points=[lower[i], lower[j], upper[j], upper[i]]
            middle=math.sin((i+0.5)*math.tau/10)
            if band in (1,2) and abs(middle)>.55:
                uv=[(.5+(p[0]-x)/.1,(height-p[2]+z)/height) for p in points]
                mesh.face(points,mats[label],uv)
            else:
                mesh.face(points,finish)
    mesh.face(rings[-1], finish)
    return mesh


def _components(materials):
    z = SURFACE_Z
    groups = []
    towels = _rolled_towel(0, -0.055, z + 0.077, 0.312, 0.077, materials)
    towels.add(_rolled_towel(-0.027, 0.092, z + 0.072, 0.286, 0.072, materials))
    groups.append((towels, (0, -0.01, z + 0.137)))
    for height, label in ((0.374, "red_label"), (0.323, "teal_label")):
        groups.append(
            (
                _cosmetic_tube(0, 0, z, height, label, materials),
                (0, 0, z + height * 0.50),
            )
        )

    # Two wrapped bars of soap sit separately on the surface.
    for x, y in ((0.010, -0.580), (0.150, -0.580)):
        bar = Mesh()
        faces = {
            side: materials["soap_edge"]
            for side in ("bottom", "top", "front", "back", "left", "right")
        }
        faces["top"] = materials["soap"]
        _box(bar, (x - 0.068, x + 0.068, y - 0.050, y + 0.050), z, z + 0.040, faces)
        groups.append((bar, (x, y, z + 0.027)))

    # A single cream jar with a tan lid and a visible printed band.
    jar = Mesh()
    _cylinder_z(
        jar, 0.080, -0.330, z, z + 0.130, 0.073, 16, materials["jar"], materials["jar"]
    )
    lid = Mesh()
    _cylinder_z(
        lid,
        0.080,
        -0.330,
        z + 0.130,
        z + 0.170,
        0.078,
        16,
        materials["lid"],
        materials["lid"],
    )
    jar.add(lid)
    groups.append((jar, (0.080, -0.330, z + 0.085)))

    # A hollow flowered cup holds two toothbrushes; each handle intersects its cavity floor.
    cup_x, cup_y = -0.020, 0.220
    cup = _cup(cup_x, cup_y, z, materials)
    handle = Mesh()
    handle.torus(0, 0, 0, 0.028, 0.006, materials["cup_handle"], sides=12, rings=4)
    for points, material, uv in handle.faces:
        loop = [
            (cup_x + 0.087 + tx, cup_y + tz, z + 0.066 - ty) for tx, ty, tz in points
        ]
        cup.face(
            loop,
            material,
            uv,
        )
    cup.smooth({materials["cup_handle"]})
    for index, (dx, dy, color, head) in enumerate(
        (
            (-0.018, -0.006, "brush_wood", "brush_blue"),
            (0.018, 0.010, "brush_blue", "brush_blue"),
        )
    ):
        brush = Mesh()
        low = (cup_x + dx, cup_y + dy, z + 0.032)
        high = (
            cup_x + dx + (-0.025 if index == 0 else 0.020),
            cup_y + dy + 0.012,
            z + 0.365,
        )
        brush.segment(low, high, 0.008, materials[color], sides=8)
        hx, hy, hz = high
        h = Mesh()
        faces = {
            side: materials[head]
            for side in ("bottom", "top", "front", "back", "left", "right")
        }
        _box(
            h,
            (hx - 0.012, hx + 0.012, hy - 0.018, hy + 0.018),
            hz - 0.012,
            hz + 0.022,
            faces,
        )
        cup.add(brush)
        cup.add(h)
    groups.append((cup, (cup_x, cup_y, z + 0.091)))
    return groups


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or name not in source_art or tuple(values[-2:]) != CANVAS:
        raise ValueError("All exact restored MD-PHP source canvases are required")
    if props.get("Facing") not in {"S", "E", "W", "N"} or props.get("Surface") != "34":
        raise ValueError("Unexpected MD-PHP orientation or support metadata")
    if "IsTableTop" not in props or "IsSurfaceOffset" not in props:
        raise ValueError("MD-PHP tabletop offset flags must remain present")
    materials = _make_materials(source_art, images)
    for name_suffix, fallback in (
        ("cup_inside", (197, 183, 172)),
        ("cup_bottom", (197, 183, 172)),
        ("soap_edge", (211, 193, 182)),
    ):
        key = PREFIX + name_suffix
        if key not in images:
            images[key] = Image.new("RGBA", (16, 16), fallback + (255,))
        materials[name_suffix] = key
    result = Mesh()
    angle = ROTATIONS[name]
    radians = math.radians(angle)
    cosine, sine = math.cos(radians), math.sin(radians)
    offsets = {
        "robin_furniture04_28": {0: (0, .032)},
        "robin_furniture04_29": {4: (-.036, 0)},
        "robin_furniture04_30": {0: (-.065, -.032), 5: (-.039, .046)},
        "robin_furniture04_31": {0: (0, -.045), 4: (-.014, 0)},
    }
    for index, ((part, (x, y, z)), (u, v)) in enumerate(zip(_components(materials), PLACEMENTS[name])):
        dx = (u + values[4] - 64) / 64
        dy = (v + values[5] - 224 + K * z) / 32
        world_x, world_y = (dx + dy) / 2, (dy - dx) / 2
        shift_x,shift_y=offsets[name].get(index,(0,0))
        result.add(
            part.transformed(
                angle,
                dx=world_x + shift_x - (x * cosine - y * sine),
                dy=world_y + shift_y - (x * sine + y * cosine),
            )
        )
    result = result.transformed(dz=-2.4494896 / 96)
    return (
        result,
        "Supported tabletop bundle of two rolled towels, two soap bars, lidded cream jar, two labeled toiletry tubes, flower cup and two toothbrushes",
    )
