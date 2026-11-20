"""Finite wood-and-hay chair for the two original Constown facings."""

import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_01_78": "S", "pineville_tiles_01_79": "E"}
PREFIX = "constown_stacked_hay_chair_"
K = 78.383666
CAMERA = (0.705, 0.705, 0.575)
HALF = 0.47
TOP = 0.38
ROTATION = {"S": 0, "E": 90}
ANCHOR = {"S": (-0.0442, -0.0833), "E": (-0.0442, 0.0833)}


def _rotate(point, degrees, anchor=(0.0, 0.0)):
    x, y, z = point
    x += anchor[0]
    y += anchor[1]
    r = math.radians(degrees)
    c, s = math.cos(r), math.sin(r)
    return x * c - y * s, x * s + y * c, z


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _source_uv(point, size):
    u, v = _project(point)
    return (
        min(1.0, max(0.0, (u - 0.5) / (size[0] - 1))),
        min(1.0, max(0.0, (v - 0.5) / (size[1] - 1))),
    )


def _face(
    mesh,
    points,
    normal,
    source_key,
    hidden_key,
    size,
    rotation,
    anchor,
    uv=None,
    hidden_uv=None,
):
    if len(points) >= 3:
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        cross = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(cross[i] * normal[i] for i in range(3)) < 0:
            points = list(reversed(points))
            if uv is not None:
                uv = list(reversed(uv))
    world = [_rotate(p, rotation, anchor) for p in points]
    n = _rotate(normal, rotation)
    facing = sum(n[i] * CAMERA[i] for i in range(3)) > 0.01
    key = source_key if facing else hidden_key
    if uv is None:
        if facing:
            uv = [_source_uv(p, size) for p in world]
        elif hidden_uv is not None:
            uv = hidden_uv
        else:
            uv = [(0.5, 0.5)] * len(world)
    mesh.face(world, key, uv)


def _box(
    mesh,
    bounds,
    source_key,
    hidden_key,
    size,
    rotation,
    anchor,
    top_key=None,
    map_hidden=False,
):
    x0, x1, y0, y1, z0, z1 = bounds
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    faces = [
        ((a, d, c, b), (0, 0, -1), hidden_key),
        ((e, f, g, h), (0, 0, 1), top_key or hidden_key),
        ((a, b, f, e), (0, -1, 0), hidden_key),
        ((d, h, g, c), (0, 1, 0), source_key),
        ((a, e, h, d), (-1, 0, 0), hidden_key),
        ((b, c, g, f), (1, 0, 0), source_key),
    ]
    for points, normal, face_key in faces:
        hidden_uv = [(0, 0), (1, 0), (1, 1), (0, 1)] if map_hidden else None
        _face(
            mesh,
            points,
            normal,
            source_key if face_key == source_key else hidden_key,
            hidden_key,
            size,
            rotation,
            anchor,
            hidden_uv=hidden_uv,
        )


