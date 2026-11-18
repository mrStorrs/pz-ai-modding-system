"""Opaque source-shaped reception curtains with finite normal-direction folds."""

import math
from collections import deque
from PIL import Image, ImageFilter, ImageDraw
from model_geometry import Mesh


def face(m, pts, key, uv=None):
    m.face(pts, key, uv or [(0.5, 0.5)] * len(pts))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    v = [ps[1][j] - ps[0][j] for j in range(3)]
    w = [ps[2][j] - ps[0][j] for j in range(3)]
    n = cross(v, w)
    ll = math.sqrt(sum(q * q for q in n))
    return tuple(q / ll for q in n)


def outward(m):
    edges = {}
    adj = [set() for _ in m.faces]
    for i, (ps, k, u) in enumerate(m.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(m.faces)):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        ids = []
        while todo:
            i = todo.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        vol = 0
        for i in ids:
            ps, k, u = m.faces[i]
            for j in range(1, len(ps) - 1):
                vol += sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
        if vol < 0:
            for i in ids:
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])


def shell(m, rows, key, cap=True):
    if cap:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def fill_seed(im, valid):
    w, h = im.size
    queue = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if valid(x, y):
                queue.append((x, y))
                seen.add((x, y))
    if not queue:
        raise ValueError("No physical surface finish seeds")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and (xx, yy) not in seen:
                im.putpixel((xx, yy), im.getpixel((x, y)))
                seen.add((xx, yy))
                queue.append((xx, yy))
    return im


def crease_normals(m):
    adjacency = {}
    normals = []
    for ps, k, u in m.faces:
        n = normal(ps)
        normals.append(n)
        for p in ps:
            adjacency.setdefault(p, []).append(n)
    for i, (ps, k, u) in enumerate(m.faces):
        base = normals[i]
        ns = []
        for p in ps:
            candidates = [
                n for n in adjacency[p] if sum(n[j] * base[j] for j in range(3)) > 0.7
            ]
            n = tuple(sum(q[j] for q in candidates) for j in range(3))
            ll = math.sqrt(sum(q * q for q in n))
            ns.append(tuple(q / ll for q in n))
        m.face_normals[i] = ns


