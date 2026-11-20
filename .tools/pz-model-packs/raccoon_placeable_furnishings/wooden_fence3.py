"""Source-recovered finite sharpened timbers, assembled once and exclusively partitioned."""

import math, copy
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {f"shisan_otherfurniture_{i}" for i in range(8, 16)}
P = "wooden_fence3_"
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
PAIRS = {"S": [8, 9], "E": [11, 10], "N": [12, 13], "W": [15, 14]}
DATA = {
    "S": {
        "a": [
            (29, 79),
            (46, 83),
            (61, 79),
            (78, 82),
            (94, 87),
            (108, 103),
            (124, 122),
            (140, 138),
        ],
        "b": [
            (13, 100),
            (29, 108),
            (45, 115),
            (62, 126),
            (77, 131),
            (93, 139),
            (109, 148),
            (125, 154),
        ],
        "fa": [(11 + 16 * i, 225 + 8 * i) for i in range(8)],
        "fb": [(35 + 16 * i, 221 + 8 * i) for i in range(8)],
        "extra": [(151, 161), (170, 249)],
    },
    "E": {
        "a": [
            (104, 77),
            (88, 79),
            (72, 76),
            (56, 75),
            (40, 86),
            (24, 99),
            (8, 119),
            (-8, 131),
        ],
        "b": [
            (96, 104),
            (80, 112),
            (64, 122),
            (48, 129),
            (32, 142),
            (16, 149),
            (0, 153),
            (-16, 160),
        ],
        "fa": [(110 - 16 * i, 227 + 8 * i) for i in range(8)],
        "fb": [(94 - 16 * i, 217 + 8 * i) for i in range(8)],
        "extra": [(-26, 163), (-59, 254)],
    },
    "N": {
        "a": [
            (51, 63),
            (68, 66),
            (84, 62),
            (100, 62),
            (115, 72),
            (131, 86),
            (147, 106),
            (163, 118),
        ],
        "b": [
            (41, 111),
            (57, 119),
            (73, 127),
            (89, 135),
            (105, 143),
            (121, 155),
            (136, 158),
            (152, 166),
        ],
        "fa": [(25 + 16 * i, 227 + 8 * i) for i in range(8)],
        "fb": [(49 + 16 * i, 215 + 8 * i) for i in range(8)],
        "extra": [(176, 140), (183, 253)],
    },
    "W": {
        "a": [
            (67, 65),
            (51, 68),
            (35, 66),
            (19, 68),
            (3, 74),
            (-13, 88),
            (-29, 108),
            (-45, 125),
        ],
        "b": [
            (75, 83),
            (59, 91),
            (43, 100),
            (27, 108),
            (12, 114),
            (-4, 123),
            (-20, 131),
            (-36, 140),
        ],
        "fa": [(101 - 16 * i, 220 + 8 * i) for i in range(8)],
        "fb": [(77 - 16 * i, 208 + 8 * i) for i in range(8)],
        "extra": [(84, 111), (-49, 253)],
    },
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][k] - ps[0][k] for k in range(3)]
    b = [ps[2][k] - ps[0][k] for k in range(3)]
    n = [
        a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
        for k in range(3)
    ]
    l = math.sqrt(dot(n, n))
    return tuple(v / l for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def ground(p):
    u, v = p
    d = (u - 64) / 64
    s = (v - 224) / 32
    return ((s + d) / 2, (s - d) / 2, 0)


def intersection(fa, ta, fb, tb):
    ax, ay = fa
    dx, dy = ta[0] - ax, ta[1] - ay
    bx, by = fb
    ex, ey = tb[0] - bx, tb[1] - by
    den = dx * ey - dy * ex
    if abs(den) < 1e-8:
        raise ValueError("Noncrossing observed timbers")
    t = ((bx - ax) * ey - (by - ay) * ex) / den
    return (ax + t * dx, ay + t * dy), t


def pole(m, foot, tip, key, index, src=None):
    axis = [tip[k] - foot[k] for k in range(3)]
    length = math.sqrt(dot(axis, axis))
    axis = [v / length for v in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = [
        axis[(k + 1) % 3] * ref[(k + 2) % 3] - axis[(k + 2) % 3] * ref[(k + 1) % 3]
        for k in range(3)
    ]
    n = math.sqrt(dot(u, u))
    u = [v / n for v in u]
    v = [
        axis[(k + 1) % 3] * u[(k + 2) % 3] - axis[(k + 2) % 3] * u[(k + 1) % 3]
        for k in range(3)
    ]
    r = 0.057 + (index % 3) * 0.002
    rows = []
    for q in [0, 0.28, 0.58, 0.86]:
        row = []
        shiftxy = (0, 0)
        if src is not None and 0 < q < 0.65:
            center = tuple(foot[k] + (tip[k] - foot[k]) * q for k in range(3))
            cu, cv = project(center)
            fu, fv = project(foot)
            tu, tv = project(tip)
            dx, dy = tu - fu, tv - fv
            ll = math.hypot(dx, dy)
            perp = (-dy / ll, dx / ll)
            runs = []
            active = []
            for offset in range(-9, 10):
                x = round(cu + 96 + offset * perp[0])
                y = round(cv + offset * perp[1])
                inside = 0 <= x < 384 and 0 <= y < 320 and src.getpixel((x, y))[3] > 210
                if inside:
                    active.append(offset)
                elif active:
                    runs.append(active)
                    active = []
            if active:
                runs.append(active)
            if runs:
                chosen = min(runs, key=lambda run: abs((run[0] + run[-1]) / 2))
                amount = (chosen[0] + chosen[-1]) / 2
                if len(chosen) < 15 and abs(amount) <= 5:
                    du, dv = amount * perp[0], amount * perp[1]
                    shiftxy = ((dv / 32 + du / 64) / 2, (dv / 32 - du / 64) / 2)
        for j in range(8):
            a = j * math.tau / 8
            rr = (
                r
                * (1 + 0.08 * math.sin(index * 7 + j * 2 + q * 5))
                * (0.90 if q == 0 else 1)
            )
            p = [
                foot[k]
                + (tip[k] - foot[k]) * q
                + rr * (u[k] * math.cos(a) + v[k] * math.sin(a))
                for k in range(3)
            ]
            p[0] += shiftxy[0]
            p[1] += shiftxy[1]
            if q == 0:
                shift = p[2] / axis[2]
                p = [p[k] - axis[k] * shift for k in range(3)]
                p[2] = 0
            row.append(tuple(p))
        rows.append(row)
    m.face(rows[0][::-1], key + "_end")
    for band, (a, b) in enumerate(zip(rows, rows[1:])):
        qa, qb = [0, 0.28, 0.58, 0.86][band : band + 2]
        for j in range(8):
            h = (j + 1) % 8
            m.face(
                [a[j], a[h], b[h], b[j]],
                key,
                [(j / 8, qa), ((j + 1) / 8, qa), ((j + 1) / 8, qb), (j / 8, qb)],
            )
    for j in range(8):
        m.face([rows[-1][j], rows[-1][(j + 1) % 8], tip], key + "_tip")


def geometry(f, src=None):
    d = copy.deepcopy(DATA[f])
    m = Mesh()
    pivots = []
    axes = []
    if f in "SN":
        d["fb"][-1], d["extra"][1] = d["extra"][1], d["fb"][-1]
    elif f == "E":
        d["fa"], d["fb"] = d["fb"], d["fa"]
        d["fa"][-1], d["extra"][1] = d["extra"][1], d["fa"][-1]
        d["b"][-1], d["extra"][0] = d["extra"][0], d["b"][-1]
    else:
        d["b"] = [
            (84, 111),
            (67, 120),
            (51, 126),
            (35, 140),
            (19, 144),
            (3, 152),
            (-13, 159),
            (-29, 167),
        ]
        d["fa"] = [(u + 15, v) for u, v in d["fa"]]
        d["fb"] = [(u + 15, v) for u, v in d["fb"]]
        d["extra"] = [(-26, 164), (-49, 253)]
    if f in "SEN":
        delta = 2 if f == "E" else 1
        d["fa"] = [(u, v - delta) for u, v in d["fa"]]
        d["fb"] = [(u, v - delta) for u, v in d["fb"]]
        u, v = d["extra"][1]
        d["extra"][1] = (u, v - delta)
    if f == "E":
        du = 3
        d["fa"] = [(u + du, v) for u, v in d["fa"]]
        d["fb"] = [(u + du, v) for u, v in d["fb"]]
        u, v = d["extra"][1]
        d["extra"][1] = (u + du, v)
    if f == "W":
        for i, (top, fp) in enumerate(zip(d["a"], d["fa"])):
            foot = ground(fp)
            z = (fp[1] - top[1]) / K
            total = sum(foot[:2])
            diff = (top[0] - 64) / 64
            tip = ((total + diff) / 2, (total - diff) / 2, z)
            pole(m, foot, tip, f"log{i * 2}", i * 2, src)
            axes.append((foot, tip, fp, top))
            pivots.append(tuple(foot[k] + 0.58 * (tip[k] - foot[k]) for k in range(3)))
        for i, (top, fp) in enumerate(zip(d["b"], d["fb"])):
            foot = ground(fp)
            choices = []
            for ga, ta, fa, pa in axes[:8] + [
                (a, b, project(a), project(b)) for a, b in zip(pivots, pivots[1:])
            ]:
                try:
                    j, ratio = intersection(fp, top, fa, pa)
                except ValueError:
                    continue
                other = (j[1] - fa[1]) / (pa[1] - fa[1])
                if not (0.1 < ratio < 0.95 and 0.1 < other < 0.95):
                    continue
                joint = tuple(ga[k] + (ta[k] - ga[k]) * other for k in range(3))
                tip = tuple(foot[k] + (joint[k] - foot[k]) / ratio for k in range(3))
                if 0.4 < tip[2] < 2.5:
                    choices.append((abs(joint[2] - 1), tip))
            if not choices:
                u, v = top
                base = ((u - 64) / 128, -(u - 64) / 128, (224 - v) / K)
                null = (1, 1, 64 / K)
                near = []
                for ga, ta, fa, pa in axes[:8]:
                    for step in range(1, 100):
                        q = step / 100
                        target = tuple(ga[k] + q * (ta[k] - ga[k]) for k in range(3))
                        t = dot(
                            tuple(target[k] - base[k] for k in range(3)), null
                        ) / dot(null, null)
                        point = tuple(base[k] + t * null[k] for k in range(3))
                        near.append((math.dist(point, target), point))
                distance, tip = min(near, key=lambda p: p[0])
                assert distance < 0.065, (i, distance)
                choices.append((0, tip))
            tip = min(choices, key=lambda p: p[0])[1]
            pole(m, foot, tip, f"log{i * 2 + 1}", i * 2 + 1, src)
            axes.append((foot, tip, fp, top))
    else:
        for i, (ta, tb, fa, fb) in enumerate(zip(d["a"], d["b"], d["fa"], d["fb"])):
            ga, gb = ground(fa), ground(fb)
            j, t = intersection(fa, ta, fb, tb)
            other = (j[1] - fb[1]) / (tb[1] - fb[1])
            assert 0.05 < t < 1.001 and 0.05 < other < 1.001, (f, i, t, other)
            s = sum(ga[:2] + gb[:2]) / 2
            diff = (j[0] - 64) / 64
            pivot = ((s + diff) / 2, (s - diff) / 2, (224 + 32 * s - j[1]) / K)
            pivots.append(pivot)
            for k, (foot, top) in enumerate([(ga, ta), (gb, tb)]):
                fp = fa if k == 0 else fb
                ratio = (j[1] - fp[1]) / (top[1] - fp[1])
                tip = tuple(foot[q] + (pivot[q] - foot[q]) / ratio for q in range(3))
                pole(m, foot, tip, f"log{i * 2 + k}", i * 2 + k, src)
                axes.append((foot, tip, fp, top))

    # The source-visible end strut joins the final crossed pair; W shows it at the other end.
    top, fp = d["extra"]
    foot = ground(fp)
    options = []
    for ga, ta, fa, pa in axes:
        try:
            j, ratio = intersection(fp, top, fa, pa)
        except ValueError:
            continue
        other = (j[1] - fa[1]) / (pa[1] - fa[1])
        if not (0.1 < ratio < 0.95 and 0.1 < other < 0.95):
            continue
        pivot = tuple(ga[q] + (ta[q] - ga[q]) * other for q in range(3))
        tip = tuple(foot[q] + (pivot[q] - foot[q]) / ratio for q in range(3))
        if 0.3 < tip[2] < 3:
            options.append((abs(pivot[2] - 0.9), tip))
    if not options:
        raise ValueError("No source-supported end strut joint " + f)
    tip = min(options, key=lambda p: p[0])[1]
    pole(m, foot, tip, "log16", 16, src)
    # A slender concealed spine provides the shared structural tie through the observed crossings.
    axis = [pivots[-1][k] - pivots[0][k] for k in range(3)]
    ll = math.sqrt(dot(axis, axis))
    axis = [v / ll for v in axis]
    u = [-axis[1], axis[0], 0]
    ll = math.sqrt(dot(u, u))
    u = [v / ll for v in u]
    v = [
        axis[(k + 1) % 3] * u[(k + 2) % 3] - axis[(k + 2) % 3] * u[(k + 1) % 3]
        for k in range(3)
    ]
    rows = [
        [
            tuple(
                p[k]
                + 0.026
                * (
                    u[k] * math.cos(j * math.tau / 8)
                    + v[k] * math.sin(j * math.tau / 8)
                )
                for k in range(3)
            )
            for j in range(8)
        ]
        for p in pivots
    ]
    m.face(rows[0][::-1], "spine")
    m.face(rows[-1], "spine")
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            h = (j + 1) % 8
            m.face([a[j], a[h], b[h], b[j]], "spine")
    out = Mesh()
    for ps, k, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], k, [uv[0], uv[j], uv[j + 1]])
    return out