def _wood_sample(image):
    colors = []
    for r, g, b, a in image.getdata():
        if a > 180 and r > g * 1.12 and g > b * 1.05 and r < 180 and b < 130:
            colors.append((r, g, b))
    if not colors:
        return (91, 62, 43)
    colors.sort(key=lambda c: c[0] + c[1] + c[2])
    return colors[len(colors) // 2]


def _wood_patch(image):
    px = image.load()
    best = None
    patch_w, patch_h = 64, 32
    for y in range(190, min(image.height - patch_h, 225), 4):
        for x in range(0, image.width - patch_w, 4):
            crop_colors = []
            for cy in range(y, y + patch_h):
                for cx in range(x, x + patch_w):
                    r, g, b, a = px[cx, cy]
                    if (
                        a > 180
                        and r > g * 1.12
                        and g > b * 1.05
                        and r < 180
                        and b < 130
                    ):
                        crop_colors.append((r, g, b))
            if best is None or len(crop_colors) > best[0]:
                best = (len(crop_colors), x, y, crop_colors)
    if best is None or best[0] < 100:
        return Image.new("RGBA", (patch_w, patch_h), _wood_sample(image) + (255,))
    _, x, y, crop_colors = best
    crop_colors.sort(key=lambda c: sum(c))
    fill = crop_colors[len(crop_colors) // 2]
    patch = image.crop((x, y, x + patch_w, y + patch_h)).convert("RGBA")
    data = []
    for r, g, b, a in patch.getdata():
        if a > 180 and r > g * 1.12 and g > b * 1.05 and r < 180 and b < 130:
            data.append((r, g, b, 255))
        else:
            data.append(fill + (255,))
    patch.putdata(data)
    return patch


def _tie_sample(image):
    colors = []
    for r, g, b, a in image.getdata():
        if a > 180 and r < 105 and g < 110 and b < 130 and b > r * 0.98:
            colors.append((r, g, b))
    if not colors:
        return (55, 52, 62)
    colors.sort(key=lambda c: c[0] + c[1] + c[2])
    return colors[len(colors) // 2]


def _add_tie_loop(mesh, y, tie_key, image_size, rotation, anchor):
    band_half_width = 0.011
    outer_x, inner_x = 0.478, 0.470
    outer_bottom, inner_bottom = 0.0, 0.008
    inner_top, outer_top = TOP, TOP + 0.008
    y0, y1 = y - band_half_width, y + band_half_width

    # A single closed rectangular loop follows the visible top, end, bottom,
    # and opposite end. Its inner skin rests on the bale instead of intersecting
    # several overlapping closed boxes at the corners.
    strips = [
        (
            (
                (-outer_x, y0, outer_top),
                (outer_x, y0, outer_top),
                (outer_x, y1, outer_top),
                (-outer_x, y1, outer_top),
            ),
            (0, 0, 1),
        ),
        (
            (
                (outer_x, y0, outer_bottom),
                (-outer_x, y0, outer_bottom),
                (-outer_x, y1, outer_bottom),
                (outer_x, y1, outer_bottom),
            ),
            (0, 0, -1),
        ),
        (
            (
                (outer_x, y0, outer_bottom),
                (outer_x, y0, outer_top),
                (outer_x, y1, outer_top),
                (outer_x, y1, outer_bottom),
            ),
            (1, 0, 0),
        ),
        (
            (
                (-outer_x, y0, outer_top),
                (-outer_x, y0, outer_bottom),
                (-outer_x, y1, outer_bottom),
                (-outer_x, y1, outer_top),
            ),
            (-1, 0, 0),
        ),
        (
            (
                (-inner_x, y0, inner_top),
                (inner_x, y0, inner_top),
                (inner_x, y1, inner_top),
                (-inner_x, y1, inner_top),
            ),
            (0, 0, -1),
        ),
        (
            (
                (inner_x, y0, inner_bottom),
                (-inner_x, y0, inner_bottom),
                (-inner_x, y1, inner_bottom),
                (inner_x, y1, inner_bottom),
            ),
            (0, 0, 1),
        ),
        (
            (
                (inner_x, y0, inner_bottom),
                (inner_x, y0, inner_top),
                (inner_x, y1, inner_top),
                (inner_x, y1, inner_bottom),
            ),
            (-1, 0, 0),
        ),
        (
            (
                (-inner_x, y0, inner_top),
                (-inner_x, y0, inner_bottom),
                (-inner_x, y1, inner_bottom),
                (-inner_x, y1, inner_top),
            ),
            (1, 0, 0),
        ),
    ]
    for points, normal in strips:
        _face(mesh, points, normal, tie_key, tie_key, image_size, rotation, anchor)

    # Close the narrow ribbon sidewalls at each end; each is an annular outline
    # around the bale's rectangular XZ section.
    for end_y, reverse in ((y0, True), (y1, False)):
        caps = [
            (
                (-outer_x, outer_top),
                (outer_x, outer_top),
                (inner_x, inner_top),
                (-inner_x, inner_top),
            ),
            (
                (outer_x, outer_bottom),
                (-outer_x, outer_bottom),
                (-inner_x, inner_bottom),
                (inner_x, inner_bottom),
            ),
            (
                (outer_x, outer_bottom),
                (outer_x, outer_top),
                (inner_x, inner_top),
                (inner_x, inner_bottom),
            ),
            (
                (-outer_x, outer_top),
                (-outer_x, outer_bottom),
                (-inner_x, inner_bottom),
                (-inner_x, inner_top),
            ),
        ]
        for cap in caps:
            ordered = list(reversed(cap)) if reverse else list(cap)
            _face(
                mesh,
                [(x, end_y, z) for x, z in ordered],
                (0, -1 if reverse else 1, 0),
                tie_key,
                tie_key,
                image_size,
                rotation,
                anchor,
            )


def _build(name, image, images, hidden_source):
    facing = NAMES[name]
    rotation = ROTATION[facing]
    anchor = ANCHOR[facing]
    source_key = PREFIX + name + "_source"
    wood_key = PREFIX + name + "_wood_sample"
    tie_key = PREFIX + name + "_twine_sample"
    images[source_key] = image.copy()
    images[wood_key] = _wood_patch(hidden_source)
    images[tie_key] = Image.new("RGBA", (16, 16), _tie_sample(image) + (255,))

    mesh = Mesh()
    # One measured closed bale/frame volume: source-textured wooden side courses,
    # straw-covered top, a square footprint and exact floor support at z=0.
    _box(
        mesh,
        (-HALF, HALF, -HALF, HALF, 0.0, TOP),
        source_key,
        wood_key,
        image.size,
        rotation,
        anchor,
        source_key,
        map_hidden=True,
    )

    # Source shows two narrow dark bindings across the straw; both are complete
    # loops around the bale, not painted lines or a flat decal.
    for y in (-0.10, 0.20):
        _add_tie_loop(mesh, y, tie_key, image.size, rotation, anchor)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "Chair"
        or props.get("GroupName") != "Stacked Hay"
    ):
        raise ValueError(f"Unexpected stacked-hay source properties: {name}")
    if props.get("Surface") != "14" or "BedType" not in props or "IsLow" not in props:
        raise ValueError(f"Unexpected source seat metadata: {name}")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError(
            "Both facing originals are required for source-finished hidden wood"
        )
    other = next(other_name for other_name in NAMES if other_name != name)
    other_values, other_packed = source_art[other]
    hidden = Image.new("RGBA", (other_values[6], other_values[7]), (0, 0, 0, 0))
    hidden.alpha_composite(
        other_packed.convert("RGBA"), (other_values[4], other_values[5])
    )
    return (
        _build(name, full, images, hidden),
        "Floor-standing measured wood-and-hay volume with two finite twine loops; rear wood grain is sampled from the alternate original facing and the seat top remains at its source-fitted z",
    )
