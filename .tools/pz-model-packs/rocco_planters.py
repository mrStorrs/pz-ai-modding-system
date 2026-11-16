"""Reference-shaped containers and source-leaf canopies for Rocco planters."""

import math
import random
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect, superellipse
from source_foliage import make as foliage, subtract_container
from authored_models import project_front
from rocco_planter_clutter import make as discarded_contents, leaf_bed
from rocco_leaf_plants import make as leaf_plant
from rocco_stem_plants import make as stem_plant


def wood_texture(images, key, base=(132, 94, 49)):
    if images[key].size == (96, 128):
        return
    texture = Image.new("RGBA", (96, 128))
    rng = random.Random(974)
    for y in range(128):
        for x in range(96):
            stave = x // 8
            grain = 8 * math.sin(x * 2.4 + math.sin(y * 0.045) * 0.8) + rng.uniform(
                -3, 3
            )
            seam = -35 if x % 8 == 0 else 0
            brightness = grain + seam + (stave % 3 - 1) * 7
            texture.putpixel(
                (x, y),
                tuple(max(0, min(255, round(c + brightness))) for c in base) + (255,),
            )
    images[key] = texture


def pot(body, radius, height, style="wood", rim=None):
    m = Mesh()
    n = 12
    rim = rim or body
    r0 = radius * (
        0.83
        if style in ("wood", "plainwood")
        else 0.85 if style == "metal" else 0.78 if style == "plastic" else 0.70
    )
    rm = radius * (1.03 if style == "wood" else 0.98)
    rt = radius * 0.96
    rings = []
    for r, z in ((r0, 0.01), (rm, height * 0.55), (rt, height)):
        rings.append(
            [
                (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
                for i in range(n)
            ]
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [lower[i], lower[j], upper[j], upper[i]],
                body,
                [
                    (i / n, 1 - lower[i][2] / height),
                    ((i + 1) / n, 1 - lower[j][2] / height),
                    ((i + 1) / n, 1 - upper[j][2] / height),
                    (i / n, 1 - upper[i][2] / height),
                ],
            )
    m.face(rings[0][::-1], body)
    inner = [(x * 0.86, y * 0.86, z) for x, y, z in rings[-1]]
    floor = [(x, y, z - 0.045) for x, y, z in inner]
    connect(m, rings[-1], inner, rim)
    connect(m, floor, inner, rim, False)
    m.face(floor, "soil")
    if style == "wood":
        for z, r in ((0.05, r0 * 1.05), (height - 0.035, rt)):
            m.torus(0, 0, z, r, 0.006, "darkmetal", 12, 4)
    if style == "plastic":
        m.torus(0, 0, height - 0.008, rt, 0.008, body, 12, 4)
    return m


def wooden_box(wood, edge, broken=False, lining=None):
    m = Mesh()
    h = 0.80
    m.box(-0.42, 0.42, -0.42, 0.42, 0.015, 0.065, wood)
    for axis in (0, 1):
        for sign in (-1, 1):
            for i in range(7):
                if broken and sign == 1 and i in (2, 3, 5):
                    continue
                x = -0.39 + i * 0.112
                a = (x, -0.42, 0.065)
                b = (x + 0.104, -0.38, h - 0.04)
                part = Mesh()
                part.box(a[0], b[0], a[1], b[1], a[2], b[2], wood)
                m.add(part.transformed(axis * 90 + (180 if sign == 1 else 0)))
    for x in (-0.40, 0.40):
        for y in (-0.40, 0.40):
            m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.045, h, edge)
    for z in (0.04, h - 0.045):
        for y in (-0.42, 0.42):
            m.box(-0.45, 0.45, y - 0.025, y + 0.025, z, z + 0.045, edge)
        for x in (-0.42, 0.42):
            m.box(x - 0.025, x + 0.025, -0.395, 0.395, z, z + 0.045, edge)
    if lining:
        for y in (-0.385, 0.385):
            m.box(-0.38, 0.38, y - 0.008, y + 0.008, 0.07, h - 0.015, lining)
        for x in (-0.385, 0.385):
            m.box(x - 0.008, x + 0.008, -0.38, 0.38, 0.07, h - 0.015, lining)
        m.box(-0.38, 0.38, -0.38, 0.38, 0.066, 0.071, lining)
        for angle in (0, 90, 180, 270):
            part = Mesh()
            for j in range(12):
                a = -0.46 + j * 0.92 / 12
                b = a + 0.92 / 12
                points = [
                    (a, 0.38, h + 0.012),
                    (b, 0.38, h + 0.012),
                    (b, 0.47, h + 0.012),
                    (a, 0.47, h + 0.012),
                ]
                part.face(points, lining)
                points = [
                    (a, 0.47, h + 0.012),
                    (b, 0.47, h + 0.012),
                    (b, 0.475, h - 0.07 - 0.018 * math.cos(j)),
                    (a, 0.475, h - 0.07 - 0.018 * math.cos(j + 1)),
                ]
                for tri in (
                    (points[0], points[1], points[2]),
                    (points[0], points[2], points[3]),
                ):
                    part.face(tri, lining)
                    part.face(tri[::-1], lining)
            m.add(part.transformed(angle))
    elif not broken:
        m.box(-0.38, 0.38, -0.38, 0.38, 0.755, 0.765, "soil")
    if broken:
        for x in (-0.25, 0.12, 0.29):
            m.segment((x, 0.45, 0.02), (x - 0.10, 0.36, 0.53), 0.028, wood, 4)
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat == wood:
            axis = (
                0
                if max(p[0] for p in ps) - min(p[0] for p in ps)
                > max(p[1] for p in ps) - min(p[1] for p in ps)
                else 1
            )
            a = min(p[axis] for p in ps)
            b = max(p[axis] for p in ps)
            if b > a:
                m.faces[i] = (
                    ps,
                    mat,
                    [
                        ((i % 12 + (p[axis] - a) / (b - a)) / 12, 1 - p[2] / h)
                        for p in ps
                    ],
                )
    return m


