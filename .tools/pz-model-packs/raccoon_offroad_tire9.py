"""One flat off-road wheel with a closed rubber annulus and recessed rusty rim."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv
from raccoon_offroad_tire5 import lug as rounded_lug, project_observed_rubber

NAME = "shisan_furniture_4_24"


def textures(images, values, image, source_art):
    rubber = "tire9_source_rubber"
    rust = "tire9_source_rust"
    if rubber in images:
        return rubber, rust
    if source_art:
        values, image = source_art[NAME]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(image, (values[4], values[5]))
    for key, box in ((rubber, (36, 207, 47, 218)), (rust, (60, 204, 70, 209))):
        patch = c.crop(box)
        assert min(patch.getchannel("A").getdata()) > 240, "finish outside source"
        patch.putalpha(255)
        images[key] = patch.resize((48, 48), Image.Resampling.BICUBIC)
    return rubber, rust


def annular_loft(m, profile, key, sides=32):
    rings = [
        [
            (r * math.cos(i * math.tau / sides), r * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(sides):
            j = (i + 1) % sides
            for ps in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                m.face(ps, key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    m = Mesh()
    rubber, rust = textures(images, values, image, source_art)
    bead = material(images, "tire9_worn_bead", (158, 157, 145))
    dark = material(images, "tire9_recess", (36, 27, 24))
    annular_loft(
        m,
        [
            (0.208, 0.037),
            (0.355, 0),
            (0.412, 0.036),
            (0.430, 0.089),
            (0.433, 0.203),
            (0.412, 0.267),
            (0.369, 0.308),
            (0.236, 0.279),
            (0.204, 0.246),
            (0.193, 0.090),
        ],
        rubber,
    )
    for i in range(8):
        for lo, hi, shift, shear in (
            (0.015, 0.140, 0, 2.1),
            (0.145, 0.263, 0.020, -2.1),
        ):
            part = Mesh()
            rounded_lug(part, i * math.tau / 8, lo, hi, shift, rubber, shear)
            for ps, k, u in part.faces:
                m.face(
                    [
                        (x * 0.43 / 0.465, y * 0.43 / 0.465, z * 0.335 / 0.27)
                        for x, y, z in ps
                    ],
                    k,
                    u,
                )
    # Recessed rim bowl and the hub annulus leave a genuine open axle hole.
    annular_loft(
        m,
        [
            (0.205, 0.278),
            (0.190, 0.247),
            (0.180, 0.220),
            (0.146, 0.190),
            (0.058, 0.190),
            (0.055, 0.172),
            (0.145, 0.172),
            (0.194, 0.213),
            (0.211, 0.264),
        ],
        rust,
    )
    m.torus(0, 0, 0.276, 0.207, 0.006, bead, 32, 4)
    m.torus(0, 0, 0.195, 0.058, 0.005, rust, 24, 4)
    for i in range(5):
        a = i * math.tau / 5 + 0.25
        m.frustum(
            0.103 * math.cos(a),
            0.103 * math.sin(a),
            0.190,
            0.010,
            0.010,
            0.002,
            dark,
            8,
        )
    for key in (rubber, rust, bead, dark):
        planar_uv(m, key, 0.15)
    m.faces = [([(x, y, z * 1.12) for x, y, z in ps], k, u) for ps, k, u in m.faces]
    m = m.transformed(dx=0.075, dy=0.025)
    project_observed_rubber(
        m,
        images,
        "tire9_observed_rubber",
        values,
        image,
        (66, 208, 24, 16),
        {rubber},
        0.35,
        (58, 60, 64),
    )
    return (
        m,
        "One flat off-road tire, chunky chevron lugs, recessed rusty rim bowl, worn bead and open central axle hole",
    )
