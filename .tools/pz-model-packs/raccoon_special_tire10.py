"""Upright wide tractor wheel, rounded casing, swept lug tread and open rusty rim."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh
from raccoon_offroad_tire5 import project_observed_rubber

PREFIX = "special_tire10_"
NAMES = {"shisan_furniture_4_80", "shisan_furniture_4_81"}


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def finishes(images, source):
    rubber = PREFIX + "rubber"
    rust = PREFIX + "rust"
    if rubber not in images:
        for key, bounds in ((rubber, (40, 16, 46, 21)), (rust, (20, 45, 24, 50))):
            patch = source.crop(bounds)
            if min(p[3] for p in patch.getdata()) < 245:
                raise ValueError("Finish crop crosses alpha margin")
            rgb = tuple(
                sorted(p[j] for p in patch.getdata())[patch.width * patch.height // 2]
                for j in range(3)
            )
            out = Image.new("RGBA", (16, 16))
            for y in range(16):
                for x in range(16):
                    p = patch.getpixel((x % patch.width, y % patch.height))
                    out.putpixel(
                        (x, y),
                        tuple(round(rgb[j] * 0.9 + p[j] * 0.1) for j in range(3))
                        + (255,),
                    )
            images[key] = out
    return rubber, rust


def revolve(mesh, profile, key, sides=16):
    area = sum(
        profile[i][0] * profile[(i + 1) % len(profile)][1]
        - profile[(i + 1) % len(profile)][0] * profile[i][1]
        for i in range(len(profile))
    )
    if area > 0:
        profile = profile[::-1]
    for k, (ra, za) in enumerate(profile):
        rb, zb = profile[(k + 1) % len(profile)]
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            mesh.face(
                [
                    (ra * math.cos(a), ra * math.sin(a), za),
                    (rb * math.cos(a), rb * math.sin(a), zb),
                    (rb * math.cos(b), rb * math.sin(b), zb),
                    (ra * math.cos(b), ra * math.sin(b), za),
                ],
                key,
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )


def perforated_disc(mesh, key):
    step = 0.016
    count = 18
    start = -count * step / 2
    z0, z1 = 0.06, 0.075
    holes = [
        (0.083 * math.cos(i * math.tau / 5), 0.083 * math.sin(i * math.tau / 5))
        for i in range(5)
    ]
    grid = []
    for j in range(count):
        row = []
        for i in range(count):
            x = start + (i + 0.5) * step
            y = start + (j + 0.5) * step
            row.append(
                0.048**2 < x * x + y * y < 0.139**2
                and all((x - a) ** 2 + (y - b) ** 2 > 0.016**2 for a, b in holes)
            )
        grid.append(row)
    active = {}
    rect = []
    for j, row in enumerate(grid + [[]]):
        runs = []
        i = 0
        while i < len(row):
            if not row[i]:
                i += 1
                continue
            a = i
            while i < len(row) and row[i]:
                i += 1
            runs.append((a, i))
        new = {}
        for run in runs:
            new[run] = active.pop(run, j)
        rect.extend((a, b, top, j) for (a, b), top in active.items())
        active = new
    for a, b, top, bottom in rect:
        x0, x1 = start + a * step, start + b * step
        y0, y1 = start + top * step, start + bottom * step
        mesh.face(
            [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
            key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )
    for j, row in enumerate(grid):
        for i, filled in enumerate(row):
            if not filled:
                continue
            x = start + i * step
            y = start + j * step
            for dx, dy, a, b in (
                (0, -1, (x, y), (x + step, y)),
                (1, 0, (x + step, y), (x + step, y + step)),
                (0, 1, (x + step, y + step), (x, y + step)),
                (-1, 0, (x, y + step), (x, y)),
            ):
                ii, jj = i + dx, j + dy
                if not (0 <= ii < count and 0 <= jj < count and grid[jj][ii]):
                    mesh.face(
                        [
                            (a[0], a[1], z0),
                            (b[0], b[1], z0),
                            (b[0], b[1], z1),
                            (a[0], a[1], z1),
                        ],
                        key,
                        [(0, 0), (1, 0), (1, 1), (0, 1)],
                    )


def lug(mesh, angle, side, wear, dark):
    rows = []
    for axial, radius, turn, width, raise_by in (
        (0.20, 0.465, 0.01, 0.07, 0.006),
        (0.145, 0.508, 0.06, 0.14, 0.02),
        (0.07, 0.54, 0.15, 0.17, 0.025),
        (-0.01, 0.54, 0.25, 0.08, 0.008),
    ):
        row = []
        for dtheta, r in (
            (-width * 0.72, radius + raise_by),
            (width * 0.72, radius + raise_by),
            (width, radius + raise_by * 0.65),
            (width, radius - 0.009),
            (width * 0.72, radius - 0.016),
            (-width * 0.72, radius - 0.016),
            (-width, radius - 0.009),
            (-width, radius + raise_by * 0.65),
        ):
            a = angle + side * (turn + dtheta)
            row.append((r * math.cos(a), r * math.sin(a), side * axial))
        rows.append(row)
    mesh.face(rows[0], dark, [(0.5 + p[0], 0.5 + p[1]) for p in rows[0]])
    mesh.face(rows[-1][::-1], dark, [(0.5 + p[0], 0.5 + p[1]) for p in rows[-1][::-1]])
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            mesh.face(
                [a[i], b[i], b[j], a[j]],
                wear if i == 0 else dark,
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )


def wheel(images, rubber, rust):
    mesh = Mesh()
    revolve(
        mesh,
        [
            (0.235, 0.205),
            (0.385, 0.235),
            (0.46, 0.205),
            (0.515, 0.13),
            (0.54, 0.055),
            (0.54, -0.055),
            (0.515, -0.13),
            (0.46, -0.205),
            (0.385, -0.235),
            (0.235, -0.205),
            (0.225, -0.145),
            (0.225, 0.145),
        ],
        rubber,
        32,
    )
    revolve(
        mesh,
        [
            (0.235, 0.205),
            (0.225, 0.195),
            (0.19, 0.105),
            (0.135, 0.075),
            (0.135, 0.06),
            (0.217, 0.085),
            (0.235, 0.185),
        ],
        rust,
        32,
    )
    revolve(
        mesh,
        [(0.235, 0.206), (0.225, 0.206), (0.225, 0.201), (0.235, 0.201)],
        material(images, "worn_lip", (166, 161, 142)),
        32,
    )
    revolve(
        mesh,
        [
            (0.235, -0.205),
            (0.225, -0.195),
            (0.21, -0.10),
            (0.22, -0.08),
            (0.235, -0.18),
        ],
        rust,
        32,
    )
    perforated_disc(mesh, rust)
    for i in range(12):
        wear = material(
            images,
            "tread_wear_" + str(i % 3),
            ((65, 68, 63), (77, 80, 74), (56, 59, 54))[i % 3],
        )
        for side in (-1, 1):
            lug(mesh, i * math.tau / 12, side, wear, rubber)
    # Rotate axle Z onto +Y. This rigid turn retains object-space cross-sections.
    mesh.faces = [
        ([(x, z, -y) for x, y, z in ps], mat, uv) for ps, mat, uv in mesh.faces
    ]
    floor = min(p[2] for ps, _, _ in mesh.faces for p in ps)
    return mesh.transformed(dz=-floor)


def fit_source(mesh, values):
    def bounds(part):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, _, _ in part.faces
            for x, y, z in ps
        ]
        return [min(p[j] for p in points) for j in range(2)] + [
            max(p[j] for p in points) for j in range(2)
        ]

    lo = bounds(mesh)
    mw, mh = lo[2] - lo[0], lo[3] - lo[1]
    tw, th = values[2], values[3]
    scale = (tw * mw + th * mh) / (mw * mw + mh * mh)
    mesh = mesh.transformed(scale=scale)
    lo = bounds(mesh)
    a = (values[4] + tw / 2 - (lo[0] + lo[2]) / 2) / 64
    b = (values[5] + th / 2 - (lo[1] + lo[3]) / 2) / 32
    return mesh.transformed(dx=(a + b) / 2, dy=(b - a) / 2)


def observed_finish(images, key, values, image, ellipse, base):
    if key in images:
        return
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    mask = canvas.getchannel("A").point(lambda a: 255 if a >= 240 else 0)
    if ellipse is not None:
        cx, cy, rx, ry = ellipse
        ImageDraw.Draw(mask).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=0)
    # Fade inside the observed silhouette; outside pixels remain clean rubber, without stretched bands.
    mask = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.0))
    images[key] = Image.composite(
        canvas.convert("RGB"), Image.new("RGB", canvas.size, base), mask
    ).convert("RGBA")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or "shisan_furniture_4_80" not in source_art:
        raise ValueError("Special Tire10 needs both original source sprites")
    rubber, rust = finishes(images, source_art["shisan_furniture_4_80"][1])
    mesh = wheel(images, rubber, rust).transformed(0 if props["Facing"] == "S" else 270)
    mesh = fit_source(mesh, values)
    # Observed wear stays on actual visible casing and tread, excluding the foreground rim.
    ellipse = (63, 190, 17, 29) if name.endswith("_80") else (70, 184, 17, 29)
    rubber_keys = {rubber} | {PREFIX + "tread_wear_" + str(i) for i in range(3)}
    observed_finish(
        images, PREFIX + "observed_rubber_" + name, values, image, ellipse, (39, 41, 38)
    )
    observed_finish(
        images, PREFIX + "observed_rim_" + name, values, image, None, (112, 60, 36)
    )
    project_observed_rubber(
        mesh,
        images,
        PREFIX + "observed_rubber_" + name,
        values,
        image,
        ellipse,
        rubber_keys,
        0,
        (39, 41, 38),
    )
    original = list(mesh.faces)
    project_observed_rubber(
        mesh,
        images,
        PREFIX + "observed_rim_" + name,
        values,
        image,
        (-100, -100, 1, 1),
        {rust, PREFIX + "worn_lip"},
        0,
        (112, 60, 36),
    )
    axis = 1 if props["Facing"] == "S" else 0
    for i, (ps, key, uv) in enumerate(mesh.faces):
        if key != PREFIX + "observed_rim_" + name:
            continue
        a, b, c = ps[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        normal = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        # Original rim markings belong to the exposed front, never the reverse of the dish.
        if normal[axis] <= 1e-10:
            mesh.faces[i] = original[i]

    return (
        mesh,
        "One upright wide off-road wheel with broad curved chevron tread, hollow rusty deep-dish rim and center/lug holes",
    )