def cloth(mesh, z=0.86, partial=False, color="white"):
    rng = random.Random(321)
    if not partial:

        def point(ix, iy):
            return (
                -0.46 + ix * 0.92 / 12,
                -0.46 + iy * 0.92 / 6,
                z
                + 0.026 * math.sin(ix * 2.1 + iy * 0.7)
                - 0.025 * math.sin(ix * math.pi / 12) * math.sin(iy * math.pi / 6),
            )

        for ix in range(12):
            for iy in range(6):
                a, b, c, d = (
                    point(ix, iy),
                    point(ix + 1, iy),
                    point(ix + 1, iy + 1),
                    point(ix, iy + 1),
                )
                mesh.face((a, b, c), color)
                mesh.face((a, c, d), color)
    for side in (0, 1, 2, 3) if not partial else (0, 1):
        part = Mesh()
        for i in range(8):
            a = -0.46 + i * 0.115
            b = a + 0.115
            bottom = z - 0.38 - rng.random() * 0.12
            nextbottom = z - 0.38 - rng.random() * 0.12
            fold = 0.035 if i % 2 else -0.025
            left = (
                (a, 0.46, z),
                (a, 0.47 + fold, z - 0.20),
                (a, 0.47 + fold * 0.6, bottom),
            )
            right = (
                (b, 0.46, z),
                (b, 0.47 - fold, z - 0.20),
                (b, 0.47 - fold * 0.6, nextbottom),
            )
            for j in range(2):
                points = (left[j], left[j + 1], right[j + 1], right[j])
                for tri in (
                    (points[0], points[1], points[2]),
                    (points[0], points[2], points[3]),
                ):
                    part.face(tri, color)
                    part.face(tri[::-1], color)
        mesh.add(part.transformed(side * 90))


def metal_tub(steel):
    m = Mesh()
    bottom = superellipse(0.43, 0.25, 0.02, power=0.36)
    top = superellipse(0.50, 0.29, 0.62, power=0.36)
    inner = superellipse(0.47, 0.26, 0.62, power=0.36)
    floor = superellipse(0.43, 0.23, 0.10, power=0.36)
    connect(m, bottom, top, steel)
    connect(m, top, inner, steel)
    connect(m, floor, inner, steel, False)
    m.face(bottom[::-1], steel)
    m.face(floor, "soil")
    for x in (-0.16, 0.16):
        m.box(x - 0.11, x + 0.11, 0.286, 0.294, 0.14, 0.48, steel)
        for z in (0.19, 0.25, 0.31, 0.37, 0.43):
            m.box(x - 0.095, x + 0.095, 0.295, 0.299, z, z + 0.009, "darkmetal")
    return m


def metal_cover(mesh):
    for j in range(8):
        y = -0.28 + j * 0.07
        end = y + 0.07
        points = [
            (0.30, y, 0.66),
            (0.50, y, 0.66),
            (0.50, end, 0.66),
            (0.30, end, 0.66),
        ]
        mesh.face(points, "white")
        points = [
            (0.50, y, 0.66),
            (0.51, y, 0.36 + 0.025 * math.sin(j)),
            (0.51, end, 0.36 + 0.025 * math.sin(j + 1)),
            (0.50, end, 0.66),
        ]
        for tri in (
            (points[0], points[1], points[2]),
            (points[0], points[2], points[3]),
        ):
            mesh.face(tri, "white")
            mesh.face(tri[::-1], "white")
    for y in (-0.15, 0, 0.15):
        mesh.ellipsoid(0.38, y, 0.69, 0.025, 0.055, 0.022, "darkwood", 8, 3)


