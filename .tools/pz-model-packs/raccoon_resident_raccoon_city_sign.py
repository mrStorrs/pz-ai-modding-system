"""Continuous two-cell city sign with original print and an inferred coated rear."""

from __future__ import annotations
import math
from PIL import Image
from statistics import median
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_resident_{i}" for i in range(4))
PREFIX = "resident_raccoon_city_sign"
K = 78.383666


PARTS = {
    "shisan_resident_0": {
        "facing": "S",
        "index": 0,
        "corners": ((5, 24), (80, 61), (80, 160), (5, 123)),
        "post": 34.5,
    },
    "shisan_resident_1": {
        "facing": "S",
        "index": 1,
        "corners": ((16, 29), (94, 68), (94, 167), (16, 128)),
        "post": 71.5,
    },
    "shisan_resident_2": {
        "facing": "E",
        "index": 0,
        "corners": ((32, 65), (110, 29), (110, 127), (32, 163)),
        "post": 53.5,
    },
    "shisan_resident_3": {
        "facing": "E",
        "index": 1,
        "corners": ((46, 60), (120, 25), (120, 120), (46, 158)),
        "post": 89.5,
    },
}


def _full(art, name):
    values, trim = art[name]
    image = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    image.alpha_composite(trim, (values[4], values[5]))
    return image


def _panel_texture(images, art, name, part, back=False):
    key = f"{PREFIX}_inferred_rear" if back else f"{PREFIX}_face_{name}"
    if key in images:
        return key
    if back:
        field = _full(art, "shisan_resident_0").crop((9, 36, 23, 44))
        valid = [
            p[:3]
            for p in field.getdata()
            if p[3] >= 200 and p[1] > p[0] * 1.3 and p[1] > p[2] * 1.15
        ]
        if not valid:
            raise ValueError("No observed unlabelled sign paint")
        base = tuple(median(p[i] for p in valid) for i in range(3))
        clean = Image.new("RGBA", field.size)
        for y in range(field.height):
            for x in range(field.width):
                p = field.getpixel((x, y))
                rgb = (
                    p[:3]
                    if p[3] >= 200 and p[1] > p[0] * 1.3 and p[1] > p[2] * 1.15
                    else base
                )
                clean.putpixel(
                    (x, y),
                    tuple(
                        min(255, round((base[i] + 0.35 * (rgb[i] - base[i])) / 0.79))
                        for i in range(3)
                    )
                    + (255,),
                )
        patch = clean.resize((128, 64), Image.Resampling.BICUBIC)
        images[key] = patch
        return key
    source_name = name
    source_part = PARTS[source_name]
    x0 = math.floor(min(c[0] for c in source_part["corners"])) - 1
    x1 = math.ceil(max(c[0] for c in source_part["corners"])) + 1
    y0 = math.floor(min(c[1] for c in source_part["corners"])) - 1
    y1 = math.ceil(max(c[1] for c in source_part["corners"])) + 1
    source = _full(art, source_name)
    patch = source.crop((x0, y0, x1, y1)).convert("RGBA")
    bg = Image.new("RGBA", patch.size, (20, 106, 62, 255))
    bg.alpha_composite(patch)
    patch = bg
    shade = 0.79 if part["facing"] == "S" else 0.755
    tl, tr, br, bl = source_part["corners"]
    sample = source.transform(
        (64, 64), Image.Transform.QUAD, (*tl, *bl, *br, *tr), Image.Resampling.BICUBIC
    )
    white = lambda p: min(p[:3]) > 145 and max(p[:3]) - min(p[:3]) < 45 and p[3] >= 200
    rows = [
        sum(white(sample.getpixel((x, y))) for x in range(2, 62)) / 60 > 0.65
        for y in range(64)
    ]
    runs = []
    start = None
    for y, ok in enumerate(rows + [False]):
        if ok and start is None:
            start = y
        if not ok and start is not None:
            runs.append((start, y))
            start = None
    lo, hi = max(runs, key=lambda p: p[1] - p[0])
    if hi - lo < 8:
        raise ValueError("Cannot recover original pale print band")
    whites = sorted(
        max(sample.getpixel((x, y))[:3])
        for y in range(lo, hi)
        for x in range(2, 62)
        if white(sample.getpixel((x, y)))
    )
    paper_gain = min(1 / shade, 255 / whites[round(0.95 * (len(whites) - 1))])
    # A shared paper gain preserves antialiased dark strokes that independent
    # channel clipping would erase against the pale background.
    for y in range(patch.height):
        for x in range(patch.width):
            u = x0 + x + 0.5
            v = y0 + y + 0.5
            tangent = (u - tl[0]) / (tr[0] - tl[0])
            top = tl[1] + tangent * (tr[1] - tl[1])
            bottom = bl[1] + tangent * (br[1] - bl[1])
            t = (v - top) / (bottom - top)
            gain = paper_gain if lo / 64 <= t <= hi / 64 else 1 / shade
            p = patch.getpixel((x, y))
            patch.putpixel(
                (x, y), tuple(min(255, round(c * gain)) for c in p[:3]) + (255,)
            )
    images[key] = patch
    return key


