"""Source-shaped ceramic vanity sink for the Estate 39 bath set."""

import hashlib
import math

from PIL import Image
from model_geometry import Mesh


OWNER = "Estate 39"
FACING = {
    "robin_furniture02_4": "N",
    "robin_furniture02_5": "E",
    "robin_furniture02_6": "S",
    "robin_furniture02_7": "W",
}
HASHES = {
    "robin_furniture02_4": "9bf1aab55c332c3c84bde3b122a68723a6c3336210a9ac391245f3ebc7479e2e",
    "robin_furniture02_5": "1a743c5bdd400e75f395aed37987221c613d41bbfe45e56d469efc36c0703cc8",
    "robin_furniture02_6": "2f73c1454869c289033af4e29ae4926a43f397602039c8b8444f30146a8e5827",
    "robin_furniture02_7": "afaf40b5ec8b4980cf8f3686a62453c90c5425538e94f28e5ed08b077ebab0c9",
}
VALUES = {
    "robin_furniture02_4": (832, 0, 104, 255, 0, 0, 128, 256),
    "robin_furniture02_5": (708, 137, 104, 132, 1, 112, 128, 256),
    "robin_furniture02_6": (725, 0, 105, 131, 22, 112, 128, 256),
    "robin_furniture02_7": (493, 144, 106, 125, 22, 130, 128, 256),
}


def _source_material(images, image, name, label, target):
    key = f"estate_bath_sink_{name}_{label}"
    if key in images:
        return key
    colors = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 128]
    if not colors:
        raise ValueError(f"Empty source material area for {name}")
    # Sample the closest opaque source pixel, retaining each facing's own cast.
    rgb = min(colors, key=lambda c: sum((c[i] - target[i]) ** 2 for i in range(3)))
    images[key] = Image.new("RGBA", (1, 1), rgb + (255,))
    return key


def _ring(cx, cy, rx, ry, cut, z):
    return [
        (cx - rx + cut, cy - ry, z),
        (cx + rx - cut, cy - ry, z),
        (cx + rx, cy - ry + cut, z),
        (cx + rx, cy + ry - cut, z),
        (cx + rx - cut, cy + ry, z),
        (cx - rx + cut, cy + ry, z),
        (cx - rx, cy + ry - cut, z),
        (cx - rx, cy - ry + cut, z),
    ]


def _closed_case(mesh, box, mat):
    x0, x1, y0, y1, z0, z1 = box
    mesh.box(x0, x1, y0, y1, z0, z1, mat)


def _counter_shell(mesh, wood, edge, dark, basin, drain):
    cx = cy = -0.69
    # A closed counter/basin shell overlaps the closed pedestal by 0.001
    # model units, avoiding coincident hidden faces while preserving contact.
    counter0 = _ring(cx, cy, 0.400, 0.400, 0.030, 0.389)
    band0 = _ring(cx, cy, 0.400, 0.400, 0.030, 0.405)
    band1 = _ring(cx, cy, 0.400, 0.400, 0.030, 0.419)
    counter1 = _ring(cx, cy, 0.400, 0.400, 0.030, 0.445)
    rim_outer = _ring(cx, cy, 0.332, 0.265, 0.028, 0.445)
    rim_top = _ring(cx, cy, 0.332, 0.265, 0.028, 0.552)
    rim_inner = _ring(cx, cy, 0.299, 0.233, 0.023, 0.552)
    bowl0 = _ring(cx, cy, 0.247, 0.166, 0.020, 0.421)
    mesh.face(list(reversed(counter0)), wood)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([counter0[i], counter0[j], band0[j], band0[i]], wood)
        mesh.face([band0[i], band0[j], band1[j], band1[i]], edge)
        mesh.face([band1[i], band1[j], counter1[j], counter1[i]], wood)
        mesh.face([counter1[i], counter1[j], rim_outer[j], rim_outer[i]], wood)
        mesh.face([rim_outer[i], rim_outer[j], rim_top[j], rim_top[i]], dark)
        mesh.face([rim_top[i], rim_top[j], rim_inner[j], rim_inner[i]], dark)
        mesh.face([rim_inner[i], rim_inner[j], bowl0[j], bowl0[i]], basin)
    mesh.face(bowl0, basin)

    # Drain is a shallow, dark round fitting centered on the basin floor.
    mesh.frustum(cx, cy, 0.420, 0.042, 0.038, 0.008, edge, sides=12)
    mesh.frustum(cx, cy, 0.427, 0.027, 0.025, 0.004, drain, sides=12)