def garden_glaze(images, key, base, ink, net=False):
    image = Image.new("RGBA", (256, 64), base + (255,))
    draw = ImageDraw.Draw(image)
    if net:
        for x in range(-64, 320, 16):
            draw.line([(x, 0), (x + 64, 64)], fill=ink + (255,), width=2)
            draw.line([(x, 0), (x - 64, 64)], fill=ink + (255,), width=2)
    else:
        for row, y in enumerate((10, 32, 54)):
            for x in range(-12 + 12 * (row % 2), 270, 24):
                draw.line(
                    [(x - 10, y), (x, y - 9), (x + 10, y), (x, y + 9), (x - 10, y)],
                    fill=ink + (255,),
                    width=1,
                )
                for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                    draw.ellipse(
                        (x + dx - 2, y + dy - 2, x + dx + 2, y + dy + 2),
                        outline=ink + (255,),
                        width=1,
                    )
    images[key] = image
    return key


def project_pot(mesh, name, values, image, images):
    exterior = Mesh()
    remaining = []
    for face in mesh.faces:
        ps, mat, uv = face
        a = [ps[1][k] - ps[0][k] for k in range(3)]
        b = [ps[2][k] - ps[0][k] for k in range(3)]
        nx, ny, nz = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        cx, cy = sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps)
        if nx * cx + ny * cy > 1e-7 and abs(nz) < math.hypot(nx, ny):
            exterior.faces.append(face)
        else:
            remaining.append(face)
    fallback = images[exterior.faces[0][1]] if exterior.faces else None
    project_front(exterior, name, values, image)
    projected = [uv for ps, mat, uv in exterior.faces if mat == name]
    if projected:
        w, h = image.size
        uvs = [p for uv in projected for p in uv]
        x0 = max(0, math.floor(min(u for u, v in uvs) * (w - 1)))
        y0 = max(0, math.floor(min(v for u, v in uvs) * (h - 1)))
        x1 = min(w, math.ceil(max(u for u, v in uvs) * (w - 1)) + 1)
        y1 = min(h, math.ceil(max(v for u, v in uvs) * (h - 1)) + 1)
        key = name + "_pot_surface"
        # Preserve fine motifs without packing unused pixels from the plant canopy.
        cropped = image.crop((x0, y0, x1, y1))
        surface = fallback.resize(cropped.size).copy()
        surface.alpha_composite(cropped)
        images[key] = surface
        exterior.faces = [
            (
                (
                    ps,
                    key,
                    [
                        (
                            (u * (w - 1) - x0) / max(1, x1 - x0 - 1),
                            (v * (h - 1) - y0) / max(1, y1 - y0 - 1),
                        )
                        for u, v in uv
                    ],
                )
                if mat == name
                else (ps, mat, uv)
            )
            for ps, mat, uv in exterior.faces
        ]
    mesh.faces = remaining + exterior.faces
    return mesh


def pot_canopy(values, image, index):
    # The upper rim can project above the modeled soil; remove it before leaf clustering.
    cx, cy, rx, ry = {
        21: (62, 180, 23, 10),
        22: (64, 195, 25, 10),
        23: (64, 196, 19, 8),
        25: (64, 186, 23, 9),
        27: (64, 190, 25, 10),
        28: (64, 193, 31, 14),
        30: (64, 195, 27, 11),
        33: (64, 198, 24, 10),
        38: (64, 198, 24, 10),
    }.get(index, (64, 198, 19, 8))
    cutout = image.copy()
    for y in range(image.height):
        for x in range(image.width):
            sx, sy = values[4] + x, values[5] + y
            if abs(sx - cx) > rx + 5 or sy < cy - ry:
                continue
            r, g, b, a = image.getpixel((x, y))
            green = g > r * 1.08 and g > b * 1.12 and g > 35
            if not green:
                cutout.putpixel((x, y), (0, 0, 0, 0))
    return cutout


def trough(mesh, props, metal=False):
    mesh.faces = [
        (
            [
                (x * (1.88 if metal else 2.1) + 0.5, y * (1 if metal else 0.82), z)
                for x, y, z in ps
            ],
            mat,
            uv,
        )
        for ps, mat, uv in mesh.faces
    ]
    return orient(mesh, props)


