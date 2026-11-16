"""Distinct source dining chairs and complete kitchen furniture assemblies."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_bedroom import soft_box, planar_uv
from rocco_bathroom import connect


def wood(images, key, base, weathered=False):
    if key in images:
        return key
    rng = random.Random(key)
    image = Image.new("RGBA", (96, 128))
    bands = [rng.uniform(-1, 1) for j in range(96)]
    for y in range(128):
        for x in range(96):
            u = x + 2 * math.sin(y * 0.06) + math.sin(y * 0.17)
            grain = math.sin(u * 0.8 + math.sin(y * 0.03)) * 3 + bands[x] * 2
            mark = rng.uniform(-5, 5) if weathered else rng.uniform(-2, 2)
            worn = (
                18 * math.sin(x * 0.31 + y * 0.06) * math.sin(x * 0.09 - y * 0.04)
                if weathered
                else 0
            )
            image.putpixel(
                (x, y),
                tuple(max(0, min(255, round(c + grain + mark + worn))) for c in base)
                + (255,),
            )
    images[key] = image
    return key


def leg(mesh, x, y, height, color, width=0.025, splay=0.04):
    lower = (x + math.copysign(splay, x), y + math.copysign(splay, y), 0)
    upper = (x, y, height)
    rings = [
        [
            (p[0] + dx * r, p[1] + dy * r, p[2])
            for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
        for p, r in ((lower, width * 0.65), (upper, width))
    ]
    connect(mesh, *rings, color)
    mesh.face(rings[0][::-1], color)
    mesh.face(rings[1], color)


def back_rail(mesh, color, width, bottom, top, y, curve=0.035):
    rail = Mesh()
    soft_box(rail, 0, 0, width, top - bottom, -0.022, 0.044, color, 0.32)
    for ps, mat, uv in rail.faces:
        mesh.face(
            [
                (x, y + z - curve * (1 - (2 * x / width) ** 2), (bottom + top) / 2 + yy)
                for x, yy, z in ps[::-1]
            ],
            mat,
            uv[::-1],
        )


def timber_chair(props, images, worn):
    mesh = Mesh()
    timber = wood(
        images,
        "raccoon_kitchen_worn_oak" if worn else "raccoon_kitchen_amber_wood",
        (136, 130, 113) if worn else (131, 57, 18),
        worn,
    )
    height = 0.49 if worn else 0.51
    width, depth = (0.60, 0.56) if worn else (0.68, 0.63)
    for x in (-width * 0.43, width * 0.43):
        for y in (-depth * 0.42, depth * 0.42):
            leg(mesh, x, y, height, timber, 0.022 if worn else 0.028)
    mesh.box(
        -width * 0.45,
        width * 0.45,
        -depth * 0.43,
        depth * 0.43,
        height - 0.065,
        height,
        timber,
    )
    if worn:
        for j in range(4):
            x = -width / 2 + j * width / 4
            chamfer(
                mesh,
                x + 0.001,
                x + width / 4 - 0.001,
                -depth / 2,
                depth / 2,
                height,
                height + 0.035,
                0.012,
                timber,
            )
    else:
        soft_box(mesh, 0, 0, width, depth, height, 0.055, timber, 0.30)
    top = 1.045 if worn else 1.17
    rear = -depth * 0.43
    for side in (-1, 1):
        mesh.segment(
            (side * width * 0.43, rear, height - 0.02),
            (side * width * 0.43, rear - 0.065, top - 0.025),
            0.017 if worn else 0.020,
            timber,
            8,
        )
    back_rail(mesh, timber, width, top - (0.16 if worn else 0.18), top, rear - 0.065)
    if not worn:
        for x in (-0.21, -0.07, 0.07, 0.21):
            mesh.segment((x, rear, 0.55), (x, rear - 0.075, 1.01), 0.010, timber, 8)
    planar_uv(mesh, timber, 0.5)
    return orient(mesh, props)


def triangle_quad(mesh, points, color):
    mesh.face(points[:3], color)
    mesh.face([points[0], points[2], points[3]], color)


def teal_chair(props, images, source_art):
    mesh = Mesh()
    key = "raccoon_kitchen_teal_brocade"
    if key not in images:
        values, pixels = source_art["shisan_kitchen_8"]
        patch = pixels.crop((18, 14, 42, 32))
        texture = Image.new("RGBA", (96, 72), (25, 64, 66, 255))
        for y in range(4):
            for x in range(4):
                part = (
                    patch.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if x % 2 else patch
                )
                if y % 2:
                    part = part.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                texture.alpha_composite(part, (x * 24, y * 18))
        images[key] = texture
    steel = material(images, "raccoon_kitchen_chair_steel", (115, 119, 106))
    piping = material(images, "raccoon_kitchen_chair_piping", (167, 171, 148))
    foot = material(images, "raccoon_kitchen_chair_feet", (32, 33, 29))
    for side in (-1, 1):
        for end in (-1, 1):
            x, y = side * 0.25, end * 0.25
            mesh.segment((x * 1.15, y * 1.15, 0.045), (x, y, 0.46), 0.016, steel, 8)
            mesh.segment(
                (x * 1.15, y * 1.15, 0), (x * 1.15, y * 1.15, 0.065), 0.018, foot, 8
            )
    soft_box(mesh, 0, 0, 0.66, 0.64, 0.43, 0.080, key, 0.40)
    planar_uv(mesh, key, 0.5)
    back_start = len(mesh.faces)
    outer = []
    inner = []
    for i in range(25):
        angle = i * math.pi / 24
        bottom = 0.57 - 0.04 * math.sin(angle)
        top = 0.68 + 0.30 * math.sin(angle)
        outer.append(
            tuple(
                (
                    (0.34 + bulge) * math.cos(angle),
                    0.16 - (0.46 + bulge) * math.sin(angle),
                    z,
                )
                for z, bulge in ((bottom, 0), ((bottom + top) / 2, 0.010), (top, 0))
            )
        )
        inner.append(
            tuple(
                (
                    (0.307 - bulge) * math.cos(angle),
                    0.16 - (0.427 - bulge) * math.sin(angle),
                    z,
                )
                for z, bulge in (
                    (bottom + 0.007, 0),
                    ((bottom + top) / 2, 0.010),
                    (top - 0.007, 0),
                )
            )
        )
    for i in range(24):
        a, b = outer[i], outer[i + 1]
        c, d = inner[i], inner[i + 1]
        for j in range(2):
            triangle_quad(mesh, [a[j], a[j + 1], b[j + 1], b[j]], key)
            triangle_quad(mesh, [c[j], d[j], d[j + 1], c[j + 1]], key)
        for points in ([a[2], c[2], d[2], b[2]], [a[0], b[0], d[0], c[0]]):
            triangle_quad(mesh, points, key)
        mesh.segment(a[2], b[2], 0.005, piping, 6)
        mesh.segment(a[0], b[0], 0.004, piping, 6)
    for j in range(2):
        triangle_quad(
            mesh, [outer[0][j], inner[0][j], inner[0][j + 1], outer[0][j + 1]], key
        )
        triangle_quad(
            mesh, [outer[-1][j], outer[-1][j + 1], inner[-1][j + 1], inner[-1][j]], key
        )
    for i in (0, 24):
        mesh.segment(outer[i][0], outer[i][2], 0.005, piping, 6)
    for j in range(back_start, len(mesh.faces)):
        ps, mat, uv = mesh.faces[j]
        if mat == key:
            mesh.faces[j] = (
                ps,
                mat,
                [
                    (
                        max(0, min(1, math.atan2(0.16 - y, x) / math.pi)),
                        max(0, min(1, (0.98 - z) / 0.55)),
                    )
                    for x, y, z in ps
                ],
            )
    return orient(mesh, props)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_kitchen_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if 8 <= index <= 11:
        if source_art is None:
            raise ValueError("Teal chair requires the verified fabric reference")
        return (
            teal_chair(props, images, source_art),
            "Raccoon reference teal curved upholstered chair with open arm gaps",
        )
    if 20 <= index <= 27:
        return timber_chair(props, images, index >= 24), (
            "Raccoon reference worn plank chair"
            if index >= 24
            else "Raccoon reference amber spindle-back chair"
        )
    return None
