"""Wall bracket, wrought hooks, sagging chain and five irregular cured cuts."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_trophies import curve
from rocco_bathroom import connect


def source_point(px, py, x=0.10):
    y = x - (px - 64) / 64
    return x, y, (224 + 32 * (x + y) - py) / 78.383666


def wire(mesh, points, radius, color, smooth=2):
    points = curve(points, smooth) if smooth else points
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, radius, color, 6)


def oval_link(mesh, center, tangent, radius, cross, color):
    axis = tuple(v / math.sqrt(sum(q * q for q in tangent)) for v in tangent)
    u = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    dot = sum(a * b for a, b in zip(axis, u))
    u = tuple(u[i] - dot * axis[i] for i in range(3))
    length = math.sqrt(sum(q * q for q in u))
    u = tuple(q / length for q in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    across = v if cross else u
    normal = (
        axis[1] * across[2] - axis[2] * across[1],
        axis[2] * across[0] - axis[0] * across[2],
        axis[0] * across[1] - axis[1] * across[0],
    )
    rings = []
    for j in range(8):
        t = j * math.tau / 8
        p = tuple(
            center[i]
            + radius * (axis[i] * 1.4 * math.cos(t) + across[i] * 0.72 * math.sin(t))
            for i in range(3)
        )
        out = tuple(axis[i] * math.cos(t) + across[i] * math.sin(t) for i in range(3))
        rings.append(
            [
                tuple(
                    p[i]
                    + 0.0035
                    * (
                        out[i] * math.cos(k * math.tau / 3)
                        + normal[i] * math.sin(k * math.tau / 3)
                    )
                    for i in range(3)
                )
                for k in range(3)
            ]
        )
    for a, b in zip(rings, rings[1:] + rings[:1]):
        connect(mesh, a, b, color, False)


def cut(mesh, rows, x, depth, back):
    rings = []
    maximum = max(r[2] for r in rows)
    low = min(r[1] for r in rows)
    high = max(r[1] for r in rows)
    for row, (px, py, width) in enumerate(rows):
        cx, cy, cz = source_point(px, py, x)
        radius = depth * math.sqrt(width / maximum)
        rings.append(
            [
                (
                    cx + radius * math.cos(i * math.tau / 12),
                    cy - width / 64 * math.sin(i * math.tau / 12),
                    cz,
                )
                for i in range(12)
            ]
        )
    mesh.face(rings[0][::-1], back)
    for row in range(len(rings) - 1):
        v0 = (rows[row][1] - low) / (high - low)
        v1 = (rows[row + 1][1] - low) / (high - low)
        for i in range(12):
            j = (i + 1) % 12
            points = [
                rings[row][i],
                rings[row][j],
                rings[row + 1][j],
                rings[row + 1][i],
            ]
            uv = [(i / 12, v0), ((i + 1) / 12, v0), ((i + 1) / 12, v1), (i / 12, v1)]
            mesh.face(points[:3], back, uv[:3])
            mesh.face([points[0], points[2], points[3]], back, [uv[0], uv[2], uv[3]])
    mesh.face(rings[-1], back)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_kitchen_{i}" for i in range(12, 16)
    }:
        return None
    if source_art is None:
        raise ValueError("Hanging cuts require the source artwork")
    mesh = Mesh()
    iron = material(images, "raccoon_meat_bracket", (103, 59, 36))
    black = material(images, "raccoon_meat_hooks", (45, 42, 36))
    steel = material(images, "raccoon_meat_chain", (117, 122, 112))
    a = source_point(94, 10)
    b = source_point(94, 77)
    mesh.segment(a, b, 0.021, iron, 8)
    mesh.segment(source_point(94, 16), source_point(43, 42), 0.025, iron, 8)
    for px, py in ((94, 11), (94, 76)):
        mesh.ellipsoid(*source_point(px, py), 0.028, 0.028, 0.025, iron, 8, 4)
    for points in (
        ((94, 37), (78, 33), (82, 23)),
        ((79, 32), (68, 37), (68, 32)),
        ((63, 39), (51, 47), (52, 40)),
    ):
        wire(mesh, [source_point(*p) for p in points], 0.010, iron, 3)
    for px, py in ((44, 43), (54, 38), (64, 33), (75, 28), (85, 23)):
        wire(
            mesh,
            [
                source_point(px, py),
                source_point(px, py + 9),
                source_point(px + 2, py + 15),
                source_point(px + 5, py + 14),
                source_point(px + 5, py + 11),
            ],
            0.008,
            black,
            2,
        )
    chain = curve(
        [source_point(*p) for p in ((48, 59), (52, 76), (67, 88), (83, 83), (94, 71))],
        5,
    )
    for i, p in enumerate(chain):
        before = chain[max(0, i - 1)]
        after = chain[min(len(chain) - 1, i + 1)]
        oval_link(
            mesh, p, tuple(b - a for a, b in zip(before, after)), 0.025, i % 2, steel
        )
    pixels = source_art["shisan_kitchen_13"][1]
    for key, rect in (
        ("pale", (81, 91, 91, 137)),
        ("dark", (36, 119, 44, 159)),
        ("fat", (53, 116, 74, 176)),
    ):
        back = "raccoon_cured_meat_" + key
        if back not in images:
            images[back] = pixels.crop(rect).resize((32, 64), Image.Resampling.BICUBIC)
    parts = [
        (
            0.02,
            0.065,
            "dark",
            [(60, 106, 1), (62, 118, 5), (58, 140, 5), (57, 163, 3), (55, 166, 1)],
        ),
        (
            0.00,
            0.070,
            "fat",
            [(80, 115, 1), (85, 125, 5), (84, 147, 5), (85, 167, 2), (85, 174, 1)],
        ),
        (
            0.08,
            0.070,
            "dark",
            [
                (68, 112, 2),
                (68, 122, 6),
                (69, 142, 7),
                (69, 163, 7),
                (69, 180, 4),
                (70, 184, 1),
            ],
        ),
        (
            0.18,
            0.075,
            "pale",
            [
                (50, 83, 1),
                (53, 92, 5),
                (56, 103, 10),
                (53, 120, 10),
                (46, 139, 4),
                (42, 148, 1),
            ],
        ),
        (
            0.14,
            0.080,
            "fat",
            [
                (86, 101, 1),
                (87, 106, 7),
                (94, 116, 9),
                (98, 130, 10),
                (93, 141, 8),
                (91, 147, 1),
            ],
        ),
    ]
    for x, depth, key, rows in parts:
        top = source_point(rows[0][0], rows[0][1], x)
        nearest = min(chain, key=lambda p: math.dist(p, top))
        wire(mesh, [nearest, (top[0], top[1], top[2] + 0.055), top], 0.006, black, 1)
        cut(mesh, rows, x, depth, "raccoon_cured_meat_" + key)
    return (
        orient(mesh, props),
        "Raccoon reference wall bracket with linked chain hooks and five solid cured cuts",
    )
