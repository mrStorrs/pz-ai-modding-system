"""Six grounded off-road wheels with broad curved swept tread and rusty rims."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bedroom import planar_uv
from raccoon_offroad_tire5 import project_observed_rubber

PREFIX = "stack_tire2_"


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def finishes(images, image):
    rubber = material(images, "rubber", (45, 47, 44))
    rust = PREFIX + "rust"
    if rust not in images:
        patch = image.crop((40, 19, 45, 21)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Stack rim crop crosses source alpha")
        images[rust] = patch.resize((32, 16), Image.Resampling.BICUBIC)
    return rubber, rust


def revolve(mesh, profile, key, sides=18):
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


def lug(mesh, angle, side, key, dark):
    rows = []
    for axial, radius, turn, width, raise_by in (
        (0.115, 0.425, 0.04, 0.10, 0.008),
        (0.055, 0.466, 0.12, 0.18, 0.024),
        (-0.015, 0.466, 0.23, 0.10, 0.008),
    ):
        row = []
        for dtheta, r in (
            (-width, radius + raise_by),
            (width, radius + raise_by),
            (width, radius - 0.014),
            (-width, radius - 0.014),
        ):
            a = angle + side * (turn + dtheta)
            row.append((r * math.cos(a), r * math.sin(a), side * axial))
        rows.append(row)
    mesh.face(rows[0], dark, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face(rows[-1][::-1], dark, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face(
                [a[i], b[i], b[j], a[j]],
                key if i == 0 else dark,
                [(0, 0), (0, 1), (1, 1), (1, 0)],
            )


def perforated_disc(mesh, key):
    step = 0.018
    count = 18
    start = -count * step / 2
    z0, z1 = -0.045, -0.03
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


def wheel(images, rubber, rust, top):
    mesh = Mesh()
    revolve(
        mesh,
        [
            (0.22, 0.020),
            (0.43, 0.145),
            (0.43, 0.11),
            (0.465, 0.045),
            (0.465, -0.045),
            (0.43, -0.11),
            (0.35, -0.145),
            (0.22, -0.11),
        ],
        rubber,
    )
    for i in range(10):
        key = material(
            images,
            "tread_" + str(i % 3),
            ((50, 52, 50), (57, 59, 56), (45, 47, 45))[i % 3],
        )
        for side in (-1, 1):
            lug(mesh, i * math.tau / 10, side, key, rubber)
    if top:
        revolve(
            mesh,
            [
                (0.235, 0.025),
                (0.22, 0.025),
                (0.202, -0.035),
                (0.155, -0.03),
                (0.155, -0.045),
                (0.215, -0.05),
                (0.24, 0.005),
            ],
            rust,
        )
        revolve(
            mesh,
            [(0.237, 0.046), (0.216, 0.046), (0.216, 0.020), (0.237, 0.020)],
            material(images, "worn_lip", (184, 177, 163)),
        )
        perforated_disc(mesh, rust)
        planar_uv(mesh, rust, 0.1)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_furniture_4_17":
        return None
    rubber, rust = finishes(images, image)
    mesh = Mesh()
    centers = [
        (0.015, 0.02),
        (0.0, 0.04),
        (-0.045, 0.06),
        (0.01, 0.035),
        (-0.005, 0.035),
        (-0.015, 0.025),
    ]
    for i, (x, y) in enumerate(centers):
        mesh.add(
            wheel(images, rubber, rust, i == 5).transformed(
                i * 13, dx=x, dy=y, dz=0.145 + i * 0.278
            )
        )
    mesh.faces = [
        ([(x, y, z * 0.982) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    left, _, right, _ = image.getbbox()
    xs = [64 * (x - y) + 64 for ps, k, u in mesh.faces for x, y, z in ps]
    radial = (right - left - 1) / (max(xs) - min(xs))
    mesh.faces = [
        ([(x * radial, y * radial, z) for x, y, z in ps], k, u)
        for ps, k, u in mesh.faces
    ]
    xs = [64 * (x - y) + 64 for ps, k, u in mesh.faces for x, y, z in ps]
    delta = values[4] + (left + right - 1) / 2 - (min(xs) + max(xs)) / 2
    mesh = mesh.transformed(dx=delta / 128, dy=-delta / 128)
    project_observed_rubber(
        mesh,
        images,
        PREFIX + "observed_rubber",
        values,
        image,
        (62, 102, 22, 14),
        {rubber, *[PREFIX + "tread_" + str(i) for i in range(3)]},
        1.65,
        (45, 47, 44),
    )
    return (
        mesh,
        "Six stacked off-road wheels with rounded casings, broad curved shoulder lugs and open rusty rims; detailed upper deep-dish rim",
    )
