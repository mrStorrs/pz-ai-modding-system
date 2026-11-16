"""Two-cell yellow medical trolley with a raised backrest and an open folding chassis."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect
from raccoon_bedroom import planar_uv


def palette(images, art):
    c = {
        k: material(images, "raccoon_gurney_" + k, rgb)
        for k, rgb in {
            "chrome": (194, 199, 181),
            "dark": (52, 53, 42),
            "wheel": (54, 52, 39),
            "strap": (212, 215, 191),
            "yellow": (214, 207, 88),
        }.items()
    }
    key = "raccoon_gurney_source_cushion"
    if key not in images:
        images[key] = (
            art["shisan_furniture_1_121"][1]
            .crop((51, 10, 65, 22))
            .resize((48, 40), Image.Resampling.BICUBIC)
        )
    c["cloth"] = key
    return c


def cushion(mesh, y0, y1, c, back=False):
    part = Mesh()
    rings = []
    for inset, z in ((0.012, 0.805), (0, 0.825), (0.008, 0.864), (0.025, 0.875)):
        points = []
        for cx, cy, start in (
            (0.32 - inset, y1 - 0.030 - inset, 0),
            (-0.32 + inset, y1 - 0.030 - inset, 90),
            (-0.32 + inset, y0 + 0.030 + inset, 180),
            (0.32 - inset, y0 + 0.030 + inset, 270),
        ):
            for i in range(3):
                angle = math.radians(start + i * 45)
                points.append(
                    (cx + 0.030 * math.cos(angle), cy + 0.030 * math.sin(angle), z)
                )
        rings.append(points)
    part.face(rings[0][::-1], c["yellow"])
    for a, b in zip(rings, rings[1:]):
        connect(part, a, b, c["cloth"])
    part.face(rings[-1], c["cloth"])
    planar_uv(part, c["cloth"], 0.4)
    if back:
        theta = math.radians(28)
        for points, color, uv in part.faces:
            mesh.face(
                [
                    (
                        x,
                        0.20
                        + (y - 0.20) * math.cos(theta)
                        + (z - 0.805) * math.sin(theta),
                        0.805
                        - (y - 0.20) * math.sin(theta)
                        + (z - 0.805) * math.cos(theta),
                    )
                    for x, y, z in points
                ],
                color,
                uv,
            )
    else:
        mesh.add(part)


def chassis(mesh, c):
    for x in (-0.33, 0.33):
        for y in (-0.32, 1.34):
            mesh.segment(
                (x - 0.018, y, 0.05), (x + 0.018, y, 0.05), 0.05, c["wheel"], 12
            )
            mesh.segment(
                (x - 0.019, y, 0.05), (x - 0.021, y, 0.05), 0.021, c["chrome"], 10
            )
            mesh.box(
                x - 0.026, x + 0.026, y - 0.018, y + 0.018, 0.085, 0.125, c["chrome"]
            )
            mesh.segment((x, y, 0.12), (x, y, 0.17), 0.014, c["chrome"], 8)
        mesh.segment((x, -0.32, 0.16), (x, 1.34, 0.16), 0.014, c["chrome"], 8)
        mesh.segment((x, -0.30, 0.18), (x, 1.28, 0.77), 0.011, c["chrome"], 8)
        mesh.segment((x, 1.28, 0.18), (x, -0.30, 0.77), 0.011, c["chrome"], 8)
        mesh.segment(
            (x - 0.015, 0.49, 0.475), (x + 0.015, 0.49, 0.475), 0.022, c["dark"], 10
        )
        mesh.segment((x, -0.34, 0.775), (x, 1.42, 0.775), 0.014, c["chrome"], 8)
        mesh.segment((x, 0.20, 0.785), (x, -0.36, 1.08), 0.014, c["chrome"], 8)
    for y in (-0.32, 1.34):
        mesh.segment((-0.33, y, 0.16), (0.33, y, 0.16), 0.014, c["chrome"], 8)
    for y in (0.20, 0.75, 1.42):
        mesh.segment((-0.33, y, 0.775), (0.33, y, 0.775), 0.012, c["chrome"], 8)
    for x in (-0.355, 0.355):
        mesh.segment((x, 0.40, 0.80), (x, 0.40, 0.95), 0.010, c["chrome"], 8)
        mesh.segment((x, 1.18, 0.80), (x, 1.18, 0.95), 0.010, c["chrome"], 8)
        path = [
            (x, 0.40, 0.95),
            (x, 0.42, 0.985),
            (x, 0.45, 1.00),
            (x, 1.13, 1.00),
            (x, 1.16, 0.985),
            (x, 1.18, 0.95),
        ]
        for a, b in zip(path, path[1:]):
            mesh.segment(a, b, 0.010, c["chrome"], 8)
    for x in (-0.34, 0.34):
        mesh.segment((x, 1.42, 0.775), (x, 1.49, 0.72), 0.012, c["chrome"], 8)
    mesh.segment((-0.34, 1.49, 0.72), (0.34, 1.49, 0.72), 0.012, c["chrome"], 8)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furniture_1_{i}" for i in (120, 121, 122, 123)
    }:
        return None
    if source_art is None:
        raise ValueError("Medical trolley requires its yellow source cushion")
    c = palette(images, source_art)
    mesh = Mesh()
    chassis(mesh, c)
    cushion(mesh, -0.43, 0.20, c, True)
    cushion(mesh, 0.21, 0.77, c)
    cushion(mesh, 0.78, 1.45, c)
    for y in (0.50, 1.10):
        mesh.box(-0.35, 0.35, y - 0.020, y + 0.020, 0.876, 0.883, c["strap"])
        mesh.box(0.07, 0.13, y - 0.024, y + 0.024, 0.883, 0.888, c["chrome"])
    return (
        orient(mesh, props),
        "Raccoon reference medical trolley with raised backrest belts guardrails and open folding caster chassis",
    )
