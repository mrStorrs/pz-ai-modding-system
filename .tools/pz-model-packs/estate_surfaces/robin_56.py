"""Source-fitted finite two-cell sections of the Ro-Miku AP wall print."""

import hashlib
import json
from PIL import Image

from mesh_clip import clean_polygon, clip_polygon
from .mural_cap import cap_section
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_robin_56_"
NAMES = {"robin_56", "robin_57", "robin_58", "robin_59"}
K = 78.383666
WALL = -0.5
FRONT = -0.48
SOURCE = {
    "robin_56": {
        "values": [444, 859, 57, 95, 9, 33, 128, 256],
        "grid": (0, 1),
        "facing": "E",
        "hash": "b3dd4afca6931f878fe82e9ca8ed4e8d5743a0b894359afe88b21d33dbdf45eb",
    },
    "robin_57": {
        "values": [263, 912, 58, 95, 2, 37, 128, 256],
        "grid": (0, 0),
        "facing": "E",
        "hash": "2e14be7b49cdf74be0b6614eb33dd508828334dafb49ad30114e4be0ca5203d7",
    },
    "robin_58": {
        "values": [816, 379, 58, 95, 66, 37, 128, 256],
        "grid": (0, 0),
        "facing": "S",
        "hash": "7e783871724046a19db84a5703d4c29491e12b359aadffa9ab1da023e401665f",
    },
    "robin_59": {
        "values": [935, 372, 57, 95, 60, 33, 128, 256],
        "grid": (1, 0),
        "facing": "S",
        "hash": "a03969969bcd148d63942a44238e1dfbd661ac08ec8655e0cd80bd21c10fcb84",
    },
}

# Pixel-center corners measured on the composited whole-panel source silhouettes.
OUTLINES = {
    "E": ((9.5, 94.5), (123.5, 37.5), (123.5, 102.5), (9.5, 159.5)),
    "S": ((66.5, 37.5), (180.5, 94.5), (180.5, 159.5), (66.5, 102.5)),
}
PRINT_GAIN = {"E": 1.186, "S": 1.162}
SECTION_SEAM = {"E": FRONT - (66.0 - 128.0) / 64, "S": FRONT + (124.0 - 64.0) / 64}


