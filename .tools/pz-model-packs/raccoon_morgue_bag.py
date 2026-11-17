"""Whole morgue cart and wrapped black body bag, exclusively partitioned by cells."""

import math
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_furniture_4_" + str(i) for i in range(88, 92)}
PREFIX = "morgue_corpse_bag_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]
SECTIONS = [
    (-0.36, 0.07, 0.96),
    (-0.29, 0.19, 1.11),
    (-0.12, 0.27, 1.03),
    (0.10, 0.29, 1.02),
    (0.34, 0.28, 0.99),
    (0.59, 0.24, 0.97),
    (0.84, 0.23, 0.94),
    (1.04, 0.19, 0.91),
    (1.20, 0.18, 0.93),
    (1.31, 0.17, 1.00),
    (1.39, 0.06, 0.86),
]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[start:] = [(ps, mat, UV) for ps, mat, _ in m.faces[start:]]


def ring(x, r, top):
    out = []
    for i in range(16):
        t = i * math.tau / 16
        end = max(0, 1 - min(abs(x + 0.28), abs(x - 1.30)) / 0.20)
        wave = (0.012 + 0.018 * end) * math.sin(7 * t + x * 23) + 0.008 * math.sin(
            11 * t - x * 29
        )
        out.append(
            (
                x,
                (r + wave) * math.cos(t),
                0.829
                + (top - 0.829) * (1 + math.sin(t)) / 2
                + wave * max(0, math.sin(t)),
            )
        )
    return out


def bag(m, key):
    dense = []
    for a, b in zip(SECTIONS, SECTIONS[1:]):
        for k in (0, 0.5):
            dense.append(tuple(a[j] + (b[j] - a[j]) * k for j in range(3)))
    dense.append(SECTIONS[-1])
    rows = [ring(x, r, top) for x, r, top in dense]
    for row, reverse in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(p[j] for p in row) / len(row) for j in range(3))
        center = (
            center[0] + (0.045 if reverse else -0.065),
            center[1],
            center[2] + 0.015,
        )
        for i in range(16):
            ps = [center, row[i], row[(i + 1) % 16]]
            m.face(ps[::-1] if reverse else ps, key)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(16):
            n = (i + 1) % 16
            m.face(
                [a[i], a[n], b[n], b[i]],
                key,
                [
                    (j / (len(rows) - 1), i / 16),
                    (j / (len(rows) - 1), (i + 1) / 16),
                    ((j + 1) / (len(rows) - 1), (i + 1) / 16),
                    ((j + 1) / (len(rows) - 1), i / 16),
                ],
            )


def strap(m, x, key):
    for (xa, ra, za), (xb, rb, zb) in zip(SECTIONS, SECTIONS[1:]):
        if xa <= x <= xb:
            t = (x - xa) / (xb - xa)
            r = ra + (rb - ra) * t
            top = za + (zb - za) * t
            break
    rows = [
        ring(x - 0.027, r + 0.005, top + 0.006),
        ring(x + 0.027, r + 0.005, top + 0.006),
    ]
    # Finite strip thickness is attached into the cloth, with closed edge faces.
    inside = [
        ring(x - 0.027, r - 0.003, top - 0.003),
        ring(x + 0.027, r - 0.003, top - 0.003),
    ]
    for i in range(16):
        j = (i + 1) % 16
        m.face([rows[0][i], rows[0][j], rows[1][j], rows[1][i]], key, UV)
        m.face([inside[1][i], inside[1][j], inside[0][j], inside[0][i]], key, UV)
        for side in (0, 1):
            ps = [rows[side][i], inside[side][i], inside[side][j], rows[side][j]]
            m.face(ps if side == 0 else ps[::-1], key, UV)


