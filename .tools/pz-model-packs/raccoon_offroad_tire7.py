"""Two worn off-road wheels: a flat wheel and a tilted wheel behind it."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from raccoon_offroad_tire5 import lug as rounded_lug, project_observed_rubber

PREFIX = "tire7_"


def material(images, key, rgb):
    key = PREFIX + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def finishes(images, image):
    rubber = PREFIX + "rubber"
    rust = PREFIX + "rust"
    if rubber not in images:
        for key, bounds in ((rubber, (88, 45, 96, 53)), (rust, (61, 44, 70, 48))):
            patch = image.crop(bounds).resize((32, 16), Image.Resampling.BILINEAR)
            for y in range(patch.height):
                for x in range(patch.width):
                    r, g, b, a = patch.getpixel((x, y))
                    if a < 240:
                        raise ValueError("Tire7 finish crosses original source alpha")
                    patch.putpixel((x, y), (r, g, b, 255))
            if key == rubber:
                rgb = tuple(
                    sorted(p[i] for p in patch.getdata())[
                        patch.width * patch.height // 2
                    ]
                    for i in range(3)
                )
                for y in range(patch.height):
                    for x in range(patch.width):
                        p = patch.getpixel((x, y))
                        patch.putpixel(
                            (x, y),
                            tuple(round(rgb[i] * 0.9 + p[i] * 0.1) for i in range(3))
                            + (255,),
                        )
            images[key] = patch
    return rubber, rust


def revolve(mesh, profile, key, sides=24):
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


def perforated_disc(mesh, rust):
    step = 0.018
    count = 18
    start = -count * step / 2
    holes = [
        (0.09 * math.cos(i * math.tau / 5), 0.09 * math.sin(i * math.tau / 5))
        for i in range(5)
    ]
    grid = []
    for j in range(count):
        row = []
        for i in range(count):
            x = start + (i + 0.5) * step
            y = start + (j + 0.5) * step
            row.append(
                0.041**2 < x * x + y * y < 0.158**2
                and all((x - a) ** 2 + (y - b) ** 2 > 0.014**2 for a, b in holes)
            )
        grid.append(row)
    z0, z1 = -0.015, 0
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
            rust,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
            rust,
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
                        rust,
                        [(0, 0), (1, 0), (1, 1), (0, 1)],
                    )


def wheel(images, rubber, rust):
    mesh = Mesh()
    tread = material(images, "lug_rubber", (64, 66, 61))
    steel = material(images, "worn_lip", (184, 177, 163))
    revolve(
        mesh,
        [
            (0.22, 0.11),
            (0.34, 0.14),
            (0.405, 0.11),
            (0.43, 0.05),
            (0.43, -0.05),
            (0.405, -0.11),
            (0.34, -0.14),
            (0.22, -0.11),
            (0.21, -0.06),
            (0.21, 0.06),
        ],
        rubber,
    )
    metal_start = len(mesh.faces)
    revolve(
        mesh,
        [
            (0.235, 0.105),
            (0.22, 0.105),
            (0.202, 0.025),
            (0.155, 0),
            (0.155, -0.015),
            (0.215, -0.010),
            (0.24, 0.085),
        ],
        rust,
    )
    revolve(
        mesh, [(0.237, 0.106), (0.232, 0.106), (0.231, 0.099), (0.237, 0.097)], steel
    )
    perforated_disc(mesh, rust)
    mesh.faces[metal_start:] = [
        ([(x, y, z + 0.017) for x, y, z in ps], k, u)
        for ps, k, u in mesh.faces[metal_start:]
    ]
    for i in range(8):
        for lo, hi, shift, shear in (
            (0.015, 0.140, 0, 2.1),
            (0.145, 0.263, 0.020, -2.1),
        ):
            part = Mesh()
            rounded_lug(part, i * math.tau / 8, lo, hi, shift, tread, shear)
            for ps, k, u in part.faces:
                mesh.face(
                    [
                        (x * 0.43 / 0.465, y * 0.43 / 0.465, z * 0.28 / 0.27 - 0.14)
                        for x, y, z in ps
                    ],
                    k,
                    u,
                )
    return mesh


def tilt(mesh, degrees, azimuth, dx, dy, dz):
    out = Mesh()
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    ca, sa = math.cos(math.radians(azimuth)), math.sin(math.radians(azimuth))
    for ps, mat, uv in mesh.faces:
        points = []
        for x, y, z in ps:
            yy = y * c - z * s
            zz = y * s + z * c
            points.append((x * ca - yy * sa + dx, x * sa + yy * ca + dy, zz + dz))
        out.face(points, mat, uv)
    return out


def pair(images, image):
    rubber, rust = finishes(images, image)
    base = wheel(images, rubber, rust)
    base.faces = [
        ([(x, y, z * 0.30 / 0.28) for x, y, z in ps], k, u) for ps, k, u in base.faces
    ]
    lower = base.transformed(dx=0.10, dy=0.035, dz=0.15)
    upper = tilt(base, 30, -75, -0.235, 0.155, 0.498)
    return lower, upper


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_furniture_4_22":
        return None
    lower, upper = pair(images, image)
    mesh = Mesh()
    mesh.add(lower)
    mesh.add(upper)
    paint = image.copy()
    mask = Image.new("1", image.size)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(11, 26), (48, 9), (64, 9), (56, 17), (24, 32), (10, 33)], fill=1)
    for y in range(image.height):
        for x in range(image.width):
            if mask.getpixel((x, y)):
                paint.putpixel((x, y), (54, 51, 53, 255))
    project_observed_rubber(
        mesh,
        images,
        PREFIX + "observed_rubber",
        values,
        paint,
        (66, 207, 24, 15),
        {PREFIX + "rubber", PREFIX + "lug_rubber"},
        0.70,
        (54, 51, 53),
    )
    return (
        mesh,
        "Two rounded off-road wheels with chunky angled tread and rusty deep steel rims; lower flat and upper tilted behind",
    )