def _source_digest(values, image):
    return hashlib.sha256(
        json.dumps(list(values[2:])).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _full_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _composite(facing, source_art):
    canvas = Image.new("RGBA", (192, 288), (0, 0, 0, 0))
    for name, spec in SOURCE.items():
        if spec["facing"] != facing:
            continue
        values, image = source_art[name]
        gx, gy = spec["grid"]
        left = (64 if facing == "E" else 0) + 64 * (gx - gy)
        top = 32 * (gx + gy)
        canvas.alpha_composite(_full_canvas(values, image), (left, top))
    return canvas


def _rgb_median(points):
    return tuple(sorted(p[c] for p in points)[len(points) // 2] for c in range(3))


def _world(q, facing, back=False):
    u, v = q
    if facing == "E":
        x = WALL if back else FRONT
        global_u = u - 64
        y = x - (global_u - 64) / 64
    else:
        y = WALL if back else FRONT
        global_u = u
        x = y + (global_u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _uv(q, bounds):
    x0, y0, x1, y1 = bounds
    return ((q[0] - 0.5 - x0) / max(1, x1 - x0), (q[1] - 0.5 - y0) / max(1, y1 - y0))


def _panel(facing, composite, images):
    # Limit the atlas image to source-owned pixels; corners remain affine UV samples.
    alpha = composite.getchannel("A")
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("whole source composite is transparent")
    x0, y0, x1, y1 = bounds
    texture = composite.crop(bounds).copy()
    gain = PRINT_GAIN[facing]
    texture.putdata(
        [
            (
                min(255, round(r * gain)),
                min(255, round(g * gain)),
                min(255, round(b * gain)),
                a,
            )
            for r, g, b, a in texture.getdata()
        ]
    )
    art_key = PREFIX + facing.lower() + "_source"
    images.setdefault(art_key, texture)
    opaque = [pixel[:3] for pixel in texture.getdata() if pixel[3] >= 250]
    border = [pixel[:3] for pixel in opaque if max(pixel) - min(pixel) < 52]
    frame_rgb = _rgb_median(border or opaque)
    back_rgb = tuple(round(channel * 0.74) for channel in frame_rgb)
    frame_key = PREFIX + "frame_" + facing.lower()
    back_key = PREFIX + "back_" + facing.lower()
    images.setdefault(frame_key, Image.new("RGBA", (8, 8), frame_rgb + (255,)))
    images.setdefault(back_key, Image.new("RGBA", (8, 8), back_rgb + (255,)))

    corners = OUTLINES[facing]
    front_points = [_world(corner, facing) for corner in corners]
    back_points = [_world(corner, facing, back=True) for corner in corners]
    front_uv = [_uv(corner, bounds) for corner in corners]
    mesh = Mesh()
    mesh.face(front_points, art_key, front_uv)
    mesh.face(
        list(reversed(back_points)),
        back_key,
        list(reversed(((0, 0), (1, 0), (1, 1), (0, 1)))),
    )
    for index in range(4):
        nxt = (index + 1) % 4
        mesh.face(
            [
                front_points[nxt],
                front_points[index],
                back_points[index],
                back_points[nxt],
            ],
            frame_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return mesh


def _section(mesh, facing, grid):
    gx, gy = grid
    local = mesh.transformed(dx=-gx, dy=-gy)
    seam = SECTION_SEAM[facing]
    if facing == "E":
        axis_offset = gy
        keep_lower = gy == 0
        axis = 1
    else:
        axis_offset = gx
        keep_lower = gx == 0
        axis = 0
    if axis_offset not in (0, 1):
        raise ValueError("unexpected section grid coordinate")
    limit = seam - axis_offset
    normal = [0, 0, 0]
    normal[axis] = 1 if keep_lower else -1
    if not keep_lower:
        limit = -limit
    result = Mesh()
    for points, material, uv in local.faces:
        clipped = clip_polygon(list(zip(points, uv)), *normal[:2], limit, nz=normal[2])
        clipped = clean_polygon(clipped)
        if len(clipped) >= 3:
            result.face([p for p, _ in clipped], material, [t for _, t in clipped])
    cut = {
        p
        for pts, _, _ in result.faces
        for p in pts
        if abs(p[axis] - (seam - axis_offset)) < 1e-7
    }
    wall_axis = 1 - axis
    face_side = sorted(
        (p for p in cut if abs(p[wall_axis] - FRONT) < 1e-7), key=lambda p: p[2]
    )
    back_side = sorted(
        (p for p in cut if abs(p[wall_axis] - WALL) < 1e-7), key=lambda p: p[2]
    )
    if len(face_side) != 2 or len(back_side) != 2:
        raise ValueError(f"Unexpected panel cut: {cut}")
    cap_section(
        result, *face_side, *back_side, normal, PREFIX + "frame_" + facing.lower()
    )
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all four original facing sections are required")
    spec = SOURCE[name]
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if (
        list(values) != spec["values"]
        or grid != spec["grid"]
        or props.get("Facing") != spec["facing"]
        or props.get("GroupName") != "Ro-Miku AP"
        or props.get("CustomName") != "Painting"
        or props.get("MoveType") != "WallObject"
        or props.get("WallOverlay") != ""
        or props.get("attachedN") != ""
    ):
        raise ValueError("source metadata changed for " + name)
    if _source_digest(values, image) != spec["hash"]:
        raise ValueError("source pixels changed for " + name)

    facing = spec["facing"]
    composite = _composite(facing, source_art)
    mesh = _panel(facing, composite, images)
    section = _section(mesh, facing, grid)
    if section.triangles() > 5000:
        raise ValueError("source section exceeds the triangle budget")
    return section, (
        f"Finite source-fitted two-cell {facing}-facing Ro-Miku AP print; "
        f"0.02-unit opaque framed board with back at wall plane {WALL:.2f}; "
        "art pixels and trim are source-derived"
    )
