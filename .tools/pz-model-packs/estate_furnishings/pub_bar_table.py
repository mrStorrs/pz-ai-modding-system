"""Source-fitted 2-cell pool table for the Estate 39 pub interior."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from match_semantics import art_hash
from mesh_clip import partition

OWNER = "Estate 39"
NAMES = tuple(f"robin_furniture01_{i}" for i in range(20, 24))
PREFIX = "estate_pub_bt_"
K = 78.383666
CAMERA = np.array((0.6123724357, 0.6123724357, 0.5))
GROUPS = {
    "S": ("robin_furniture01_20", "robin_furniture01_21"),
    "E": ("robin_furniture01_23", "robin_furniture01_22"),
}
GRID = {
    "robin_furniture01_20": (0, 0),
    "robin_furniture01_21": (1, 0),
    "robin_furniture01_22": (0, 1),
    "robin_furniture01_23": (0, 0),
}
SOURCE_ORIGIN = {"S": (0, 0), "E": (-64, 0)}
SOURCE_SIZE = {"S": (192, 288), "E": (192, 288)}
EXPECTED = {
    "robin_furniture01_20": (
        "aeaab084a34c6724cdcfd7697ee4f578de0ae27c0cd959f81d04705f9bf7ae6c",
        (0, 332, 124, 128, 0, 126, 128, 256),
    ),
    "robin_furniture01_21": (
        "5e01d671cf17c933fa79be13ec6aae4ffaaaf415e220bb76d5c8d12abef8700d",
        (0, 203, 125, 127, 0, 122, 128, 256),
    ),
    "robin_furniture01_22": (
        "c6fba98110c1b0630ec72ea5444edfba87f55764b7d5523694527b92baa73a8f",
        (258, 0, 126, 128, 0, 123, 128, 256),
    ),
    "robin_furniture01_23": (
        "3b60ed74427ba8a3868c47a9927c1157e70a00bb7e47ca760d9c119893ca4577",
        (127, 203, 125, 127, 0, 127, 128, 256),
    ),
}
EXPECTED_PROPERTIES = {
    name: {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Table",
        "Facing": "S" if name.endswith(("_20", "_21")) else "E",
        "ForceSingleItem": "",
        "GroupName": "Ro-Miku Pub-BT",
        "IsLow": "",
        "IsMoveAble": "",
        "IsTable": "",
        "Material": "Wood",
        "Material2": "Nails",
        "PickUpWeight": "100",
        "SpriteGridPos": ",".join(map(str, GRID[name])),
        "Surface": "34",
        "solidtrans": "",
    }
    for name in NAMES
}


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def point(s, t, facing):
    return (s, t, 0) if facing == "S" else (t, s, 0)


def box_st(mesh, facing, s0, s1, t0, t1, z0, z1, key):
    a = point(s0, t0, facing)
    b = point(s1, t1, facing)
    mesh.box(
        min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z0, z1, key
    )


def tapered_square(mesh, x, y, z0, z1, bottom, top, key):
    lower = [
        (x - bottom / 2, y - bottom / 2, z0),
        (x + bottom / 2, y - bottom / 2, z0),
        (x + bottom / 2, y + bottom / 2, z0),
        (x - bottom / 2, y + bottom / 2, z0),
    ]
    upper = [
        (x - top / 2, y - top / 2, z1),
        (x + top / 2, y - top / 2, z1),
        (x + top / 2, y + top / 2, z1),
        (x - top / 2, y + top / 2, z1),
    ]
    mesh.face(lower[::-1], key)
    mesh.face(upper, key)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lower[i], lower[j], upper[j], upper[i]], key)


def pocket(mesh, s, t, facing, dark):
    x, y, _ = point(s, t, facing)
    mesh.torus(x, y, 0.842, 0.058, 0.016, dark, 12, 5)
    # The rail gap remains open above a recessed, source-darkened pocket floor.
    mesh.frustum(x, y, 0.755, 0.047, 0.047, 0.055, dark, 12)


def rosette(mesh, facing, s, t, z, dark, silver):
    x, y, _ = point(s, t, facing)
    # Small square corner escutcheon with a raised four-sided center.
    box_st(
        mesh,
        facing,
        s - 0.052,
        s + 0.052,
        t - 0.016,
        t + 0.016,
        z - 0.044,
        z + 0.044,
        dark,
    )
    mesh.frustum(x, y, z - 0.026, 0.035, 0.022, 0.052, silver, 8)


def build_whole(facing, images):
    felt = material(images, "felt", (43, 119, 112))
    wood = material(images, "wood", (48, 45, 44))
    edge = material(images, "edge", (91, 91, 89))
    dark = material(images, "pocket_dark", (18, 19, 20))
    green = material(images, "cushion", (28, 75, 69))
    inset = material(images, "leg_inset", (34, 34, 34))
    silver = material(images, "hardware", (83, 84, 82))
    m = Mesh()
    s0, s1, t0, t1 = -0.49, 1.49, -0.49, 0.49
    # Heavy apron, its lower molding and the independent playing bed.
    box_st(m, facing, s0, s1, t0, t1, 0.565, 0.785, wood)
    box_st(
        m, facing, s0 - 0.006, s1 + 0.006, t0 - 0.006, t1 + 0.006, 0.575, 0.598, edge
    )
    box_st(
        m, facing, s0 + 0.075, s1 - 0.075, t0 + 0.075, t1 - 0.075, 0.785, 0.822, wood
    )
    box_st(m, facing, s0 + 0.12, s1 - 0.12, t0 + 0.12, t1 - 0.12, 0.822, 0.832, felt)

    # Rail breaks at the four end pockets and two side pockets expose real wells.
    gap = 0.070
    segments = ((s0 + gap, 0.5 - gap), (0.5 + gap, s1 - gap))
    for side in (-1, 1):
        tc = side * 0.43
        for a, b in segments:
            box_st(m, facing, a, b, tc - 0.06, tc + 0.06, 0.81, 0.866, wood)
            box_st(m, facing, a, b, tc - 0.058, tc - 0.041, 0.844, 0.873, edge)
            inner_t = side * 0.375
            box_st(
                m, facing, a, b, inner_t - 0.014, inner_t + 0.014, 0.833, 0.858, green
            )
    for end in (s0, s1):
        sc = end + (0.06 if end < 0 else -0.06)
        for a, b in ((t0 + gap, t1 - gap),):
            box_st(m, facing, sc - 0.06, sc + 0.06, a, b, 0.81, 0.866, wood)
            box_st(m, facing, sc - 0.041, sc - 0.024, a, b, 0.844, 0.873, edge)
            inner_s = end + (0.12 if end < 0 else -0.12)
            box_st(
                m, facing, inner_s - 0.014, inner_s + 0.014, a, b, 0.833, 0.858, green
            )

    for s in (s0, 0.5, s1):
        for t in (t0, t1):
            pocket(
                m,
                s + (0.04 if s == s0 else -0.04 if s == s1 else 0),
                t + (-0.01 if t < 0 else 0.01),
                facing,
                dark,
            )

    # Three paired carved supports under the long table body.
    for s in (-0.34, 0.5, 1.34):
        for t in (-0.345, 0.345):
            x, y, _ = point(s, t, facing)
            box_st(
                m, facing, s - 0.073, s + 0.073, t - 0.073, t + 0.073, 0, 0.078, wood
            )
            tapered_square(m, x, y, 0.066, 0.545, 0.105, 0.083, wood)
            box_st(
                m,
                facing,
                s - 0.082,
                s + 0.082,
                t - 0.082,
                t + 0.082,
                0.535,
                0.616,
                wood,
            )
            box_st(
                m, facing, s - 0.042, s + 0.042, t - 0.056, t - 0.047, 0.16, 0.49, inset
            )
            box_st(
                m, facing, s - 0.042, s + 0.042, t + 0.047, t + 0.056, 0.16, 0.49, inset
            )
            box_st(
                m, facing, s - 0.05, s + 0.05, t - 0.055, t - 0.048, 0.12, 0.145, edge
            )
            box_st(
                m, facing, s - 0.05, s + 0.05, t + 0.048, t + 0.055, 0.12, 0.145, edge
            )
            rosette(m, facing, s, t, 0.675, dark, silver)
    return m


def source_texture(facing, source_art, images):
    key = PREFIX + "print_" + facing
    if key in images:
        return key, SOURCE_ORIGIN[facing]
    names = GROUPS[facing]
    offsets = {n: (64 * (GRID[n][0] - GRID[n][1]), 32 * sum(GRID[n])) for n in names}
    left = min(x for x, y in offsets.values())
    top = min(y for x, y in offsets.values())
    width = max(offsets[n][0] + 128 for n in names) - left
    height = max(offsets[n][1] + 256 for n in names) - top
    canvas = Image.new("RGBA", (width, height), (48, 45, 44, 255))
    for n in names:
        values, image = source_art[n]
        dx, dy = offsets[n]
        canvas.alpha_composite(
            image.convert("RGBA"), (dx + values[4] - left, dy + values[5] - top)
        )
    images[key] = canvas
    return key, (left, top)


def finish_source_view(mesh, key, grid, origin, size):
    out = Mesh()
    gx, gy = grid
    left, top = origin
    width, height = size
    for ps, material_key, uv in mesh.faces:
        normal = np.cross(np.array(ps[1]) - ps[0], np.array(ps[2]) - ps[0])
        length = float(np.linalg.norm(normal))
        if length < 1e-10:
            raise ValueError("degenerate clipped table face")
        normal /= length
        # Keep the leg and cushion finishes on the physical parts. The combined
        # sprite's felt previously projected teal stripes onto the lower legs.
        if float(normal @ CAMERA) > 0.035 and min(p[2] for p in ps) >= 0.56 and material_key not in {
            PREFIX + "felt", PREFIX + "cushion", PREFIX + "pocket_dark"
        }:
            projected = []
            for x, y, z in ps:
                px = 64 + 64 * ((x + gx) - (y + gy)) - left
                py = 224 + 32 * ((x + gx) + (y + gy)) - K * z - top
                projected.append(
                    (
                        max(0, min(width - 1, px - 0.5)) / (width - 1),
                        max(0, min(height - 1, py - 0.5)) / (height - 1),
                    )
                )
            out.face(ps, key, projected)
        else:
            out.face(ps, material_key, uv)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four exact table sections are required")
    if props != EXPECTED_PROPERTIES[name]:
        raise ValueError("Source properties changed: " + name)
    digest, expected_values = EXPECTED[name]
    if tuple(values) != expected_values or art_hash(values, image) != digest:
        raise ValueError("Approved source art or trim changed: " + name)
    facing = props["Facing"]
    whole = build_whole(facing, images)
    gx, gy = GRID[name]
    cells = tuple(GRID[n] for n in GROUPS[facing])
    local = whole.transformed(dx=-gx, dy=-gy)
    section = partition(
        local, {"SpriteGridPos": props["SpriteGridPos"], "_GridCells": cells}
    )
    source_key, origin = source_texture(facing, source_art, images)
    out = finish_source_view(section, source_key, (gx, gy), origin, SOURCE_SIZE[facing])
    if out.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {out.triangles()}")
    return (
        out,
        "Source-fitted half of a two-cell billiards table: teal playing bed, segmented cushion/wood rails with six recessed pockets, dark apron, lower molding, and three pairs of carved floor-support legs; each OBJ owns its original grid section.",
    )