def _cyl_z(mesh, x, y, z0, z1, r, mat, sides=10):
    lower = [
        (
            x + r * math.cos(i * math.tau / sides),
            y + r * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    upper = [(px, py, z1) for px, py, _ in lower]
    mesh.face(list(reversed(lower)), mat)
    mesh.face(upper, mat)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lower[i], lower[j], upper[j], upper[i]], mat)


def _tube(mesh, points, radius, mat, sides=8):
    segments = list(zip(points, points[1:]))
    for i, (a, b) in enumerate(segments):
        direction = [b[k] - a[k] for k in range(3)]
        length = math.sqrt(sum(x * x for x in direction))
        unit = [x / length for x in direction]
        start = [a[k] - (0.002 * unit[k] if i else 0) for k in range(3)]
        end = [
            b[k] + (0.002 * unit[k] if i < len(segments) - 1 else 0) for k in range(3)
        ]
        mesh.segment(start, end, radius, mat, sides)


def _rotate(mesh, facing, name, mount):
    # The S reference is canonical. Match its faucet and side profile to the
    # three explicitly authored orthogonal source facings.
    turns = {"S": 0, "E": -90, "N": 180, "W": 90}[facing]
    out = Mesh()
    c = math.cos(math.radians(turns))
    s = math.sin(math.radians(turns))
    # Preserve the small per-facing horizontal tile-local origin differences;
    # the source's raised image origin remains a documented fixed-camera offset.
    source_shift = {
        "robin_furniture02_4": (-19, 13),
        "robin_furniture02_5": (-14, 0),
        "robin_furniture02_6": (10, 0),
        "robin_furniture02_7": (15, 12),
    }[name]
    du, dv = source_shift
    dx = (du + dv) / 128
    dy = (dv - du) / 128
    dx = max(-0.10, min(0.10, dx))
    dy = max(-0.10, min(0.10, dy))
    rise = 70.0 / 78.383666 - 0.445
    for points, material, uv in mesh.faces:
        out.face(
            [
                (
                    c * (x + 0.69) * 1.25 - s * (y + 0.69) * 0.75 + dx,
                    s * (x + 0.69) * 1.25 + c * (y + 0.69) * 0.75 + dy,
                    z + rise,
                )
                for x, y, z in points
            ],
            material,
            uv,
        )
    mount_z0, mount_z1 = rise + 0.15, rise + 0.27
    # Narrow brackets keep most of the original vanity underside open.
    rear = -0.304
    for offset in (-0.17, 0.17):
        if facing == "E":
            out.box(
                -0.5,
                rear + dx + 0.03,
                dy + offset - 0.03,
                dy + offset + 0.03,
                mount_z0,
                mount_z1,
                mount,
            )
        elif facing == "W":
            out.box(
                -rear + dx - 0.03,
                0.5,
                dy + offset - 0.03,
                dy + offset + 0.03,
                mount_z0,
                mount_z1,
                mount,
            )
        elif facing == "S":
            out.box(
                dx + offset - 0.03,
                dx + offset + 0.03,
                -0.5,
                rear + dy + 0.03,
                mount_z0,
                mount_z1,
                mount,
            )
        else:
            out.box(
                dx + offset - 0.03,
                dx + offset + 0.03,
                -rear + dy - 0.03,
                0.5,
                mount_z0,
                mount_z1,
                mount,
            )
    return out


