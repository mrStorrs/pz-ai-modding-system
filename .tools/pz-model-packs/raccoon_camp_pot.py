"""A hollow rusted camp pot suspended from a thin chained tripod above charred sticks."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_hanging_meat import oval_link
from raccoon_bedroom import planar_uv


def palette(images, art):
    c = {
        key: material(images, "raccoon_camp_pot_" + key, rgb)
        for key, rgb in {
            "rust": (124, 65, 35),
            "wood": (92, 83, 58),
            "char": (39, 38, 29),
            "ash": (62, 61, 46),
        }.items()
    }
    source = art["shisan_furniture_1_127"][1]
    for key, box, base in (
        ("outside", (36, 97, 51, 102), (115, 63, 33)),
        ("inside", (34, 85, 49, 94), (132, 78, 41)),
        ("pole", (39, 24, 42, 61), (135, 75, 40)),
    ):
        name = "raccoon_camp_pot_source_" + key
        if name not in images:
            sample = (
                source.transform(
                    (12, 96),
                    Image.Transform.QUAD,
                    (47.5, 25, 58, 65, 61, 65, 50.5, 25),
                    Image.Resampling.BICUBIC,
                )
                if key == "pole"
                else source.crop(box).resize((32, 48), Image.Resampling.BICUBIC)
            )
            opaque = Image.new("RGBA", sample.size, base + (255,))
            opaque.alpha_composite(sample)
            images[name] = opaque
        c[key] = name
    return c


def bowl(mesh, c):
    profile = (
        (0, 0.040),
        (0.065, 0.045),
        (0.13, 0.10),
        (0.18, 0.20),
        (0.174, 0.305),
        (0.162, 0.305),
        (0.167, 0.20),
        (0.115, 0.115),
        (0.055, 0.065),
        (0, 0.065),
    )
    rings = [
        [
            (
                radius * math.cos(i * math.tau / 12) - 0.10,
                radius * math.sin(i * math.tau / 12) - 0.04,
                z,
            )
            for i in range(12)
        ]
        for radius, z in profile
    ]
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(12):
            k = (i + 1) % 12
            points = [a[i], a[k], b[k], b[i]]
            mesh.face(
                points,
                c["outside"] if j < 5 else c["inside"],
                [
                    (i / 12, (a[i][2] - 0.04) / 0.265),
                    ((i + 1) / 12, (a[k][2] - 0.04) / 0.265),
                    ((i + 1) / 12, (b[k][2] - 0.04) / 0.265),
                    (i / 12, (b[i][2] - 0.04) / 0.265),
                ],
            )


def tripod(mesh, c):
    center = (-0.10, -0.04)
    for i, (x, y) in enumerate(((-0.344, 0.406), (0.469, 0.031), (-0.461, -0.570))):
        mesh.frustum(x, y, 0, 0.012, 0.012, 0.012, c["rust"], 8)
        tip = (
            center[0] + (i - 1) * 0.025,
            center[1] + (0.012 if i == 1 else -0.012),
            1.32 + (i == 1) * 0.04,
        )
        mesh.segment((x, y, 0.012), tip, 0.010, c["pole"], 8)
    for z in (1.265, 1.285, 1.305):
        points = [
            (
                center[0] + 0.040 * math.cos(i * math.tau / 12),
                center[1] + 0.040 * math.sin(i * math.tau / 12),
                z,
            )
            for i in range(13)
        ]
        for a, b in zip(points, points[1:]):
            mesh.segment(a, b, 0.005, c["rust"], 4)
    mesh.frustum(center[0], center[1], 1.305, 0.045, 0.038, 0.012, c["rust"], 12)
    for i in range(35):
        oval_link(
            mesh,
            (-0.10, -0.04, 0.45 + i * 0.0235),
            (0, 0, 1),
            0.0085,
            bool(i % 2),
            c["rust"],
        )
    for i in range(3):
        angle = i * math.tau / 3
        mesh.segment(
            (-0.10, -0.04, 0.45),
            (-0.10 + 0.17 * math.cos(angle), -0.04 + 0.17 * math.sin(angle), 0.307),
            0.0045,
            c["rust"],
            6,
        )


def firewood(mesh, c):
    mesh.frustum(-0.10, -0.04, 0, 0.12, 0.11, 0.006, c["char"], 12)
    for i in range(7):
        angle = i * math.tau / 7
        x, y = math.cos(angle), math.sin(angle)
        mesh.segment(
            (-0.10 - x * 0.12, -0.04 - y * 0.12, 0.023),
            (-0.10 + x * 0.14, -0.04 + y * 0.14, 0.023),
            0.017,
            c["wood"] if i % 2 else c["ash"],
            6,
        )
        mesh.segment(
            (-0.10 - x * 0.055, -0.04 - y * 0.055, 0.025),
            (-0.10 + x * 0.06, -0.04 + y * 0.06, 0.025),
            0.019,
            c["char"],
            6,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_furniture_1_127":
        return None
    if source_art is None:
        raise ValueError("Camp pot requires its verified rusted source finishes")
    mesh = Mesh()
    c = palette(images, source_art)
    bowl(mesh, c)
    tripod(mesh, c)
    firewood(mesh, c)
    planar_uv(mesh, c["pole"], 0.3)
    return (
        orient(mesh, props),
        "Raccoon reference hollow rusted camp pot with linked suspension tripod and charred firewood",
    )
