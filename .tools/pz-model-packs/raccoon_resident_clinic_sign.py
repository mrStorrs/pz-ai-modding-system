"""Finite weathered clinic direction boards on turned wooden posts."""

import math
from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh
from raccoon_rpd_police_badge import _ear

K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
PARTS = {
    "shisan_resident_24": dict(
        axis=1,
        plane=0.008,
        main=[
            (18, 99),
            (106, 145),
            (106, 147),
            (106, 164),
            (104, 170),
            (101, 170),
            (18, 125),
        ],
        arrow=[(26, 151), (35, 143), (99, 172), (99, 191), (96, 194), (35, 164)],
        posts=[(-0.495, -0.05, 89), (0.411, -0.05, 110)],
        crop=(34, 177, 38, 199),
    ),
    "shisan_resident_25": dict(
        axis=0,
        plane=0.042,
        main=[
            (26, 141),
            (112, 102),
            (114, 102),
            (114, 123),
            (110, 128),
            (28, 168),
            (26, 165),
        ],
        arrow=[
            (34, 184),
            (44, 168),
            (102, 137),
            (104, 137),
            (104, 149),
            (102, 158),
            (99, 162),
            (43, 189),
        ],
        posts=[(-0.015, 0.43, 116), (-0.015, -0.43, 81)],
        crop=(34, 193, 38, 224),
    ),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a, b, c = ps[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    q = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    l = math.sqrt(dot(q, q))
    return tuple(x / l for x in q)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in PARTS:
        return None
    p = PARTS[name]
    axis = p["axis"]
    plane = p["plane"]
    if props.get("CustomName") != "Moreau's Clinic" or props.get("Facing") != (
        "S" if axis == 1 else "E"
    ):
        raise ValueError("Clinic source changed")
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(image, (values[4], values[5]))
    prefix = "clinic_parent_" + name + "_"
    front = prefix + "front"
    wood = prefix + "wood"
    edge = prefix + "edge"
    post = prefix + "post"
    postfront = prefix + "post_observed"
    crop = full.crop(p["crop"])
    opaque = [x[:3] for x in crop.getdata() if x[3] >= 220]
    if not opaque:
        raise ValueError("No observed post wood")
    base = tuple(round(median(x[c] for x in opaque)) for c in range(3))
    if front not in images:
        tex = Image.new("RGBA", (image.width + 2, image.height + 2))
        shade = 0.79 if axis == 1 else 0.755
        for y in range(tex.height):
            for x in range(tex.width):
                u = x + values[4] - 1
                v = y + values[5] - 1
                rgb = (
                    full.getpixel((u, v))
                    if 0 <= u < 128 and 0 <= v < 256
                    else (0, 0, 0, 0)
                )
                color = rgb[:3] if rgb[3] >= 96 else base
                tex.putpixel(
                    (x, y), tuple(min(255, round(c / shade)) for c in color) + (255,)
                )
        images[front] = tex
        hidden = Image.new("RGBA", crop.size)
        for y in range(crop.height):
            for x in range(crop.width):
                q = crop.getpixel((x, y))
                rgb = q[:3] if q[3] >= 220 else base
                hidden.putpixel(
                    (x, y), tuple(min(255, round(c / 0.8)) for c in rgb) + (255,)
                )
        tl, tr = p["main"][0], p["main"][1]
        grain = []
        for row in (2, 3, 4):
            band = []
            for j in range(84):
                t = (j + 0.5) / 84
                u = tl[0] + t * (tr[0] - tl[0])
                v = tl[1] + t * (tr[1] - tl[1]) + row
                q = full.getpixel((round(u), round(v)))
                if q[3] >= 220 and min(q[:3]) >= 85 and max(q[:3]) - min(q[:3]) < 65:
                    band.append(q[:3])
                else:
                    band.append(None)
            grain.append(band)
        valid = [q for row in grain for q in row if q]
        if not valid:
            raise ValueError("No clean board-grain strip")
        tone = tuple(round(median(q[c] for q in valid)) for c in range(3))
        rear = hidden.transpose(Image.Transpose.ROTATE_90)
        for y in range(rear.height):
            for x in range(rear.width):
                q = rear.getpixel((x, y))
                rgb = tuple(
                    min(
                        255,
                        max(0, round(tone[c] / 0.79 + 0.5 * (q[c] - base[c] / 0.8))),
                    )
                    for c in range(3)
                )
                rear.putpixel((x, y), rgb + (255,))
        images[wood] = rear.resize((84, 32), Image.Resampling.BICUBIC)
        images[post] = hidden.copy()
        images[edge] = Image.new(
            "RGBA", (4, 4), tuple(min(255, round(c / 0.85)) for c in base) + (255,)
        )

    def point(u, v):
        if axis == 1:
            x, y = (u - 64) / 64 + plane, plane
        else:
            x, y = plane, plane - (u - 64) / 64
        return x, y, (224 + 32 * (x + y) - v) / K

    def uv(ps):
        return [
            (
                (project(q)[0] - values[4] + 0.5) / (image.width + 1),
                (project(q)[1] - values[5] + 0.5) / (image.height + 1),
            )
            for q in ps
        ]

    m = Mesh()
    for poly in (p["main"], p["arrow"]):
        f = [point(*q) for q in poly]
        b = [tuple(c - 0.012 if j == axis else c for j, c in enumerate(q)) for q in f]
        for a, c, d in _ear(poly):
            q = [f[a], f[c], f[d]]
            m.face(q, front, uv(q))
            q = [b[d], b[c], b[a]]
            m.face(
                q,
                wood,
                [
                    (
                        (
                            t[0 if axis == 1 else 1]
                            - min(t[0 if axis == 1 else 1] for t in f)
                        )
                        / (
                            max(t[0 if axis == 1 else 1] for t in f)
                            - min(t[0 if axis == 1 else 1] for t in f)
                        ),
                        (t[2] - min(t[2] for t in f))
                        / (max(t[2] for t in f) - min(t[2] for t in f)),
                    )
                    for t in [f[d], f[c], f[a]]
                ],
            )
        for i in range(len(f)):
            j = (i + 1) % len(f)
            m.face([f[j], f[i], b[i], b[j]], edge)
    # Shaped closed post profiles include a pointed worn cap and finite ground disk.
    for cx, cy, topv in p["posts"]:
        cx += 0.008
        cy += 0.008
        z = (224 + 32 * (cx + cy) - topv) / K
        rows = []
        profile = [
            (0, 0.043),
            (0.012, 0.047),
            (z - 0.125, 0.047),
            (z - 0.065, 0.040),
            (z - 0.022, 0.027),
            (z, 0.012),
        ]
        for zz, r in profile:
            rows.append(
                [
                    (
                        cx + r * math.cos(math.tau * i / 16),
                        cy + r * math.sin(math.tau * i / 16),
                        zz,
                    )
                    for i in range(16)
                ]
            )
        m.face(rows[0][::-1], wood)
        for ri, (a, b) in enumerate(zip(rows, rows[1:])):
            for i in range(16):
                j = (i + 1) % 16
                q = [a[i], a[j], b[j], b[i]]
                n = normal(q)
                # Only the exposed source segments use projected post paint; boards occlude the rest.
                key = postfront if dot(n, CAM) > 0.05 else post
                ns = []
                for rr, ii in [(ri, i), (ri, j), (ri + 1, j), (ri + 1, i)]:
                    lo = max(0, rr - 1)
                    hi = min(len(profile) - 1, rr + 1)
                    slope = (profile[hi][1] - profile[lo][1]) / (
                        profile[hi][0] - profile[lo][0]
                    )
                    nn = (
                        math.cos(math.tau * ii / 16),
                        math.sin(math.tau * ii / 16),
                        -slope,
                    )
                    ll = math.sqrt(dot(nn, nn))
                    ns.append(tuple(v / ll for v in nn))
                m.face(
                    q,
                    key,
                    (
                        uv(q)
                        if key == postfront
                        else [
                            (i / 16, 1 - a[i][2] / z),
                            (j / 16, 1 - a[j][2] / z),
                            (j / 16, 1 - b[j][2] / z),
                            (i / 16, 1 - b[i][2] / z),
                        ]
                    ),
                    ns,
                )
        m.face(rows[-1], edge)
    if postfront not in images:
        mask = Image.new("1", full.size)
        draw = ImageDraw.Draw(mask)
        for poly in (p["main"], p["arrow"]):
            draw.polygon(poly, fill=1)
        tex = Image.new("RGBA", images[front].size)
        shades = {}
        depth = {}
        for fi, (ps, key, st) in enumerate(m.faces):
            if key != postfront:
                continue
            ns = m.face_normals[fi]
            for jj in range(1, len(ps) - 1):
                ids = (0, jj, jj + 1)
                tri = [project(ps[i]) for i in ids]
                (ax, ay), (bx, by), (cx, cy) = tri
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-10:
                    continue
                for y in range(
                    max(0, math.floor(min(t[1] for t in tri))),
                    min(256, math.ceil(max(t[1] for t in tri))),
                ):
                    for x in range(
                        max(0, math.floor(min(t[0] for t in tri))),
                        min(128, math.ceil(max(t[0] for t in tri))),
                    ):
                        u = (
                            (by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)
                        ) / den
                        v = (
                            (cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)
                        ) / den
                        w = 1 - u - v
                        if min(u, v, w) < -1e-8:
                            continue
                        bs = (u, v, w)
                        d = sum(bs[j] * dot(ps[ids[j]], CAM) for j in range(3))
                        if d <= depth.get((x, y), -1e20):
                            continue
                        depth[x, y] = d
                        shades[x, y] = sum(
                            bs[j] * (0.65 + 0.35 * max(0, dot(ns[ids[j]], LIGHT)))
                            for j in range(3)
                        )
        for y in range(tex.height):
            for x in range(tex.width):
                u = x + values[4] - 1
                v = y + values[5] - 1
                q = (
                    full.getpixel((u, v))
                    if 0 <= u < 128 and 0 <= v < 256
                    else (0, 0, 0, 0)
                )
                if q[3] >= 128 and (u, v) in shades and not mask.getpixel((u, v)):
                    rgb = tuple(min(255, round(c / shades[u, v])) for c in q[:3])
                else:
                    rgb = images[post].getpixel(
                        (u % images[post].width, v % images[post].height)
                    )[:3]
                tex.putpixel((x, y), rgb + (255,))
        images[postfront] = tex
    return (
        m,
        "Source-shaped finite clinic planks and arrow board, two grounded turned wooden posts; unseen rear inferred",
    )