def caster(m, x, y, rubber, rust, metal):
    part = Mesh()
    part.torus(0, 0, 0, 0.091, 0.023, rubber, 12, 4)
    part.frustum(0, 0, -0.025, 0.070, 0.070, 0.05, rust, 12)
    part.frustum(0, 0, -0.028, 0.022, 0.022, 0.056, metal, 8)
    # Rotate into the vertical X/Z plane, correcting the swapped handedness.
    part.faces = [
        ([(a + x + 0.025, c + y, b + 0.114) for a, b, c in ps][::-1], key, uv[::-1])
        for ps, key, uv in part.faces
    ]
    m.add(part)
    for dy in (-0.035, 0.035):
        m.segment((x, y + dy, 0.245), (x + 0.025, y + dy, 0.114), 0.010, metal, 6)
    m.frustum(x, y, 0.224, 0.033, 0.033, 0.035, metal, 10)


def whole(images, source_art, image):
    cloth = PREFIX + "cloth"
    if cloth not in images:
        image = source_art["shisan_furniture_4_88"][1]
        crop = image.crop((30, 17, 55, 32)).convert("RGBA")
        if crop.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Wrap source finish crosses alpha")
        images[cloth] = (
            crop.convert("RGB")
            .convert("RGBA")
            .resize((64, 64), Image.Resampling.BILINEAR)
        )
    if PREFIX + "rectified_shelf" not in images:
        canvas = source_canvas(source_art, "S")
        # Remove the photographed upright before the shelf finish goes beneath real frame geometry.
        for yy in range(199, 230):
            for xx in range(164, 176):
                left = canvas.getpixel((160, yy))
                right = canvas.getpixel((180, yy))
                f = (xx - 160) / 20
                canvas.putpixel(
                    (xx, yy),
                    tuple(
                        round(a * (1 - f) + b * f) for a, b in zip(left[:3], right[:3])
                    )
                    + (canvas.getpixel((xx, yy))[3],),
                )
        patch = canvas.transform(
            (128, 64),
            Image.Transform.QUAD,
            (133, 203, 119, 211, 164, 225, 194, 222),
            Image.Resampling.BICUBIC,
        )
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Lower shelf source crosses alpha")
        images[PREFIX + "rectified_shelf"] = patch.convert("RGB").convert("RGBA")
    shelf = PREFIX + "rectified_shelf"
    tray = material(images, "tray", (70, 76, 81))
    edge = material(images, "steel_edge", (131, 142, 143))
    metal = material(images, "frame", (94, 106, 108))
    rust = material(images, "wheel_rust", (111, 67, 40))
    rubber = material(images, "rubber", (37, 40, 34))
    belt = material(images, "restraints", (75, 73, 64))
    fold = material(images, "fold_shadow", (47, 49, 48))
    m = Mesh()
    box(m, -0.42, 1.47, -0.40, 0.40, 0.780, 0.805, tray)
    for y in (-0.403, 0.403):
        m.segment((-0.415, y, 0.812), (1.465, y, 0.812), 0.009, edge, 8)
    for x in (-0.415, 1.465):
        m.segment((x, -0.403, 0.812), (x, 0.403, 0.812), 0.009, edge, 8)
    # Two structural portals carry the tray and lower shelf on four casters.
    for x in (0.20, 1.25):
        for y in (-0.36, 0.36):
            m.segment((x, y, 0.242), (x, y, 0.764), 0.014, metal, 8)
            caster(m, x, y, rubber, rust, metal)
        m.segment((x, -0.36, 0.764), (x, 0.36, 0.764), 0.014, metal, 8)
    box(m, 0.10, 1.36, -0.337, 0.337, 0.282, 0.299, shelf)
    for y in (-0.345, 0.345):
        m.segment((0.10, y, 0.301), (1.36, y, 0.301), 0.009, metal, 6)
    for y in (-0.36, 0.36):
        m.segment((0.20, y, 0.30), (1.25, y, 0.65), 0.008, metal, 6)
    bag(m, cloth)
    strap(m, 0.18, belt)
    strap(m, 0.94, belt)
    # Gathered plastic folds at the two wrapped ends are finite shallow ridges.
    for x, z in ((-0.28, 1.04), (1.29, 0.945)):
        for sign in (-1, 1):
            m.segment(
                (x - 0.025, sign * 0.03, z + 0.024),
                (x + 0.055, sign * 0.13, z - 0.06),
                0.008,
                fold,
                5,
            )
    return m.transformed(dy=0.06)