def _surface_art(mesh, images, source_art, materials):
    values, crop = source_art["robin_furniture02_6"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(crop, tuple(values[4:6]))
    # Each parallelogram stays within one uninterrupted band of the source artwork.
    samples = {
        "granite": ((41, 142), (22, 11), (0, 5)),
        "ceramic": ((34, 160), (29, 14), (0, 8)),
        "timber": ((31, 149), (29, 14), (0, 3)),
        "countertop": ((28, 142), (24, 12), (-2, 1)),
        "basin": ((63, 136), (9, 4), (-3, 2)),
    }
    for material, finish in materials.items():
        for index, (points, current, _) in enumerate(mesh.faces):
            if current != material:
                continue
            spans = [
                max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)
            ]
            top = spans[2] < 1e-7
            surface = "countertop" if top and finish == "timber" else finish
            key = "estate_vanity_surface_" + surface
            if key not in images:
                origin, across, down = samples[surface]
                sample = Image.new("RGBA", (32, 12))
                for j in range(12):
                    for i in range(32):
                        x, y = [
                            round(origin[k] + across[k] * i / 31 + down[k] * j / 11)
                            for k in (0, 1)
                        ]
                        sample.putpixel((i, j), canvas.getpixel((x, y)))
                images[key] = sample
            # Run the long grain along each board and around the stone rim.
            axes = (0, 1) if top else (int(spans[1] > spans[0]), 2)
            uv = []
            for point in points:
                u, v = [
                    (point[k] - min(p[k] for p in points)) / max(spans[k], 1e-8)
                    for k in axes
                ]
                uv.append((u, v if top else 1 - v))
            mesh.faces[index] = (points, key, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    facing = FACING[name]
    if (
        tuple(values) != VALUES[name]
        or props.get("Facing") != facing
        or props.get("CustomName") != "Sink"
        or props.get("GroupName") != "Ro-Miku MB-CS"
    ):
        raise ValueError(f"Unexpected source metadata for {name}")
    if hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source image changed for {name}")

    # Observed palette: warm tan counter edge and bowl, charcoal inset rim,
    # near-white blank pedestal and chrome fittings. No doors are visible.
    pedestal = _source_material(images, image, name, "porcelain", (250, 248, 237))
    counter = _source_material(images, image, name, "counter", (194, 176, 141))
    edge = _source_material(images, image, name, "edge", (212, 210, 202))
    rim = _source_material(images, image, name, "rim", (62, 62, 62))
    basin = _source_material(images, image, name, "basin", (196, 178, 144))
    chrome = _source_material(images, image, name, "chrome", (212, 210, 202))
    chrome_hi = _source_material(images, image, name, "chrome_hi", (250, 248, 237))
    drain = _source_material(images, image, name, "drain", (53, 53, 53))

    mesh = Mesh()
    mesh.box(-1.083, -0.297, -1.083, -0.297, 0.14, 0.390, pedestal)
    _counter_shell(mesh, counter, edge, rim, basin, drain)

    # Rear-deck faucet: two small controls and an arched single spout, each
    # physically seated on the top rather than painted into its surface.
    for x in (-0.79, -0.59):
        _cyl_z(mesh, x, -0.938, 0.549, 0.576, 0.018, chrome, 10)
        _cyl_z(mesh, x, -0.938, 0.574, 0.594, 0.024, chrome_hi, 10)
        _tube(
            mesh,
            [(x, -0.938, 0.592), (x + (0.065 if x > -0.69 else -0.065), -0.910, 0.61)],
            0.010,
            chrome,
            6,
        )
    _cyl_z(mesh, -0.69, -1.006, 0.443, 0.680, 0.014, chrome, 10)
    _tube(
        mesh,
        [
            (-0.69, -1.006, 0.680),
            (-0.69, -0.996, 0.730),
            (-0.69, -0.926, 0.760),
            (-0.69, -0.847, 0.740),
            (-0.69, -0.847, 0.650),
        ],
        0.013,
        chrome,
        10,
    )

    _surface_art(
        mesh,
        images,
        source_art,
        {
            pedestal: "ceramic",
            counter: "timber",
            rim: "granite",
            basin: "basin",
        },
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}")
    return (
        _rotate(mesh, facing, name, edge),
        "Wall-supported white ceramic vanity with warm counter, real open basin, dark inset rim, drain and supported arched faucet/controls",
    )
