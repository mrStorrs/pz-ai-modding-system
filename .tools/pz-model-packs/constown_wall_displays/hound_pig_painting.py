"""Source-fitted framed Hound pig paintings for Constown42."""

import math
import sys
from pathlib import Path

from PIL import Image


def _workspace_root(path):
    for parent in path.parents:
        if (parent / ".tools/pz-model-packs/model_geometry.py").is_file():
            return parent
    raise RuntimeError("Cannot locate the workspace model helpers")


ROOT = _workspace_root(Path(__file__).resolve())
TOOLS = ROOT / ".tools/pz-model-packs"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

OWNER = "Constown42"
PREFIX = "constown_hound_pig_painting_"
K = 78.383666
WALL = -0.5
FRONT = -0.4921875

EXPECTED = {
    "pineville_tiles_02_14": {
        "values": [959, 741, 37, 91, 14, 54, 128, 256],
        "facing": "E",
        "attachment": "attachedW",
        "outer": [(36.5, 1.5), (-0.5, 19.5), (-0.5, 85.5), (35.5, 68.5)],
        "inner": [(32, 7), (8, 20), (8, 66), (32, 54)],
    },
    "pineville_tiles_02_15": {
        "values": [983, 318, 38, 95, 76, 56, 128, 256],
        "facing": "S",
        "attachment": "attachedS",
        "outer": [(0.5, 1.5), (37.5, 19.5), (37.5, 85.5), (0.5, 68.5)],
        "inner": [(4, 9), (34, 22), (34, 67), (4, 54)],
    },
}


def _materials(name, image, images):
    art_key = PREFIX + name + "_source_art"
    back_key = PREFIX + name + "_rear_finish"
    edge_key = PREFIX + name + "_frame_edge"
    if art_key in images and back_key in images and edge_key in images:
        return art_key, back_key, edge_key
    rgba = image.convert("RGBA")
    expected = EXPECTED[name]
    inner = expected["inner"]
    outer = expected["outer"]

    def inside(poly, x, y):
        sign = None
        for a, b in zip(poly, poly[1:] + poly[:1]):
            cross = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
            if abs(cross) > 1e-6:
                current = cross > 0
                if sign is None:
                    sign = current
                elif sign != current:
                    return False
        return True

    pixels = rgba.load()
    frame = []
    for y in range(rgba.height):
        for x in range(rgba.width):
            sample_x, sample_y = x + 0.5, y + 0.5
            if (
                pixels[x, y][3] >= 180
                and inside(outer, sample_x, sample_y)
                and not inside(inner, sample_x, sample_y)
            ):
                frame.append(pixels[x, y][:3])
    if not frame:
        raise ValueError("No source-owned frame pixels for " + name)
    color = tuple(sorted(p[c] for p in frame)[len(frame) // 2] for c in range(3))
    bg = Image.new("RGBA", rgba.size, color + (255,))
    bg.alpha_composite(rgba)
    exposure = 1 / (0.755 if EXPECTED[name]["facing"] == "E" else 0.79)
    bg = bg.point(lambda channel: min(255, round(channel * exposure)))
    images[art_key] = bg
    images[back_key] = Image.new(
        "RGBA", (8, 8), tuple(round(c * 0.72) for c in color) + (255,)
    )
    images[edge_key] = Image.new("RGBA", (8, 8), color + (255,))
    return art_key, back_key, edge_key


def _point(pixel, values, facing, depth):
    u = values[4] + pixel[0] + 0.5
    v = values[5] + pixel[1] + 0.5
    if facing == "E":
        x = depth
        y = x + 1 - u / 64
    else:
        y = depth
        x = u / 64 + y - 1
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(pixel, image):
    x = min(image.width - 1, max(0, pixel[0]))
    y = min(image.height - 1, max(0, pixel[1]))
    return (x / max(1, image.width - 1), y / max(1, image.height - 1))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _oriented(mesh, points, material, uv, wanted):
    n = _normal(points)
    if sum(n[i] * wanted[i] for i in range(3)) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
        n = tuple(-v for v in n)
    mesh.face(points, material, uv)
    length = math.sqrt(sum(v * v for v in n))
    normal = tuple(v / length for v in n)
    mesh.face_normals[len(mesh.faces) - 1] = [normal] * len(points)


def _source_uvs(pixels, image):
    return [_uv(p, image) for p in pixels]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in EXPECTED:
        return None
    spec = EXPECTED[name]
    if list(values) != spec["values"]:
        raise ValueError("Source packing changed for " + name)
    if props.get("Facing") != spec["facing"] or spec["attachment"] not in props:
        raise ValueError("Facing or attachment property changed for " + name)
    if props.get("MoveType") != "WallObject" or props.get("CustomName") != "Painting":
        raise ValueError("Unexpected moveable properties for " + name)

    art_key, back_key, edge_key = _materials(name, image, images)
    outer_px = spec["outer"]
    inner_px = spec["inner"]
    outer = [_point(p, values, spec["facing"], FRONT) for p in outer_px]
    inner = [_point(p, values, spec["facing"], FRONT) for p in inner_px]
    panel = [_point(p, values, spec["facing"], FRONT - 0.004) for p in inner_px]
    back = [
        (WALL, p[1], p[2]) if spec["facing"] == "E" else (p[0], WALL, p[2])
        for p in outer
    ]
    front_uv = _source_uvs(outer_px, image)
    inner_uv = _source_uvs(inner_px, image)
    center = tuple(sum(p[i] for p in outer) / len(outer) for i in range(3))
    normal = (1, 0, 0) if spec["facing"] == "E" else (0, 1, 0)
    mesh = Mesh()

    # The front ring and inset original print are separate physical surfaces.
    for i in range(4):
        j = (i + 1) % 4
        _oriented(
            mesh,
            [outer[i], outer[j], inner[j], inner[i]],
            art_key,
            [front_uv[i], front_uv[j], inner_uv[j], inner_uv[i]],
            normal,
        )
        a, b, c, d = inner[i], inner[j], panel[j], panel[i]
        mid = tuple(sum(p[k] for p in (a, b, c, d)) / 4 for k in range(3))
        inward = tuple(center[k] - mid[k] for k in range(3))
        _oriented(
            mesh, [a, b, c, d], back_key, [(0, 0), (1, 0), (1, 1), (0, 1)], inward
        )
    _oriented(mesh, panel, art_key, inner_uv, normal)

    # The opaque rear board reaches the renderer's actual facing wall plane.
    _oriented(
        mesh,
        back[::-1],
        back_key,
        [(0, 1), (1, 1), (1, 0), (0, 0)],
        tuple(-v for v in normal),
    )
    for i in range(4):
        j = (i + 1) % 4
        a, b, c, d = outer[i], outer[j], back[j], back[i]
        mid = tuple(sum(p[k] for p in (a, b, c, d)) / 4 for k in range(3))
        outward = tuple(mid[k] - center[k] for k in range(3))
        [front_uv[i], front_uv[j], front_uv[j], front_uv[i]]
        _oriented(
            mesh, [a, b, c, d], edge_key, [(0, 0), (1, 0), (1, 1), (0, 1)], outward
        )
    description = (
        f"Source-pixel-fitted framed Hound pig painting, {spec['facing']} facing, "
        f"closed opaque board flush to {spec['attachment']} wall, source print inset"
    )
    return mesh, description