def source_canvas(source_art, facing):
    canvas = Image.new("RGBA", (320, 384))
    for index, gx, gy in (
        ((88, 0, 0), (89, 1, 0)) if facing == "S" else ((91, 0, 0), (90, 0, 1))
    ):
        values, image = source_art[f"shisan_furniture_4_{index}"]
        canvas.alpha_composite(
            image, (64 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return canvas


def fit_source(mesh, canvas):
    target = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    target = (target[0] - 64, target[1], target[2] - 64, target[3])

    def bounds(m):
        p = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(q[0] for q in p),
            min(q[1] for q in p),
            max(q[0] for q in p),
            max(q[1] for q in p),
        )

    a, b, c, d = bounds(mesh)
    scale = (target[2] - target[0]) / (c - a)
    original = Mesh()
    original.faces = [
        ([(x * scale, y * scale, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    lo, hi = 0.4, 1.6
    for _ in range(40):
        f = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * f) for x, y, z in ps], k, u) for ps, k, u in original.faces
        ]
        a, b, c, d = bounds(trial)
        if d - b < target[3] - target[1]:
            lo = f
        else:
            hi = f
    sx = ((target[0] + target[2] - a - c) / 2) / 64
    sy = ((target[1] + target[3] - b - d) / 2) / 32
    return trial.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2)


def observed_wrap(mesh, images, canvas, facing):
    key = PREFIX + "observed_wrap_" + facing
    if key not in images:
        # Background and tray pixels are excluded by the projected cloth silhouette.
        mask = Image.new("L", canvas.size)
        from PIL import ImageDraw

        draw = ImageDraw.Draw(mask)
        for ps, material, uv in mesh.faces:
            if material != PREFIX + "cloth":
                continue
            draw.polygon(
                [
                    (128 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)
                    for x, y, z in ps
                ],
                fill=255,
            )
        mask = mask.filter(ImageFilter.MinFilter(5)).filter(
            ImageFilter.GaussianBlur(0.8)
        )
        alpha = canvas.getchannel("A").point(lambda a: 255 if a >= 240 else 0)
        from PIL import ImageChops

        mask = ImageChops.multiply(mask, alpha)
        images[key] = Image.composite(
            canvas.convert("RGB"), Image.new("RGB", canvas.size, (72, 77, 80)), mask
        ).convert("RGBA")
    for i, (ps, material, uv) in enumerate(mesh.faces):
        if material != PREFIX + "cloth":
            continue
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        if 0.612 * (n[0] + n[1]) + 0.5 * n[2] <= 0:
            continue
        mesh.faces[i] = (
            ps,
            key,
            [
                ((128 + 64 * (x - y)) / 320, (224 + 32 * (x + y) - 78.383666 * z) / 384)
                for x, y, z in ps
            ],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = whole(images, source_art, image)
    # Actual E source tail advances +Y, unlike the nominal S0/E270 convention.
    turn = 0 if props["Facing"] == "S" else 90
    m = m.transformed(turn)
    canvas = source_canvas(source_art, props["Facing"])
    m = fit_source(m, canvas)
    observed_wrap(m, images, canvas, props["Facing"])
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cells = [(0, 0), (1, 0)] if props["Facing"] == "S" else [(0, 0), (0, 1)]
    render_props = dict(props, _GridCells=cells)
    triangles = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            triangles.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    return (
        partition(triangles.transformed(dx=-gx, dy=-gy), render_props),
        "Rusted four-caster morgue cart with lower shelf and finite strapped black wrapped bag; source E90 interpretation",
    )