def _post_texture(images, art, name, part):
    key = f"{PREFIX}_post_{name}"
    if key in images:
        return key
    p = part
    full = _full(art, name)
    center = int(round(p["post"]))
    if p["facing"] == "S":
        crop = full.crop(
            (
                center - 3,
                164 if p["index"] == 0 else 178,
                center + 4,
                196 if p["index"] == 0 else 211,
            )
        )
    else:
        crop = full.crop(
            (
                center - 3,
                173 if p["index"] == 0 else 163,
                center + 4,
                211 if p["index"] == 0 else 194,
            )
        )
    pixels = crop.load()
    opaque = [
        pixels[x, y][:3]
        for y in range(crop.height)
        for x in range(crop.width)
        if pixels[x, y][3] > 100
    ]
    avg = (
        tuple(sum(c[i] for c in opaque) // len(opaque) for i in range(3))
        if opaque
        else (32, 37, 39)
    )
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = pixels[x, y]
            if a < 255:
                pixels[x, y] = (*avg, 255)
    images[key] = crop.resize((12, 24), Image.Resampling.BILINEAR)
    return key


def _solid(images, key, color):
    name = f"{PREFIX}_{key}"
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), (*color, 255))
    return name


def _source_point(part, u, v, depth):
    """Invert source pixel-edge coordinates at the chosen sign-face depth."""
    p = part
    if p["facing"] == "S":
        y = depth
        x = (u - 64) / 64 + y
        z = (224 + 32 * (x + y) - v) / K
    else:
        x = depth
        y = x - (u - 64) / 64
        z = (224 + 32 * (x + y) - v) / K
    return (
        x,
        y,
        z
        + (
            {"shisan_resident_2": 0.5 / K, "shisan_resident_3": -0.5 / K}.get(
                part["name"], 0
            )
        ),
    )


def _local_uv(part, u, v, crop):
    x0, y0, x1, y1 = crop
    return ((u - x0 - 0.5) / (x1 - x0 - 1), (v - y0 - 0.5) / (y1 - y0 - 1))


def _post_center(part):
    p = part
    u = p["post"]
    if p["facing"] == "S":
        y = 0.0
        x = (u - 64) / 64 + y
    else:
        x = -0.08
        y = x - (u - 64) / 64
    return x, y


def _make_mesh(images, art, name, part):
    mesh = Mesh()
    p = part
    coords = list(p["corners"])
    crop = (
        math.floor(min(c[0] for c in coords)) - 1,
        math.floor(min(c[1] for c in coords)) - 1,
        math.ceil(max(c[0] for c in coords)) + 1,
        math.ceil(max(c[1] for c in coords)) + 1,
    )
    face_depth = 0.025 if p["facing"] == "S" else -0.055
    back_depth = face_depth - 0.018

    def point(uv, depth):
        return _source_point(p, uv[0], uv[1], depth)

    front = [point(uv, face_depth) for uv in coords]
    back = [
        (
            (x, y - (face_depth - back_depth), z)
            if p["facing"] == "S"
            else (x - (face_depth - back_depth), y, z)
        )
        for x, y, z in front
    ]
    tex = _panel_texture(images, art, name, p)
    tex_back = _panel_texture(images, art, name, p, True)
    uv = [_local_uv(p, *uv, crop) for uv in coords]
    rim = _solid(images, "ivory_edge", (207, 201, 174))
    postmat = _post_texture(images, art, name, p)
    # The source segments meet at the cell boundary. Only exposed end edges are capped.
    if p["index"] == 0:
        mesh.face(front, tex, uv)
        mesh.face(
            back[::-1],
            tex_back,
            [
                (p["index"] * 0.5, 1),
                ((p["index"] + 1) * 0.5, 1),
                ((p["index"] + 1) * 0.5, 0),
                (p["index"] * 0.5, 0),
            ],
        )
        mesh.face([front[0], front[3], back[3], back[0]], rim)
    else:
        mesh.face(front, tex, uv)
        mesh.face(
            back[::-1],
            tex_back,
            [
                (p["index"] * 0.5, 1),
                ((p["index"] + 1) * 0.5, 1),
                ((p["index"] + 1) * 0.5, 0),
                (p["index"] * 0.5, 0),
            ],
        )
        mesh.face([front[1], back[1], back[2], front[2]], rim)
    mesh.face([front[0], back[0], back[1], front[1]], rim)
    mesh.face([front[3], front[2], back[2], back[3]], rim)
    cx, cy = _post_center(p)
    bottom_left, bottom_right = coords[3], coords[2]
    post_u = p["post"]
    ratio = (post_u - bottom_left[0]) / (bottom_right[0] - bottom_left[0])
    post_v = bottom_left[1] + ratio * (bottom_right[1] - bottom_left[1])
    lower_z = point((post_u, post_v), face_depth)[2]
    if p["facing"] == "S":
        halfx = 0.055
        halfy = 0.028
        x0, x1 = cx - halfx, cx + halfx
        y0, y1 = cy - halfy, cy + halfy
    else:
        halfx = 0.028
        halfy = 0.055
        x0, x1 = cx - halfx, cx + halfx
        y0, y1 = cy - halfy, cy + halfy
    z0 = 0.0
    z1 = lower_z + 0.018
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]
    for face in faces:
        if all(abs(q[2] - face[0][2]) < 1e-8 for q in face):
            post_uv = [((q[0] - x0) / (x1 - x0), (q[1] - y0) / (y1 - y0)) for q in face]
        elif all(abs(q[0] - face[0][0]) < 1e-8 for q in face):
            post_uv = [((q[1] - y0) / (y1 - y0), (z1 - q[2]) / (z1 - z0)) for q in face]
        else:
            post_uv = [((q[0] - x0) / (x1 - x0), (z1 - q[2]) / (z1 - z0)) for q in face]
        mesh.face(face, postmat, post_uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in PARTS:
        return None
    if source_art is None:
        raise ValueError("source_art required for exact sign lettering")
    part = dict(PARTS[name], name=name)
    mesh = _make_mesh(images, source_art, name, part)
    return (
        mesh,
        "Two-cell freestanding Raccoon City sign; printed segment %d with grounded steel post"
        % part["index"],
    )
