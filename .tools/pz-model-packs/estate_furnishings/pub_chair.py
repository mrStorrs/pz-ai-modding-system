"""Source-shaped Estate39 pub chair with a supported padded high seat."""

import hashlib
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_cooking01_{i}" for i in (24, 25, 26, 27))
FACING_NAMES = dict(zip(("E", "S", "W", "N"), NAMES))
EXPECTED = {
    "robin_cooking01_24": (
        "462063c95f47555ce1efcca2c2403832ebcd9116a17d11a7a38046e4a7d82b61",
        (105, 614, 72, 137, 29, 105, 128, 256),
    ),
    "robin_cooking01_25": (
        "8d6bd642aa83d6993b8433ebb437e7b9d07196b70d42542436b66c786ab90368",
        (208, 512, 72, 137, 28, 105, 128, 256),
    ),
    "robin_cooking01_26": (
        "b19dd04f84633dcfd22a21cfaca13b596e2df47e885d57707739d3e460cf580f",
        (362, 398, 72, 124, 30, 118, 128, 256),
    ),
    "robin_cooking01_27": (
        "8ccc42aadd2cde8392d14d1bececf127f0ff7d0cc3756d78de2e98ebb793b045",
        (0, 780, 72, 124, 29, 118, 128, 256),
    ),
}
PREFIX = "estate_pub_chair_"
PROJECTION_K = 78.383666
ART_PAD = 8
SEAT_TOP = 41 / 96 * 2.4494896
CHAIR_TOP = 1.319