P = "reception_room_curtain_"
NAMES = {"shisan_rpd4_82", "shisan_rpd4_83"}
K = 78.383666
STOREY = 2.4494896
CAM = (0.6123724357, 0.6123724357, 0.5)
TS = [
    0,
    0.012,
    0.025,
    0.045,
    0.065,
    0.09,
    0.12,
    0.15,
    0.19,
    0.25,
    0.34,
    0.44,
    0.56,
    0.70,
    0.80,
    0.88,
    0.93,
    0.96,
    0.98,
    0.995,
    1,
]
NX = 40
_ANCHORS = {}
_CACHE = {}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def unit(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def smooth(a, b, x):
    t = max(0, min(1, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def source_canvas(values, image):
    im = Image.new("RGBA", (128, 256))
    im.alpha_composite(image, (values[4], values[5]))
    return im


def domain(src, n):
    slope = 0.5 if n.endswith("82") else -0.5
    rows = {}
    top = {}
    samples = []
    for y in range(256):
        for x in range(128):
            if src.getpixel((x, y))[3] < 128:
                continue
            q = y - slope * x
            rows.setdefault(q, []).append(x)
            top[x] = min(top.get(x, q), q)
            samples.append((x, q))
    lo = min(rows) + 0.35
    hi = max(rows)
    keys = sorted(rows)

    def bounds(q):
        pts = [x for qq in keys if abs(qq - q) <= 0.65 for x in rows[qq]]
        if not pts:
            pts = rows[min(keys, key=lambda a: abs(a - q))]
        left = min(pts) - 0.5
        right = max(pts) + 0.5
        if n.endswith("82"):
            xx = max(0, min(127, round(left - 0.5)))
            yy = max(0, min(255, round(q + slope * xx)))
            r, g, b, a = src.getpixel((xx, yy))
            if a > 8 and r + g + b > 30:
                left -= min(0.55, a / 255)
        else:
            xx = max(0, min(127, round(right + 0.5)))
            yy = max(0, min(255, round(q + slope * xx)))
            r, g, b, a = src.getpixel((xx, yy))
            if a > 8 and r + g + b > 30:
                right += min(0.55, a / 255)
        return left, max(left + 0.35, right)

    rect = src.transform(
        (128, 256),
        Image.Transform.AFFINE,
        (1, 0, 0, slope, 1, lo - 4),
        Image.Resampling.BILINEAR,
    )
    small = rect.getchannel("R").filter(ImageFilter.GaussianBlur(1.1))
    large = rect.getchannel("R").filter(ImageFilter.GaussianBlur(4.0))
    return slope, lo, hi, bounds, top, small, large


def build(src, n):
    slope, lo, hi, bounds, top, small, large = domain(src, n)
    m = Mesh()
    front = []
    back = []
    records = []
    s = n.endswith("82")
    view = n.rsplit("_", 1)[1]
    key = P + view + "_"
    uvrows = []
    ts = list(TS)
    for _ in range(3):
        best = (-1, None)
        for j in range(81, 399):
            tt = j / 400
            if min(abs(tt - v) for v in ts) < 0.006:
                continue
            before = max(v for v in ts if v < tt)
            after = min(v for v in ts if v > tt)
            f = (tt - before) / (after - before)
            a = bounds(lo + (hi - lo) * before)
            b = bounds(lo + (hi - lo) * after)
            actual = bounds(lo + (hi - lo) * tt)
            err = max(
                abs(actual[k] - (a[k] * (1 - f) + b[k] * f)) for k in range(2)
            ) * (1.25 if tt > 0.65 else 1)
            if err > best[0]:
                best = (err, tt)
        ts.append(best[1])
        ts.sort()
    for t in ts:
        q = lo + (hi - lo) * t
        left, right = bounds(q)
        width = right - left
        frac = min(0.020, 0.32 / max(width, 1))
        us = (
            ([0, frac] + [i / NX for i in range(1, NX + 1)])
            if s
            else ([i / NX for i in range(NX)] + [1 - frac, 1])
        )
        ff = []
        bb = []
        rr = []
        uvr = []
        z = STOREY * (1 - t) + 0.018 * t
        mean = (q + K * z - (192 if s else 256)) / 64
        thick = 0.0025 + 0.0035 * smooth(0.86, 0.99, t)
        for u in us:
            px = left + (right - left) * u
            xx = max(0, min(127, round(px)))
            yy = max(0, min(255, round(q - lo + 4)))
            base = large.getpixel((xx, yy))
            contrast = max(
                -1, min(1, (small.getpixel((xx, yy)) - base) / max(20, base * 0.5))
            )
            edge = math.sin(math.pi * u) ** 0.55
            amp = (
                0.008 + 0.016 * smooth(0.10, 0.36, t) + 0.008 * smooth(0.88, 1, t)
            ) * smooth(0.005, 0.045, t)
            offset = amp * contrast * edge
            bt = 0.130 - 0.035 * u * u if s else 0.135 + 0.010 * u
            be = bt + 0.045 + 0.015 * u + 0.008 * math.sin(math.tau * 4 * u)
            band = smooth(bt, bt + 0.012, t) * smooth(-be, -be + 0.012, -t)
            offset += 0.010 * band * edge
            thickp = thick + 0.002 * band
            axis = max(mean + offset, -0.5 + thickp + 0.0008)
            if s:
                p = ((px - 64) / 64 + mean, axis, z)
                b = (p[0], axis - thickp, z)
            else:
                p = (axis, mean - (px - 64) / 64, z)
                b = (axis - thickp, p[1], z)
            ff.append(p)
            bb.append(b)
            rr.append((px, q, t, thickp))
            uvr.append((u, t))
        front.append(ff)
        back.append(bb)
        records.append(rr)
        uvrows.append(uvr)
    cols = len(front[0])
    nr = len(front)
    for j in range(nr - 1):
        for i in range(cols - 1):
            aa = front[j][i]
            b = front[j][i + 1]
            c = front[j + 1][i + 1]
            d = front[j + 1][i]
            aa2 = back[j][i]
            b2 = back[j][i + 1]
            c2 = back[j + 1][i + 1]
            d2 = back[j + 1][i]
            lining = i == 0 if s else i == cols - 2
            fk = key + ("lining" if lining else "front")
            bk = key + ("back_header" if ts[j] < 0.13 else "back")
            face(m, [aa, b, c], fk)
            face(m, [aa, c, d], fk)
            face(m, [aa2, c2, b2], bk)
            face(m, [aa2, d2, c2], bk)
    loop = (
        [(0, i) for i in range(cols)]
        + [(j, cols - 1) for j in range(1, nr)]
        + [(nr - 1, i) for i in range(cols - 2, -1, -1)]
        + [(j, 0) for j in range(nr - 2, 0, -1)]
    )
    for (j, i), (jj, ii) in zip(loop, loop[1:] + loop[:1]):
        face(m, [front[jj][ii], front[j][i], back[j][i], back[jj][ii]], key + "edge")
    # Concealed finite mounting pins attach the sewn heading to the actual wall.
    xmin = min(top)
    xmax = max(top)
    anchors = []
    for frac in [0.15, 0.38, 0.62, 0.85]:
        target = xmin + (xmax - xmin) * frac
        tx = min(top, key=lambda x: abs(x - target))
        tq = top[tx] + 8
        candidates = [
            (abs(px - target) + 0.7 * abs(q - tq), j, i)
            for j, row in enumerate(records)
            for i, (px, q, t, th) in enumerate(row)
            if 1 < j < nr - 2 and 2 < i < cols - 3
        ]
        _, j, i = min(candidates)
        p = front[j][i]
        th = records[j][i][3]
        tipaxis = (p[1] if s else p[0]) - th + 0.0006
        w = 0.010
        h = 0.014
        if s:
            root = [
                (p[0] - w, -0.5, p[2] - h),
                (p[0] + w, -0.5, p[2] - h),
                (p[0] + w, -0.5, p[2] + h),
                (p[0] - w, -0.5, p[2] + h),
            ]
            tip = [
                (p[0] - 0.0013, tipaxis, p[2] - 0.0018),
                (p[0] + 0.0013, tipaxis, p[2] - 0.0018),
                (p[0] + 0.0013, tipaxis, p[2] + 0.0018),
                (p[0] - 0.0013, tipaxis, p[2] + 0.0018),
            ]
        else:
            root = [
                (-0.5, p[1] - w, p[2] - h),
                (-0.5, p[1] + w, p[2] - h),
                (-0.5, p[1] + w, p[2] + h),
                (-0.5, p[1] - w, p[2] + h),
            ]
            tip = [
                (tipaxis, p[1] - 0.0013, p[2] - 0.0018),
                (tipaxis, p[1] + 0.0013, p[2] - 0.0018),
                (tipaxis, p[1] + 0.0013, p[2] + 0.0018),
                (tipaxis, p[1] - 0.0013, p[2] + 0.0018),
            ]
        shell(m, [root, tip], key + "mount")
        anchors.append(
            {
                "cloth_point": p,
                "body_thickness": th,
                "wall_axis": "Y" if s else "X",
                "wall_plane": -0.5,
                "grid_vertex": [j, i],
            }
        )
    _ANCHORS[n] = anchors
    outward(m)
    return m


def visible(m):
    width, height = 128, 256
    depth = [-1e9] * (width * height)
    ids = [None] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for ps, key, uv in m.faces:
        nn = normal(ps)
        if sum(nn[j] * camera[j] for j in range(3)) <= 0:
            continue
        points = [project(p) + (sum(p[j] * camera[j] for j in range(3)),) for p in ps]
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < -1e-7:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    index = y * width + x
                    if z > depth[index]:
                        depth[index] = z
                        ids[index] = key
    return ids


def recover(images, m, src, n):
    view = n.rsplit("_", 1)[1]
    key = P + view + "_"
    ids = visible(m)
    points = [
        project(p)
        for ps, k, u in m.faces
        if k in [key + "front", key + "lining"]
        for p in ps
    ]
    x0 = max(0, math.floor(min(p[0] for p in points)))
    x1 = min(128, math.ceil(max(p[0] for p in points)) + 1)
    y0 = max(0, math.floor(min(p[1] for p in points)))
    y1 = min(256, math.ceil(max(p[1] for p in points)) + 1)
    im = src.crop((x0, y0, x1, y1))
    valid = set()
    samples = []
    header = []
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            owner = ids[(y + y0) * 128 + x + x0]
            if a > 64 and owner == key + "front":
                im.putpixel(
                    (x, y),
                    (
                        min(255, round(r / 0.83)),
                        min(255, round(g / 0.83)),
                        min(255, round(b / 0.83)),
                        255,
                    ),
                )
                valid.add((x, y))
                samples.append((r, g, b))
            if a > 128 and y < im.height * 0.15:
                header.append((r, g, b))
    if not valid:
        raise ValueError("No original physical cloth finish")
    images[key + "front"] = fill_seed(im, lambda x, y: (x, y) in valid)
    rgb = tuple(round(sum(c[j] for c in samples) / len(samples)) for j in range(3))
    hrgb = tuple(round(sum(c[j] for c in header) / len(header)) for j in range(3))
    images[key + "back"] = Image.new("RGBA", (4, 4), rgb + (255,))
    images[key + "back_header"] = Image.new("RGBA", (4, 4), hrgb + (255,))
    images[key + "edge"] = Image.new("RGBA", (4, 4), rgb + (255,))
    images[key + "mount"] = Image.new("RGBA", (4, 4), (25, 3, 2, 255))
    images[key + "lining"] = Image.new("RGBA", (4, 4), (67, 46, 28, 255))
    # Coverage samples retain the observed subpixel returned edge, including alpha below128.
    coverage = Image.new("L", (512, 1024))
    draw = ImageDraw.Draw(coverage)
    for ps, k, u in m.faces:
        if k == key + "lining" and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0:
            draw.polygon([(project(p)[0] * 4, project(p)[1] * 4) for p in ps], fill=255)
    coverage = coverage.resize((128, 256), Image.Resampling.BOX)
    line = src.crop((x0, y0, x1, y1))
    known = set()
    for yy in range(line.height):
        for xx in range(line.width):
            r, g, b, a = line.getpixel((xx, yy))
            if coverage.getpixel((xx + x0, yy + y0)) > 0 and (
                a >= 128 or a > 8 and r + g + b > 20
            ):
                line.putpixel(
                    (xx, yy),
                    (
                        min(255, round(r / 0.83)),
                        min(255, round(g / 0.83)),
                        min(255, round(b / 0.83)),
                        255,
                    ),
                )
                known.add((xx, yy))
    if not known:
        raise ValueError("No original coverage-supported bound edge")
    images[key + "lining"] = fill_seed(line, lambda x, y: (x, y) in known)
    for fi, (ps, k, u) in enumerate(m.faces):
        if k in [key + "front", key + "lining"]:
            m.faces[fi] = (
                ps,
                k,
                [
                    (
                        max(0, min(1, (project(p)[0] - x0) / max(1, x1 - x0 - 1))),
                        max(0, min(1, (project(p)[1] - y0) / max(1, y1 - y0 - 1))),
                    )
                    for p in ps
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original curtain facings are required")
    if P + "82_front" not in images or not _CACHE:
        for n in sorted(NAMES):
            v, im = source_art[n]
            src = source_canvas(v, im)
            m = build(src, n)
            recover(images, m, src, n)
            out = Mesh()
            for ps, key, uv in m.faces:
                for j in range(1, len(ps) - 1):
                    qs = [ps[0], ps[j], ps[j + 1]]
                    cr = cross(
                        tuple(qs[1][a] - qs[0][a] for a in range(3)),
                        tuple(qs[2][a] - qs[0][a] for a in range(3)),
                    )
                    if sum(q * q for q in cr) > 1e-18:
                        out.face(qs, key, [uv[0], uv[j], uv[j + 1]])
            crease_normals(out)
            _CACHE[n] = out
    return (
        _CACHE[name],
        "Original opaque red reception curtain with finite normal-direction pleats, gathered raised heading, thick wrinkled hem and subpixel bound edge; source-shaped hanging outline with concealed actual wall contacts and sampled original velvet finishes",
    )
