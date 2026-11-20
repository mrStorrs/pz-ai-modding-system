"""Source-projected, turned-wood East District Office floor lamp."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd7_11"
PREFIX = "east_office_floor_lamp1_"
VIEW = (0.519615, 0.69282, 0.5)


def source_canvas(source_art):
    values, art = source_art[NAME]
    _, _, _, _, ox, oy, w, h = values
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def sample(images, key, source, rect, fallback):
    if key in images:
        return key
    crop = source.crop(rect).convert("RGBA")
    if crop.getchannel("A").getbbox() is None:
        raise ValueError("empty source finish crop: " + key)
    base = Image.new("RGBA", crop.size, fallback + (255,))
    base.alpha_composite(crop)
    images[key] = base.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def source_uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    l = math.sqrt(sum(q * q for q in n))
    return tuple(q / l for q in n) if l else (0, 0, 0)


def cyl_uv(points):
    out = []
    for x, y, z in points:
        a = math.atan2(y, x) / math.tau % 1
        out.append((a, max(0, min(1, z / 1.8))))
    if max(u for u, v in out) - min(u for u, v in out) > 0.5:
        out = [(u + 1 if u < 0.5 else u, v) for u, v in out]
    lo = min(u for u, v in out)
    hi = max(u for u, v in out)
    return [((u - lo) / (hi - lo or 1), v) for u, v in out]


def lathe(mesh, profile, frontmat, sidemat, segments=20, open_ends=False):
    rows = [
        [
            (
                r * math.cos(i * math.tau / segments),
                r * math.sin(i * math.tau / segments),
                z,
            )
            for i in range(segments)
        ]
        for r, z in profile
    ]
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        if max(profile[k][0], profile[k + 1][0]) < 1e-8:
            continue
        for i in range(segments):
            j = (i + 1) % segments
            pts = [a[i], a[j], b[j], b[i]]
            n = normal(pts)
            key = frontmat if sum(n[q] * VIEW[q] for q in range(3)) > 0.05 else sidemat
            uv = [source_uv(p) for p in pts] if key == frontmat else cyl_uv(pts)
            mesh.face(pts, key, uv)
    if not open_ends:
        for row, reverse in ((rows[0], True), (rows[-1], False)):
            pts = list(reversed(row)) if reverse else row
            key = (
                frontmat
                if sum(normal(pts)[q] * VIEW[q] for q in range(3)) > 0.05
                else sidemat
            )
            mesh.face(
                pts,
                key,
                [source_uv(p) for p in pts] if key == frontmat else cyl_uv(pts),
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("verified floor-lamp source required")
    if (
        props.get("CustomName") != "Floor Lamp1"
        or props.get("GroupName") != "East District Office"
    ):
        raise ValueError("unexpected floor lamp metadata")
    source = source_canvas(source_art)
    art_key = PREFIX + "source_projection_pixel_centers"
    if art_key not in images:
        front = source.copy()
        alpha = front.getchannel("A")
        alpha.putdata([255 if a else 0 for a in alpha.getdata()])
        front.putalpha(alpha)
        images[art_key] = front
    shade_side = sample(
        images, PREFIX + "shade_inner", source, (56, 112, 60, 124), (190, 187, 172)
    )
    wood_side = sample(
        images, PREFIX + "turned_wood", source, (61, 169, 67, 196), (67, 28, 21)
    )
    m = Mesh()
    # A single turned profile carries the broad foot, collar, narrow shaft and shade socket.
    lathe(
        m,
        [
            (0.112, 0),
            (0.125, 0.012),
            (0.119, 0.030),
            (0.095, 0.048),
            (0.070, 0.066),
            (0.048, 0.084),
            (0.040, 0.108),
            (0.052, 0.132),
            (0.041, 0.164),
            (0.031, 0.215),
            (0.029, 0.31),
            (0.033, 0.47),
            (0.028, 0.63),
            (0.032, 0.79),
            (0.028, 0.94),
            (0.044, 1.015),
            (0.051, 1.050),
            (0.043, 1.083),
            (0.052, 1.135),
        ],
        art_key,
        wood_side,
        24,
    )
    # Flared ivory diffuser with a closed domed top; the source shows no visible bulb/opening.
    lathe(
        m,
        [
            (0.150, 1.100),
            (0.154, 1.115),
            (0.151, 1.155),
            (0.144, 1.230),
            (0.137, 1.385),
            (0.132, 1.455),
            (0.126, 1.525),
            (0.116, 1.565),
            (0.088, 1.578),
            (0.052, 1.576),
            (0.014, 1.560),
        ],
        art_key,
        shade_side,
        24,
    )
    m.smooth({art_key, shade_side, wood_side})
    return (
        m,
        "turned wood floor lamp with a flared hollow ivory shade, annular rim, central socket, sculpted pedestal foot, and floor-contact base",
    )
