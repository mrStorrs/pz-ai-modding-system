"""Measured source-facing geometry for Estate 39's white corner counter."""

import hashlib
import math
import random
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_cooking01_{i}" for i in (40, 42, 44, 46))
FACING_NAMES = dict(zip(("N", "E", "S", "W"), NAMES))
EXPECTED = {
    "robin_cooking01_40": (
        "9928d45dea8d9ad9ad0feb2671859cff89b22d0b9e9f3b9cbcb7415d39d977f3",
        (259, 0, 126, 119, 1, 136, 128, 256),
    ),
    "robin_cooking01_42": (
        "eec0fef919f9c5b94afa224c974e95a54abdcfde881c8d84b23f3b542936cdec",
        (490, 367, 105, 131, 0, 124, 128, 256),
    ),
    "robin_cooking01_44": (
        "b87dc9ed8c4fb8c75ad9fba5c19f489f8b1a51df02d8d33c4ee835df5f954e58",
        (127, 309, 124, 121, 1, 125, 128, 256),
    ),
    "robin_cooking01_46": (
        "4d42a5f05c00bf5d00c441116246d531d751c3a83c3090e714a23253ff40627a",
        (755, 0, 107, 130, 20, 125, 128, 256),
    ),
}
PREFIX = "estate_white_corner_counter_"
CAMERA_K = 78.383666
FLOOR, BODY_TOP, TOP = 0.0, 0.78, 0.90
NOTCH = 0.12
SOURCE_FIT = {"N": (-0.5, 1.5), "E": (0.0, 1.5), "S": (-1.0, 1.5), "W": (-2.0, 1.5)}
SOURCE_SCALE_XY, SOURCE_SCALE_Z = 0.96, 0.99


def profile(scale=1.0):
    n = NOTCH * scale
    return [
        (-0.5 * scale, -0.5 * scale),
        (n, -0.5 * scale),
        (0.5 * scale, -0.5 * scale),
        (0.5 * scale, n),
        (n, n),
        (n, 0.5 * scale),
        (-0.5 * scale, 0.5 * scale),
        (-0.5 * scale, n),
    ]


