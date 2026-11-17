"""Two stacked off-road wheel/tire assemblies with physical chevron tread."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_offroad_tire5 import lug as rounded_lug, project_observed_rubber

NAMES = {"shisan_furniture_4_21"}
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def solid(images, key, rgb):
    key = "tire6_" + key
    if key not in images:
        images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
    return key


def materials(images, source_art):
    rubber = "tire6_source_rubber"
    rust = "tire6_source_rust"
    if rubber not in images:
        v, im = source_art["shisan_furniture_4_21"]
        c = Image.new("RGBA", (128, 256))
        c.paste(im, (v[4], v[5]))
        for key, bounds in ((rubber, (57, 170, 64, 174)), (rust, (62, 183, 71, 187))):
            patch = c.crop(bounds)
            if patch.getextrema()[3][0] < 200:
                raise ValueError("Wheel material sample intersects source alpha")
            patch.putalpha(255)
            images[key] = patch.resize((32, 16))
    return rubber, rust


def lathe(m, profile, key, sides=40):
    rows = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    # The cross-section is CCW in radius/Z; theta followed by profile points outward.
    for j, a in enumerate(rows):
        b = rows[(j + 1) % len(rows)]
        for i in range(sides):
            k = (i + 1) % sides
            m.face(
                [a[i], a[k], b[k], b[i]],
                key,
                [
                    (i / sides, j / len(rows)),
                    ((i + 1) / sides, j / len(rows)),
                    ((i + 1) / sides, (j + 1) / len(rows)),
                    (i / sides, (j + 1) / len(rows)),
                ],
            )


def wheel(m, z, rubber, rust, tread, bead, metal, dark, upper):
    profile = [
        (0.185, z + 0.045),
        (0.35, z + 0.018),
        (0.46, z + 0.055),
        (0.478, z + 0.143),
        (0.46, z + 0.232),
        (0.335, z + 0.279),
        (0.195, z + 0.266),
        (0.176, z + 0.075),
    ]
    lathe(m, profile, rubber, 32)
    for i in range(8):
        for lo, hi, shift, shear in (
            (0.015, 0.140, 0, 2.1),
            (0.145, 0.263, 0.020, -2.1),
        ):
            part = Mesh()
            rounded_lug(
                part,
                i * math.tau / 8,
                lo,
                hi,
                (0.06 if upper else 0) + shift,
                tread,
                shear,
            )
            part.faces = [
                (
                    [
                        (x * 0.478 / 0.465, y * 0.478 / 0.465, z0 * 0.285 / 0.270 + z)
                        for x, y, z0 in ps
                    ],
                    k,
                    u,
                )
                for ps, k, u in part.faces
            ]
            m.add(part)
    rim = [
        (0.037, z + 0.155),
        (0.153, z + 0.155),
        (0.187, z + 0.245),
        (0.18, z + 0.259),
        (0.168, z + 0.247),
        (0.115, z + 0.175),
        (0.037, z + 0.175),
    ]
    lathe(m, rim, rust, 24 if upper else 12)
    lathe(
        m,
        [
            (0.177, z + 0.246),
            (0.184, z + 0.256),
            (0.180, z + 0.262),
            (0.174, z + 0.250),
        ],
        metal,
        20,
    )
    lathe(m, [(0.185, z + 0.250), (0.194, z + 0.261), (0.189, z + 0.269)], bead, 24)
    if upper:
        for i in range(5):
            a = i * math.tau / 5
            m.frustum(
                0.073 * math.cos(a),
                0.073 * math.sin(a),
                z + 0.176,
                0.012,
                0.012,
                0.002,
                dark,
                8,
            )
        lathe(
            m,
            [
                (0.037, z + 0.157),
                (0.044, z + 0.157),
                (0.047, z + 0.177),
                (0.037, z + 0.177),
            ],
            dark,
            20,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Tire6 requires original source_art")
    rubber, rust = materials(images, source_art)
    tread = solid(images, "tread", (64, 66, 61))
    bead = solid(images, "bead", (50, 48, 40))
    metal = solid(images, "rim_worn_edge", (184, 177, 163))
    dark = solid(images, "hub_recess", (37, 27, 24))
    m = Mesh()
    wheel(m, 0, rubber, rust, tread, bead, metal, dark, False)
    wheel(m, 0.285, rubber, rust, tread, bead, metal, dark, True)
    # The lower wheel's rounded profile touches the floor at its lowest annular band.
    floor = min(p[2] for ps, k, u in m.faces for p in ps)
    m.faces = [
        (
            [
                (x * 0.9 + 0.01171875, y * 0.9 - 0.01171875, (z - floor) * 1.097)
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]
    project_observed_rubber(
        m,
        images,
        "tire6_observed_rubber_finish",
        values,
        image,
        (66, 184, 23, 17),
        {rubber, tread},
        0.57,
        (58, 60, 66),
    )
    return (
        m,
        "Two stacked horizontal off-road tires with chevron tread, rusty dished rims and open axle bores",
    )
