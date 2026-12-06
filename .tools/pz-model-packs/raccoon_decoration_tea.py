"""Pale pear-shaped vessel and four open cups on the original round tray."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_livingroom_21"
PREFIX = "decoration_tea_"


def lathe(mesh, x, y, profile, keys, sides):
    rows = [
        (
            [
                (
                    x + r * math.cos(i * math.tau / sides),
                    y + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            if r
            else [(x, y, z)]
        )
        for r, z in profile
    ]
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        key = keys[j] if isinstance(keys, list) else keys
        for i in range(sides):
            n = (i + 1) % sides
            if len(a) == 1:
                mesh.face([a[0], b[n], b[i]], key)
            elif len(b) == 1:
                mesh.face([a[i], a[n], b[0]], key)
            else:
                mesh.face(
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (i / sides, j / (len(rows) - 1)),
                        ((i + 1) / sides, j / (len(rows) - 1)),
                        ((i + 1) / sides, (j + 1) / (len(rows) - 1)),
                        (i / sides, (j + 1) / (len(rows) - 1)),
                    ],
                )


def finishes(images, source):
    if PREFIX + "body" in images:
        return
    for key, box in [
        ("body", (27, 19, 32, 24)),
        ("cup", (13, 30, 16, 34)),
        ("inner", (11, 18, 14, 20)),
        ("cool_inner", (20, 14, 23, 17)),
        ("rim", (28, 2, 31, 4)),
        ("tray", (22, 38, 25, 40)),
        ("foot", (25, 35, 28, 36)),
        ("neck", (29, 8, 31, 11)),
    ]:
        patch = source.crop(box).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 235:
            raise ValueError("Source finish crossed alpha boundary: " + key)
        patch.putalpha(255)
        lift = {"body": 1.04, "cup": 1.13, "tray": 1.04, "cool_inner": 1.07}.get(key, 1)
        if lift != 1:
            patch.putdata(
                [
                    tuple(min(255, round(v * lift)) for v in p[:3]) + (255,)
                    for p in patch.getdata()
                ]
            )
        images[PREFIX + key] = patch.resize((12, 12), Image.Resampling.BILINEAR)
    images[PREFIX + "cup_rim"] = images[PREFIX + "inner"].copy()
    image = images[PREFIX + "rim"].copy()
    image.putdata(
        [
            tuple(min(255, round(v * 1.06)) for v in p[:3]) + (255,)
            for p in image.getdata()
        ]
    )
    images[PREFIX + "bottle_inner"] = image


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    finishes(images, image)
    body = PREFIX + "body"
    cup = PREFIX + "cup"
    inner = PREFIX + "inner"
    cool = PREFIX + "cool_inner"
    rim = PREFIX + "rim"
    tray = PREFIX + "tray"
    foot = PREFIX + "foot"
    m = Mesh()
    lathe(
        m,
        0,
        0,
        [
            (r * 0.960, z)
            for r, z in [
                (0, 0.008),
                (0.194, 0),
                (0.210, 0),
                (0.236, 0.007),
                (0.247, 0.020),
                (0.247, 0.035),
                (0.237, 0.048),
                (0.225, 0.045),
                (0.218, 0.029),
                (0, 0.029),
            ]
        ],
        tray,
        40,
    )
    profile = [
        (0, 0.029),
        (0.075, 0.029),
        (0.095, 0.040),
        (0.114, 0.062),
        (0.122, 0.105),
        (0.122, 0.142),
        (0.105, 0.190),
        (0.084, 0.235),
        (0.052, 0.273),
        (0.030, 0.302),
        (0.031, 0.340),
        (0.036, 0.390),
        (0.061, 0.406),
        (0.062, 0.425),
        (0.057, 0.429),
        (0.041, 0.429),
        (0.046, 0.413),
        (0.028, 0.390),
        (0.020, 0.351),
        (0.0195, 0.300),
        (0.045, 0.270),
        (0.078, 0.230),
        (0.100, 0.180),
        (0.111, 0.120),
        (0.106, 0.075),
        (0.075, 0.055),
        (0, 0.055),
    ]
    keys = [body] * (len(profile) - 1)
    keys[0] = keys[1] = keys[2] = foot
    for j in range(13, 17):
        keys[j] = rim
    for j in range(17, len(keys)):
        keys[j] = PREFIX + "bottle_inner"
    for j in (8, 9, 10):
        keys[j] = PREFIX + "neck"
    lathe(
        m,
        0.090,
        -0.019,
        [(r, 0.029 + (z - 0.029) * 0.89) for r, z in profile],
        keys,
        28,
    )
    # Four rims are observed; the rear cup is mostly hidden by the large vessel.
    for index, (x, y) in enumerate(
        [(-0.098, -0.082), (-0.098, 0.044), (-0.063, 0.155), (0.048, 0.147)]
    ):
        profile = [
            (0, 0.029),
            (0.036, 0.029),
            (0.042, 0.038),
            (0.045, 0.060),
            (0.052, 0.128),
            (0.055, 0.149),
            (0.052, 0.155),
            (0.045, 0.155),
            (0.043, 0.146),
            (0.039, 0.066),
            (0.029, 0.052),
            (0, 0.052),
        ]
        keys = [cup] * (len(profile) - 1)
        for j in (5, 6, 7):
            keys[j] = PREFIX + "cup_rim"
        for j in range(8, len(keys)):
            keys[j] = cool if index == 0 else inner
        scale = 0.80 if index == 0 else (1.10 if index == 1 else 1)
        lathe(
            m,
            x + 0.008,
            y + 0.008,
            [(r, 0.029 + (z - 0.029) * scale) for r, z in profile],
            keys,
            18,
        )
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    original_keys = [key for ps, key, uv in out.faces]
    out.faces = [
        (ps, key if key == tray else PREFIX + "ceramic_group", uv)
        for ps, key, uv in out.faces
    ]
    out.smooth({tray, PREFIX + "ceramic_group"})
    out.faces = [
        (ps, original_keys[i], uv) for i, (ps, key, uv) in enumerate(out.faces)
    ]
    for i, (ps, key, uv) in enumerate(out.faces):
        a, b, c = ps
        u = tuple(b[j] - a[j] for j in range(3))
        v = tuple(c[j] - a[j] for j in range(3))
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        if any(sum(n[j] * nn[j] for j in range(3)) <= 0 for nn in out.face_normals[i]):
            out.face_normals[i] = [n] * 3
    # Original neck shading follows the actual curved front; unseen rear stays sampled.
    photo = PREFIX + "neck_observed"
    if photo not in images:
        base = Image.new("RGBA", image.size, (177, 177, 170, 255))
        opaque = image.copy()
        opaque.putalpha(255)
        images[photo] = Image.composite(
            opaque, base, image.getchannel("A").point(lambda a: 255 if a >= 235 else 0)
        )
    camera = (0.612372, 0.612372, 0.5)
    for i, (ps, key, uv) in enumerate(out.faces):
        z = sum(p[2] for p in ps) / 3
        if key not in (body, PREFIX + "neck") or not 0.235 < z < 0.355:
            continue
        normal = out.face_normals[i][0]
        if (
            sum(a * b for a, b in zip(normal, camera)) < 0.25
            or normal[0] + normal[1] < 0.1
        ):
            continue
        coords = []
        for x, y, z in ps:
            x += 0.011
            y -= 0.087
            coords.append(
                (
                    (64 * (x - y) + 64 - values[4]) / (image.width - 1),
                    (224 + 32 * (x + y) - 78.383666 * z - values[5])
                    / (image.height - 1),
                )
            )
        if all(0 <= v <= 1 for p in coords for v in p):
            out.faces[i] = (ps, photo, coords)
    return (
        out.transformed(dx=0.011, dy=-0.087),
        "Pale pear-shaped open pouring vessel and four hollow handleless cups on a shallow round gray tray",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        [NAME],
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
