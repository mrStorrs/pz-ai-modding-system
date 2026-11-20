"""Source-shaped floor rack sections for the HavenFall bike stand."""

import math
import random
from hashlib import sha256
from PIL import Image
from model_geometry import Mesh


OWNER = "HavenFall"
AUDITED = {
    "HavenFall-Storage-02_10": (
        (891, 426, 81, 59, 36, 187, 128, 256),
        "67cbf4c89bb7946695e243e8c214e7c1349765ad7457c98c92b5b4b6f86092ac",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_11": (
        (717, 598, 83, 60, 21, 181, 128, 256),
        "c6110385e0a169f1b7536bd18fd33b643276ecfb0b6db9d54a82d05b59d18cc6",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "1,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_20": (
        (545, 760, 83, 60, 24, 181, 128, 256),
        "1801dab6e10ab1819ea51d5c2b7285da98b3b5000d8a05741dfdf87a7ab4a4b0",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_21": (
        (253, 0, 117, 219, 11, 27, 128, 256),
        "d9bbeb647580499e5c82664d972146659d9b0d59b997750d79990ecd07e89b63",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "1,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_22": (
        (372, 0, 113, 217, 0, 27, 128, 256),
        "b7e24b9d746c9ece660089de9eae29975e7b2817a59666c12f1b9f66c726dc0e",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "0,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_23": (
        (924, 757, 54, 249, 43, 0, 128, 256),
        "4f1b5ab1662b7aa645a324f2ab16f3b230187e15b1f9d8aff549bfa889ced3d6",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "1,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_8": (
        (219, 990, 54, 30, 31, 219, 128, 256),
        "80a86dd78b57e563c15639ab690c916db9940e8e895c1f5708ea27979b3f4582",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "0,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_9": (
        (158, 990, 59, 30, 15, 214, 128, 256),
        "b7a8ff43afed31100a393f2d74493a6fca7f3efec490c0953778463fb3a187ea",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_bike01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "20",
            "SpriteGridPos": "1,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
}
NAMES = tuple(AUDITED)
FIXED_POSES = {
    8: ((0.133, 0.233), (0.945, 0.9675, 0.8), (0.0, 0.0)),
    9: ((-0.077, 0.225), (0.945, 1.0325, 0.65), (-0.00390625, 0.00390625)),
    10: ((0.105, -0.087), (0.9675, 1.16, 0.77), (0.0, 0.015625)),
    11: ((-0.085, -0.067), (0.9675, 1.105, 0.85), (0.0234375, 0.0078125)),
    20: ((-0.0715, -0.0845), (1.1275, 0.9675, 0.65), (0.01171875, 0.01953125)),
    21: ((-0.095, 0.1037), (1.105, 1.0325, 0.8), (0.03125, -0.015625)),
    22: ((0.209, -0.054), (0.9675, 1, 0.75), (0.0234375, -0.0234375)),
    23: ((0.2325, 0.1255), (0.84, 1, 1), (0.0, 0.0)),
}


FIT_CORRECTION = {
    8: ((0.133, 0.23300005), (1, 1, 1), (0.0, 0.0)),
    9: ((-0.08090625, 0.22890625), (1, 1, 1), (0.0, 0.0)),
    10: ((0.105, -0.071375), (0.9675, 0.9675, 0.87), (0.0, 0.0)),
    11: ((-0.0615625, -0.0591875), (0.9675, 1.0325, 0.85), (0.0, 0.0)),
    20: ((-0.05978125, -0.0649688), (1, 0.9675, 1.07), (-0.0078125, -0.0078125)),
    21: ((-0.06375, 0.088075), (1.0325, 0.9125, 0.83), (-0.00390625, 0.01953125)),
    22: ((0.2324375, -0.0774375), (1.055, 1, 0.8), (0.0, 0.0)),
    23: ((0.2325, 0.1255), (1, 1, 1), (0.0, 0.0)),
}


def sampled_material(images, key, rgb):
    if key not in images:
        image = Image.new("RGBA", (16, 16))
        rng = random.Random(key)
        for y in range(16):
            for x in range(16):
                delta = rng.randrange(-3, 4)
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, c + delta)) for c in rgb) + (255,),
                )
        images[key] = image
    return key


def swept_hoop(mesh, x, y_front, y_rear, z_floor, z_top, rear_rise, radius, color):
    bend = min(0.095, (y_rear - y_front) * 0.18, (z_top - z_floor) * 0.28)
    y0, y1 = y_front + bend, y_rear - bend
    points = [(x, y_front, z_floor - 0.025), (x, y_front, z_top - bend)]
    for i in range(1, 5):
        angle = math.pi - i * math.pi / 8
        points.append(
            (x, y0 + bend * math.cos(angle), z_top - bend + bend * math.sin(angle))
        )
    points.append((x, y1, z_top))
    for i in range(1, 5):
        angle = math.pi / 2 - i * math.pi / 8
        points.append(
            (x, y1 + bend * math.cos(angle), z_top - bend + bend * math.sin(angle))
        )
    points.append((x, y_rear, z_floor - 0.025))

    points = [
        (
            x,
            y,
            z
            + rear_rise
            * (y - y_front)
            / (y_rear - y_front)
            * max(0, (z - z_floor) / (z_top - z_floor)),
        )
        for x, y, z in points
    ]
    rings = []
    sides = 6
    for index, center in enumerate(points):
        before = points[max(0, index - 1)]
        after = points[min(len(points) - 1, index + 1)]
        tangent = tuple(after[j] - before[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in tangent))
        tangent = tuple(v / length for v in tangent)
        # The arch lies in YZ, so its cross-section can keep a stable X axis.
        across = (1.0, 0.0, 0.0)
        normal = (0.0, tangent[2], -tangent[1])
        nlen = math.sqrt(sum(v * v for v in normal))
        normal = tuple(v / nlen for v in normal)
        rings.append(
            [
                tuple(
                    center[j]
                    + radius
                    * (
                        across[j] * math.cos(k * math.tau / sides)
                        + normal[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], color)
    mesh.face(rings[-1], color)
    for row, (first, second) in enumerate(zip(rings, rings[1:])):
        for side in range(sides):
            next_side = (side + 1) % sides
            a, b, c, d = first[side], first[next_side], second[next_side], second[side]

            def cross(p, q, r):
                u = tuple(q[i] - p[i] for i in range(3))
                v = tuple(r[i] - p[i] for i in range(3))
                return (
                    u[1] * v[2] - u[2] * v[1],
                    u[2] * v[0] - u[0] * v[2],
                    u[0] * v[1] - u[1] * v[0],
                )

            center = tuple((a[i] + b[i] + c[i] + d[i]) * 0.25 for i in range(3))
            axis_center = tuple(
                (points[row][i] + points[row + 1][i]) * 0.5 for i in range(3)
            )
            outward = tuple(center[i] - axis_center[i] for i in range(3))
            split_a = (cross(a, b, c), cross(a, c, d))
            split_b = (cross(a, b, d), cross(b, c, d))
            score_a = min(sum(n[i] * outward[i] for i in range(3)) for n in split_a)
            score_b = min(sum(n[i] * outward[i] for i in range(3)) for n in split_b)
            triangles = (
                ((a, b, c), (a, c, d)) if score_a >= score_b else ((a, b, d), (b, c, d))
            )
            for triangle in triangles:
                mesh.face(triangle, color)


def rail(mesh, x0, x1, y, z0, z1, width, color):
    mesh.box(x0, x1, y - width / 2, y + width / 2, z0, z1, color)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in AUDITED:
        return None
    record, digest, expected = AUDITED[name]
    props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if props != expected:
        raise ValueError(f"Audited HavenFall bike rack props changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact bike rack artwork is required: {name}")
    for packed, crop in ((values, image), source_art[name]):
        if (
            tuple(packed) != record
            or crop.mode != "RGBA"
            or crop.size != record[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall bike rack artwork changed: {name}")

    gold = sampled_material(images, "havenfall_bike01_sampled_rail", (186, 145, 64))
    steel = sampled_material(images, "havenfall_bike01_sampled_tube", (44, 38, 31))
    bolt = sampled_material(images, "havenfall_bike01_dark_mount", (60, 51, 35))
    mesh = Mesh()

    # Both two-cell facings use the same source layout: hoops in row 0 and
    # the rear runner in row 1. Each source sprite owns a single finite piece.
    index = int(name.rsplit("_", 1)[1])
    hoop_row = index in {10, 11, 20, 21}
    z0, z1 = 0.0, 0.030
    if hoop_row:
        rail(mesh, -0.42, 0.42, 0.110, z0, z1, 0.055, gold)
        rail(mesh, -0.42, 0.42, 0.460, z0, z1, 0.055, gold)
        end_x = -0.385 if index in {10, 20} else 0.385
        mesh.box(end_x - 0.032, end_x + 0.032, 0.110, 0.460, z0, z1, gold)
        for pocket in (-0.225, 0.225):
            # Each wheel slot has two narrow parallel hoops in the source.
            for x in (pocket - 0.044, pocket + 0.044):
                swept_hoop(mesh, x, 0.110, 0.460, 0.027, 0.38, -0.145, 0.0108, steel)
                for y in (0.110, 0.460):
                    mesh.box(
                        x - 0.022,
                        x + 0.022,
                        y - 0.035,
                        y + 0.035,
                        z1 - 0.004,
                        z1 + 0.007,
                        gold,
                    )
                    mesh.frustum(x, y, z1 + 0.005, 0.008, 0.008, 0.004, bolt, 6)
    else:
        half_length = 0.42 if index in {9, 22} else 0.40 if index == 8 else 0.38
        rail(mesh, -half_length, half_length, -0.205, z0, z1, 0.055, gold)
        for x in (-0.30, -0.10, 0.10, 0.30):
            mesh.frustum(x, -0.205, z1 - 0.004, 0.013, 0.013, 0.012, bolt, 8)

    # E art is an actual quarter-turned view. Rotate local geometry around the
    # tile anchor while preserving its source-owned section and world grid.
    if props.get("Facing") == "E":
        mesh = mesh.transformed(270)
        offsets = {
            20: (-0.3565, -0.0845),
            21: (-0.380, 0.1037),
            22: (0.414, -0.054),
            23: (0.4375, 0.1255),
        }
        dx, dy = offsets[index]
        mesh = mesh.transformed(dx=dx, dy=dy)
    elif props.get("Facing") != "S":
        raise ValueError(f"Unexpected facing {props.get('Facing')} for {name}")
    else:
        offsets = {
            8: (0.133, 0.438),
            9: (-0.077, 0.430),
            10: (0.105, -0.372),
            11: (-0.085, -0.352),
        }
        dx, dy = offsets[index]
        mesh = mesh.transformed(dx=dx, dy=dy)
    (px, py), (sx, sy, sz), (tx, ty) = FIXED_POSES[index]
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (px + (x - px) * sx + tx, py + (y - py) * sy + ty, z * sz)
                for x, y, z in points
            ],
            material,
            uv,
        )
    (px, py), (sx, sy, sz), (tx, ty) = FIT_CORRECTION[index]
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (px + (x - px) * sx + tx, py + (y - py) * sy + ty, z * sz)
                for x, y, z in points
            ],
            material,
            uv,
        )
    return (
        mesh,
        "HavenFall floor rack: sampled gold runners, four paired wheel slots, joined runner mounts and visible fasteners",
    )