def projection_image(image, values, key, images):
    if key in images:
        return
    canvas = Image.new("RGBA", (128, 256), (24, 24, 24, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    images[key] = canvas
    visible_dark = [
        p[:3] for p in image.convert("RGBA").getdata() if p[3] > 127 and max(p[:3]) < 88
    ]
    if visible_dark:
        rgb = tuple(
            sorted(p[i] for p in visible_dark)[len(visible_dark) // 2] for i in range(3)
        )
    else:
        rgb = (27, 27, 26)
    images[key.replace("source_", "dark_")] = Image.new("RGBA", (16, 16), rgb + (255,))


def local_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - CAMERA_K * z
    return (min(1, max(0, (px - 0.5) / 127)), min(1, max(0, (py - 0.5) / 255)))


def face(mesh, points, source_material, dark_material):
    a = [points[1][j] - points[0][j] for j in range(3)]
    b = [points[2][j] - points[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    visible = n[0] * 0.519615 + n[1] * 0.69282 + n[2] * 0.5 > 1e-10
    if visible:
        mesh.face(points, source_material, [local_uv(p) for p in points])
    else:
        mesh.face(points, dark_material, [(0.5, 0.5)] * len(points))


def cap(mesh, scale, z, source_material, dark_material, upward=True):
    rectangles = [
        [(-0.5, -0.5), (NOTCH, -0.5), (NOTCH, NOTCH), (-0.5, NOTCH)],
        [(-0.5, NOTCH), (NOTCH, NOTCH), (NOTCH, 0.5), (-0.5, 0.5)],
        [(NOTCH, -0.5), (0.5, -0.5), (0.5, NOTCH), (NOTCH, NOTCH)],
    ]
    for polygon in rectangles:
        points = [(x * scale, y * scale, z) for x, y in polygon]
        if not upward:
            points.reverse()
        face(mesh, points, source_material, dark_material)


def shell(mesh, levels, source_material, dark_material, bottom_cap=True):
    rings = [profile(scale) for _z, scale in levels]
    if bottom_cap:
        cap(
            mesh,
            levels[0][1],
            levels[0][0],
            source_material,
            dark_material,
            upward=False,
        )
    for row in range(len(levels) - 1):
        za, _ = levels[row]
        zb, _ = levels[row + 1]
        a, b = rings[row], rings[row + 1]
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(
                mesh,
                [
                    (a[i][0], a[i][1], za),
                    (a[j][0], a[j][1], za),
                    (b[j][0], b[j][1], zb),
                    (b[i][0], b[i][1], zb),
                ],
                source_material,
                dark_material,
            )


def oriented_box(mesh, start, end, width, z0, z1, source_material, dark_material):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux

    def cross(t, side, z):
        return (
            start[0] + ux * t + nx * side * width / 2,
            start[1] + uy * t + ny * side * width / 2,
            z,
        )

    a0, b0 = cross(0, -1, z0), cross(length, -1, z0)
    c0, d0 = cross(length, 1, z0), cross(0, 1, z0)
    a1, b1 = cross(0, -1, z1), cross(length, -1, z1)
    c1, d1 = cross(length, 1, z1), cross(0, 1, z1)
    for poly in [
        (a0, d0, c0, b0),
        (a1, b1, c1, d1),
        (a0, b0, b1, a1),
        (b0, c0, c1, b1),
        (c0, d0, d1, c1),
        (d0, a0, a1, d1),
    ]:
        face(mesh, poly, source_material, dark_material)


def vertical_box(mesh, x0, x1, y0, y1, z0, z1, source_material, dark_material):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for poly in [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]:
        face(mesh, poly, source_material, dark_material)


def door_leaf(mesh, start, end, surface_mat, edge_mat, dark_mat):
    length = math.dist(start, end)
    ux, uy = ((end[0] - start[0]) / length, (end[1] - start[1]) / length)
    nx, ny = -uy, ux
    oriented_box(mesh, start, end, 0.034, 0.08, 0.745, edge_mat, dark_mat)
    front_sign = 1 if nx * 0.519615 + ny * 0.69282 >= 0 else -1
    ox, oy = nx * front_sign * 0.020, ny * front_sign * 0.020
    inset_a = (start[0] + ux * 0.043 + ox, start[1] + uy * 0.043 + oy)
    inset_b = (end[0] - ux * 0.043 + ox, end[1] - uy * 0.043 + oy)
    # The inset slab meets the frame front and forms a visible raised panel in neutral renders.
    oriented_box(mesh, inset_a, inset_b, 0.006, 0.123, 0.702, surface_mat, dark_mat)


def counter_mesh(key, dark, interior, trim, panel):
    mesh = Mesh()
    # A short tapered plinth transitions into the source-measured full-height carcass.
    shell(mesh, [(FLOOR, 0.94), (0.045, 0.94), (0.10, 1.0), (BODY_TOP, 1.0)], key, dark)
    shell(mesh, [(BODY_TOP, 1.0), (TOP, 1.0)], key, dark, bottom_cap=False)
    cap(mesh, 1.0, TOP, key, dark, upward=True)

    # The source's S-facing open cabinet has two leaves hinged at the re-entrant corner.
    # The leaves swing into the void between the two L arms; the rest of the facings hide them.
    door_leaf(mesh, (0.22, 0.22), (0.48, 0.145), panel, trim, interior)
    door_leaf(mesh, (0.22, 0.22), (0.145, 0.48), panel, trim, interior)
    # A diagonal rear panel closes the observed dark cabinet cavity behind the open leaves.
    oriented_box(mesh, (0.12, 0.32), (0.32, 0.12), 0.025, 0.08, BODY_TOP, interior, interior)
    # The central spine and hinge bridge the leaves into both carcass returns.
    oriented_box(mesh, (0.12, 0.12), (0.22, 0.22), 0.034, 0.08, 0.75, interior, interior)
    vertical_box(mesh, 0.20, 0.24, 0.20, 0.24, 0.08, 0.75, interior, interior)
    mesh.ellipsoid(0.405, 0.187, 0.43, 0.012, 0.012, 0.012, trim, sides=8, rings=4)
    mesh.ellipsoid(0.187, 0.405, 0.43, 0.012, 0.012, 0.012, trim, sides=8, rings=4)
    return mesh


def orient_projected(mesh, degrees, material, dark, stone, facing):
    out = Mesh()
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    du, dv = SOURCE_FIT[facing]
    dx = du / 128 + dv / 64
    dy = -du / 128 + dv / 64
    for points, old_material, uv in mesh.faces:
        world = [
            (
                SOURCE_SCALE_XY * (x * c - y * s) + dx,
                SOURCE_SCALE_XY * (x * s + y * c) + dy,
                SOURCE_SCALE_Z * z,
            )
            for x, y, z in points
        ]
        a = [world[1][j] - world[0][j] for j in range(3)]
        b = [world[2][j] - world[0][j] for j in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if old_material not in (material, dark):
            out.face(world, old_material, uv)
        elif all(p[2] >= BODY_TOP for p in points):
            out.face(world, stone, [
                (x + 0.5, y + 0.5) if n[2] > 0 else (
                    (x if abs(n[1]) > abs(n[0]) else y) + 0.5, (TOP - z) / (TOP - BODY_TOP)
                )
                for x, y, z in points
            ])
        elif n[0] * 0.519615 + n[1] * 0.69282 + n[2] * 0.5 > 1e-10:
            out.face(world, material, [local_uv(p) for p in world])
        else:
            out.face(world, dark, [(0.5, 0.5)] * len(world))
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All original Estate39 corner-counter facings are required")
    for source_name in NAMES:
        source_values, source_image = source_art[source_name]
        digest, expected_values = EXPECTED[source_name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(
            source_image.convert("RGBA"), (source_values[4], source_values[5])
        )
        if (
            tuple(source_values) != expected_values
            or hashlib.sha256(canvas.tobytes()).hexdigest() != digest
        ):
            raise ValueError("Approved Estate39 source changed: " + source_name)
    facing = props.get("Facing")
    if facing not in FACING_NAMES or FACING_NAMES[facing] != name:
        raise ValueError("Facing metadata does not match the assigned source sprite")
    if props.get("Surface") != "35" or props.get("GenericCraftingSurface") != "true":
        raise ValueError("Counter surface metadata changed")
    material = PREFIX + "source_" + facing
    dark = PREFIX + "dark_" + facing
    values, source = source_art[name]
    projection_image(source, values, material, images)
    stone = PREFIX + "worktop"
    if stone not in images:
        _, finish = source_art["robin_cooking01_44"]
        tones = sorted(
            (p for p in finish.getdata() if p[3] >= 250 and min(p[:3]) >= 135
             and max(p[:3]) - min(p[:3]) < 44),
            key=lambda p: sum(p[:3]),
        )
        if not tones:
            raise ValueError("White corner counter has no visible worktop finish")
        rng = random.Random("Estate 39 pale stone")
        grain = Image.new("RGBA", (32, 32))
        grain.putdata([
            rng.choice(tones[len(tones) // 6 : max(1, len(tones) * 5 // 6)])
            for _ in range(32 * 32)
        ])
        images[stone] = grain
    finishes = {
        "interior": (26, 28, 28),
        "trim": (46, 141, 137),
        "door": (187, 193, 185),
    }
    for label, color in finishes.items():
        images.setdefault(PREFIX + label, Image.new("RGBA", (2, 2), (*color, 255)))
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}[facing]
    mesh = orient_projected(
        counter_mesh(material, dark, PREFIX + "interior", PREFIX + "trim", PREFIX + "door"),
        rotation, material, dark, stone, facing
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "Finite L-plan corner carcass with source-height gray top, tapered toe, open inner cabinet and paired hinged door leaves; exact source facing artwork baked through local projection",
    )
