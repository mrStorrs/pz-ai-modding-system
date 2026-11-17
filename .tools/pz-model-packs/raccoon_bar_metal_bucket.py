"""Source-shaped sealed beer keg with finite pierced upper guard."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_bar_{i}" for i in range(92, 96)}
PREFIX = "bar_metal_bucket_"
ANCHORS = {
    92: (0.002734375, 0.225390625),
    93: (0.213671875, -0.016796875),
    94: (-0.005078125, -0.235546875),
    95: (-0.262890625, -0.008984375),
}
PROFILE = [
    (0.246, 0),
    (0.257, 0.006),
    (0.268, 0.020),
    (0.269, 0.045),
    (0.257, 0.065),
    (0.254, 0.082),
    (0.256, 0.31),
    (0.274, 0.345),
    (0.277, 0.365),
    (0.264, 0.385),
    (0.256, 0.410),
    (0.256, 0.552),
    (0.277, 0.582),
    (0.278, 0.602),
    (0.264, 0.627),
    (0.256, 0.642),
    (0.256, 0.795),
    (0.260, 0.810),
    (0.262, 0.832),
    (0.257, 0.848),
    (0.240, 0.861),
]
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    l = math.sqrt(dot(n, n))
    return tuple(v / l for v in n)


def proj(p, ident=92):
    x, y, z = p
    cx, cy = ANCHORS[ident]
    return (64 + 64 * (x + cx - y - cy), 224 + 32 * (x + cx + y + cy) - 78.383666 * z)


def point(r, t, z):
    return (r * math.cos(t), r * math.sin(t), z)


def geometry():
    m = Mesh()
    N = 32
    ts = [i * math.tau / N for i in range(N)]
    for (r, z), (r1, z1) in zip(PROFILE, PROFILE[1:]):
        for i, t in enumerate(ts):
            t1 = ts[(i + 1) % N]
            m.face(
                [point(r, t, z), point(r, t1, z), point(r1, t1, z1), point(r1, t, z1)],
                "body",
            )
    for i, t in enumerate(ts):
        t1 = ts[(i + 1) % N]
        m.face(
            [(0, 0, 0), point(PROFILE[0][0], t1, 0), point(PROFILE[0][0], t, 0)],
            "under",
        )
        m.face([point(0.240, t, 0.861), point(0.240, t1, 0.861), (0, 0, 0.861)], "deck")
    # The guard is a closed annular shell; slot edge surfaces bridge its two walls.
    centers = [math.radians(80), math.radians(260)]
    half = math.radians(20)
    rounding = 0.016 / 0.274
    zc = 0.890
    angles = set(ts + [math.tau])
    for c in centers:
        for sign in (-1, 1):
            for j in range(6):
                angles.add(
                    c + sign * (half - rounding + rounding * math.sin(j * math.pi / 10))
                )
    angles = sorted(angles)

    def h(t):
        d = min(abs((t - c + math.pi) % math.tau - math.pi) for c in centers)
        if d >= half - 1e-10:
            return 0
        if d <= half - rounding:
            return 0.016
        return 0.016 * math.sqrt(max(0, 1 - ((d - half + rounding) / rounding) ** 2))

    def p(r, t, z):
        return point(r, t % math.tau, z)

    for a, b in zip(angles, angles[1:]):
        ha, hb = h(a), h(b)
        for r, reverse, key in ((0.260, False, "guard"), (0.245, True, "inner")):
            for a0, a1, b0, b1 in (
                (0.835, zc - ha, 0.835, zc - hb),
                (zc + ha, 0.914, zc + hb, 0.914),
            ):
                ps = [p(r, a, a0), p(r, b, b0), p(r, b, b1), p(r, a, a1)]
                m.face(ps[::-1] if reverse else ps, key)
        for j in range(6):
            pa = j * math.pi / 6
            pb = (j + 1) * math.pi / 6
            ps = [
                p(0.2525 + 0.0075 * math.cos(pa), a, 0.914 + 0.0075 * math.sin(pa)),
                p(0.2525 + 0.0075 * math.cos(pa), b, 0.914 + 0.0075 * math.sin(pa)),
                p(0.2525 + 0.0075 * math.cos(pb), b, 0.914 + 0.0075 * math.sin(pb)),
                p(0.2525 + 0.0075 * math.cos(pb), a, 0.914 + 0.0075 * math.sin(pb)),
            ]
            ns = [
                (
                    math.cos(t) * math.cos(phi),
                    math.sin(t) * math.cos(phi),
                    math.sin(phi),
                )
                for t, phi in ((a, pa), (b, pa), (b, pb), (a, pb))
            ]
            m.face(ps, "lip", normals=ns)
        m.face(
            [
                p(0.260, a, 0.835),
                p(0.245, a, 0.835),
                p(0.245, b, 0.835),
                p(0.260, b, 0.835),
            ],
            "inner",
        )
        if ha > 0 or hb > 0:
            for sign in (-1, 1):
                ps = [
                    p(0.260, a, zc + sign * ha),
                    p(0.260, b, zc + sign * hb),
                    p(0.245, b, zc + sign * hb),
                    p(0.245, a, zc + sign * ha),
                ]
                if sign == 1:
                    ps = [ps[0]] + ps[:0:-1]
                m.face(ps[:3], "inner")
                m.face([ps[0], ps[2], ps[3]], "inner")
    m.frustum(0, 0, 0.860, 0.051, 0.047, 0.009, "socket", sides=16)
    for i in range(16):
        a = i * math.tau / 16
        b = (i + 1) % 16 * math.tau / 16
        for (ra, za), (rb, zb) in zip(
            ((0.038, 0.868), (0.043, 0.874)), ((0.043, 0.874), (0.038, 0.892))
        ):
            m.face(
                [
                    point(ra, a, za),
                    point(ra, b, za),
                    point(rb, b, zb),
                    point(rb, a, zb),
                ],
                "bung",
            )
        m.face([(0, 0, 0.868), point(0.038, b, 0.868), point(0.038, a, 0.868)], "bung")
        m.face([point(0.038, a, 0.892), point(0.038, b, 0.892), (0, 0, 0.892)], "bung")
    m.smooth({"body", "guard", "inner", "bung"})
    return m


def raster(m, ident):
    depth = [-1e9] * (128 * 256)
    shades = [1.0] * (128 * 256)
    labels = [""] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        ns = m.face_normals.get(fi, [n] * len(ps))
        pp = [
            proj(p, ident) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(nn, LIGHT)))
            for p, nn in zip(ps, ns)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az, al = a
            bx, by, bz, bl = b
            cx, cy, cz, cl = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(256, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(128, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    idx = y * 128 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        shades[idx] = aa * al + bb * bl + cc * cl
                        labels[idx] = key
    return shades, labels


def finishes(images, src, m, ident, prefix):
    if prefix + "wrap_body" in images:
        return
    shades, labels = raster(m, ident)
    for kind in ("body", "deck", "guard", "socket", "bung"):
        colors = {}
        q = deque()
        for y in range(256):
            for x in range(128):
                idx = y * 128 + x
                c = src.getpixel((x, y))
                if labels[idx] != kind or c[3] < 200:
                    continue
                if (
                    kind not in ("bung", "socket")
                    and c[0] > c[1] * 1.7
                    and c[0] > c[2] * 1.2
                ):
                    continue
                colors[x, y] = tuple(
                    min(255, round(v / shades[idx])) for v in c[:3]
                ) + (255,)
                q.append((x, y))
        if not q:
            colors[64, 180] = (80, 83, 80, 255)
            q.append((64, 180))
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if 0 <= p[0] < 128 and 0 <= p[1] < 256 and p not in colors:
                    colors[p] = colors[x, y]
                    q.append(p)
        field = Image.new("RGBA", (128, 256))
        field.putdata([colors[x, y] for y in range(256) for x in range(128)])
        images[prefix + "field_" + kind] = field
    for kind, key in (("inner", "inner"), ("lip", "rim")):
        samples = [
            tuple(
                min(255, round(v / shades[i]))
                for v in src.getpixel((i % 128, i // 128))[:3]
            )
            for i, label in enumerate(labels)
            if label == kind and src.getpixel((i % 128, i // 128))[3] > 200
        ]
        color = tuple(
            sorted(c[k] for c in samples)[len(samples) // 2] for k in range(3)
        )
        images[prefix + key] = Image.new("RGBA", (8, 8), color + (255,))
    images[prefix + "under"] = Image.new("RGBA", (8, 8), (52, 55, 54, 255))


def wrap(images, m, ident, prefix):
    if prefix + "wrap_body" in images:
        return
    for kind in ("body", "guard"):
        im = Image.new("RGBA", (129, 97 if kind == "body" else 17))
        ww, hh = im.size
        field = images[prefix + "field_" + kind]
        for y in range(hh):
            z = (1 - y / (hh - 1)) * (0.861 if kind == "body" else 0.079) + (
                0 if kind == "body" else 0.835
            )
            if kind == "body":
                r = PROFILE[-1][0]
                for (ra, za), (rb, zb) in zip(PROFILE, PROFILE[1:]):
                    if za <= z <= zb:
                        r = ra + (rb - ra) * (z - za) / (zb - za)
                        break
            else:
                r = 0.260
            # Hidden steel keeps the observed physical hoop finish without repeating front stains.
            v = 83 + 24 * sum(
                math.exp(-(((z - h) / 0.013) ** 2))
                for h in (0.029, 0.365, 0.637, 0.830)
            )
            neutral = (round(v), round(v + 3), round(v - 1))
            for x in range(ww):
                t = math.pi / 4 + (x / (ww - 1) - 0.5) * math.tau
                d = abs((t - math.pi / 4 + math.pi) % math.tau - math.pi)
                seg = math.floor((t % math.tau) / (math.tau / 32))
                mid = (seg + 0.5) * math.tau / 32
                rr = r * math.cos(math.pi / 32) / math.cos((t % math.tau) - mid)
                px, py = proj(point(rr, t, z), ident)
                c = field.getpixel(
                    (max(0, min(127, round(px))), max(0, min(255, round(py))))
                )
                w = max(0, min(1, (math.pi / 2 + 0.10 - d) / 0.45))
                im.putpixel(
                    (x, y),
                    tuple(round(w * c[k] + (1 - w) * neutral[k]) for k in range(3))
                    + (255,),
                )
        images[prefix + "wrap_" + kind] = im
    shades, labels = raster(m, ident)
    for kind in ("deck", "socket", "bung"):
        pts = [(i % 128, i // 128) for i, k in enumerate(labels) if k == kind]
        rect = (
            min(x for x, y in pts) - 1,
            min(y for x, y in pts) - 1,
            max(x for x, y in pts) + 2,
            max(y for x, y in pts) + 2,
        )
        key = prefix + "field_" + kind
        images[key] = images[key].crop(rect)
        images[key].info["source_rect"] = rect
    for kind in ("body", "guard", "inner", "lip", "reverse"):
        images.pop(prefix + ("field_" + kind if kind != "reverse" else kind), None)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = geometry()
    ident = int(name.rsplit("_", 1)[1])
    prefix = PREFIX + str(ident) + "_"
    v, im = values, image
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(im, (v[4], v[5]))
    finishes(images, src, m, ident, prefix)
    wrap(images, m, ident, prefix)
    out = Mesh()
    for fi, (ps, kind, uv) in enumerate(m.faces):
        key = prefix + ("under" if kind == "under" else "field_" + kind)
        if kind in ("body", "guard"):
            key = prefix + "wrap_" + kind
            us = [
                ((math.atan2(p[1], p[0]) - math.pi / 4) / math.tau + 0.5) % 1
                for p in ps
            ]
            us = [0 if u > 1 - 1e-10 else u for u in us]
            if max(us) - min(us) > 0.5:
                us = [u + 1 if u < 0.5 else u for u in us]
            uv = [
                (
                    u,
                    min(
                        1,
                        max(
                            0,
                            1
                            - (p[2] - (0 if kind == "body" else 0.835))
                            / (0.861 if kind == "body" else 0.079),
                        ),
                    ),
                )
                for p, u in zip(ps, us)
            ]
        elif kind in ("inner", "lip"):
            key = prefix + ("inner" if kind == "inner" else "rim")
            uv = [(0.5, 0.5)] * len(ps)
        elif kind != "under":
            x0, y0, x1, y1 = images[key].info["source_rect"]
            uv = [
                (
                    min(1, max(0, (proj(p, ident)[0] - x0) / (x1 - x0 - 1))),
                    min(1, max(0, (proj(p, ident)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        else:
            uv = [(0.5, 0.5)] * len(ps)
        cx, cy = ANCHORS[ident]
        out.face(
            [(x + cx, y + cy, z) for x, y, z in ps],
            key,
            uv,
            normals=m.face_normals.get(fi),
        )
    return (
        out,
        "Sealed worn steel beer keg; pressed hoops, recessed deck, burgundy bung and finite pierced upper guard",
    )
