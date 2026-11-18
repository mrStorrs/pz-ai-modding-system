"""Weathered pail with a lowered supported wire bail and open beaded interior."""

import math
from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh

NAME = "shisan_resident_31"
N = 32
C = (0.0235, -0.0235)
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(v):
    d = math.sqrt(dot(v, v))
    return tuple(c / d for c in v)


def normal(ps):
    return unit(
        cross(
            tuple(ps[1][i] - ps[0][i] for i in range(3)),
            tuple(ps[2][i] - ps[0][i] for i in range(3)),
        )
    )


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def ring(r, z, fluted=False):
    amp = (
        0.004 * math.sin(math.pi * max(0, min(1, (z - 0.027) / 0.459))) if fluted else 0
    )
    return [
        (
            C[0]
            + (r + amp * math.cos(8 * math.tau * i / N)) * math.cos(math.tau * i / N),
            C[1]
            + (r + amp * math.cos(8 * math.tau * i / N)) * math.sin(math.tau * i / N),
            z,
        )
        for i in range(N)
    ]


def loft(m, rows, key):
    for row, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(N):
            j = (i + 1) % N
            m.face(
                [a[i], a[j], b[j], b[i]],
                key,
                [
                    (i / N, 1 - a[i][2] / 0.502),
                    ((i + 1) / N, 1 - a[j][2] / 0.502),
                    ((i + 1) / N, 1 - b[j][2] / 0.502),
                    (i / N, 1 - b[i][2] / 0.502),
                ],
            )


def bail_path():
    a = math.radians(23)
    return [
        (
            C[0] + 0.225 * math.cos(math.pi * i / 24),
            C[1] - 0.008 + 0.260 * math.sin(math.pi * i / 24) * math.cos(a),
            0.510 - 0.260 * math.sin(math.pi * i / 24) * math.sin(a),
        )
        for i in range(25)
    ]


def geometry():
    m = Mesh()
    outer = [
        ring(r, z, True)
        for z, r in (
            (0, 0.150),
            (0.027, 0.157),
            (0.069, 0.168),
            (0.370, 0.209),
            (0.458, 0.226),
            (0.486, 0.232),
        )
    ]
    loft(m, outer, "outer")
    m.face(list(reversed(outer[0])), "bottom")
    rim = [outer[-1], ring(0.240, 0.502), ring(0.204, 0.502)]
    loft(m, rim, "rim")
    inside = [rim[-1]] + [
        ring(r, z)
        for z, r in (
            (0.490, 0.216),
            (0.472, 0.217),
            (0.456, 0.215),
            (0.449, 0.211),
            (0.442, 0.215),
            (0.417, 0.208),
            (0.405, 0.202),
            (0.398, 0.198),
            (0.391, 0.202),
            (0.060, 0.151),
        )
    ]
    loft(m, inside, "inside")
    m.face(inside[-1], "floor")
    body_end = len(m.faces)
    # Finite annular eyes support the lowered wire through their real openings.
    for side in (-1, 1):
        x = C[0] + side * 0.221
        y = C[1] - 0.014
        z = 0.515
        rings = []
        for yy, rx, rz in (
            (y - 0.005, 0.018, 0.024),
            (y - 0.005, 0.008, 0.012),
            (y + 0.005, 0.018, 0.024),
            (y + 0.005, 0.008, 0.012),
        ):
            rings.append(
                [
                    (
                        x + rx * math.cos(math.tau * i / 12),
                        yy,
                        z + rz * math.sin(math.tau * i / 12),
                    )
                    for i in range(12)
                ]
            )
        of, inf, ob, inb = rings
        for i in range(12):
            j = (i + 1) % 12
            for ps in (
                [of[i], of[j], inf[j], inf[i]],
                [ob[j], ob[i], inb[i], inb[j]],
                [of[j], of[i], ob[i], ob[j]],
                [inf[i], inf[j], inb[j], inb[i]],
            ):
                m.face(ps, "hardware")
    path = bail_path()
    rows = []
    a = math.radians(23)
    axis = (0, math.sin(a), math.cos(a))
    for i, p in enumerate(path):
        t = math.pi * i / 24
        tangent = unit(
            (
                -0.225 * math.sin(t),
                0.260 * math.cos(t) * math.cos(a),
                -0.260 * math.cos(t) * math.sin(a),
            )
        )
        other = unit(cross(tangent, axis))
        rows.append(
            [
                tuple(
                    p[k]
                    + 0.0045
                    * (
                        math.cos(math.tau * j / 8) * axis[k]
                        + math.sin(math.tau * j / 8) * other[k]
                    )
                    for k in range(3)
                )
                for j in range(8)
            ]
        )
    for lo, hi in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([lo[i], lo[j], hi[j], hi[i]], "wire")
    m.face(list(reversed(rows[0])), "hardware")
    m.face(rows[-1], "hardware")
    m.smooth({"outer", "rim", "inside", "wire"})
    return m, body_end


