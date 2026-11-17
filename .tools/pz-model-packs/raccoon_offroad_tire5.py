"""Three flat-stacked off-road wheels with annular rubber shells and dish rims."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material

NAME = "shisan_furniture_4_20"
PREFIX = "tire5_"


def profile_ring(mesh, profile, zbase, materials, sides=32, phase=0):
    for j, (radius, z) in enumerate(profile):
        r2, z2 = profile[(j + 1) % len(profile)]
        for i in range(sides):
            a = phase + i * math.tau / sides
            b = phase + (i + 1) * math.tau / sides
            ps = [
                (radius * math.cos(a), radius * math.sin(a), zbase + z),
                (radius * math.cos(b), radius * math.sin(b), zbase + z),
                (r2 * math.cos(b), r2 * math.sin(b), zbase + z2),
                (r2 * math.cos(a), r2 * math.sin(a), zbase + z2),
            ]
            mesh.face(
                ps,
                materials[j],
                [
                    (i / sides, j / len(profile)),
                    ((i + 1) / sides, j / len(profile)),
                    ((i + 1) / sides, (j + 1) / len(profile)),
                    (i / sides, (j + 1) / len(profile)),
                ],
            )


def lug(mesh, theta, z0, z1, phase, material, shear):
    def radius(z):
        profile = [
            (0.015, 0.365),
            (0.055, 0.439),
            (0.105, 0.465),
            (0.175, 0.465),
            (0.225, 0.439),
            (0.263, 0.365),
        ]
        for (a, ra), (b, rb) in zip(profile, profile[1:]):
            if a <= z <= b:
                return ra + (rb - ra) * (z - a) / (b - a)
        raise ValueError("Tread row outside sidewall profile")

    width = 0.18
    ts = [-width, -width * 0.7, 0, width * 0.7, width]
    zs = [z0 + (z1 - z0) * i / 3 for i in range(4)]

    def point(t, z, extra):
        r = radius(z) + extra
        angle = theta + phase + (z - 0.14) * shear + t
        return r * math.cos(angle), r * math.sin(angle), z

    rows = []
    for j, z in enumerate(zs):
        rows.append(
            [
                point(
                    t,
                    z,
                    0.008
                    + 0.044
                    * math.sin(math.pi * j / 3)
                    * math.sqrt(max(0, 1 - (t / width) ** 2)),
                )
                for t in ts
            ]
        )
    inners = [[point(t, z, -0.007) for t in ts] for z in (z0, z1)]
    faces = []
    for j in range(3):
        for i in range(4):
            faces.append(
                [rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]]
            )
    for j in range(2):
        for i in range(4):
            faces.append(
                [inners[j][i], inners[j][i + 1], rows[j * 3][i + 1], rows[j * 3][i]]
            )
    for i in range(4):
        faces.append([inners[0][i], inners[1][i], inners[1][i + 1], inners[0][i + 1]])
    for i in (0, 4):
        faces.append(
            [inners[0][i], inners[1][i], rows[3][i], rows[2][i], rows[1][i], rows[0][i]]
        )
    allpoints = [p for row in rows + inners for p in row]
    center = tuple(sum(p[k] for p in allpoints) / len(allpoints) for k in range(3))
    for ps in faces:
        aa = [ps[1][k] - ps[0][k] for k in range(3)]
        bb = [ps[2][k] - ps[0][k] for k in range(3)]
        normal = [
            aa[(k + 1) % 3] * bb[(k + 2) % 3] - aa[(k + 2) % 3] * bb[(k + 1) % 3]
            for k in range(3)
        ]
        if (
            sum(
                normal[k] * (sum(p[k] for p in ps) / len(ps) - center[k])
                for k in range(3)
            )
            < 0
        ):
            ps = ps[::-1]
        mesh.face(ps, material, [(0.5 + p[0], 0.5 + p[1]) for p in ps])


def project_observed_rubber(
    m,
    images,
    finish,
    values,
    image,
    metal_ellipse,
    rubber_keys,
    top_height,
    metal_fill=None,
):
    if finish not in images:
        photo = Image.new("RGBA", (128, 256))
        photo.alpha_composite(image, (values[4], values[5]))
        queue = deque()
        seen = set()
        for yy in range(256):
            for xx in range(128):
                # Exclude the foreground metal wheel so it cannot paint the rubber.
                cx, cy, rx, ry = metal_ellipse
                metal = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 < 1
                if metal:
                    photo.putpixel((xx, yy), metal_fill + (255,))
                if photo.getpixel((xx, yy))[3] >= 240 and (
                    not metal or metal_fill is not None
                ):
                    queue.append((xx, yy))
                    seen.add((xx, yy))
        if not queue:
            raise ValueError("Tire reference has no opaque rubber finish")
        while queue:
            xx, yy = queue.popleft()
            for x, y in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                if 0 <= x < 128 and 0 <= y < 256 and (x, y) not in seen:
                    seen.add((x, y))
                    photo.putpixel((x, y), photo.getpixel((xx, yy))[:3] + (255,))
                    queue.append((x, y))
        photo.putalpha(255)
        images[finish] = photo
    for index, (ps, key, uv) in enumerate(m.faces):
        if key not in rubber_keys:
            continue
        aa = [ps[1][i] - ps[0][i] for i in range(3)]
        bb = [ps[2][i] - ps[0][i] for i in range(3)]
        normal = [
            aa[(i + 1) % 3] * bb[(i + 2) % 3] - aa[(i + 2) % 3] * bb[(i + 1) % 3]
            for i in range(3)
        ]
        if 0.612 * (normal[0] + normal[1]) + 0.5 * normal[2] <= 0:
            continue
        if (
            sum(x + y for x, y, z in ps) / len(ps) < 0
            and max(p[2] for p in ps) < top_height
        ):
            continue
        # Bake observed wear onto real carcass/tread surfaces; unseen sides keep plain rubber.
        m.faces[index] = (
            ps,
            finish,
            [
                (
                    max(0, min(1, (64 * (x - y) + 64) / 128)),
                    max(0, min(1, (224 + 32 * (x + y) - 78.383666 * z) / 256)),
                )
                for x, y, z in ps
            ],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    side = PREFIX + "source_sidewall"
    if side not in images:
        patch = image.crop((33, 10, 40, 14)).convert("RGBA")
        if min(patch.getchannel("A").getdata()) < 240:
            raise ValueError("Rubber crop crosses transparent source margin")
        images[side] = patch.resize((56, 32), Image.Resampling.BILINEAR)
    rubber = material(images, PREFIX + "tread_rubber", (28, 29, 28))
    lugs = material(images, PREFIX + "lug_tops", (64, 66, 61))
    inner = material(images, PREFIX + "inner_wall", (25, 24, 22))
    rust = material(images, PREFIX + "rust_dish", (114, 62, 40))
    if images[rust].size == (16, 16):
        patch = image.crop((37, 22, 45, 25)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Rust crop crosses source alpha")
        images[rust] = patch.resize((64, 24), Image.Resampling.BICUBIC)
    steel = material(images, PREFIX + "worn_bead", (184, 177, 163))
    hole = material(images, PREFIX + "lug_holes", (32, 27, 24))
    m = Mesh()
    section = [
        (0.192, 0.025),
        (0.255, 0),
        (0.365, 0.015),
        (0.439, 0.055),
        (0.465, 0.105),
        (0.465, 0.175),
        (0.439, 0.225),
        (0.365, 0.263),
        (0.255, 0.270),
        (0.192, 0.245),
    ]
    # Profile closes around the annular rubber body, leaving its central opening empty.
    mats = [inner, side, side, rubber, rubber, rubber, side, side, side, inner]
    for wheel in range(3):
        base = 0.270 * wheel
        profile_ring(m, section, base, mats, 26, phase=wheel * 0.07)
        # Dish-shaped rusty steel rim narrows to an actual open center bore.
        rim = [
            (0.035, 0.155),
            (0.172, 0.203),
            (0.186, 0.238),
            (0.201, 0.243),
            (0.201, 0.253),
            (0.182, 0.253),
            (0.161, 0.214),
            (0.035, 0.167),
        ]
        profile_ring(
            m,
            rim,
            base,
            [rust, rust, steel, steel, steel, rust, rust, rust],
            24 if wheel == 2 else 8,
        )
        for i in range(8):
            for z0, z1, shift, shear in (
                (0.015, 0.140, 0, 2.1),
                (0.145, 0.263, 0.020, -2.1),
            ):
                part = Mesh()
                lug(part, i * math.tau / 8, z0, z1, wheel * 0.07 + shift, lugs, shear)
                m.add(part.transformed(dz=base))
    # Small dark bolt recess markings sit on the top dish; the large center remains open.
    for i in range(5):
        t = i * math.tau / 5
        cx, cy = 0.112 * math.cos(t), 0.112 * math.sin(t)
        z = 0.54 + 0.167 + (0.112 - 0.035) / (0.161 - 0.035) * (0.214 - 0.167) + 0.001
        points = [
            (
                cx + 0.008 * math.cos(j * math.tau / 6),
                cy + 0.008 * math.sin(j * math.tau / 6),
                z
                + 0.008
                * math.cos(j * math.tau / 6 - t)
                * (0.214 - 0.167)
                / (0.161 - 0.035),
            )
            for j in range(6)
        ]
        m.face(points, hole, [(0.5, 0.5)] * len(points))
    m.faces = [
        (
            [
                (x * 0.90 - 0.01171875, y * 0.90 + 0.01171875, z * 1.115)
                for x, y, z in ps
            ],
            k,
            u,
        )
        for ps, k, u in m.faces
    ]
    project_observed_rubber(
        m,
        images,
        PREFIX + "projected_rubber_finish",
        values,
        image,
        (63, 159, 23, 14),
        {side, rubber, lugs},
        0.87,
        (59, 61, 67),
    )
    return (
        m,
        "Three horizontal off-road wheels, open annular tires, raised diagonal tread, rusty dished rims and open center bore",
    )