def sampled_material(images, source_art, label, predicate, fallback):
    key = PREFIX + label
    if key in images:
        return key
    pixels = []
    for source_name in NAMES:
        _values, crop = source_art[source_name]
        for r, g, b, a in crop.convert("RGBA").getdata():
            if a >= 180 and predicate(r, g, b):
                pixels.append((r, g, b))
    if not pixels:
        pixels = [fallback]
    base = tuple(
        sorted(c[channel] for c in pixels)[len(pixels) // 2] for channel in range(3)
    )
    images[key] = Image.new("RGBA", (16, 16), base + (255,))
    return key


def projected_texture(source, key, images, back):
    if key in images:
        return
    canvas = Image.new(
        "RGBA", (source.width + 2 * ART_PAD, source.height + 2 * ART_PAD), back + (255,)
    )
    canvas.alpha_composite(source.convert("RGBA"), (ART_PAD, ART_PAD))
    images[key] = canvas


def round_square(cx, cy, width, depth, z, chamfer=0.006):
    x0, x1 = cx - width / 2, cx + width / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    c = min(chamfer, width / 4, depth / 4)
    return [
        (x0 + c, y0, z),
        (x1 - c, y0, z),
        (x1, y0 + c, z),
        (x1, y1 - c, z),
        (x1 - c, y1, z),
        (x0 + c, y1, z),
        (x0, y1 - c, z),
        (x0, y0 + c, z),
    ]


def cap(mesh, ring, material, reverse=False, uv=None):
    points = list(reversed(ring)) if reverse else list(ring)
    coords = list(reversed(uv)) if reverse and uv else uv
    mesh.face(points, material, coords)


def connect(mesh, lower, upper, material):
    for i in range(len(lower)):
        j = (i + 1) % len(lower)
        mesh.face([lower[i], lower[j], upper[j], upper[i]], material)


def post(mesh, cx, cy, top, wood):
    rows = []
    for z, width in (
        (0.0, 0.047),
        (0.06, 0.044),
        (0.35, 0.049),
        (0.88, 0.055),
        (top, 0.055),
    ):
        rows.append(round_square(cx, cy, width, width, z, 0.006))
    cap(mesh, rows[0], wood, True)
    for lower, upper in zip(rows, rows[1:]):
        connect(mesh, lower, upper, wood)
    cap(mesh, rows[-1], wood)


def seat_shell(mesh, wood, fabric, source_key):
    outer = round_square(0, 0, 0.49, 0.49, 0.90, 0.038)
    outer2 = round_square(0, 0, 0.50, 0.50, 0.955, 0.045)
    outer3 = round_square(0, 0, 0.50, 0.50, 0.985, 0.045)
    inner = round_square(0, 0, 0.439, 0.434, 0.985, 0.039)
    cushion1 = round_square(0, 0, 0.448, 0.443, 0.995, 0.043)
    cushion2 = round_square(0, 0, 0.460, 0.451, 1.025, 0.048)
    cushion3 = round_square(0, 0, 0.420, 0.415, SEAT_TOP, 0.041)
    cap(mesh, outer, wood, True)
    connect(mesh, outer, outer2, wood)
    connect(mesh, outer2, outer3, wood)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([outer3[i], outer3[j], inner[j], inner[i]], wood)
    connect(mesh, inner, cushion1, fabric)
    connect(mesh, cushion1, cushion2, fabric)
    connect(mesh, cushion2, cushion3, fabric)
    cap(mesh, cushion3, source_key)
    mesh.smooth([fabric])


def back_panel(mesh, wood):
    x0, x1 = -0.211, 0.211
    y0, y1 = -0.248, -0.208
    z0, z1 = 1.167, 1.295
    # Front is the +Y face; both broad faces retain source-owned wood finish.
    front = [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]
    rear = [(x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (x0, y0, z0)]
    mesh.face(front, "back_source")
    mesh.face(rear, "back_source")
    for points in (
        [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
        [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
        [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
    ):
        mesh.face(points, wood)
    mesh.box(x0, x1, y0 + 0.004, y1 - 0.003, 1.099, 1.130, wood)


def orient(mesh, facing):
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}[facing]
    # Keep the seat at the tile-defined support height while fitting the narrower footprint.
    projected_offset = {"E": 0, "S": 1, "W": 0, "N": 3}[facing] / 128
    rotated = mesh.transformed(degrees)
    fitted = Mesh()
    for points, material, uv in rotated.faces:
        fitted.face([(0.935*x + projected_offset, 0.935*y - projected_offset, z)
                     for x, y, z in points], material, uv)
    return fitted


def apply_projected_finishes(mesh, key, values, size):
    painted = Mesh()
    width, height = size
    left, top = values[4] - ART_PAD, values[5] - ART_PAD
    for points, material, local_uv in mesh.faces:
        if material == "back_source":
            uv = []
            for x, y, z in points:
                px = 64 + 64 * (x - y)
                py = 224 + 32 * (x + y) - PROJECTION_K * z
                u = min(1, max(0, (px - left - 0.5) / (width - 1)))
                v = min(1, max(0, (py - top - 0.5) / (height - 1)))
                uv.append((u, v))
            painted.face(points, key, uv)
        else:
            painted.face(
                points,
                material if material.startswith(PREFIX) else PREFIX + material,
                local_uv,
            )
    return painted


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four original Estate39 pub-chair facings are required")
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
    if FACING_NAMES.get(facing) != name:
        raise ValueError("Facing metadata does not match the assigned sprite")
    if props.get("CustomName") != "Chair" or props.get("Surface") != "41":
        raise ValueError("Pub-chair identity/support metadata changed")
    wood = sampled_material(
        images,
        source_art,
        "wood",
        lambda r, g, b: 8 < r < 90 and r > g * 1.08 and g > b * 1.03,
        (45, 34, 28),
    )
    fabric = sampled_material(
        images,
        source_art,
        "cushion_side",
        lambda r, g, b: abs(r - g) < 18 and abs(g - b) < 18 and 65 <= r <= 195,
        (127, 126, 123),
    )
    values, source = source_art[name]
    backdrop = images[wood].getpixel((0, 0))[:3]
    projection_key = PREFIX + "source_" + facing
    projected_texture(source, projection_key, images, backdrop)
    mesh = Mesh()
    rear_y, front_y = -0.225, 0.225
    left_x, right_x = -0.225, 0.225
    for x in (left_x, right_x):
        post(mesh, x, rear_y, CHAIR_TOP, wood)
        post(mesh, x, front_y, 0.95, wood)
    seat_shell(mesh, wood, fabric, "cushion_top")
    # The four apron rails and solid seat core support the upholstered shell.
    mesh.box(-0.215, 0.215, -0.243, -0.205, 0.892, 0.923, "wood")
    mesh.box(-0.215, 0.215, 0.205, 0.243, 0.892, 0.923, "wood")
    mesh.box(-0.243, -0.205, -0.215, 0.215, 0.893, 0.922, "wood")
    mesh.box(0.205, 0.243, -0.215, 0.215, 0.893, 0.922, "wood")
    mesh.box(-0.205, 0.205, -0.205, 0.205, 0.91, 0.955, "wood")
    # A low rectangular foot ring ties all four legs together.
    foot_bottom, foot_top = 0.099, 0.135
    mesh.box(-0.214, 0.214, -0.245, -0.207, foot_bottom, foot_top, "wood")
    mesh.box(-0.214, 0.214, 0.207, 0.245, foot_bottom, foot_top, "wood")
    mesh.box(
        -0.244, -0.204, -0.213, 0.213, foot_bottom + 0.001, foot_top - 0.001, "wood"
    )
    mesh.box(0.204, 0.244, -0.213, 0.213, foot_bottom + 0.001, foot_top - 0.001, "wood")
    back_panel(mesh, wood)
    # The ladder back obscures the seat in the north and west sprites.
    # Carry UVs from the unobstructed south-facing cushion through the physical rotation.
    south_values, south_art = source_art[FACING_NAMES["S"]]
    seat_key = PREFIX + "source_S"
    projected_texture(south_art, seat_key, images, backdrop)
    sw, sh = images[seat_key].size
    for index, (points, material, uv) in enumerate(mesh.faces):
        if material == "cushion_top":
            aligned = orient(mesh, "S").faces[index][0]
            mapped = [((64 + 64*(x-y) - south_values[4] + ART_PAD - .5)/(sw-1),
                       (224 + 32*(x+y) - PROJECTION_K*z - south_values[5] + ART_PAD - .5)/(sh-1))
                      for x,y,z in aligned]
            mesh.faces[index] = (points, seat_key, mapped)
            break
    oriented = orient(mesh, facing)
    final = apply_projected_finishes(oriented, projection_key, values, images[projection_key].size)
    if final.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name}: {final.triangles()}")
    return (
        final,
        "Four-post high pub chair with a rounded upholstered square seat, rear ladder-back board, continuous rear supports, open under-seat bay and low four-sided footrest ring",
    )