def bary(p, tri):
    (ax, ay), (bx, by), (cx, cy) = tri
    x, y = p
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-10:
        return None
    a = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
    b = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
    return (a, b, 1 - a - b)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if props.get("CustomName") != "Bucket":
        raise ValueError("Wrong original pail")
    source = Image.new("RGBA", tuple(values[-2:]))
    source.alpha_composite(image, (values[4], values[5]))
    raw, body_end = geometry()
    psall = [p for ps, k, uv in raw.faces for p in ps]
    xy = [project(p) for p in psall]
    x0 = math.floor(min(p[0] for p in xy)) - 2
    y0 = math.floor(min(p[1] for p in xy)) - 2
    w = math.ceil(max(p[0] for p in xy)) + 3 - x0
    h = math.ceil(max(p[1] for p in xy)) + 3 - y0
    front = "resident_bucket_parent_observed"
    interior = "resident_bucket_parent_inner"
    back = "resident_bucket_parent_hidden"
    metal = "resident_bucket_parent_hardware"
    dark = "resident_bucket_parent_inner_unseen"
    floor_key = "resident_bucket_parent_floor"
    if front not in images:
        hardware = Image.new("1", source.size)
        draw = ImageDraw.Draw(hardware)
        draw.line([project(p) for p in bail_path()], fill=1, width=2)
        for ps, k, uv in raw.faces[body_end:]:
            if k == "hardware":
                draw.polygon([project(p) for p in ps], fill=1)
        crop = source.crop(
            (values[4] + 12, values[5] + 29, values[4] + 31, values[5] + 53)
        )
        valid = [p[:3] for p in crop.getdata() if p[3] >= 220]
        base = tuple(round(median(p[i] for p in valid)) for i in range(3))
        clean = source.copy()
        for y in range(source.height):
            for x in range(source.width):
                if not hardware.getpixel((x, y)):
                    continue
                neighbors = [
                    (abs(d), source.getpixel((x, y + d)))
                    for d in range(-5, 6)
                    if d
                    and 0 <= y + d < source.height
                    and not hardware.getpixel((x, y + d))
                    and source.getpixel((x, y + d))[3] >= 220
                ]
                rgb = min(neighbors, key=lambda p: p[0])[1][:3] if neighbors else base
                clean.putpixel((x, y), rgb + (255,))
        gray = [
            source.getpixel((x, y))[:3]
            for y in range(source.height)
            for x in range(source.width)
            if hardware.getpixel((x, y))
            and source.getpixel((x, y))[3] >= 200
            and min(source.getpixel((x, y))[:3]) > 95
        ]
        rgb = tuple(
            min(255, round(median(p[i] for p in gray) / 0.88)) for i in range(3)
        )
        images[metal] = Image.new("RGBA", (8, 8), rgb + (255,))
        cavity_crop = source.crop(
            (values[4] + 12, values[5] + 7, values[4] + 32, values[5] + 18)
        )
        cavity_pixels = [p[:3] for p in cavity_crop.getdata() if p[3] >= 220]
        cavity_rgb = tuple(round(median(p[i] for p in cavity_pixels)) for i in range(3))
        images[dark] = Image.new(
            "RGBA",
            (8, 8),
            tuple(min(255, round(c / 0.85)) for c in cavity_rgb) + (255,),
        )
        deepest = sorted(cavity_pixels, key=lambda p: sum(p))[
            : max(1, len(cavity_pixels) // 3)
        ]
        images[floor_key] = Image.new(
            "RGBA",
            (8, 8),
            tuple(
                min(255, round(median(p[i] for p in deepest) / 0.85)) for i in range(3)
            )
            + (255,),
        )
        hidden = Image.new("RGBA", crop.size)
        for y in range(crop.height):
            for x in range(crop.width):
                p = crop.getpixel((x, y))
                c = p[:3] if p[3] >= 220 else base
                hidden.putpixel(
                    (x, y), tuple(min(255, round(v / 0.79)) for v in c) + (255,)
                )
        images[back] = hidden
        depth = {}
        shading = {}
        kind = {}
        for fi, (ps, k, uv) in enumerate(raw.faces[:body_end]):
            n = normal(ps)
            if dot(n, CAM) <= 0:
                continue
            ns = raw.face_normals.get(fi, [n] * len(ps))
            shades = [0.65 + 0.35 * max(0, dot(n, LIGHT)) for n in ns]
            for j in range(1, len(ps) - 1):
                ids = (0, j, j + 1)
                tri = [project(ps[i]) for i in ids]
                for y in range(
                    max(0, math.floor(min(p[1] for p in tri))),
                    min(256, math.ceil(max(p[1] for p in tri))),
                ):
                    for x in range(
                        max(0, math.floor(min(p[0] for p in tri))),
                        min(128, math.ceil(max(p[0] for p in tri))),
                    ):
                        b = bary((x + 0.5, y + 0.5), tri)
                        if b is None or min(b) < -1e-8:
                            continue
                        d = sum(b[a] * dot(ps[ids[a]], CAM) for a in range(3))
                        if d > depth.get((x, y), -1e20):
                            depth[x, y] = d
                            shading[x, y] = sum(b[a] * shades[ids[a]] for a in range(3))
                            kind[x, y] = k
        face = Image.new("RGBA", (w, h))
        inner = Image.new("RGBA", (w, h))
        for j in range(h):
            for i in range(w):
                x = x0 + i
                y = y0 + j
                p = (
                    clean.getpixel((x, y))
                    if 0 <= x < 128 and 0 <= y < 256
                    else (0, 0, 0, 0)
                )
                shade = shading.get((x, y), 0.82)
                own = hidden.getpixel((x % hidden.width, y % hidden.height))
                bodypaint = (
                    tuple(min(255, round(c / shade)) for c in p[:3]) + (255,)
                    if p[3] >= 96 and kind.get((x, y)) in ("outer", "rim")
                    else own
                )
                insidepaint = (
                    tuple(min(255, round(c / shade)) for c in p[:3]) + (255,)
                    if p[3] >= 96 and kind.get((x, y)) in ("inside", "floor")
                    else images[dark].getpixel((0, 0))
                )
                face.putpixel((i, j), bodypaint)
                inner.putpixel((i, j), insidepaint)
        images[front] = face
        images[interior] = inner
    result = Mesh()
    for fi, (ps, k, uv) in enumerate(raw.faces):
        n = normal(ps)
        ns = raw.face_normals.get(fi)
        if k in ("hardware", "wire"):
            key = metal
        elif k == "floor":
            key = floor_key
        elif k == "inside":
            key = interior if dot(n, CAM) > 0 else dark
        elif k == "bottom":
            key = back
        elif dot(n, CAM) > 0:
            key = front
        else:
            key = back
        if key in (front, interior):
            uv = [
                ((u - x0 - 0.5) / (w - 1), (v - y0 - 0.5) / (h - 1))
                for u, v in map(project, ps)
            ]
        elif key in (metal, dark, floor_key):
            uv = [(0, 0)] * len(ps)
        if k == "bottom":
            uv = [
                (
                    0.5 + 0.45 * math.cos(math.tau * i / len(ps)),
                    0.5 + 0.45 * math.sin(math.tau * i / len(ps)),
                )
                for i in range(len(ps))
            ]
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            result.face(
                [ps[i] for i in ids],
                key,
                [uv[i] for i in ids],
                [ns[i] for i in ids] if ns else None,
            )
    return (
        result,
        "weathered fluted metal pail with rolled rim, beaded open interior, supported eye lugs and lowered forward wire bail",
    )
