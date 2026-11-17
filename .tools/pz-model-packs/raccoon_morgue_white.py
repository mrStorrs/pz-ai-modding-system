"""Two-cell covered morgue trolley with closed draped cloth and real rolling frame."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from mesh_clip import partition
from raccoon_morgue_bag import fit_source, caster

NAMES = tuple("shisan_furniture_4_" + str(i) for i in (84, 85, 86, 87))
P = "morgue_white_cloth_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def textures(images, art):
    if P + "cloth" in images:
        return
    src = Image.new("RGBA", (256, 400))
    for i, n in enumerate(NAMES[:2]):
        v, im = art[n]
        src.alpha_composite(im, (64 * i + v[4], 32 * i + v[5]))
    clean = src.crop((100, 179, 107, 183))
    if clean.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Clean cloth crosses alpha")
    images[P + "cloth"] = Image.new("RGBA", (8, 8), (212, 208, 191, 255))
    images[P + "cloth_rear"] = Image.new("RGBA", (16, 16), (212, 208, 191, 255))
    crop = src.crop((75, 201, 90, 207))
    assert crop.getchannel("A").getextrema()[0] >= 240
    crop = (
        crop.convert("RGB").point(lambda v: min(255, round(v * 1.25))).convert("RGBA")
    )
    images[P + "tray"] = crop.resize((64, 32), Image.Resampling.BILINEAR)


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        a, b = [j for j in range(3) if ranges[j] > 1e-8]
        m.faces[i] = (
            ps,
            ma,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def wheel(m, x, y, metal, rubber, rust):
    caster(m, x, y, rubber, rust, metal)
    m.frustum(x, y, 0.248, 0.022, 0.022, 0.07, metal, 8)


def covered(m, material):
    nx, ny = 32, 20
    grid = []
    for i in range(nx + 1):
        x = -0.48 + 1.96 * i / nx
        row = []
        for j in range(ny + 1):
            y = -0.42 + 0.84 * j / ny
            shape = (
                0.17 * math.exp(-(((x + 0.17) / 0.24) ** 2) - (y / 0.17) ** 4)
                + 0.12 * math.exp(-(((x - 0.29) / 0.45) ** 2) - (y / 0.24) ** 4)
                + 0.10 * math.exp(-(((x - 0.99) / 0.24) ** 2) - (y / 0.18) ** 4)
            )
            z = (
                0.91
                + shape
                - 0.19 * (abs(y) / 0.42) ** 5
                - 0.10 * abs((x - 0.5) / 0.98) ** 10
                + 0.014 * math.sin(x * 18 + y * 12) * (abs(y) / 0.42)
            )
            row.append((x, y, z))
        grid.append(row)
    # Triangulated grid avoids nonplanar quad fan normals on the draped form.
    for i in range(nx):
        for j in range(ny):
            ps = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
            uv = [
                (i / nx, j / ny),
                ((i + 1) / nx, j / ny),
                ((i + 1) / nx, (j + 1) / ny),
                (i / nx, (j + 1) / ny),
            ]
            for ids in ((0, 1, 2), (0, 2, 3)):
                m.face([ps[k] for k in ids], material, [uv[k] for k in ids])
                m.face(
                    [(ps[k][0], ps[k][1], ps[k][2] - 0.008) for k in ids[::-1]],
                    material,
                    [uv[k] for k in ids[::-1]],
                )
    boundary = (
        [grid[i][0] for i in range(nx + 1)]
        + [grid[-1][j] for j in range(1, ny + 1)]
        + [grid[i][-1] for i in range(nx - 1, -1, -1)]
        + [grid[0][j] for j in range(ny - 1, 0, -1)]
    )
    for i, a in enumerate(boundary):
        b = boundary[(i + 1) % len(boundary)]
        m.face(
            [a, (a[0], a[1], a[2] - 0.008), (b[0], b[1], b[2] - 0.008), b],
            material,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )


def whole(images, art):
    textures(images, art)
    metal = mat(images, "steel", (100, 110, 111))
    rubber = mat(images, "rubber", (44, 43, 35))
    rust = mat(images, "rust", (105, 65, 42))
    tray = P + "tray"
    m = Mesh()
    box(m, -0.43, 1.43, -0.34, 0.34, 0.29, 0.325, tray)
    for y in (-0.34, 0.34):
        box(m, -0.43, 1.43, y - 0.018, y + 0.018, 0.30, 0.36, metal)
    for x in (-0.43, 1.43):
        box(m, x - 0.018, x + 0.018, -0.34, 0.34, 0.30, 0.36, metal)
    box(m, -0.35, 1.35, -0.27, 0.27, 0.85, 0.88, metal)
    for x in (-0.32, 1.32):
        for y in (-0.28, 0.28):
            m.segment((x, y, 0.31), (x, y, 0.86), 0.016, metal, 8)
            wheel(m, x, y, metal, rubber, rust)
        m.segment((x, -0.28, 0.78), (x, 0.28, 0.78), 0.012, metal, 6)
    for y in (-0.27, 0.27):
        m.segment((-0.40, y, 0.81), (1.40, y, 0.81), 0.013, metal, 6)
    covered(m, P + "cloth")
    # Preserve only the hand/short forearm actually exposed in both source facings.
    skin = mat(images, "visible_hand", (139, 103, 83))
    stain = mat(images, "hand_stain", (107, 50, 43))
    h = Mesh()
    h.segment((0.04, 0.35, 0.71), (0.06, 0.46, 0.67), 0.031, stain, 8)
    h.ellipsoid(0.065, 0.465, 0.625, 0.040, 0.025, 0.054, skin, 8, 4)
    for i in range(4):
        h.segment(
            (0.042 + i * 0.014, 0.466, 0.61),
            (0.045 + i * 0.014, 0.475, 0.565 + 0.006 * (i % 2)),
            0.006,
            skin,
            5,
        )
    h.segment((0.098, 0.458, 0.64), (0.115, 0.467, 0.60), 0.009, skin, 6)
    m.add(h.transformed(dx=0.36, dz=0.12))
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass all assigned source art"
    mesh = whole(images, source_art)
    p = dict(props)
    facing = p["Facing"]
    canvas = Image.new("RGBA", (320, 384))
    indices = ((84, 0, 0), (85, 1, 0)) if facing == "S" else ((87, 0, 0), (86, 0, 1))
    for index, gx, gy in indices:
        v, im = source_art[f"shisan_furniture_4_{index}"]
        canvas.alpha_composite(im, (64 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
    # Fit the complete physical trolley before exclusively cutting its world cells.
    if facing == "E":
        mesh = mesh.transformed(270, dy=1)
    mesh = fit_source(mesh, canvas)
    key = P + "observed_cloth_" + facing
    if key not in images:
        mask = Image.new("L", canvas.size)
        draw = ImageDraw.Draw(mask)
        for ps, material, uv in mesh.faces:
            if material == P + "cloth":
                draw.polygon(
                    [
                        (128 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)
                        for x, y, z in ps
                    ],
                    fill=255,
                )
        from PIL import ImageChops, ImageFilter

        mask = mask.filter(ImageFilter.MinFilter(5)).filter(
            ImageFilter.GaussianBlur(0.8)
        )
        outline = Image.new("L", canvas.size)
        points = (
            [
                (38, 137),
                (26, 147),
                (19, 155),
                (18, 172),
                (43, 172),
                (68, 180),
                (92, 196),
                (117, 206),
                (138, 221),
                (145, 230),
                (151, 222),
                (148, 211),
                (160, 217),
                (168, 219),
                (172, 213),
                (170, 203),
                (161, 189),
                (154, 185),
                (138, 185),
                (113, 175),
                (93, 166),
                (70, 155),
            ]
            if facing == "S"
            else [
                (17, 190),
                (145, 126),
                (159, 132),
                (181, 164),
                (134, 181),
                (119, 184),
                (95, 207),
                (60, 231),
                (39, 211),
                (30, 204),
                (17, 204),
            ]
        )
        if facing == "S":
            points = [(x + 64, y) for x, y in points]
        ImageDraw.Draw(outline).polygon(points, fill=255)
        mask = ImageChops.multiply(mask, outline.filter(ImageFilter.MinFilter(3)))

        mask = ImageChops.multiply(
            mask, canvas.getchannel("A").point(lambda a: 255 if a >= 240 else 0)
        )
        images[key] = Image.composite(
            canvas.convert("RGB"), Image.new("RGB", canvas.size, (212, 208, 191)), mask
        ).convert("RGBA")
    for i, (ps, material, uv) in enumerate(mesh.faces):
        if material != P + "cloth":
            continue
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        if 0.612 * (n[0] + n[1]) + 0.5 * n[2] > 0:
            mesh.faces[i] = (
                ps,
                key,
                [
                    (
                        (128 + 64 * (x - y)) / 320,
                        (224 + 32 * (x + y) - 78.383666 * z) / 384,
                    )
                    for x, y, z in ps
                ],
            )
        else:
            mesh.faces[i] = (ps, P + "cloth_rear", uv)
    if facing == "E":
        cells = ((0, 0), (0, 1))
        if name == NAMES[3]:
            p["SpriteGridPos"] = "0,0"
    else:
        cells = ((0, 0), (1, 0))
    gx, gy = map(int, p["SpriteGridPos"].split(","))
    local = mesh.transformed(dx=-gx, dy=-gy)
    p["_GridCells"] = cells
    return (
        partition(local, p),
        "Covered two-cell steel morgue trolley with stained draped sheet, source-visible hand, lower tray and rust-edged casters",
    )
