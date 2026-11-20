"""Original tufted leather armchair with rounded upholstery and supported short feet."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_crane import triangulate

NAMES = {f"shisan_rpd4_{i}" for i in range(12, 16)}
FACES = {
    "S": "shisan_rpd4_12",
    "E": "shisan_rpd4_13",
    "N": "shisan_rpd4_14",
    "W": "shisan_rpd4_15",
}
DEGREES = {"S": 0, "E": 270, "N": 180, "W": 90}
PREFIX = "directors_office_sofa1_"
K = 78.383666


def rotate(p, f):
    a = math.radians(DEGREES[f])
    x, y, z = p
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)


def project(p, f):
    x, y, z = rotate(p, f)
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original armchair views are required")
    current = props["Facing"]
    m = Mesh()
    parts = []
    placeholder = PREFIX + "construction"
    images.setdefault(placeholder, Image.new("RGBA", (4, 4), (80, 29, 13, 255)))

    def face(ps):
        m.face(ps, placeholder, [(0.5, 0.5)] * len(ps))

    def cap(ps):
        area = sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(ps, ps[1:] + ps[:1]))
        row = ps if area > 0 else ps[::-1]
        vertices, indices = triangulate([(x, z) for x, y, z in row], [])
        for ids in indices:
            tri = [row[i] for i in ids]
            face(tri if area > 0 else tri[::-1])

    def finish(label, start):
        parts.append((label, start, len(m.faces)))

    def rounded_loop(x0, x1, y0, y1, r, sides=4):
        out = []
        for cx, cy, a in [
            (x1 - r, y1 - r, 0),
            (x0 + r, y1 - r, 90),
            (x0 + r, y0 + r, 180),
            (x1 - r, y0 + r, 270),
        ]:
            for j in range(sides):
                t = math.radians(a + j * 90 / sides)
                out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        return out

    def rounded_box(label, x0, x1, y0, y1, z0, z1, r=0.04):
        start = len(m.faces)
        rows = []
        for z, inset in [(z0, 0.025), (z0 + 0.025, 0), (z1 - 0.025, 0), (z1, 0.025)]:
            rows.append(
                [
                    (x, y, z)
                    for x, y in rounded_loop(
                        x0 + inset,
                        x1 - inset,
                        y0 + inset,
                        y1 - inset,
                        max(0.01, r - inset * 0.5),
                    )
                ]
            )
        face(rows[0][::-1])
        face(rows[-1])
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                face([a[i], a[j], b[j], b[i]])
        finish(label, start)

    rounded_box("upholstered_base", -0.33, 0.35, -0.35, 0.32, 0.045, 0.305, 0.055)
    # Reclined padded outer back, wider at its rounded crest than at the seat join.
    start = len(m.faces)
    rows = []
    for z, w, yc, t in [
        (0.25, 0.60, -0.33, 0.13),
        (0.34, 0.65, -0.35, 0.13),
        (0.925, 0.68, -0.515, 0.11),
        (0.978, 0.64, -0.53, 0.07),
    ]:
        rows.append(
            [
                (x, y, z)
                for x, y in rounded_loop(
                    0.025 - w / 2, 0.025 + w / 2, yc - t / 2, yc + t / 2, 0.025, 4
                )
            ]
        )
    face(rows[0][::-1])
    face(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face([a[i], a[j], b[j], b[i]])
    finish("reclining_outer_back", start)
    # A finite tufted front pad has actual shallow depressions around staggered button centers.
    start = len(m.faces)
    nx, nz = 20, 24
    grid = []
    buttons = []
    for row, z in enumerate([0.45, 0.57, 0.69, 0.81, 0.90]):
        for x in [-0.19, -0.035, 0.12, 0.25] if row % 2 else [-0.21, -0.06, 0.09, 0.24]:
            buttons.append((x, z))
    for j in range(nz + 1):
        v = j / nz
        z = 0.355 + 0.585 * v
        w = 0.57 + 0.045 * v
        row = []
        for i in range(nx + 1):
            u = i / nx
            x = 0.015 + (u - 0.5) * w
            base = -0.285 - 0.195 * ((z - 0.34) / 0.60) + 0.018
            bulge = (
                0.045 * math.sin(math.pi * u) ** 0.65 * math.sin(math.pi * v) ** 0.55
            )
            dent = sum(
                0.020 * math.exp(-(((x - a) / 0.037) ** 2) - ((z - b) / 0.034) ** 2)
                for a, b in buttons
            )
            row.append((x, base + bulge - dent, z))
        grid.append(row)
    for j in range(nz):
        for i in range(nx):
            face([grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]])
    edge = (
        grid[0]
        + [grid[j][-1] for j in range(1, nz + 1)]
        + list(reversed(grid[-1][:-1]))
        + [grid[j][0] for j in range(nz - 1, 0, -1)]
    )
    # Front edge is counterclockwise in X/Z, outward +Y; cap the unseen rear with the same boundary offset.
    rear = [(x, -0.285 - 0.195 * ((z - 0.34) / 0.60) - 0.035, z) for x, y, z in edge]
    center = tuple(sum(p[j] for p in rear) / len(rear) for j in range(3))
    for a, b in zip(rear, rear[1:] + rear[:1]):
        face([center, a, b])
    for a, b, c, d in zip(edge, edge[1:] + edge[:1], rear[1:] + rear[:1], rear):
        face([a, b, c, d])
    finish("tufted_back_pad", start)
    rounded_box("seat_cushion", -0.295, 0.285, -0.32, 0.315, 0.29, 0.380, 0.075)
    # The visible cushion welt is a bounded closed leather tube, partly seated in the cushion edge.
    start = len(m.faces)
    loop = rounded_loop(-0.295, 0.285, -0.32, 0.315, 0.075, 6)
    rows = []
    for i, (x, y) in enumerate(loop):
        before = loop[i - 1]
        after = loop[(i + 1) % len(loop)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        le = math.hypot(dx, dy)
        nx, ny = dy / le, -dx / le
        rows.append(
            [
                (
                    x + 0.0055 * nx * math.cos(j * math.tau / 6),
                    y + 0.0055 * ny * math.cos(j * math.tau / 6),
                    0.334 + 0.0055 * math.sin(j * math.tau / 6),
                )
                for j in range(6)
            ]
        )
    for a, b in zip(rows, rows[1:] + rows[:1]):
        for i in range(6):
            j = (i + 1) % 6
            face([a[i], b[i], b[j], a[j]])
    finish("seat_welt", start)
    # Unified side panels and rolled top arms, with a slightly raised front scroll.
    for side, xcenter in [(-1, -0.315), (1, 0.315)]:
        start = len(m.faces)
        rows = []
        for y, top, inset in [
            (0.240, 0.577, 0.012),
            (0.220, 0.592, 0),
            (-0.35, 0.570, 0),
            (-0.40, 0.565, 0.010),
        ]:
            profile = [
                (-0.060, 0.115),
                (0.060, 0.115),
                (0.060, top - 0.115),
                (0.085, top - 0.070),
            ]
            profile += [
                (
                    0.085 * math.cos(a * math.pi / 8),
                    top - 0.055 + 0.090 * math.sin(a * math.pi / 8),
                )
                for a in range(9)
            ]
            profile += [(-0.070, top - 0.14)]
            row = []
            for xx, z in profile:
                yy = y
                if y > 0.19:
                    yy = (
                        0.300
                        - 0.055 * math.exp(-(((z - 0.470) / 0.055) ** 2))
                        - 0.050 * math.exp(-(((z - 0.630) / 0.035) ** 2))
                    )
                    if y < 0.23:
                        yy -= 0.030
                row.append(
                    (xcenter + (xx * 0.82 * (1 - inset * 8)) * side, yy, z + inset)
                )
            rows.append(row)
        cap(rows[0])
        cap(rows[-1][::-1])
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                face([a[i], b[i], b[j], a[j]])
        finish("rolled_arm_" + str(side), start)
    # Four finite dark wood feet; visible supports remain real floor contacts.
    for i, x in enumerate([-0.33, 0.28]):
        for j, y in enumerate([-0.32, 0.29]):
            start = len(m.faces)
            bottom = [
                (x - 0.015, y - 0.017, 0),
                (x + 0.015, y - 0.017, 0),
                (x + 0.015, y + 0.017, 0),
                (x - 0.015, y + 0.017, 0),
            ]
            top = [
                (x - 0.027, y - 0.028, 0.080),
                (x + 0.027, y - 0.028, 0.080),
                (x + 0.027, y + 0.028, 0.080),
                (x - 0.027, y + 0.028, 0.080),
            ]
            face(bottom[::-1])
            face(top)
            for k in range(4):
                h = (k + 1) % 4
                face([bottom[k], bottom[h], top[h], top[k]])
            finish("wood_foot_" + str(i) + str(j), start)
    # Correct each authored closed component's winding once in canonical object space.
    for label, start, end in parts:
        vol = sum(
            sum(
                ps[0][j]
                * (
                    ps[i][(j + 1) % 3] * ps[i + 1][(j + 2) % 3]
                    - ps[i][(j + 2) % 3] * ps[i + 1][(j + 1) % 3]
                )
                for j in range(3)
            )
            / 6
            for ps, k, u in m.faces[start:end]
            for i in range(1, len(ps) - 1)
        )
        if vol < 0:
            for i in range(start, end):
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])

    def normal(ps):
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        le = math.sqrt(sum(v * v for v in n))
        return tuple(v / le for v in n)

    # Share normals across lighting/material boundaries around the genuine padded forms.
    totals = {}
    for fi, (ps, k, u) in enumerate(m.faces):
        n = normal(ps)
        for p in ps:
            a = totals.setdefault(p, [0, 0, 0])
            for j in range(3):
                a[j] += n[j]
    for fi, (ps, k, u) in enumerate(m.faces):
        flat = normal(ps)
        ns = []
        for p in ps:
            n = totals[p]
            le = math.sqrt(sum(v * v for v in n))
            q = tuple(v / le for v in n)
            ns.append(q if sum(a * b for a, b in zip(q, flat)) > 1e-7 else flat)
        m.face_normals[fi] = ns
    # Rectify each part only from its own projected source footprint; hidden faces use an observed opposite view.
    source = {}
    for f, n in FACES.items():
        v, im = source_art[n]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        source[f] = canvas
    texture_meta = {}

    def part_texture(label, start, end, f):
        base = PREFIX + label + "_" + f
        if (label, f) in texture_meta:
            return texture_meta[label, f]
        projected = [[project(p, f) for p in ps] for ps, k, u in m.faces[start:end]]
        xx = [x for ps in projected for x, y in ps]
        yy = [y for ps in projected for x, y in ps]
        bounds = (
            max(0, math.floor(min(xx)) - 1),
            max(0, math.floor(min(yy)) - 1),
            min(127, math.ceil(max(xx)) + 1),
            min(255, math.ceil(max(yy)) + 1),
        )
        x0, y0, x1, y1 = bounds
        texture_meta[label, f] = (base, bounds)
        if base in images:
            return base, bounds
        w, h = x1 - x0 + 1, y1 - y0 + 1
        depth = [-1e9] * (w * h)
        lighting = [0.0] * (w * h)
        for fi in range(start, end):
            ps, k, uv = m.faces[fi]
            n = normal(ps)
            if sum(a * b for a, b in zip(rotate(n, f), (0.612372, 0.612372, 0.5))) <= 0:
                continue
            ns = m.face_normals[fi]
            pts = []
            for p, n in zip(ps, ns):
                x, y = project(p, f)
                q = rotate(p, f)
                nn = rotate(n, f)
                light = 0.65 + 0.35 * max(
                    0, 0.3 * nn[0] + 0.4 * nn[1] + 0.8660254 * nn[2]
                )
                pts.append(
                    (
                        x,
                        y,
                        sum(a * b for a, b in zip(q, (0.612372, 0.612372, 0.5))),
                        light,
                    )
                )
            for j in range(1, len(pts) - 1):
                aa, bb, cc = pts[0], pts[j], pts[j + 1]
                ax, ay, az, al = aa
                bx, by, bz, bl = bb
                cx, cy, cz, cl = cc
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-12:
                    continue
                for y in range(
                    max(y0, math.floor(min(ay, by, cy))),
                    min(y1, math.ceil(max(ay, by, cy))) + 1,
                ):
                    for x in range(
                        max(x0, math.floor(min(ax, bx, cx))),
                        min(x1, math.ceil(max(ax, bx, cx))) + 1,
                    ):
                        u = (
                            (by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)
                        ) / den
                        v = (
                            (cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)
                        ) / den
                        t = 1 - u - v
                        if min(u, v, t) < -1e-8:
                            continue
                        d = u * az + v * bz + t * cz
                        idx = (y - y0) * w + x - x0
                        if d > depth[idx]:
                            depth[idx] = d
                            lighting[idx] = u * al + v * bl + t * cl
        seeds = {}
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = source[f].getpixel((x, y))
                shade = lighting[(y - y0) * w + x - x0]
                if (
                    shade > 0
                    and c[3] > 140
                    and (c[0] > c[1] * 1.12 or label.startswith("wood_foot"))
                ):
                    seeds[x - x0, y - y0] = tuple(
                        min(255, round(v / shade)) for v in c[:3]
                    )
        if not seeds:
            # An entirely occluded support uses only its own observed matching foot's dark wood sample.
            samples = [
                source["S"].getpixel((x, y))[:3]
                for x in range(62, 72)
                for y in range(234, 245)
                if (
                    lambda c: c[3] > 100 and 1.1 * c[1] < c[0] < 3 * c[1] and c[0] < 45
                )(source["S"].getpixel((x, y)))
            ]
            seeds[0, 0] = (
                tuple(
                    round(sum(c[j] for c in samples) / len(samples)) for j in range(3)
                )
                if samples
                else (70, 24, 11)
            )
        queue = deque(seeds)
        w, h = x1 - x0 + 1, y1 - y0 + 1
        while queue:
            x, y = queue.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                q = x + dx, y + dy
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in seeds:
                    seeds[q] = seeds[x, y]
                    queue.append(q)
        im = Image.new("RGBA", (w, h))
        for p, c in seeds.items():
            im.putpixel(p, (*c, 255))
        images[base] = im
        return base, bounds

    for label, start, end in parts:
        for fi in range(start, end):
            ps, k, uv = m.faces[fi]
            n = normal(ps)
            scores = {
                f: sum(a * b for a, b in zip(rotate(n, f), (0.612372, 0.612372, 0.5)))
                for f in FACES
            }
            f = current if scores[current] > 0.04 else max(scores, key=scores.get)
            base, bounds = part_texture(label, start, end, f)
            x0, y0, x1, y1 = bounds
            key = base
            uv = [
                (
                    max(0, min(1, (project(p, f)[0] - x0 - 0.5) / (x1 - x0))),
                    max(0, min(1, (project(p, f)[1] - y0 - 0.5) / (y1 - y0))),
                )
                for p in ps
            ]
            m.faces[fi] = (ps, key, uv)
    out = m.transformed(degrees=DEGREES[current])
    out.authored_parts = parts
    return (
        out,
        "Original tufted brown leather armchair with reclined padded back, finite button depressions, rounded seat, rolled unified arms, low upholstered frame and four grounded short wood feet",
    )
