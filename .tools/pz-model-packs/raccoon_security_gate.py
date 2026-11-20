"""Raccoon City's four-square security gate, including its native open tiles."""

import hashlib
import math
from pathlib import Path
from statistics import median

from PIL import Image

from match_semantics import art_hash
from model_geometry import Mesh
from source_assets import tiledefs

OWNER = "RaccoonCityB42"
PREFIX = "shisan_metalfence_"
PIXELS_PER_HEIGHT = 78.383666
# The last four open tiles occupy their square's south or east edge.
ROTATIONS = (-90, -90, 0, 0, 0, 0, -90, -90, -90, -90, 0, 0, 180, 180, 90, 90)
ART_HASHES = (
    "04c1bd85b12ad29651233ad3bb0455378803f1728670c328e873f817e7af3a3e",
    "1f704a59384622f3a1e2339693413de6c7f264e3d6bb92311422f996fe2c2a82",
    "9eadf3f7241685e1fef793909787ae82e3cb74e99051cfa7cfa6812040fa1ac0",
    "b5ba6e7f31dd7046e865a52ee158347f19d3efe1ca0413d902f768ecb46e53c7",
    "9eadf3f7241685e1fef793909787ae82e3cb74e99051cfa7cfa6812040fa1ac0",
    "b5ba6e7f31dd7046e865a52ee158347f19d3efe1ca0413d902f768ecb46e53c7",
    "04c1bd85b12ad29651233ad3bb0455378803f1728670c328e873f817e7af3a3e",
    "1f704a59384622f3a1e2339693413de6c7f264e3d6bb92311422f996fe2c2a82",
    "a418af37309e435b51e9c1ca19a39d59734b2523d66c44385924cf6c284dff99",
    "0cd9932f2540b3d6c861c6b5db4ce7c3a9e864a7645f8477d161e0c68dfa5028",
    "1f16c15b140e214464f0c05b650a18b8ed8d87c8f937d9aa980bcee6bf710ee7",
    "7221beaea32b7c68fae074a6cf28aa9a2f2bcfaac1abde6df7f99fe195d56bae",
    "3d8e61bcb6839b7eafcdef32b591145b3ccaef48f6e2d91364f6eaec4138a99f",
    "12baaa28200c624de5306a3c610d70882b53b929958b9388ec5bf143d3a0d4b8",
    "42624d9ab13f4047ce10e719865f48d8879c0dc8f0619dd336db7e963897ad9c",
    "4779fc2894614df982279c54fb57b9e7c6dbcf5933971aa2cb3433f14d1b793d",
)
GATES = {f"{PREFIX}{index}": index - 8 for index in range(8, 24)}


def catalogue_entries(report, owner):
    if owner != OWNER:
        return {}
    (entry,) = (
        entry
        for entry in report["tilefiles"]
        if entry["mod"] == owner and Path(entry["path"]).name == "shisantiles.tiles"
    )
    path = Path(entry["path"])
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"Gate tile definitions changed: {path}")
    definitions = tiledefs(path)
    return {
        name: {"owner": owner, "properties": definitions[name], "tiledef": str(path)}
        for name in GATES
    }


def paint(source, slope, bottom, top_offset, bottom_offset, flipped, backing):
    x0, x1 = 4, source.width - 4
    result = Image.new("RGBA", (x1 - x0, bottom_offset - top_offset + 1))
    for row in range(result.height):
        for col, x in enumerate(range(x0, x1)):
            y = round(bottom + slope * x - bottom_offset + row)
            r, g, b, a = source.getpixel((x, y))
            if a < 128:
                r, g, b = backing
            target_x = result.width - 1 - col if flipped else col
            result.putpixel((target_x, row), (r, g, b, 255))
    return result


def rail(mesh, key, metal, x0, x1, z0, z1, depth):
    mesh.box(x0, x1, -0.5 - depth, -0.5 + depth, z0, z1, metal)
    for face in (len(mesh.faces) - 4, len(mesh.faces) - 3):
        points, _, _ = mesh.faces[face]
        mesh.faces[face] = (
            points,
            key,
            [((x - x0) / (x1 - x0), (z1 - z) / (z1 - z0)) for x, _, z in points],
        )


def chain_link(mesh, material, width, low, high):
    pitch = 0.105
    for slope, depth in ((-1.18, -0.497), (1.18, -0.503)):
        first_row = math.floor((low - width * abs(slope)) / pitch)
        end_row = math.ceil((high + width * abs(slope)) / pitch) + 1
        for row in range(first_row, end_row):
            intercept = row * pitch
            ends = sorted(((low - intercept) / slope, (high - intercept) / slope))
            left, right = max(-width, ends[0]), min(width, ends[1])
            if right - left > 0.002:
                mesh.segment(
                    (left, depth, slope * left + intercept),
                    (right, depth, slope * right + intercept),
                    0.0038,
                    material,
                    sides=4,
                )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in GATES:
        return None
    variant = GATES[name]
    rotation = ROTATIONS[variant]
    if art_hash(values, image) != ART_HASHES[variant] or "DoubleDoor" not in props:
        raise ValueError(f"Original security gate changed: {name}")
    slope = 0.5 if rotation in (0, 180) else -0.5
    pixel_rows = [
        [y - slope * x for y in range(image.height) if image.getpixel((x, y))[3] >= 150]
        for x in range(5, image.width - 5)
    ]
    bottom = median(max(rows) for rows in pixel_rows if rows)
    top = median(min(rows) for rows in pixel_rows if rows)
    height = (bottom - top) / PIXELS_PER_HEIGHT + 0.026
    flipped = rotation in (90, 180)
    mesh = Mesh()
    steel, wire = "raccoon_gate_rust", "raccoon_gate_wire"
    for key, color in ((steel, (69, 55, 44)), (wire, (91, 88, 79))):
        if key not in images:
            images[key] = Image.new("RGBA", (2, 2), (*color, 255))
    mesh.box(-0.5, 0.5, -0.519, -0.481, height - 0.046, height, steel)
    mesh.box(-0.5, 0.5, -0.519, -0.481, 0.024, 0.065, steel)
    left, right = (image.width - 4, 3) if flipped else (3, image.width - 4)
    for side, screen_x in ((-1, left), (1, right)):
        edge_rows = [
            y - slope * screen_x
            for y in range(image.height)
            if image.getpixel((screen_x, y))[3] >= 150
        ]
        extended = bool(edge_rows) and (
            min(edge_rows) < top - 3 or max(edge_rows) > bottom + 3
        )
        center = side * 0.478
        half = 0.022 if extended else 0.013
        mesh.box(
            center - half, center + half, -0.53, -0.47,
            0.012, height + (0.045 if extended else 0), steel,
        )
    chain_link(mesh, wire, 0.477, 0.056, height - 0.04)
    for part, low, high, depth, backing in (
        ("lower_band", 47, 70, 0.018, (42, 36, 27)),
        ("center_rail", 70, 98, 0.024, (66, 69, 73)),
        ("upper_band", 98, 119, 0.018, (42, 36, 27)),
    ):
        key = f"raccoon_gate_{ART_HASHES[variant][:10]}_{part}"
        if key not in images:
            images[key] = paint(image, slope, bottom, low, high, flipped, backing)
        rail(
            mesh, key, steel, -0.476, 0.476,
            0.026 + low / PIXELS_PER_HEIGHT, 0.026 + high / PIXELS_PER_HEIGHT, depth,
        )
    return (
        mesh.transformed(degrees=rotation),
        "Security double gate with open diamond wire and original hazard bands on steel rails",
    )
