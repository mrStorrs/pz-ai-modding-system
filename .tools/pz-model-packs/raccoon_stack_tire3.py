"""Five stacked agricultural tires with broad curved lugs and rusty top wheel."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_offroad_tire5 import project_observed_rubber

NAME = "shisan_furniture_4_18"
PREFIX = "stack_tire3_"


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def lathe(m, profile, key, sides=20):
    for j, (r, z) in enumerate(profile):
        rn, zn = profile[(j + 1) % len(profile)]
        for i in range(sides):
            t = i * math.tau / sides
            tn = (i + 1) * math.tau / sides
            m.face(
                [
                    (r * math.cos(t), r * math.sin(t), z),
                    (r * math.cos(tn), r * math.sin(tn), z),
                    (rn * math.cos(tn), rn * math.sin(tn), zn),
                    (rn * math.cos(t), rn * math.sin(t), zn),
                ],
                key,
                [
                    (i / sides, j / len(profile)),
                    ((i + 1) / sides, j / len(profile)),
                    ((i + 1) / sides, (j + 1) / len(profile)),
                    (i / sides, (j + 1) / len(profile)),
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    rubber = material(images, "rubber", (45, 47, 44))
    wear = rubber
    rust = material(images, "rust", (129, 72, 47))
    edge = material(images, "rim_lip", (184, 177, 163))
    hub = material(images, "hub", (149, 101, 82))
    bolt = material(images, "bolt_marks", (59, 56, 49))
    if images[rust].size == (8, 8):
        patch = image.crop((42, 18, 48, 20)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Top wheel rust sample crosses source alpha")
        images[rust] = patch.resize((32, 16), Image.Resampling.BICUBIC)
    tire = Mesh()
    sides = 51
    profile = [
        (0.200, -0.11, 0, 0),
        (0.355, -0.135, 0, 0),
        (0.455, -0.09, 0.037, 0.045),
        (0.478, -0.04, 0.027, 0),
        (0.478, 0.06, 0.027, -0.028),
        (0.465, 0.135, 0.040, 0.045),
        (0.335, 0.135, 0.026, 0.072),
        (0.200, 0.105, 0, 0),
    ]
    rings = []
    for r, z, raise_r, shift in profile:
        rings.append(
            [
                (
                    (r + raise_r * (i % 3 != 0))
                    * math.cos(i * math.tau / sides + shift),
                    (r + raise_r * (i % 3 != 0))
                    * math.sin(i * math.tau / sides + shift),
                    z,
                )
                for i in range(sides)
            ]
        )
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(sides):
            j = (i + 1) % sides
            tire.face([a[i], a[j], b[j], b[i]], rubber)
    m = Mesh()
    centers = []
    offsets = [(0, 0), (0.012, -0.006), (-0.008, 0.010), (0.008, 0.006), (0, 0)]
    for i, (dx, dy) in enumerate(offsets):
        z = 0.135 + i * 0.266
        centers.append((dx - 0.012, dy + 0.012, z))
        m.add(tire.transformed(degrees=i * 7, dx=dx - 0.012, dy=dy + 0.012, dz=z))
    # Only the exposed top wheel needs its steel dish; lower cavities remain open.
    metal = Mesh()
    lathe(
        metal,
        [
            (0.198, -0.09),
            (0.209, 0.103),
            (0.188, 0.103),
            (0.164, 0.035),
            (0.045, 0.020),
            (0.045, -0.005),
            (0.155, -0.005),
            (0.198, 0.005),
        ],
        rust,
    )
    lathe(metal, [(0.198, 0.098), (0.212, 0.098), (0.212, 0.110), (0.198, 0.110)], edge)
    lathe(metal, [(0.045, 0.021), (0.144, 0.021), (0.144, 0.034), (0.045, 0.034)], hub)
    for i in range(5):
        t = i * math.tau / 5
        metal.frustum(
            0.099 * math.cos(t),
            0.099 * math.sin(t),
            0.035,
            0.012,
            0.012,
            0.008,
            bolt,
            6,
        )
    x, y, z = centers[-1]
    m.add(metal.transformed(dx=x, dy=y, dz=z))
    m.faces = [
        (
            [
                ((x + 0.012) * 0.95 - 0.012, (y - 0.012) * 0.95 + 0.012, z)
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
        PREFIX + "observed_rubber",
        values,
        image,
        (60, 121, 21, 13),
        {rubber, wear},
        1.30,
        (58, 60, 64),
    )
    return (
        m,
        "Five contacting chunky agricultural tires, curved chevron tread and recessed rusty top wheel with open axle bore",
    )
