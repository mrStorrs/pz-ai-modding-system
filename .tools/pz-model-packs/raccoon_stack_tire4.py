"""Four contacting off-road wheels with curved integral tread and a top rusty rim."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv
from raccoon_offroad_tire5 import project_observed_rubber

NAME = "shisan_furniture_4_19"


def textures(images, values, image, source_art):
    keys = (
        "stack_tire4_source_rubber",
        "stack_tire4_source_rust",
        "stack_tire4_source_wear",
    )
    if keys[0] in images:
        return keys
    if source_art:
        values, image = source_art[NAME]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(image, (values[4], values[5]))
    for key, box in zip(
        keys, ((30, 145, 41, 156), (54, 142, 64, 147), (73, 160, 78, 164))
    ):
        patch = c.crop(box)
        assert (
            min(patch.getchannel("A").getdata()) > 240
        ), "finish includes source alpha"
        patch.putalpha(255)
        images[key] = patch.resize((48, 48), Image.Resampling.BICUBIC)
    return keys


def tire(mesh, rubber, wear, phase=0):
    sides = 54
    # The broad raised tread is part of the closed curved casing, with deep gaps.
    profile = (
        (0.203, 0.035, 0, 0),
        (0.348, 0, 0, 0),
        (0.416, 0, 0.037, 0.045),
        (0.420, 0.150, 0.041, -0.028),
        (0.407, 0.260, 0.037, 0.045),
        (0.349, 0.310, 0.026, 0.072),
        (0.211, 0.272, 0, 0),
        (0.192, 0.085, 0, 0),
    )
    rings = []
    for r, z, raise_r, shift in profile:
        row = []
        for i in range(sides):
            crest = 1 if i % 3 in (1, 2) else 0
            a = i * math.tau / sides + phase + shift
            rr = r + raise_r * crest
            row.append((rr * math.cos(a), rr * math.sin(a), z))
        rings.append(row)
    for k, (a, b) in enumerate(zip(rings, rings[1:] + rings[:1])):
        for i in range(sides):
            j = (i + 1) % sides
            # Broad shoulder wear follows the raised tread, without metal on rubber.
            mat = wear if k in (3, 4) and i % 3 == 1 and (i // 3) % 3 == 1 else rubber
            mesh.face([a[i], a[j], b[j]], mat)
            mesh.face([a[i], b[j], b[i]], mat)


def rim(mesh, rust, bead, recess):
    sides = 24
    profile = (
        (0.204, 0.277),
        (0.189, 0.246),
        (0.176, 0.217),
        (0.145, 0.190),
        (0.038, 0.190),
        (0.035, 0.173),
        (0.145, 0.173),
        (0.194, 0.214),
        (0.211, 0.264),
    )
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
            mesh.face([a[i], a[j], b[j]], rust)
            mesh.face([a[i], b[j], b[i]], rust)
    mesh.torus(0, 0, 0.277, 0.207, 0.006, bead, 24, 4)
    for i in range(5):
        a = i * math.tau / 5 + 0.3
        mesh.frustum(
            0.103 * math.cos(a),
            0.103 * math.sin(a),
            0.190,
            0.010,
            0.010,
            0.002,
            recess,
            8,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    rubber, rust, wear = textures(images, values, image, source_art)
    bead = material(images, "stack_tire4_worn_bead", (184, 177, 163))
    recess = material(images, "stack_tire4_bolt_recess", (35, 26, 24))
    out = Mesh()
    for layer in range(4):
        part = Mesh()
        tire(part, rubber, wear, phase=layer * 0.065)
        if layer == 3:
            rim(part, rust, bead, recess)
        # Closely contacting shoulder/lug volumes represent the compressed source stack.
        for j, (ps, key, uv) in enumerate(part.faces):
            part.faces[j] = ([(x, y, z * 0.965) for x, y, z in ps], key, uv)
        for key in (rubber, rust, wear, bead, recess):
            if any(mat == key for ps, mat, uv in part.faces):
                planar_uv(part, key, 0.15)
        out.add(
            part.transformed(
                dx=0.015 - layer * 0.0078, dy=0.036 + layer * 0.0078, dz=layer * 0.277
            )
        )
    project_observed_rubber(
        out,
        images,
        "stack_tire4_observed_rubber",
        values,
        image,
        (63, 143, 24, 16),
        {rubber, wear},
        1.10,
        (58, 60, 64),
    )
    return (
        out,
        "Four closely contacting flat off-road tires, integral broad curved tread, real annular bores and one visible recessed rusty top rim",
    )