def planted_volume(mesh, custom, image, images):
    """Give dense crops a leafy body beneath their separately cut source leaves."""
    pixels = [
        p[:3]
        for p in image.getdata()
        if p[3] > 100 and p[1] > p[0] * 1.1 and p[1] > p[2] * 1.1
    ]
    if not pixels:
        return
    rng = random.Random(201)
    palette = sorted(pixels, key=lambda p: sum(p))
    texture = Image.new("RGBA", (128, 128), palette[len(palette) // 5] + (255,))
    draw = ImageDraw.Draw(texture)
    for j in range(650):
        x, y = rng.randrange(-8, 136), rng.randrange(-8, 136)
        a = rng.random() * math.tau
        length = rng.uniform(4, 9)
        width = length * 0.45
        dx, dy = math.cos(a) * length, math.sin(a) * length
        wx, wy = -math.sin(a) * width, math.cos(a) * width
        color = palette[rng.randrange(len(palette) // 4, len(palette) * 9 // 10)]
        draw.polygon(
            [(x - dx, y - dy), (x + wx, y + wy), (x + dx, y + dy), (x - wx, y - wy)],
            fill=color + (255,),
        )
        draw.line(
            [(x - dx * 0.7, y - dy * 0.7), (x + dx * 0.7, y + dy * 0.7)],
            fill=tuple(max(0, c - 15) for c in color) + (255,),
            width=1,
        )
    images["rocco_crop_" + custom] = texture
    mat = "rocco_crop_" + custom
    if custom == "Hedge":
        rings = [
            superellipse(0.42, 0.29, 0.81, power=0.32),
            superellipse(0.44, 0.30, 1.46, power=0.32),
            superellipse(0.39, 0.26, 1.66, power=0.40),
        ]
        for lower, upper in zip(rings, rings[1:]):
            connect(mesh, lower, upper, mat)
        mesh.face(rings[0][::-1], mat)
        mesh.face(rings[-1], mat)
    elif custom.lower() == "kale":
        for cx in (-0.28, 0, 0.28):
            mesh.segment((cx, 0, 0.76), (cx, 0, 0.83), 0.009, mat, 6)
            for leaf in range(9):
                angle = leaf * math.tau / 9
                dx, dy = math.cos(angle), math.sin(angle)
                rows = []
                for t, width in ((0, 0.012), (0.25, 0.065), (0.65, 0.055)):
                    r = 0.01 + 0.14 * t
                    x, y = cx + dx * r, dy * r
                    z = 0.82 + 0.16 * t
                    ripple = 0.014 * math.sin(leaf + t * 13)
                    rows.append(
                        [
                            (x - dy * width, y + dx * width, z + ripple),
                            (x, y, z + 0.015),
                            (x + dy * width, y - dx * width, z - ripple),
                        ]
                    )
                for j in range(2):
                    for side in (0, 1):
                        ps = [
                            rows[j][side],
                            rows[j + 1][side],
                            rows[j + 1][side + 1],
                            rows[j][side + 1],
                        ]
                        uv = [
                            (side / 2, j / 3),
                            (side / 2, (j + 1) / 3),
                            ((side + 1) / 2, (j + 1) / 3),
                            ((side + 1) / 2, j / 3),
                        ]
                        for ids in ((0, 1, 2), (0, 2, 3)):
                            p = [ps[k] for k in ids]
                            u = [uv[k] for k in ids]
                            mesh.face(p, mat, u)
                            mesh.face(p[::-1], mat, u[::-1])
                for side in (0, 1):
                    ps = [
                        rows[-1][side],
                        (cx + dx * 0.15, dy * 0.15, 0.98),
                        rows[-1][side + 1],
                    ]
                    mesh.face(ps, mat)
                    mesh.face(ps[::-1], mat)
    else:
        mesh.ellipsoid(0, 0, 0.92, 0.43, 0.29, 0.12, mat, 16, 5)


def dead_pea_trellis(mesh, images):
    leaf = material(images, "dead_pea_leaves", (153, 115, 59))
    for x in (-0.40, -0.14, 0.14, 0.40):
        mesh.segment((x, 0, 0.76), (x, 0.015, 1.65), 0.009, "lightwood", 6)
    for z in (0.94, 1.18, 1.42):
        mesh.segment((-0.44, 0, z), (0.44, 0, z), 0.007, "lightwood", 6)
    for x in (-0.34, -0.08, 0.20):
        for j in range(9):
            z = 0.81 + j * 0.075
            mesh.segment(
                (x + 0.025 * math.sin(j * 2), -0.025, z),
                (x + 0.025 * math.sin((j + 1) * 2), -0.025, z + 0.075),
                0.003,
                "darkwood",
                4,
            )
            root = (x + 0.025 * math.sin(j * 2), -0.025, z)
            side = -1 if j % 2 else 1
            tip = (root[0] + side * (0.065 + 0.015 * math.sin(j)), -0.035, z - 0.04)
            middle = (root[0] + side * 0.035, -0.015, z + 0.012)
            left = (middle[0], -0.044, z - 0.005)
            right = (middle[0], 0.012, z - 0.005)
            for ps in ((root, left, tip, middle), (root, middle, tip, right)):
                for tri in ((ps[0], ps[1], ps[2]), (ps[0], ps[2], ps[3])):
                    mesh.face(tri, leaf)
                    mesh.face(tri[::-1], leaf)


def planted_cutout(props, values, image, source_art):
    index = {("S", "0,0"): 2, ("S", "1,0"): 3, ("E", "0,1"): 0, ("E", "0,0"): 1}.get(
        (props.get("Facing"), props.get("SpriteGridPos"))
    )
    reference = (source_art or {}).get("Roccos_Tiles_Plants_01_" + str(index))
    if reference is None:
        return None
    return subtract_container(values, image, reference)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Roccos_Tiles" or not name.startswith(
        ("Roccos_Tiles_Plants_01_", "Roccos_Tiles_Plants_02_")
    ):
        return None
    index = int(name.rsplit("_", 1)[1])
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    m = Mesh()
    wood = material(images, "planter_staves", (111, 78, 40))
    edge = material(images, "planter_frame", (103, 74, 40))
    steel = material(images, "planter_steel", (140, 146, 139))
    terra = material(images, "planter_terracotta", (121, 66, 39))
    ceramic = material(images, "planter_white", (190, 191, 176))
    dark = material(images, "planter_liner", (42, 68, 43))
    if custom == "Tainted Water" and group != "Metal Planter":
        dark = material(images, "planter_garbage_liner", (67, 78, 83))
    if custom == "Broken" and "_Plants_01_" in name:
        wood = material(images, "broken_planter_staves", (107, 78, 43))
        edge = material(images, "broken_planter_frame", (85, 63, 35))
        wood_texture(images, wood, (107, 78, 43))
    else:
        wood_texture(images, wood)
    if "_Plants_01_" in name:
        metal = group == "Metal Planter"
        m = (
            metal_tub(steel)
            if metal
            else wooden_box(
                wood,
                edge,
                custom == "Broken",
                (
                    dark
                    if custom in ("Tainted Water", "Empty Container", "Water Container")
                    else None
                ),
            )
        )
        base = 0.57 if metal else 0.80
        if custom == "Broken":
            for x, y in ((-0.35, 0.47), (0.26, 0.47), (0.37, -0.29), (-0.15, 0.10)):
                m.ellipsoid(
                    x, y, 0.03 if y > 0.4 else 0.085, 0.09, 0.08, 0.025, "soil", 7, 3
                )
            images[name] = image
            return (
                project_front(trough(m, props), name, values, image),
                "Rocco reference broken planter",
            )
        if custom == "Coffin" and not metal:
            linen = material(images, "coffin_linen", (181, 178, 159))
            petals = material(images, "coffin_petals", (224, 225, 207))
            center = material(images, "coffin_flower_centers", (166, 171, 124))
            cloth(m, color=linen)
            m.box(-0.37, -0.345, -0.12, -0.085, 0.84, 1.45, wood)
            m.box(-0.48, -0.24, -0.125, -0.08, 1.22, 1.28, wood)
            rng = random.Random(69)
            for i in range(16):
                x, y = rng.uniform(-0.25, 0.25), rng.uniform(-0.24, 0.24)
                m.ellipsoid(x, y, 0.90, 0.040, 0.065, 0.025, "leaf", 6, 2)
                for petal in range(5):
                    a = petal * math.tau / 5
                    m.ellipsoid(
                        x + 0.040 * math.cos(a),
                        y + 0.040 * math.sin(a),
                        0.93,
                        0.032,
                        0.032,
                        0.020,
                        petals,
                        6,
                        2,
                    )
                m.ellipsoid(x, y, 0.952, 0.017, 0.022, 0.014, center, 8, 3)
            return trough(m, props), "Rocco reference flower-covered wooden coffin"
        if custom in ("Empty", "Empty Container"):
            return trough(m, props), "Rocco reference empty " + (
                "metal tub" if metal else "wood planter"
            )
        if custom == "Tainted Water" and not metal:
            discarded_contents(m, images, custom)
            return trough(m, props), "Rocco reference tarp-lined rubbish box"
        if custom == "Water Container" and not metal:
            water = material(images, "planter_water", (130, 155, 150))
            m.box(-0.37, 0.37, -0.37, 0.37, 0.68, 0.686, water)
            return trough(m, props), "Rocco reference lined water container"
        if custom == "Straw" or metal and custom == "Coffin":
            rng = random.Random(71)
            (
                m.face(superellipse(0.43, 0.23, 0.53, power=0.36), "soil")
                if metal
                else None
            )
            for i in range(55 if metal else 200):
                x, y = rng.uniform(-0.34, 0.34), rng.uniform(-0.25, 0.25)
                m.segment(
                    (x, y, base - 0.05),
                    (
                        x
                        + rng.uniform(
                            -0.13 if metal else -0.05, 0.13 if metal else 0.05
                        ),
                        y
                        + rng.uniform(
                            -0.13 if metal else -0.05, 0.13 if metal else 0.05
                        ),
                        base
                        + rng.uniform(0.08 if metal else 0.15, 0.32 if metal else 0.53),
                    ),
                    0.004,
                    "lightwood",
                    4,
                )
            if metal:
                for x, y, z in ((-0.34, -0.12, 0.28), (-0.20, -0.15, 0.20)):
                    bottle = Mesh()
                    bottle.frustum(x, y, base, 0.025, 0.025, z, "white", 8)
                    bottle.frustum(x, y, base + z, 0.012, 0.012, 0.04, "white", 8)
                    m.add(bottle)
                for x in (-0.24, 0.10, 0.32):
                    m.box(x - 0.04, x + 0.04, 0.04, 0.10, base, base + 0.025, "rust")
            world = trough(m, props, metal)
            if metal:
                world = project_front(world, name, values, image)
            return world, "Rocco reference dry planted " + (
                "wash tub" if metal else "straw box"
            )
        if metal:
            m.face(superellipse(0.45, 0.24, 0.56, power=0.36), "soil")
        if metal and custom == "Tainted Water":
            metal_cover(m)
        if metal and custom in ("Grass", "Flower", "Tainted Water"):
            leaf_bed(m, images, custom)
        if custom.lower() == "dying greenpeas":
            dead_pea_trellis(m, images)
            return (
                trough(m, props, metal),
                "Rocco reference dead pea vines and bamboo trellis",
            )
        if not metal and custom.lower() in ("hedge", "green bush", "kale"):
            planted_volume(m, custom, image, images)
        if custom == "Trash":
            discarded_contents(m, images, custom)
        flower = any(
            word in custom.lower()
            for word in (
                "flower",
                "rose",
                "avender",
                "comfrey",
                "watermelon",
                "soybean",
            )
        )
        world = trough(m, props, metal)
        if metal:
            world = project_front(world, name, values, image)
        cutout = (
            planted_cutout(props, values, image, source_art)
            if not metal and custom != "Trash"
            else None
        )
        leaf_image = cutout if cutout is not None else image
        if custom == "Hedge":
            world.add(
                foliage(
                    name,
                    values,
                    leaf_image,
                    images,
                    base,
                    roots=(),
                    flowers=False,
                    pre_masked=cutout is not None,
                    spacing=18,
                    plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
                )
            )
            return world, "Rocco reference solid trimmed hedge"
        leaves = foliage(
            name,
            values,
            leaf_image,
            images,
            base,
            roots=() if metal and custom == "Tainted Water" else ((0, 0),),
            flowers=flower,
            dry="dying" in custom.lower() or custom == "weed",
            plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
            pre_masked=cutout is not None,
            min_leaf_z=base - 0.04 if not metal and custom != "Trash" else None,
            axis_spread=0.26 if not metal else 0.06,
        )
        if not metal and "flowerbed" in custom.lower():
            for offset in (-0.13, 0.13):
                world.add(
                    leaves.transformed(dy=offset)
                    if props.get("Facing") in ("S", "N")
                    else leaves.transformed(dx=offset)
                )
        else:
            world.add(leaves)
        if custom == "Trash":
            for x, y in ((-0.2, 0.12), (0.17, -0.12)):
                world.frustum(x, y, 0.78, 0.035, 0.035, 0.08, "metal", 10)
        return world, "Rocco reference " + group + " " + custom
    if index < 5:
        if index == 2:
            stone = material(images, "square_planter_stone", (161, 152, 123))
            carving = material(images, "square_planter_carving", (130, 120, 92))
            m.box(-0.21, 0.21, -0.21, 0.21, 0, 0.035, stone)
            for y in (-0.20, 0.20):
                m.box(-0.21, 0.21, y - 0.02, y + 0.02, 0.035, 0.41, stone)
            for x in (-0.20, 0.20):
                m.box(x - 0.02, x + 0.02, -0.18, 0.18, 0.035, 0.41, stone)
            m.box(-0.18, 0.18, -0.18, 0.18, 0.33, 0.335, "soil")
            for angle in (0, 90, 180, 270):
                part = Mesh()
                part.torus(0, 0, 0, 0.065, 0.003, carving, 12, 4)
                for petal in range(5):
                    a = petal * math.tau / 5
                    part.torus(
                        0.025 * math.cos(a),
                        0.025 * math.sin(a),
                        0,
                        0.024,
                        0.0025,
                        carving,
                        8,
                        4,
                    )
                part.faces = [
                    ([(x, 0.222 + z, 0.22 + y) for x, y, z in ps][::-1], mat, uv[::-1])
                    for ps, mat, uv in part.faces
                ]
                m.add(part.transformed(angle))
            return m, "Rocco reference carved square garden pot"
        if index == 4:
            m = pot(steel, 0.22, 0.28, "metal")
            for sign in (-1, 1):
                for y in (-0.055, 0.055):
                    m.segment(
                        (sign * 0.21, y, 0.24), (sign * 0.31, y, 0.30), 0.009, steel, 6
                    )
                m.segment(
                    (sign * 0.31, -0.055, 0.30),
                    (sign * 0.31, 0.055, 0.30),
                    0.009,
                    steel,
                    6,
                )
            return (
                project_pot(m, name, values, image, images),
                "Rocco reference cooking-pot planter",
            )
        rgb, ink, h, r = (
            ((48, 85, 88), (182, 185, 165), 0.42, 0.22)
            if index == 0
            else (
                ((103, 78, 42), (192, 179, 135), 0.42, 0.22)
                if index == 1
                else ((157, 84, 38), (60, 91, 118), 0.30, 0.28)
            )
        )
        glaze = garden_glaze(images, name + "_glaze", rgb, ink, index == 3)
        m = pot(
            glaze, r, h, "ceramic", material(images, "garden_rim_" + str(index), rgb)
        )
        m = project_pot(m, name, values, image, images)
        return m, "Rocco reference decorated empty garden pot " + str(index)
    if 9 <= index <= 38:
        body, h, r, style = wood, 0.28, 0.16, "wood"
        rim = None
        if index in (20, 26, 29, 31):
            body, h, r, style = (
                material(images, "planter_charcoal", (83, 88, 75)),
                0.30,
                0.18,
                "plastic",
            )
        if index == 21:
            body, h, r, style = terra, 0.40, 0.20, "ceramic"
        if index in (22, 24, 27):
            body, h, r, style = (
                ceramic,
                0.38 if index == 22 else 0.34,
                0.20 if index == 22 else 0.17,
                "ceramic",
            )
        if index == 25:
            h, r = 0.30, 0.13
        if index in (23, 25):
            style = "plainwood"
        if index in (32, 34, 35, 36, 37):
            body, h, r, style = steel, 0.28, 0.22, "metal"
        if index in (30, 33, 38):
            colors = (
                ((157, 84, 38), (60, 91, 118))
                if index == 30
                else (
                    ((48, 85, 88), (182, 185, 165))
                    if index == 33
                    else ((83, 82, 70), (192, 190, 168))
                )
            )
            body = garden_glaze(images, name + "_glaze", *colors, net=index == 30)
            rim = material(images, name + "_plain_glaze", colors[0])
            style = "ceramic"
            h = 0.30 if index == 30 else 0.38
            r = 0.24 if index == 30 else 0.20
        if index == 28:
            m, _ = make(owner, "Roccos_Tiles_Plants_02_2", {}, values, image, images)
            h = 0.41
        else:
            m = pot(body, r, h, style, rim)
        if index in (30, 33, 38) or style == "metal":
            m = project_pot(m, name, values, image, images)
        if style == "metal":
            for sign in (-1, 1):
                m.segment(
                    (sign * 0.20, -0.06, h - 0.07),
                    (sign * 0.26, -0.06, h - 0.02),
                    0.008,
                    steel,
                    6,
                )
                m.segment(
                    (sign * 0.26, -0.06, h - 0.02),
                    (sign * 0.26, 0.06, h - 0.02),
                    0.008,
                    steel,
                    6,
                )
                m.segment(
                    (sign * 0.26, 0.06, h - 0.02),
                    (sign * 0.20, 0.06, h - 0.07),
                    0.008,
                    steel,
                    6,
                )
        if index in (24, 32, 34, 35):
            m.add(leaf_plant(index, h, images))
        elif index in (13, 16, 17):
            m.add(stem_plant(index, h, images))
        elif index in (36, 37):
            cap = material(
                images,
                "mushroom_brown" if index == 36 else "mushroom_ivory",
                (130, 99, 69) if index == 36 else (179, 177, 145),
            )
            for j, (x, y, z, radius) in enumerate(
                (
                    (-0.11, 0.04, 0.13, 0.062),
                    (0.04, -0.08, 0.26, 0.075),
                    (0.11, 0.07, 0.16, 0.060),
                    (-0.04, 0.11, 0.08, 0.052),
                    (-0.08, -0.10, 0.07, 0.050),
                    (0.09, -0.02, 0.07, 0.045),
                )
            ):
                m.frustum(x, y, h - 0.04, 0.012, 0.012, z, "paper", 8)
                m.ellipsoid(x, y, h + z - 0.04, radius, radius, 0.050, cap, 12, 4)
                if index == 37:
                    for dx, dy in ((0, 0), (0.025, 0.01), (-0.02, 0.02), (0, -0.02)):
                        m.ellipsoid(
                            x + dx,
                            y + dy,
                            h + z + 0.007,
                            0.008,
                            0.008,
                            0.004,
                            "darkwood",
                            6,
                            2,
                        )
        else:
            m.add(
                foliage(
                    name,
                    values,
                    pot_canopy(values, image, index),
                    images,
                    h,
                    stem=(
                        "darkwood"
                        if index in (9, 10, 14, 16, 17, 18, 21, 23, 27, 28, 35)
                        else "green"
                    ),
                    roots=(
                        tuple(
                            (x, y)
                            for x, y in ((-0.04, 0.02), (0.03, 0.03), (0.05, -0.03))
                        )
                        if index in (27, 31)
                        else ((0, 0),)
                    ),
                    dry=index in (14, 16, 17, 18, 23, 35),
                    white_flowers=index == 38,
                    spacing=props.get("_LeafSpacing", 8),
                    depth_spread=0.22,
                    min_leaf_z=h - 0.04,
                    dark_centers=index == 31,
                    stem_radius=0.020 if index == 28 else 0.007,
                )
            )
        return m, "Rocco reference potted source plant " + str(index)
    if 104 <= index <= 114:
        if index == 114:
            layout = [(0, 0, 0.20, 0.43, "white")]
        elif index == 112:
            layout = [
                (-0.12, 0.12, 0.20, 0.42, "white"),
                (0.28, -0.10, 0.12, 0.25, "wood"),
            ]
        elif index == 107:
            layout = [
                (-0.18, 0.28, 0.15, 0.35, "wood"),
                (0.10, -0.22, 0.13, 0.30, "wood"),
                (0.30, 0.30, 0.15, 0.30, "wood"),
            ]
        elif index == 110:
            layout = [
                (-0.20, 0.30, 0.18, 0.30, "plastic"),
                (0.12, -0.20, 0.18, 0.35, "white"),
                (0.30, 0.35, 0.18, 0.30, "plastic"),
            ]
        elif index == 106:
            layout = [
                (-0.20, -0.20, 0.18, 0.30, "plastic"),
                (-0.12, 0.30, 0.16, 0.28, "wood"),
                (0.30, -0.12, 0.20, 0.40, "terra"),
            ]
        elif index == 111:
            layout = [
                (0.30, -0.12, 0.17, 0.34, "white"),
                (-0.12, 0.30, 0.16, 0.28, "wood"),
                (0.30, 0.30, 0.20, 0.40, "terra"),
            ]
        elif index == 104:
            layout = [
                (-0.12, -0.12, 0.19, 0.40, "white"),
                (-0.12, 0.30, 0.16, 0.35, "wood"),
                (0.30, -0.12, 0.17, 0.35, "wood"),
            ]
        else:
            style = (
                "plastic"
                if index in (110, 113)
                else "plainwood" if index == 109 else "wood"
            )
            layout = [
                (-0.20, -0.20, 0.135, 0.45 if index in (105, 108) else 0.30, style),
                (-0.20, 0.20, 0.14, 0.33 if index in (105, 108) else 0.30, style),
                (
                    0.20,
                    -0.20,
                    0.18 if index == 110 else 0.14,
                    0.35 if index == 110 else 0.33 if index in (105, 108) else 0.30,
                    "white" if index == 110 else style,
                ),
                (0.20, 0.20, 0.13, 0.30, style),
            ]
        members = {
            104: (22, 16, 13),
            106: (20, 14, 21),
            107: (10, 11, 16),
            109: (25, 25, 25, 25),
            110: (31, 22, 20),
            111: (24, 12, 21),
            112: (27, 9),
            113: (31, 31, 31, 31),
            114: (22,),
        }.get(index)
        if members:
            if source_art is None:
                raise ValueError("Matching source plant art is required for " + name)
            sizes = {
                20: (0.18, 0.30),
                21: (0.20, 0.40),
                22: (0.20, 0.38),
                24: (0.17, 0.34),
                25: (0.13, 0.30),
                27: (0.17, 0.34),
                31: (0.18, 0.30),
            }
            for member, (x, y, r, h, style) in zip(members, layout):
                member_name = "Roccos_Tiles_Plants_02_" + str(member)
                member_values, member_image = source_art[member_name]
                plant, _ = make(
                    owner,
                    member_name,
                    {"_LeafSpacing": 12},
                    member_values,
                    member_image,
                    images,
                    source_art,
                )
                source_r, source_h = sizes.get(member, (0.16, 0.28))
                m.faces.extend(
                    (
                        [
                            (
                                px * r / source_r + x,
                                py * r / source_r + y,
                                pz * h / source_h,
                            )
                            for px, py, pz in ps
                        ],
                        mat,
                        uv,
                    )
                    for ps, mat, uv in plant.faces
                )
            return m, "Rocco reference assembled source pot arrangement " + str(index)
        grey = material(images, "planter_arrangement_charcoal", (83, 88, 75))
        for x, y, r, h, style in layout:
            body = (
                ceramic
                if style == "white"
                else terra if style == "terra" else grey if style == "plastic" else wood
            )
            m.add(
                pot(
                    body, r, h, "ceramic" if style in ("white", "terra") else style
                ).transformed(dx=x, dy=y)
            )
        if index == 108:
            root_specs = tuple(
                (x, y, h, h + 0.20, 0.35) for x, y, r, h, style in layout
            )
            m.add(
                foliage(
                    name,
                    values,
                    image,
                    images,
                    min(h for x, y, r, h, style in layout),
                    roots=tuple((x, y) for x, y, r, h, style in layout),
                    stem="darkwood",
                    flowers=True,
                    white_flowers=False,
                    spacing=8,
                    depth_spread=0.24,
                    min_leaf_z=min(h for x, y, r, h, style in layout) - 0.04,
                    root_specs=root_specs,
                    warm_regions=((75, 160, 125, 203),),
                )
            )
        return m, "Rocco reference source pot arrangement " + str(index)
    return None