def source_canvas(f, art):
    src = Image.new("RGBA", (384, 320))
    for i in PAIRS[f]:
        n = f"shisan_otherfurniture_{i}"
        v, im = art[n]
        gx, gy = (0, 0) if i == PAIRS[f][0] else ((1, 0) if f in "SN" else (0, 1))
        src.alpha_composite(im, (96 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5]))
    return src


def materials(images, f, src, m):
    prefix = P + f + "_"
    if prefix + "spine" in images:
        return
    # Per-timber ownership prevents neighboring spikes and background becoming bark paint.
    labels = [""] * (384 * 320)
    depth = [-1e9] * len(labels)
    shades = [1.0] * len(labels)
    for ps, key, uv in m.faces:
        if dot(normal(ps), CAM) <= 0:
            continue
        pts = [(project(p)[0] + 96, project(p)[1], dot(p, CAM)) for p in ps]
        a, b, c = pts
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        for y in range(
            max(0, int(min(ay, by, cy))), min(320, int(max(ay, by, cy)) + 1)
        ):
            for x in range(
                max(0, int(min(ax, bx, cx))), min(384, int(max(ax, bx, cx)) + 1)
            ):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                w = 1 - u - v
                if min(u, v, w) < 0:
                    continue
                z = u * az + v * bz + w * cz
                ix = y * 384 + x
                if z > depth[ix]:
                    depth[ix] = z
                    labels[ix] = key
                    shades[ix] = 0.65 + 0.35 * max(
                        0, dot(normal(ps), (0.3, 0.4, 0.8660254))
                    )
    for key in sorted({k for ps, k, uv in m.faces}):
        seeds = {}
        points = [p for ps, k, uv in m.faces if k == key for p in ps]
        us = [project(p)[0] + 96 for p in points]
        vs = [project(p)[1] for p in points]
        rect = (
            math.floor(min(us)) - 1,
            math.floor(min(vs)) - 1,
            math.ceil(max(us)) + 2,
            math.ceil(max(vs)) + 2,
        )
        base = (155, 143, 104) if key.endswith("_tip") else (95, 83, 59)
        for y in range(max(0, rect[1]), min(320, rect[3])):
            for x in range(max(0, rect[0]), min(384, rect[2])):
                if labels[y * 384 + x] != key:
                    continue
                c = src.getpixel((x, y))
                if key.endswith("_tip") and not (
                    c[0] > 145 and c[1] > 130 and c[2] > 85
                ):
                    continue
                if c[3] > 220:
                    seeds[x, y] = tuple(
                        min(255, round(v / shades[y * 384 + x])) for v in c[:3]
                    ) + (255,)
        if key.endswith("_tip") and not seeds:
            pale = [
                c
                for c in src.getdata()
                if c[3] > 220 and c[0] > 160 and c[1] > 145 and c[2] > 100
            ]
            if pale:
                base = tuple(
                    sorted(c[k] for c in pale)[len(pale) // 2] for k in range(3)
                )
        if seeds:
            colors = list(seeds.values())
            base = tuple(
                sorted(c[k] for c in colors)[len(colors) // 2] for k in range(3)
            )
        texture = Image.new(
            "RGBA", (rect[2] - rect[0], rect[3] - rect[1]), base + (255,)
        )
        queue = deque(seeds)
        while queue:
            x, y = queue.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                a, b = x + dx, y + dy
                if (
                    max(0, rect[0]) <= a < min(384, rect[2])
                    and max(0, rect[1]) <= b < min(320, rect[3])
                    and labels[b * 384 + a] == key
                    and (a, b) not in seeds
                ):
                    seeds[a, b] = seeds[x, y]
                    queue.append((a, b))
        for (x, y), c in seeds.items():
            texture.putpixel((x - rect[0], y - rect[1]), c)
        texture = texture.resize(
            (max(2, round(texture.width * 0.75)), max(2, round(texture.height * 0.75))),
            Image.Resampling.BICUBIC,
        )
        texture.info["rect"] = rect
        images[prefix + key] = texture
        hh = 8 if key.endswith("_end") else 16 if key.endswith("_tip") else 32
        hidden = Image.new("RGBA", (8, hh), base + (255,))
        original = [
            (xy, c) for xy, c in seeds.items() if labels[xy[1] * 384 + xy[0]] == key
        ]
        if original:
            for v in range(hh):
                y = rect[1] + v * (rect[3] - rect[1] - 1) / (hh - 1)
                near = sorted(original, key=lambda item: abs(item[0][1] - y))[:16]
                near.sort(key=lambda item: item[0][0])
                for u in range(8):
                    hidden.putpixel(
                        (u, v),
                        tuple(
                            max(
                                0,
                                min(
                                    255,
                                    max(
                                        base[k] - 20,
                                        min(
                                            base[k] + 20,
                                            near[
                                                min(len(near) - 1, u * len(near) // 8)
                                            ][1][k],
                                        ),
                                    ),
                                ),
                            )
                            for k in range(3)
                        )
                        + (255,),
                    )
        images[prefix + key + "_plain"] = hidden


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    f = props["Facing"]
    art = source_art or {name: (values, image)}
    src = source_canvas(f, art)
    m = geometry(f, src)
    materials(images, f, src, m)
    textured = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        material = P + f + "_" + key
        if dot(normal(ps), CAM) > 0:
            x0, y0, x1, y1 = images[material].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] + 96 - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        else:
            material += "_plain"
        textured.face(ps, material, uv)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    axis = 0 if f in "SN" else 1
    owner_cell = gx if axis == 0 else gy
    out = Mesh()
    for ps, key, uv in textured.faces:
        if owner_cell == 1 and all(abs(p[axis] - 0.5) < 1e-9 for p in ps):
            continue
        vertices = (
            clean_polygon(
                clip_polygon(
                    list(zip(ps, uv)), 1 if axis == 0 else 0, 1 if axis == 1 else 0, 0.5
                )
            )
            if owner_cell == 0
            else clean_polygon(
                clip_polygon(
                    list(zip(ps, uv)),
                    -1 if axis == 0 else 0,
                    -1 if axis == 1 else 0,
                    -0.5,
                )
            )
        )
        if len(vertices) < 3:
            continue
        out.face(
            [(p[0] - gx, p[1] - gy, p[2]) for p, u in vertices],
            key,
            [u for p, u in vertices],
        )
    return (
        out,
        "Source-shaped sharpened weathered timber obstacle, actual crossed logs/end strut and finite open gaps, whole built once then exclusive source-cell partition.",
    )
