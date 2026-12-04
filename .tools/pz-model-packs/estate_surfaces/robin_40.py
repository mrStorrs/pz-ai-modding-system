"""Finite wall-supported sections of the two-cell Ro-Miku Dancer painting."""

import hashlib
import math
from PIL import Image
from .mural_cap import cap_section
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_robin_40_"
SURFACE_X = -0.49
WALL_X = -0.50
K = 78.383666
SEAM_U = 1.5
PRINT_GAIN = 1.30
NAMES = {"robin_40", "robin_41"}
EXPECTED = {
    "robin_40": {
        "values": [683, 507, 57, 178, 9, 23, 128, 256],
        "grid": (0, 1),
        "sha256": "756c7bd08c738cdec68bc58d1e3a46b540265b40d53692d982c0e0bf6ec488be",
    },
    "robin_41": {
        "values": [505, 721, 57, 177, 2, 28, 128, 256],
        "grid": (0, 0),
        "sha256": "1ffdbf97233ea711e79fea7b2c2d5cf3188b9b378e71156cdc97e10933e17ae3",
    },
}
OUTLINE = ((-54.0, 83.0), (57.0, 29.0), (57.0, 176.0), (-54.0, 231.0))


def _canvas_hash(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return hashlib.sha256(canvas.tobytes()).hexdigest()


def _clip_u(poly, bound, greater):
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        inside_a = a[0] >= bound - 1e-9 if greater else a[0] <= bound + 1e-9
        inside_b = b[0] >= bound - 1e-9 if greater else b[0] <= bound + 1e-9
        if inside_a:
            out.append(a)
        if inside_a != inside_b:
            t = (bound - a[0]) / (b[0] - a[0])
            out.append((bound, a[1] + t * (b[1] - a[1])))
    return out


def _world_point(uv, grid):
    u, v = uv
    gx, gy = grid
    u_local = u + 64 * gy
    v_local = v - 32 * gy
    y = SURFACE_X - (u_local - 64) / 64
    z = (224 + 32 * (SURFACE_X + y) - v_local) / K
    return SURFACE_X, y, z


def _source_pixel(uv, values, grid):
    u, v = uv
    gx, gy = grid
    return (u + 64 * gy - values[4], v - 32 * gy - values[5])


def _front_uv(pixel, image):
    pad = 3
    return ((pixel[0] + pad) / (image.width + 5), (pixel[1] + pad) / (image.height + 5))


def _paper_rgb(images):
    if not isinstance(images, (tuple, list)):
        images = [images]
    colors = [
        p[:3]
        for image in images
        for p in image.getdata()
        if p[3] >= 128 and p[0] > p[1] * 1.15 and p[1] > p[2] * 1.08
    ]
    if not colors:
        raise ValueError("source has no measurable warm paper field")
    return tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))


def _texture(image):
    out = Image.new("RGBA", (image.width + 6, image.height + 6), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (3, 3))
    pixels = []
    for r, g, b, a in out.getdata():
        gain = min(PRINT_GAIN, 255 / max(1, r, g, b))
        pixels.append(
            (
                round(r * gain),
                round(g * gain),
                round(b * gain),
                a,
            )
        )
    out.putdata(pixels)
    return out


def _faces(poly_uv, image, values, grid, print_key, back_key, edge_key):
    if len(poly_uv) < 3:
        raise ValueError("empty source-owned painting section")
    front = [_world_point(p, grid) for p in poly_uv]
    back = [(WALL_X, p[1], p[2]) for p in front]
    left_section = all(p[0] <= SEAM_U + 1e-8 for p in poly_uv)
    uv = [_front_uv(_source_pixel(p, values, grid), image) for p in poly_uv]
    mesh = Mesh()
    for i in range(1, len(poly_uv) - 1):
        mesh.face(
            [front[0], front[i], front[i + 1]], print_key, [uv[0], uv[i], uv[i + 1]]
        )
        mesh.face([back[i + 1], back[i], back[0]], back_key, [(0, 1), (1, 1), (1, 0)])
    cut = None
    for i, a in enumerate(poly_uv):
        j = (i + 1) % len(poly_uv)
        b = poly_uv[j]
        if abs(a[0] - SEAM_U) < 1e-8 and abs(b[0] - SEAM_U) < 1e-8:
            cut = (front[i], front[j], back[i], back[j])
            continue
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            edge_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    if cut is None:
        raise ValueError("Missing shared Dancer panel edge")
    cap_section(mesh, *cut, (0, -1 if left_section else 1, 0), edge_key)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = EXPECTED[name]
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if (
        list(values) != spec["values"]
        or grid != spec["grid"]
        or props.get("Facing") != "E"
        or props.get("GroupName") != "Ro-Miku Dancer"
        or props.get("CustomName") != "Painting"
        or props.get("MoveType") != "WallObject"
        or props.get("attachedW") != ""
        or props.get("WallOverlay") != ""
    ):
        raise ValueError(f"unexpected source metadata for {name}")
    if _canvas_hash(values, image) != spec["sha256"]:
        raise ValueError(f"source canvas hash changed for {name}")

    lower, upper = (
        (float("-inf"), SEAM_U) if name == "robin_40" else (SEAM_U, float("inf"))
    )
    polygon = list(OUTLINE)
    if math.isfinite(lower):
        polygon = _clip_u(polygon, lower, True)
    if math.isfinite(upper):
        polygon = _clip_u(polygon, upper, False)
    print_key = PREFIX + name + "_print"
    back_key = PREFIX + "paper_back"
    edge_key = PREFIX + name + "_paper_edge"
    images.setdefault(print_key, _texture(image))
    paper = _paper_rgb(image)
    family_paper = _paper_rgb(
        [source_art[n][1] for n in sorted(NAMES)] if source_art else image
    )
    images.setdefault(
        back_key,
        Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.82) for c in family_paper) + (255,)
        ),
    )
    images.setdefault(edge_key, Image.new("RGBA", (8, 8), paper + (255,)))
    mesh = _faces(polygon, image, values, grid, print_key, back_key, edge_key)
    if mesh.triangles() > 5000:
        raise ValueError("painting section exceeds triangle budget")
    return mesh, (
        "Source-owned section of a two-cell Ro-Miku Dancer wall painting; "
        "finite 0.01-unit board, exact x=-0.50 wall back, opaque inferred paper reverse"
    )
