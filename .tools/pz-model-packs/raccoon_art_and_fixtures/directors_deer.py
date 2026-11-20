"""Source-shaped mounted stag, built whole then exclusively source-strip partitioned."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clean_polygon

NAMES = ("shisan_rpd4_62", "shisan_rpd4_63")
P = "directors_deer_"
K = 78.383666
Q = math.sqrt(0.5)
CAM = (0.6123724357, 0.6123724357, 0.5)
HASHES = {
    "shisan_rpd4_62": "8792ceebbe1761eec80453724c355cd67c478403c3153dd048d2a68cfbd483a3",
    "shisan_rpd4_63": "5510db2903359476453efd8e6088b7922dbacb7d62ba20661dee9237fbc4330c",
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(v):
    d = math.sqrt(dot(v, v))
    assert d > 1e-12
    return tuple(q / d for q in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    return norm(
        cross(
            tuple(ps[1][j] - ps[0][j] for j in range(3)),
            tuple(ps[2][j] - ps[0][j] for j in range(3)),
        )
    )


def project(p):
    x, y, z = p
    return (128 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def lift(u, py, z):
    d = (u - 128) / 64
    s = (py - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def hornpoint(u, py, s=-0.18):
    return ((s + (u - 128) / 64) / 2, (s - (u - 128) / 64) / 2, (224 + 32 * s - py) / K)


def canvas(art):
    src = Image.new("RGBA", (256, 320))
    for n in NAMES:
        values, im = art[n]
        gx, gy = (0, 1) if n == NAMES[0] else (0, 0)
        src.alpha_composite(
            im, (values[4] + 64 + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return src


def geometry():
    m = Mesh()
    parts = []

    def record(start, label, parent=None, contact=None):
        parts.append(
            {
                "label": label,
                "start": start,
                "end": len(m.faces),
                "parent": parent,
                "contact": contact,
            }
        )
        return len(parts) - 1

    def rowshell(rows, key, label, parent=None, contact=None):
        start = len(m.faces)
        m.face(rows[0][::-1], key)
        m.face(rows[-1], key)
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                m.face([a[i], a[j], b[j]], key)
                m.face([a[i], b[j], b[i]], key)
        return record(start, label, parent, contact)

    f = (-0.45, -0.8930286)
    side = (-f[1], f[0])
    cx = -0.01875
    cy = 0.51875
    n = 32
    base = rowshell(
        [
            [
                (
                    cx
                    + f[0] * a * math.cos(i * math.tau / n)
                    + side[0] * b * math.sin(i * math.tau / n),
                    cy
                    + f[1] * a * math.cos(i * math.tau / n)
                    + side[1] * b * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
            for a, b, z in [(0.72, 0.35, 0), (0.74, 0.36, 0.025), (0.73, 0.35, 0.065)]
        ],
        "base",
        "oval wood-slice plinth",
    )

    def tube(
        path, radii, key, label, parent=None, contact=None, sides=12, steps=2, flat=1
    ):
        old = path
        rr = radii
        path = []
        rs = []
        for i in range(len(old) - 1):
            a, b, c, d = (
                old[max(0, i - 1)],
                old[i],
                old[i + 1],
                old[min(len(old) - 1, i + 2)],
            )
            for k in range(steps):
                t = k / steps
                path.append(
                    tuple(
                        0.5
                        * (
                            2 * b[j]
                            + (-a[j] + c[j]) * t
                            + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                            + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                        )
                        for j in range(3)
                    )
                )
                rs.append(rr[i] * (1 - t) + rr[i + 1] * t)
        path.append(old[-1])
        rs.append(rr[-1])
        rows = []
        last = None
        for i, p in enumerate(path):
            a = path[max(0, i - 1)]
            b = path[min(len(path) - 1, i + 1)]
            axis = norm(tuple(b[j] - a[j] for j in range(3)))
            if last is None:
                ref = (1, 0, 0) if abs(axis[0]) < 0.85 else (0, 1, 0)
                u = norm(cross(axis, ref))
            else:
                u = norm(tuple(last[j] - dot(last, axis) * axis[j] for j in range(3)))
            v = cross(axis, u)
            last = u
            rows.append(
                [
                    tuple(
                        p[j]
                        + rs[i]
                        * (
                            u[j] * math.cos(k * math.tau / sides)
                            + flat * v[j] * math.sin(k * math.tau / sides)
                        )
                        for j in range(3)
                    )
                    for k in range(sides)
                ]
            )
        return rowshell(
            rows, key, label, parent, path[0] if contact is None else contact
        )

    # One continuous rounded rump, torso, shoulder, neck and skull.
    spec = [
        (72, 176, 1.05, 0.015, 0.045),
        (78, 175, 1.08, 0.18, 0.25),
        (87, 171, 1.12, 0.18, 0.27),
        (104, 159, 1.05, 0.15, 0.24),
        (114, 149, 1.00, 0.145, 0.22),
        (108, 136, 1.10, 0.15, 0.20),
        (116, 118, 1.30, 0.09, 0.12),
        (117, 102, 1.49, 0.085, 0.105),
        (112, 95, 1.57, 0.095, 0.105),
        (112, 91, 1.62, 0.02, 0.03),
    ]
    old = [(lift(u, y, z), a, b) for u, y, z, a, b in spec]
    centers = []
    expanded = []
    for i in range(len(old) - 1):
        a, b, c, d = (
            old[max(0, i - 1)][0],
            old[i][0],
            old[i + 1][0],
            old[min(len(old) - 1, i + 2)][0],
        )
        for k in range(2):
            t = k / 2
            centers.append(
                tuple(
                    0.5
                    * (
                        2 * b[j]
                        + (-a[j] + c[j]) * t
                        + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                        + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                    )
                    for j in range(3)
                )
            )
            expanded.append(
                (
                    0,
                    0,
                    0,
                    old[i][1] * (1 - t) + old[i + 1][1] * t,
                    old[i][2] * (1 - t) + old[i + 1][2] * t,
                )
            )
    centers.append(old[-1][0])
    expanded.append(spec[-1])
    spec = expanded
    rows = []
    sides = 20
    for i, (p, item) in enumerate(zip(centers, spec)):
        a = centers[max(0, i - 1)]
        b = centers[min(len(centers) - 1, i + 1)]
        axis = norm(tuple(b[j] - a[j] for j in range(3)))
        u = norm(tuple((1 if j == 0 else 0) - axis[0] * axis[j] for j in range(3)))
        v = cross(axis, u)
        rx, ry = item[3:]
        rows.append(
            [
                tuple(
                    p[j]
                    + rx * u[j] * math.cos(k * math.tau / sides)
                    + ry * v[j] * math.sin(k * math.tau / sides)
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    body = rowshell(rows, "fur", "continuous rump torso neck skull")
    legs = [
        (
            "near hind leg",
            [(85, 179, 1.0), (86, 194, 0.78), (83, 218, 0.44), (82, 249, 0.17)],
            (0.105, 0.068, 0.03, 0.019),
            (83, 257),
        ),
        (
            "far hind leg",
            [(75, 177, 1.04), (72, 198, 0.65), (74, 222, 0.32), (75, 233, 0.17)],
            (0.09, 0.055, 0.028, 0.018),
            (76, 240),
        ),
        (
            "near front leg",
            [(111, 163, 0.85), (109, 178, 0.60), (108, 195, 0.45), (109, 210, 0.17)],
            (0.10, 0.05, 0.025, 0.018),
            (110, 216),
        ),
        (
            "far front leg",
            [(107, 161, 0.87), (103, 181, 0.50), (103, 195, 0.30), (103, 199, 0.17)],
            (0.065, 0.038, 0.022, 0.017),
            (104, 204),
        ),
    ]
    for label, path, radii, foot in legs:
        hoofcenter = lift(*foot, 0.11)
        ankle = (hoofcenter[0], hoofcenter[1], 0.19)
        pp = [lift(*q) for q in path]
        pp[-1] = ankle
        leg = tube(pp, radii, "leg", label, body, sides=10)
        hx, hy, hz = hoofcenter
        hoof = rowshell(
            [
                [
                    (
                        hx + 0.036 * math.cos(k * math.tau / 12),
                        hy + 0.048 * math.sin(k * math.tau / 12),
                        z,
                    )
                    for k in range(12)
                ]
                for z in [0.060, 0.115, 0.195]
            ],
            "hoof",
            label + " dark hoof",
            leg,
            (hx, hy, 0.185),
        )
        # Hoof/platform joints are checked separately against the actual support volume.
        parts[hoof]["support"] = base
    tube(
        [lift(76, 177, 1.06), lift(73, 188, 0.89), lift(75, 198, 0.79)],
        [0.04, 0.045, 0.008],
        "tail",
        "short tail and pale rump marking",
        body,
        sides=10,
    )
    head = centers[-2]
    away = (-Q, -Q, 0)
    muzzle = [
        tuple(head[j] + away[j] * d + (-h if j == 2 else 0) for j in range(3))
        for d, h in [(0.045, 0.06), (0.12, 0.12), (0.20, 0.16)]
    ]
    mu = tube(
        muzzle, [0.075, 0.066, 0.038], "fur", "away-facing muzzle", body, sides=12
    )
    tube(
        [
            tuple(muzzle[-1][j] - away[j] * 0.012 for j in range(3)),
            tuple(muzzle[-1][j] + away[j] * 0.025 for j in range(3)),
        ],
        [0.04, 0.035],
        "hoof",
        "dark nose",
        mu,
        sides=10,
    )
    for sign, label in [(-1, "left eye"), (1, "right eye")]:
        skull = centers[-3]
        eye = (
            skull[0] - Q * 0.065 + sign * Q * 0.04,
            skull[1] - Q * 0.065 - sign * Q * 0.04,
            skull[2] - 0.025,
        )
        start = len(m.faces)
        m.ellipsoid(*eye, 0.014, 0.014, 0.016, "hoof", sides=10, rings=5)
        record(start, label, body, eye)
    for label, pts in [
        ("left ear", [(107, 101), (99, 100), (91, 92)]),
        ("right ear", [(117, 101), (127, 99), (137, 92)]),
    ]:
        tube(
            [hornpoint(u, y, -0.17) for u, y in pts],
            [0.025, 0.085, 0.005],
            "fur",
            label,
            body,
            sides=10,
            flat=0.23,
        )
    antlers = []
    for label, points in [
        (
            "left antler main",
            [(109, 98), (105, 94), (99, 89), (91, 83), (85, 75), (86, 64), (88, 53)],
        ),
        (
            "right antler main",
            [
                (115, 98),
                (116, 94),
                (126, 89),
                (137, 83),
                (144, 75),
                (144, 66),
                (138, 58),
                (134, 55),
            ],
        ),
    ]:
        pp = [hornpoint(u, y, -0.18) for u, y in points]
        r = [0.035 - (0.028 * i / (len(pp) - 1)) for i in range(len(pp))]
        antlers.append(tube(pp, r, "antler", label, body, sides=8))
    for label, points, parent in [
        ("left outer tine", [(86, 69), (92, 60), (99, 54)], antlers[0]),
        ("left short tine", [(85, 78), (82, 70), (83, 60)], antlers[0]),
        ("left brow tine", [(103, 92), (101, 86), (100, 82)], antlers[0]),
        ("right outer tine", [(138, 82), (133, 71), (128, 61)], antlers[1]),
        ("right brow tine", [(119, 93), (119, 86), (119, 82)], antlers[1]),
    ]:
        tube(
            [hornpoint(u, y, -0.18) for u, y in points],
            [0.021, 0.015, 0.004],
            "antler",
            label,
            parent,
            sides=8,
        )
    for fi in range(parts[base]["start"], parts[base]["end"]):
        ps, key, uv = m.faces[fi]
        if max(p[2] for p in ps) - min(p[2] for p in ps) > 1e-6:
            m.faces[fi] = (ps, "bark", uv)
    m.smooth({"fur", "leg", "tail", "antler", "hoof", "base", "bark"})
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if len(ps) > 3 or any(dot(nn, n) < 0.08 for n in m.face_normals[fi]):
            m.face_normals[fi] = [nn] * len(ps)
    m.parts = parts
    return m


def raster_labels(m):
    depth = [-1e9] * (256 * 320)
    labels = [""] * (256 * 320)
    for ps, key, uv in m.faces:
        if dot(normal(ps), CAM) <= 0:
            continue
        pp = [project(p) + (dot(p, CAM),) for p in ps]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(320, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(256, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                    bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    i = y * 256 + x
                    if z > depth[i]:
                        depth[i] = z
                        labels[i] = key
    return labels


def prepare(images, art):
    if P + "fur_front" in images:
        return
    src = canvas(art)
    labels = raster_labels(geometry())
    configs = {
        "fur": (56, 90, 140, 231),
        "tail": (62, 174, 83, 208),
        "antler": (77, 47, 148, 95),
        "hoof": (65, 197, 116, 263),
        "base": (52, 198, 137, 277),
        "leg": (63, 155, 118, 264),
        "bark": (52, 240, 137, 277),
    }
    for key, box in configs.items():
        x0, y0, x1, y1 = box
        colors = {}
        queue = deque()
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b, a = src.getpixel((x, y))
                valid = a >= 180 and labels[y * 256 + x] == key
                if key == "fur":
                    valid = (
                        valid and y < 200 and r > 35 and r > g * 1.02 and r < g * 1.9
                    )
                elif key == "antler":
                    valid = valid and r > 80 and g > 55
                elif key == "base":
                    valid = (
                        valid
                        and r > 35
                        and r < g * 1.55
                        and not (r > g * 1.18 and g > b * 1.25)
                    )
                elif key == "leg":
                    valid = valid and r > 60 and g > 35 and r > g * 1.15 and g > b * 1.2
                elif key == "bark":
                    valid = valid and r > 25 and r > g * 1.04
                elif key == "hoof":
                    valid = valid and max(r, g, b) < 65
                elif key == "tail":
                    valid = valid and r > g and r < g * 1.55
                if valid:
                    colors[x, y] = tuple(
                        min(255, round(c / 0.84)) for c in [r, g, b]
                    ) + (255,)
                    queue.append((x, y))
        assert colors, key
        median = tuple(
            sorted(q[j] for q in colors.values())[len(colors) // 2] for j in range(3)
        ) + (255,)
        while queue:
            x, y = queue.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if x0 <= q[0] < x1 and y0 <= q[1] < y1 and q not in colors:
                    colors[q] = colors[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", (x1 - x0, y1 - y0))
        tex.putdata([colors[x, y] for y in range(y0, y1) for x in range(x0, x1)])
        images[P + key + "_front"] = tex
        images[P + key + "_back"] = Image.new("RGBA", (1, 1), median)
    clean = src.crop((89, 151, 97, 171))
    clean.putdata(
        [
            tuple(min(255, round(c / 0.84)) for c in q[:3]) + (255,)
            for q in clean.getdata()
        ]
    )
    images[P + "fur_back"] = clean
    images[P + "fur_front"].info["configs"] = configs


def whole(images, art):
    prepare(images, art)
    m = geometry()
    out = Mesh()
    configs = images[P + "fur_front"].info["configs"]
    for fi, (ps, key, uv) in enumerate(m.faces):
        front = dot(normal(ps), CAM) > 0
        if front:
            x0, y0, x1, y1 = configs[key]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0) / (x1 - x0))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0))),
                )
                for p in ps
            ]
        else:
            uv = (
                [
                    (
                        max(0, min(1, (p[1] - 0.1) / 1.2)),
                        max(0, min(1, (p[2] - 0.7) / 1.2)),
                    )
                    for p in ps
                ]
                if key == "fur"
                else [(0.5, 0.5)] * len(ps)
            )
        out.face(
            ps, P + key + ("_front" if front else "_back"), uv, m.face_normals.get(fi)
        )
    out.parts = m.parts
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Original source drift"
    assert source_art and all(n in source_art for n in NAMES)
    for n in NAMES:
        assert art_hash(*source_art[n]) == HASHES[n], "Context source drift"
    assert props["Facing"] == "E" and props["SpriteGridPos"] == (
        "0,1" if name == NAMES[0] else "0,0"
    )
    m = whole(images, source_art)
    out = Mesh()
    rear = name == NAMES[0]

    def clipattrs(vertices, nx, ny, limit, nz=0):
        result = []
        prev = vertices[-1]
        before = nx * prev[0][0] + ny * prev[0][1] + nz * prev[0][2] - limit
        for cur in vertices:
            after = nx * cur[0][0] + ny * cur[0][1] + nz * cur[0][2] - limit
            if (before <= 0) != (after <= 0):
                t = before / (before - after)
                result.append(
                    (
                        tuple(
                            prev[0][j] + t * (cur[0][j] - prev[0][j]) for j in range(3)
                        ),
                        tuple(
                            prev[1][j] + t * (cur[1][j] - prev[1][j]) for j in range(5)
                        ),
                    )
                )
            if after <= 0:
                result.append(cur)
            prev = cur
            before = after
        return result

    for part in m.parts:
        for fi in range(part["start"], part["end"]):
            ps, key, uv = m.faces[fi]
            normals = m.face_normals[fi]
            for fan in range(1, len(ps) - 1):
                ids = [0, fan, fan + 1]
                verts = [(ps[j], tuple(uv[j]) + tuple(normals[j])) for j in ids]
                # Use the same shared boundary for the platform, torso and all accessories.
                regions = [
                    clipattrs(verts, 0, -1 if rear else 1, 0, -0.5 if rear else 0.5)
                ]
                for verts in regions:
                    verts = clean_polygon(verts)
                    if len(verts) < 3:
                        continue
                    points = [(p[0], p[1] - (1 if rear else 0), p[2]) for p, a in verts]
                    attrs = [a for p, a in verts]
                    for j in range(1, len(points) - 1):
                        ids = [0, j, j + 1]
                        tri = [points[k] for k in ids]
                        uvs = [attrs[k][:2] for k in ids]
                        nn = [norm(attrs[k][2:]) for k in ids]
                        geometric = normal(tri)
                        if any(dot(geometric, n) < 0.08 for n in nn):
                            nn = [geometric] * 3
                        out.face(tri, key, uvs, nn)
    assert out.triangles() <= 5000, out.triangles()
    return (
        out,
        "Original whole mounted stag: continuous rounded torso-neck-skull, four shaped legs/hooves, ears/muzzle/tail, individually branched curved antlers and oval log plinth; exclusively source-strip partitioned",
    )
