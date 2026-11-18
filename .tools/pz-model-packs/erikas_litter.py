"""Finite source-shaped litter; upright and fallen bottle reconstructions."""

import math
from collections import deque
from statistics import median
from PIL import Image, ImageDraw
from model_geometry import Mesh

OWNER = "Erikas_Tiles"
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
PREFIX = "erikas_litter_parent_"


def world(u, v, z=0):
    a = (u - 64) / 64
    b = (v - 224 + K * z) / 32
    return ((a + b) / 2, (b - a) / 2, z)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    q = cross(
        tuple(ps[1][j] - ps[0][j] for j in range(3)),
        tuple(ps[2][j] - ps[0][j] for j in range(3)),
    )
    l = math.sqrt(sum(v * v for v in q))
    return tuple(v / l for v in q)


def outline(rx, ry, r):
    out = []
    for x, y, a in [
        (rx - r, ry - r, 0),
        (-rx + r, ry - r, 90),
        (-rx + r, -ry + r, 180),
        (rx - r, -ry + r, 270),
    ]:
        for j in range(4):
            t = math.radians(a + 11.25 + j * 22.5)
            out.append((x + r * math.cos(t), y + r * math.sin(t)))
    mx = max(abs(x) for x, y in out)
    my = max(abs(y) for x, y in out)
    return [(x * rx / mx, y * ry / my) for x, y in out]


def canvas(values, image):
    out = Image.new("RGBA", (128, 256))
    out.alpha_composite(image, (values[4], values[5]))
    return out


def acceptable(name, part, p):
    index = int(name.rsplit("_", 1)[1])
    r, g, b, a = p
    if a < 64 or max(r, g, b) <= 35:
        return False
    if index not in BOTTLES:
        if part.startswith("pink"):
            return r >= g * 1.08 and b >= g * 0.95
        if part.startswith("white"):
            return max(r, g, b) - min(r, g, b) < 55 and max(r, g, b) > 65
        if part.startswith("brown"):
            return r >= g * 1.07 and b <= g * 0.95
        if part.startswith("red"):
            return r >= g * 1.15
        return True
    green = (index in (24, 25, 28, 29) and part != "packet") or (
        index in (32, 33) and part == "0"
    )
    blue = index in (30, 31)
    if green:
        return r <= g * 1.22 and b <= g * 1.35
    if blue:
        return b >= r * 0.98 and b >= g * 0.9
    return r >= g * 0.92 and b <= g * 1.18


def paint(images, source, name, part, region):
    key = PREFIX + name + "_" + part
    mask = Image.new("1", source.size)
    ImageDraw.Draw(mask).polygon(region, fill=1)
    bbox = mask.getbbox()
    x0, y0, x1, y1 = bbox
    w = x1 - x0
    h = y1 - y0
    colors = [None] * (w * h)
    queue = deque()
    observed = []
    for y in range(h):
        for x in range(w):
            p = source.getpixel((x + x0, y + y0))
            if mask.getpixel((x + x0, y + y0)) and acceptable(name, part, p):
                colors[y * w + x] = p[:3]
                queue.append((x, y))
                observed.append(p[:3])
    if not observed:
        raise ValueError(("No own-surface bottle art", name, part))
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and colors[yy * w + xx] is None:
                colors[yy * w + xx] = colors[y * w + x]
                queue.append((xx, yy))
    index = int(name.rsplit("_", 1)[1])
    compensation = (
        0.953108891
        if index in PAPER
        or index in (36, 37)
        or part == "packet"
        or part.startswith("whitepaper")
        else 0.78 if index in BOTTLES else 0.88
    )
    texture = Image.new("RGBA", (w, h))
    texture.putdata(
        [tuple(min(255, round(v / compensation)) for v in c) + (255,) for c in colors]
    )
    images[key] = texture
    dark = key + "_unseen"
    q = sorted(observed, key=sum)
    c = q[len(q) // 4]
    if index in BOTTLES:
        green = (index in (24, 25, 28, 29) and part != "packet") or (
            index in (32, 33) and part == "0"
        )
        blue = index in (30, 31)
        if green:
            coat = [p for p in observed if p[1] > p[0] * 1.08 and p[1] > p[2] * 1.10]
        elif blue:
            coat = [p for p in observed if p[2] > p[0] * 1.25 and p[2] > p[1] * 1.1]
        else:
            coat = [p for p in observed if p[0] > p[1] * 1.25 and p[1] > p[2] * 1.1]
        if coat:
            c = tuple(
                min(255, round(median(p[j] for p in coat) / 0.78)) for j in range(3)
            )
    images[dark] = Image.new("RGBA", (1, 1), c + (255,))
    return key, dark, bbox


def finish(mesh, images, source, name, part, region):
    key, dark, (x0, y0, x1, y1) = paint(images, source, name, part, region)
    triangles = []
    for ps, role, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            triangles.append(
                ([ps[0], ps[j], ps[j + 1]], role, [uv[0], uv[j], uv[j + 1]])
            )
    mesh.faces = triangles
    for i, (ps, role, uv) in enumerate(mesh.faces):
        if role == "metal":
            mask = Image.new("1", source.size)
            ImageDraw.Draw(mask).polygon(region, fill=1)
            colors = [
                source.getpixel((x, y))[:3]
                for y in range(y0, y1)
                for x in range(x0, x1)
                if mask.getpixel((x, y))
                and source.getpixel((x, y))[3] >= 64
                and max(source.getpixel((x, y))[:3]) - min(source.getpixel((x, y))[:3])
                < 25
                and max(source.getpixel((x, y))[:3]) > 90
            ]
            if not colors:
                raise ValueError(("No observed can end metal", name, part))
            material = key + "_metal"
            images[material] = Image.new(
                "RGBA",
                (1, 1),
                tuple(
                    min(255, round(median(c[j] for c in colors) / 0.9))
                    for j in range(3)
                )
                + (255,),
            )
            mesh.faces[i] = (ps, material, [(0.5, 0.5)] * len(ps))
            continue
        if role == "baginside":
            mesh.faces[i] = (ps, dark, [(0.5, 0.5)] * len(ps))
            continue
        if role == "inner":
            u, v = (61, 233) if name.endswith("_13") else (86, 236)
            colors = [
                source.getpixel((x, y))[:3]
                for y in range(v - 2, v + 3)
                for x in range(u - 3, u + 4)
                if source.getpixel((x, y))[3] >= 64
                and 10 < max(source.getpixel((x, y))[:3]) < 110
            ]
            if not colors:
                raise ValueError(("No observed bag mouth", name))
            material = key + "_inner"
            images[material] = Image.new(
                "RGBA",
                (1, 1),
                tuple(round(median(c[j] for c in colors)) for j in range(3)) + (255,),
            )
            mesh.faces[i] = (ps, material, [(0.5, 0.5)] * len(ps))
            continue
        if role in ("cap", "neck", "shoulder", "inner"):
            material = dark
            if role in ("cap", "neck") and part.isdigit():
                center = CAPS[int(name.rsplit("_", 1)[1])][int(part)]
                cx, cy = center
                cy += 4 if role == "neck" else 0
                if role == "neck" and int(name.rsplit("_", 1)[1]) in (36, 37):
                    cx += 4 if name.endswith("_36") else -4
                pixels = [
                    source.getpixel((x, y))
                    for y in range(cy - 1, cy + 2)
                    for x in range(cx - 1, cx + 2)
                    if source.getpixel((x, y))[3] >= 64
                ]
                if not pixels:
                    raise ValueError(
                        ("Unobserved bottle hardware", name, part, role, center)
                    )
                rgb = tuple(
                    min(255, round(median(p[j] for p in pixels) / 0.9))
                    for j in range(3)
                )
                material = key + "_" + role
                images[material] = Image.new("RGBA", (1, 1), rgb + (255,))
            mesh.faces[i] = (ps, material, [(0.5, 0.5)] * len(ps))
            continue
        n = normal(ps)
        if sum(a * b for a, b in zip(n, CAMERA)) > 0.025:
            coords = []
            for x, y, z in ps:
                u = 64 + 64 * (x - y)
                v = 224 + 32 * (x + y) - K * z
                coords.append(
                    (
                        max(0, min(1, (u - x0 - 0.5) / max(1, x1 - x0 - 1))),
                        max(0, min(1, (v - y0 - 0.5) / max(1, y1 - y0 - 1))),
                    )
                )
            mesh.faces[i] = (ps, key, coords)
        else:
            mesh.faces[i] = (ps, dark, [(0.5, 0.5)] * len(ps))
    return mesh


def bottle(u, v, height, rx, ry, neck=0.27, lying=False, reverse=False):
    m = Mesh()
    body = height * (1 - neck - 0.13)
    shoulder = height * (1 - neck)
    neck_r = min(rx, ry) * 0.40
    levels = [
        (0, 0.94, 0.94),
        (0.008, 1, 1),
        (body, 1, 1),
        (shoulder, neck_r / rx, neck_r / ry),
        (height - 0.016, neck_r / rx, neck_r / ry),
        (height - 0.014, neck_r * 1.15 / rx, neck_r * 1.15 / ry),
        (height, neck_r * 1.15 / rx, neck_r * 1.15 / ry),
    ]
    rows = []
    for z, sx, sy in levels:
        row = outline(
            rx * sx, ry * sy, min(rx * sx, ry * sy) * (1 if z >= shoulder else 0.45)
        )
        rows.append([(x, y, z) for x, y in row])
    m.face(rows[0][::-1], "body")
    for band, (a, b) in enumerate(zip(rows, rows[1:])):
        role = (
            "body"
            if band <= 1
            else "shoulder" if band == 2 else "neck" if band <= 3 else "cap"
        )
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], role)
    m.face(rows[-1], "cap")
    if lying:
        ax, ay = (
            (-0.948683298, -0.316227766)
            if not reverse
            else (-0.316227766, -0.948683298)
        )
        center = world(u, v, ry)
        result = Mesh()
        for ps, k, uv in m.faces:
            result.face(
                [
                    (center[0] + ax * z - ay * x, center[1] + ay * z + ax * x, ry + y)
                    for x, y, z in ps
                ],
                k,
                uv,
            )
        return result
    origin = world(u, v)
    return m.transformed(dx=origin[0], dy=origin[1], dz=origin[2])


def boxregion(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# Screen anchors are the observed footprint centers, not the packed shadow bounds.
BOTTLES = {
    24: [(99, 220, 0.32, 0.065, 0.035, 0.25, boxregion(91, 195, 108, 225))],
    25: [(27, 220, 0.32, 0.065, 0.035, 0.27, boxregion(20, 193, 34, 223))],
    26: [(54, 205, 0.33, 0.075, 0.045, 0.25, boxregion(45, 177, 67, 227))],
    27: [(69, 202, 0.33, 0.075, 0.045, 0.25, boxregion(60, 171, 78, 226))],
    28: [
        (
            77,
            230,
            0.32,
            0.065,
            0.040,
            0.25,
            [(65, 199), (85, 199), (85, 234), (65, 234)],
        )
    ],
    29: [(53, 222, 0.32, 0.065, 0.040, 0.25, boxregion(45, 187, 63, 225))],
    30: [(110, 226, 0.40, 0.065, 0.04, 0.34, boxregion(104, 193, 117, 230))],
    31: [(20, 226, 0.41, 0.065, 0.035, 0.34, boxregion(13, 189, 31, 230))],
    32: [
        (
            54,
            204,
            0.47,
            0.045,
            0.035,
            0.55,
            [
                (50, 167),
                (57, 167),
                (57, 181),
                (60, 188),
                (56, 190),
                (56, 209),
                (50, 207),
            ],
        ),
        (63, 207, 0.31, 0.065, 0.045, 0.22, boxregion(56, 180, 70, 211)),
    ],
    33: [
        (
            72,
            204,
            0.47,
            0.045,
            0.035,
            0.55,
            [
                (69, 167),
                (76, 167),
                (76, 208),
                (70, 208),
                (70, 189),
                (65, 188),
                (69, 181),
            ],
        ),
        (63, 207, 0.31, 0.065, 0.045, 0.22, boxregion(56, 180, 70, 211)),
    ],
    34: [(95, 223, 0.39, 0.065, 0.045, 0.40, boxregion(86, 181, 110, 226))],
    35: [(31, 223, 0.39, 0.065, 0.045, 0.40, boxregion(16, 181, 40, 226))],
    36: [(79, 213.5, 0.48, 0.040, 0.033, 0.36, boxregion(59, 193, 84, 218))],
    37: [(47, 213.5, 0.48, 0.040, 0.033, 0.36, boxregion(42, 193, 67, 218))],
    38: [
        (
            105,
            219,
            0.32,
            0.06,
            0.045,
            0.37,
            [(100, 194), (112, 194), (112, 222), (101, 222)],
        ),
        (95, 227, 0.31, 0.080, 0.050, 0.22, boxregion(85, 198, 104, 231)),
    ],
    39: [
        (20, 219, 0.32, 0.06, 0.045, 0.37, boxregion(14, 194, 26, 222)),
        (32, 227, 0.31, 0.080, 0.050, 0.22, boxregion(23, 198, 41, 231)),
    ],
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("trash_erika_01_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if not 0 <= index < 56:
        return None
    if props.get("MoveType") != "FloorRug" or props.get("CustomName") != "Trash":
        raise ValueError("Source litter identity changed")
    source = canvas(values, image)
    out = Mesh()
    if index < 15 and index != 1:
        return (
            mixed(name, index, source, images),
            "Individually reconstructed cans, lids, crumpled paper, packets and food debris; source-owned finish and inferred hidden depth",
        )
    if index in (46, 47):
        return (
            rocks(name, index, source, images),
            "Individually grounded source-shaped faceted stones with own observed surfaces",
        )
    if 48 <= index <= 55:
        return (
            leaves(name, source, images),
            "Individually closed thin fallen-leaf surfaces; observed color patches and inferred hidden blade edges",
        )
    if 40 <= index <= 45:
        return (
            twigs(name, source, images),
            "Individually traced finite woody branches with source-sampled bark and flattened floor contact",
        )
    if index in PAPER:
        return (
            paper(name, index, source, images),
            "Finite source-contoured paper sheets with observed printing and separate overlapping layers",
        )
    for j, spec in enumerate(BOTTLES[index]):
        u, v, h, rx, ry, n, region = spec
        m = bottle(u, v, h, rx, ry, n, lying=index in (36, 37), reverse=index == 37)
        finish(m, images, source, name, str(j), region)
        for ps, k, uv in m.faces:
            out.face(ps, k, uv)
    if index in (28, 29):
        points = (
            [(50, 211), (61, 205), (74, 211), (63, 218)]
            if index == 28
            else [(59, 202), (69, 197), (79, 202), (68, 209)]
        )
        packet = prism(points, 0.05, "body")
        finish(packet, images, source, name, "packet", points)
        for ps, k, uv in packet.faces:
            out.face(ps, k, uv)
    return (
        out,
        "Finite source-shaped litter bottles with shoulders, necks and caps; observed prints restricted to own visible surfaces, hidden glass and profile depth inferred",
    )


PAPER = {1, 15, 16, 17, 18, 19, 20, 21, 22, 23}


def prism(ring, height, key):
    from raccoon_rpd_police_badge import _area, _ear

    if _area(ring) < 0:
        ring = ring[::-1]
    top = [world(u, v, height) for u, v in ring]
    bottom = [(x, y, 0) for x, y, z in top]
    m = Mesh()
    for ids in _ear(ring):
        m.face([top[i] for i in ids], key)
        m.face([bottom[i] for i in ids[::-1]], key)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        m.face([bottom[i], bottom[j], top[j], top[i]], key)
    return m


def paper(name, index, source, images):
    from raccoon_god_xianbei import simple_rings
    from raccoon_rpd_police_badge import _area, _ear

    mask = Image.new("L", source.size)
    mask.putdata(
        [255 if p[3] >= 64 and max(p[:3]) > 35 else 0 for p in source.getdata()]
    )
    out = Mesh()
    for j, ring in enumerate(simple_rings(mask)):
        if _area(ring) < 0:
            ring = ring[::-1]
        if abs(_area(ring)) < 8:
            continue
        m = (
            bent_paper(ring, 211 if index == 19 else 214)
            if index in (19, 21)
            else prism(ring, 0.004, "body")
        )
        finish(m, images, source, name, str(j), ring)
        for ps, k, uv in m.faces:
            out.face(ps, k, uv)
    if not out.faces:
        raise ValueError(("No paper footprint", name))
    return out


def skeleton(mask):
    pixels = {
        (x, y)
        for y in range(mask.height)
        for x in range(mask.width)
        if mask.getpixel((x, y))
    }
    offsets = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
    for iteration in range(128):
        changed = False
        for phase in (0, 1):
            remove = []
            for x, y in sorted(pixels):
                q = [(x + dx, y + dy) in pixels for dx, dy in offsets]
                b = sum(q)
                a = sum(not q[i] and q[(i + 1) % 8] for i in range(8))
                if not 2 <= b <= 6 or a != 1:
                    continue
                if phase == 0:
                    condition = not (q[0] and q[2] and q[4]) and not (
                        q[2] and q[4] and q[6]
                    )
                else:
                    condition = not (q[0] and q[2] and q[6]) and not (
                        q[0] and q[4] and q[6]
                    )
                if condition:
                    remove.append((x, y))
            if remove:
                changed = True
                pixels.difference_update(remove)
        if not changed:
            break
    return pixels


def simplify_line(points, tolerance=0.75):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    ll = math.hypot(dx, dy)
    distances = [
        (
            math.hypot(p[0] - a[0], p[1] - a[1])
            if ll < 1e-8
            else abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / ll
        )
        for p in points[1:-1]
    ]
    if max(distances) <= tolerance:
        return [a, b]
    i = distances.index(max(distances)) + 1
    return simplify_line(points[: i + 1], tolerance)[:-1] + simplify_line(
        points[i:], tolerance
    )


def twigs(name, source, images):
    mask = Image.new("L", source.size)
    mask.putdata(
        [
            (
                255
                if p[3] >= 48
                and max(p[:3]) > 35
                and p[0] >= p[1] * 0.95
                and p[2] <= p[1] * 1.1
                else 0
            )
            for p in source.getdata()
        ]
    )
    pixels = skeleton(mask)
    adj = {
        p: {
            (p[0] + dx, p[1] + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if (dx or dy) and (p[0] + dx, p[1] + dy) in pixels
        }
        for p in pixels
    }
    adj = {
        p: {
            q
            for q in neighbors
            if not (
                q[0] != p[0]
                and q[1] != p[1]
                and ((p[0], q[1]) in pixels or (q[0], p[1]) in pixels)
            )
        }
        for p, neighbors in adj.items()
    }
    edges = {tuple(sorted((p, q))) for p in adj for q in adj[p]}
    paths = []
    while edges:
        candidates = sorted(
            p
            for p in adj
            if len(adj[p]) != 2 and any(tuple(sorted((p, q))) in edges for q in adj[p])
        )
        start = candidates[0] if candidates else min(min(e) for e in edges)
        path = [start]
        previous = None
        current = start
        while True:
            choices = sorted(
                q for q in adj[current] if tuple(sorted((current, q))) in edges
            )
            if not choices:
                break
            nxt = choices[0]
            edges.remove(tuple(sorted((current, nxt))))
            path.append(nxt)
            previous, current = current, nxt
            if len(adj[current]) != 2 or current == start:
                break
        if len(path) > 1:
            paths.append(path)
    out = Mesh()
    radius = 0.015
    joints = {point for point in adj if len(adj[point]) > 2}
    for j, path in enumerate(paths):
        line = simplify_line(path)
        color = tuple(
            min(255, round(median(source.getpixel(point)[i] for point in path) / 0.82))
            for i in range(3)
        )
        key = PREFIX + name + "_branch_" + str(j)
        images[key] = Image.new("RGBA", (1, 1), color + (255,))
        if line[0] == line[-1]:
            continue
        centers = [world(point[0] + 0.5, point[1] + 0.5, radius) for point in line]
        if (
            len(centers) == 2
            and math.dist(centers[0], centers[1]) < radius * 1.2
            and line[0] in joints
            and line[-1] in joints
        ):
            continue
        for endpoint, neighbor, point in [(0, 1, line[0]), (-1, -2, line[-1])]:
            if point in joints:
                aa, bb = centers[endpoint], centers[neighbor]
                length = math.dist(aa, bb)
                fraction = min(0.3, radius * 0.55 / length)
                centers[endpoint] = tuple(
                    x + (y - x) * fraction for x, y in zip(aa, bb)
                )
        rows = []
        for k, c in enumerate(centers):
            aa = centers[max(0, k - 1)]
            bb = centers[min(len(centers) - 1, k + 1)]
            dx = bb[0] - aa[0]
            dy = bb[1] - aa[1]
            length = math.hypot(dx, dy)
            px = -dy / length
            py = dx / length
            r = (
                radius * 0.75
                if (k == 0 and line[0] in joints)
                or (k == len(centers) - 1 and line[-1] in joints)
                else radius
            )
            rows.append(
                [
                    (
                        c[0] + px * r * math.cos(math.tau * q / 8),
                        c[1] + py * r * math.cos(math.tau * q / 8),
                        (
                            0
                            if c[2] + r * math.sin(math.tau * q / 8) < radius * 0.31
                            else c[2] + r * math.sin(math.tau * q / 8)
                        ),
                    )
                    for q in range(8)
                ]
            )
        m = Mesh()
        capface(m, rows[0], key, True)
        capface(m, rows[-1], key)
        for ra, rb in zip(rows, rows[1:]):
            for k in range(8):
                aa, ab, bb, ba = ra[k], ra[(k + 1) % 8], rb[(k + 1) % 8], rb[k]
                m.face([aa, ab, bb], key)
                m.face([aa, bb, ba], key)
        add(out, m)
    for j, point in enumerate(sorted(joints)):
        u, v = point
        color = tuple(min(255, round(c / 0.82)) for c in source.getpixel(point)[:3])
        key = PREFIX + name + "_joint_" + str(j)
        images[key] = Image.new("RGBA", (1, 1), color + (255,))
        origin = world(u + 0.5, v + 0.5, radius)
        m = Mesh()
        rows = [
            [
                (
                    origin[0] + r * math.cos(math.tau * k / 8),
                    origin[1] + r * math.sin(math.tau * k / 8),
                    z,
                )
                for k in range(8)
            ]
            for r, z in [
                (radius, 0),
                (radius * 1.16, radius * 1.16),
                (radius * 0.5, radius * 2.16),
            ]
        ]
        capface(m, rows[0], key, True)
        capface(m, rows[-1], key)
        for ra, rb in zip(rows, rows[1:]):
            for k in range(8):
                m.face([ra[k], ra[(k + 1) % 8], rb[(k + 1) % 8], rb[k]], key)
        add(out, m)
    if not out.faces:
        raise ValueError(("No observed twig structure", name))
    return out


ROCKS = {
    46: [
        (75, 211, 0.15, 0.15, 0.10, [(62, 197), (87, 197), (88, 214), (65, 215)]),
        (100, 221, 0.14, 0.175, 0.12, boxregion(85, 205, 115, 226)),
    ],
    47: [
        (87, 217, 0.14, 0.11, 0.085, boxregion(77, 204, 100, 222)),
        (76, 222, 0.095, 0.115, 0.075, boxregion(66, 212, 87, 228)),
        (97, 228, 0.08, 0.10, 0.07, boxregion(86, 218, 105, 232)),
        (65, 235, 0.06, 0.09, 0.055, boxregion(57, 228, 74, 238)),
    ],
}


def rocks(name, index, source, images):
    out = Mesh()
    for j, (u, v, h, rx, ry, region) in enumerate(ROCKS[index]):
        origin = world(u, v)
        rows = []
        for scale, z, shift in [
            (0.80, 0, 0),
            (1, h * 0.25, 0),
            (0.95, h * 0.70, -0.012),
            (0.55, h, 0.008),
        ]:
            rows.append(
                [
                    (
                        origin[0] + rx * scale * math.cos(math.tau * k / 8) + shift,
                        origin[1] + ry * scale * math.sin(math.tau * k / 8),
                        z,
                    )
                    for k in range(8)
                ]
            )
        m = Mesh()
        m.face(rows[0][::-1], "stone")
        m.face(rows[-1], "stone")
        for a, b in zip(rows, rows[1:]):
            for k in range(8):
                m.face([a[k], a[(k + 1) % 8], b[(k + 1) % 8], b[k]], "stone")
        finish(m, images, source, name, str(j), region)
        for ps, k, uv in m.faces:
            out.face(ps, k, uv)
    return out


def hull(points):
    points = sorted(set(points))

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    chains = []
    for seq in (points, points[::-1]):
        chain = []
        for p in seq:
            while len(chain) >= 2 and turn(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
        chains.append(chain)
    return chains[0][:-1] + chains[1][:-1]


def leaves(name, source, images):
    observed = {
        (x, y): source.getpixel((x, y))
        for y in range(256)
        for x in range(128)
        if source.getpixel((x, y))[3] >= 64 and max(source.getpixel((x, y))[:3]) > 35
    }
    todo = set(observed)
    groups = []
    while todo:
        seed = max(todo, key=lambda p: (sum(observed[p][:3]), p))
        reference = observed[seed]
        todo.remove(seed)
        stack = [seed]
        points = []
        while stack:
            p = stack.pop()
            points.append(p)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (p[0] + dx, p[1] + dy)
                if (
                    q in todo
                    and sum((observed[q][i] - reference[i]) ** 2 for i in range(3))
                    <= 36**2
                ):
                    todo.remove(q)
                    stack.append(q)
        groups.append(points)
    large = [g for g in groups if len(g) >= 5]
    small = [g for g in groups if len(g) < 5]
    for g in small:
        best = (
            min(large, key=lambda a: min(math.dist(p, q) for p in g for q in a))
            if large
            else None
        )
        if best is not None and min(math.dist(p, q) for p in g for q in best) <= 2.1:
            best.extend(g)
        elif len(g) >= 2:
            large.append(g)
    out = Mesh()
    for j, points in enumerate(large):
        ring = hull(
            [
                (x + dx, y + dy)
                for x, y in points
                for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
            ]
        )
        if len(ring) < 3:
            continue
        points2 = [world(u, v) for u, v in ring]
        cx = sum(p[0] for p in points2) / len(points2)
        cy = sum(p[1] for p in points2) / len(points2)
        rx = max(abs(p[0] - cx) for p in points2)
        ry = max(abs(p[1] - cy) for p in points2)
        area = (
            abs(
                sum(
                    a[0] * b[1] - b[0] * a[1]
                    for a, b in zip(points2, points2[1:] + points2[:1])
                )
            )
            / 2
        )
        curl = 0.003 + 0.035 * math.sqrt(area)
        outer = [
            (
                x,
                y,
                curl
                * (
                    0.5
                    + 0.35 * ((x - cx) / max(rx, 1e-8)) ** 2
                    + 0.15 * ((y - cy) / max(ry, 1e-8)) ** 2
                ),
            )
            for x, y, z in points2
        ]
        inner = [(cx + (x - cx) * 0.22, cy + (y - cy) * 0.22, 0) for x, y, z in points2]
        upper = [(x, y, z + 0.002) for x, y, z in outer]
        m = Mesh()
        m.face(inner[::-1], "leaf")
        for k in range(len(ring)):
            j2 = (k + 1) % len(ring)
            m.face([inner[k], inner[j2], outer[j2]], "leaf")
            m.face([inner[k], outer[j2], outer[k]], "leaf")
            m.face([outer[k], outer[j2], upper[j2], upper[k]], "leaf")
            m.face([upper[k], upper[j2], (cx, cy, 0.002)], "leaf")
        finish(m, images, source, name, str(j), ring)
        for ps, k, uv in m.faces:
            out.face(ps, k, uv)
    return out


def bent_paper(ring, crease):
    from raccoon_rpd_police_badge import _area, _ear

    intersections = {}

    def crossing(a, b):
        edge = tuple(sorted((a, b)))
        if edge not in intersections:
            first, last = edge
            fraction = (crease - first[1]) / (last[1] - first[1])
            intersections[edge] = (first[0] + fraction * (last[0] - first[0]), crease)
        return intersections[edge]

    def clipped(polygon, lower):
        result = []
        for a, b in zip(polygon, polygon[1:] + polygon[:1]):
            if (a[1] <= crease) if lower else (a[1] >= crease):
                result.append(a)
            if (a[1] < crease < b[1]) or (b[1] < crease < a[1]):
                result.append(crossing(a, b))
        clean = []
        for point in result:
            if not clean or point != clean[-1]:
                clean.append(point)
        if len(clean) > 1 and clean[0] == clean[-1]:
            clean.pop()
        return clean

    def top(point):
        u, v = point
        return world(u, v, 0.003 + max(0, crease - v) * 0.007)

    def underside(point):
        x, y, z = top(point)
        return x, y, z - 0.003

    mesh = Mesh()
    for ids in _ear(ring):
        triangle = [ring[i] for i in ids]
        for lower in (True, False):
            polygon = clipped(triangle, lower)
            if len(polygon) < 3 or abs(_area(polygon)) < 1e-9:
                continue
            for indices in _ear(polygon):
                mesh.face([top(polygon[i]) for i in indices], "paper")
                mesh.face([underside(polygon[i]) for i in indices[::-1]], "paper")
    boundary = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        boundary.append(a)
        if (a[1] < crease < b[1]) or (b[1] < crease < a[1]):
            boundary.append(crossing(a, b))
    for a, b in zip(boundary, boundary[1:] + boundary[:1]):
        mesh.face([underside(a), underside(b), top(b), top(a)], "paper")
    return mesh


def add(out, m):
    for ps, k, uv in m.faces:
        out.face(ps, k, uv)


def capface(m, ring, key, reverse=False):
    center = tuple(sum(p[a] for p in ring) / len(ring) for a in range(3))
    if reverse:
        ring = ring[::-1]
    for j in range(len(ring)):
        m.face([center, ring[j], ring[(j + 1) % len(ring)]], key)


def can(a, b, r):
    aa = world(*a, r)
    bb = world(*b, r)
    dx = bb[0] - aa[0]
    dy = bb[1] - aa[1]
    length = math.hypot(dx, dy)
    ax = dx / length
    ay = dy / length
    rows = []
    for t, scale in [
        (0, 0.96),
        (0.008, 1),
        (0.017, 0.94),
        (length - 0.017, 0.94),
        (length - 0.008, 1),
        (length, 0.96),
        (length - 0.004, 0.79),
        (length - 0.012, 0.76),
    ]:
        row = []
        for j in range(12):
            angle = math.tau * j / 12
            x = r * scale * math.cos(angle)
            y = r * scale * math.sin(angle)
            z = r + y
            row.append(
                (
                    aa[0] + ax * t - ay * x,
                    aa[1] + ay * t + ax * x,
                    0 if z < r * 0.20 else z,
                )
            )
        rows.append(row)
    m = Mesh()
    capface(m, rows[0], "metal", True)
    capface(m, rows[-1], "can")
    for a, b in zip(rows, rows[1:]):
        for j in range(12):
            m.face([a[j], a[(j + 1) % 12], b[(j + 1) % 12], b[j]], "can")
    return m


def crumple(u, v, rx, ry, h):
    origin = world(u, v)
    rows = []
    folds = (1, 0.82, 1.10, 0.68, 1.14, 0.93, 0.72, 1.06, 0.79, 1.09, 0.70, 0.96)
    for level, (scale, z) in enumerate(
        [(0.85, 0), (1, h * 0.24), (0.88, h * 0.53), (0.57, h * 0.78), (0.21, h)]
    ):
        rows.append(
            [
                (
                    origin[0] + rx * scale * math.cos(math.tau * j / 12) * folds[j],
                    origin[1]
                    + ry * scale * math.sin(math.tau * j / 12) * folds[(j + 3) % 12],
                    z if level == 0 else z * (1 + 0.08 * math.sin(j * 2.3 + level)),
                )
                for j in range(12)
            ]
        )
    m = Mesh()
    capface(m, rows[0], "paper", True)
    capface(m, rows[-1], "paper")
    for a, b in zip(rows, rows[1:]):
        for j in range(12):
            aa, ab, bb, ba = a[j], a[(j + 1) % 12], b[(j + 1) % 12], b[j]
            m.face([aa, ab, bb], "paper")
            m.face([aa, bb, ba], "paper")
    return m


CANS = {
    0: [
        (
            (61, 193),
            (73, 207),
            0.065,
            [(55, 188), (67, 188), (79, 201), (79, 213), (65, 213), (54, 199)],
        )
    ],
    3: [((73, 235), (61, 242), 0.060, boxregion(52, 231, 77, 246))],
    4: [((83, 202), (83, 210), 0.055, boxregion(76, 199, 89, 216))],
    5: [((24, 215), (33, 223), 0.052, boxregion(19, 212, 39, 228))],
    6: [
        (
            (64, 219),
            (53, 233),
            0.065,
            [(47, 222), (58, 215), (70, 217), (70, 229), (58, 240), (47, 240)],
        )
    ],
    10: [((96, 207), (107, 219), 0.070, boxregion(90, 203, 113, 226))],
    12: [((105, 202), (108, 210), 0.055, boxregion(98, 195, 114, 215))],
}
CRUMPLES = {
    0: [("brown", (53, 199, 0.085, 0.065, 0.10), boxregion(40, 188, 61, 205))],
    2: [
        ("brown", (91, 222, 0.19, 0.11, 0.18), boxregion(76, 205, 108, 227)),
        ("white", (110, 226, 0.075, 0.05, 0.075), boxregion(103, 216, 117, 230)),
    ],
    3: [("white", (23, 217, 0.12, 0.075, 0.105), boxregion(10, 209, 36, 222))],
    6: [("brown", (73, 226, 0.09, 0.06, 0.10), boxregion(66, 215, 85, 231))],
    8: [
        ("printedwad", (35, 219, 0.12, 0.08, 0.17), boxregion(22, 200, 44, 219)),
        (
            "printedwad",
            (26, 227, 0.10, 0.065, 0.085),
            [(25, 215), (38, 220), (39, 229), (27, 231), (22, 227), (23, 219)],
        ),
        ("brown", (54, 212, 0.10, 0.07, 0.14), boxregion(45, 201, 64, 217)),
    ],
    9: [
        ("white", (53, 244, 0.090, 0.050, 0.04), boxregion(44, 238, 63, 249)),
        ("white", (61, 245, 0.055, 0.035, 0.022), boxregion(56, 241, 67, 249)),
        ("white", (62, 231, 0.15, 0.095, 0.15), boxregion(48, 215, 73, 238)),
        ("white", (82, 230, 0.11, 0.075, 0.10), boxregion(75, 220, 92, 238)),
    ],
    11: [
        ("white", (27, 210, 0.14, 0.08, 0.11), boxregion(17, 201, 39, 216)),
        ("brown", (24, 223, 0.12, 0.085, 0.13), boxregion(13, 211, 37, 231)),
        ("white", (12, 222, 0.125, 0.08, 0.12), boxregion(3, 211, 22, 229)),
        ("white", (29, 234, 0.16, 0.095, 0.11), boxregion(17, 224, 42, 241)),
    ],
    12: [
        ("green", (88, 209, 0.16, 0.09, 0.16), boxregion(73, 196, 98, 217)),
        (
            "printedwad",
            (70, 216, 0.13, 0.08, 0.12),
            [(59, 212), (68, 207), (80, 211), (81, 217), (73, 224), (61, 221)],
        ),
        ("white", (112, 221, 0.10, 0.07, 0.15), boxregion(103, 208, 122, 232)),
        ("brown", (102, 224, 0.08, 0.055, 0.08), boxregion(94, 215, 111, 229)),
    ],
    14: [("brown", (70, 214.5, 0.17, 0.095, 0.145), boxregion(57, 200, 83, 220))],
}
PACKETS = {
    0: [("brown", [(40, 198), (49, 195), (55, 198), (48, 203), (40, 201)], 0.018)],
    6: [("brown", [(75, 223), (84, 222), (85, 226), (76, 229)], 0.018)],
    8: [("blue", [(3, 220), (19, 216), (31, 220), (23, 231), (5, 229)], 0.008)],
    9: [
        ("blue", [(60, 216), (71, 215), (78, 221), (65, 224)], 0.010),
        ("red", [(62, 231), (76, 231), (90, 241), (77, 245), (65, 240)], 0.018),
    ],
    11: [("red", [(42, 232), (54, 234), (55, 241), (44, 242), (39, 237)], 0.012)],
}


def mixed(name, index, source, images):
    out = Mesh()
    for j, (a, b, r, region) in enumerate(CANS.get(index, [])):
        m = can(a, b, r)
        finish(m, images, source, name, "can" + str(j), region)
        add(out, m)
    for j, (role, args, region) in enumerate(CRUMPLES.get(index, [])):
        m = open_paper_bag(*args) if index == 8 and role == "brown" else crumple(*args)
        finish(m, images, source, name, role + str(j), region)
        add(out, m)
    for j, (role, ring, h) in enumerate(PACKETS.get(index, [])):
        m = wrapper(ring, h)
        finish(m, images, source, name, role + str(j), ring)
        add(out, m)
    if index in (0, 6):
        u, v, r = (47, 209, 0.080) if index == 0 else (78, 235, 0.080)
        origin = world(u, v, 0.005)
        m = Mesh()
        m.frustum(origin[0], origin[1], 0, r, r, 0.006, "lid", sides=12)
        finish(m, images, source, name, "lid", boxregion(u - 7, v - 4, u + 7, v + 4))
        add(out, m)
    if index == 3:
        add(out, tray(name, source, images))
    if index == 7:
        add(out, peel(name, source, images))
    if index in (12, 13):
        add(out, snackbag(name, index, source, images))
    if not out.faces:
        raise ValueError(("Unmodeled litter content", name))
    return out


def tray(name, source, images):
    origin = world(55, 230)
    rows = []
    for rx, ry, z in [
        (0.17, 0.15, 0),
        (0.19, 0.17, 0.11),
        (0.175, 0.155, 0.103),
        (0.155, 0.135, 0.025),
    ]:
        rows.append(
            [
                (origin[0] + x, origin[1] + y, z)
                for x, y in [(-rx, -ry), (rx, -ry), (rx, ry), (-rx, ry)]
            ]
        )
    m = Mesh()
    m.face(rows[0][::-1], "tray")
    m.face(rows[-1], "tray")
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            m.face([a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]], "tray")
    finish(
        m,
        images,
        source,
        name,
        "pinktray",
        [(32, 217), (54, 209), (79, 224), (78, 238), (56, 241), (34, 228)],
    )
    out = Mesh()
    add(out, m)
    for j, (u, v) in enumerate([(53, 220), (58, 224), (64, 228)]):
        crumb = crumple(u, v, 0.026, 0.018, 0.016).transformed(
            dx=K * 0.025 / 64, dy=K * 0.025 / 64, dz=0.025
        )
        finish(
            crumb,
            images,
            source,
            name,
            "browncrumb" + str(j),
            boxregion(u - 4, v - 4, u + 4, v + 4),
        )
        add(out, crumb)
    from raccoon_god_xianbei import simple_rings
    from raccoon_rpd_police_badge import _area

    mask = Image.new("L", source.size)
    mask.putdata(
        [
            255 if p[3] >= 64 and p[1] > p[0] * 1.08 and p[1] > p[2] * 1.05 else 0
            for p in source.getdata()
        ]
    )
    for j, ring in enumerate(simple_rings(mask)):
        if _area(ring) < 0:
            continue
        shard = prism(ring, 0.006, "green")
        finish(shard, images, source, name, "greenfragment" + str(j), ring)
        add(out, shard)
    return out


def peel(name, source, images):
    out = Mesh()
    core = crumple(47, 225, 0.045, 0.035, 0.025)
    finish(core, images, source, name, "browncore", boxregion(43, 221, 51, 229))
    add(out, core)
    paths = [
        [(47, 225, 0.006, 0.044), (42, 219, 0.035, 0.037), (37, 216, 0.005, 0.008)],
        [(47, 225, 0.006, 0.044), (53, 220, 0.028, 0.035), (59, 221, 0.005, 0.007)],
        [(47, 225, 0.006, 0.044), (47, 230, 0.030, 0.027), (51, 234, 0.005, 0.006)],
        [(47, 225, 0.006, 0.044), (42, 228, 0.016, 0.031), (41, 231, 0.005, 0.006)],
    ]
    for j, path in enumerate(paths):
        nodes = [world(u, v, z) for u, v, z, w in path]
        rows = []
        for k, (u, v, z, w) in enumerate(path):
            a = nodes[max(0, k - 1)]
            b = nodes[min(len(nodes) - 1, k + 1)]
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            ll = math.hypot(dx, dy)
            px = -dy / ll
            py = dx / ll
            c = nodes[k]
            rows.append(
                [
                    (c[0] + px * side * w, c[1] + py * side * w, c[2] + dz)
                    for side, dz in [(-1, -0.005), (1, -0.005), (1, 0.005), (-1, 0.005)]
                ]
            )
        m = Mesh()
        m.face(rows[0][::-1], "peel")
        m.face(rows[-1], "peel")
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                m.face([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]], "peel")
        finish(
            m, images, source, name, "brownpeel" + str(j), boxregion(36, 215, 61, 236)
        )
        add(out, m)
    return out


def snackbag(name, index, source, images):
    from raccoon_god_xianbei import simple_rings
    from raccoon_rpd_police_badge import _area

    a, b, width, height = (
        ((48, 215), (59, 233), 0.15, 0.06)
        if index == 13
        else ((90, 220), (86, 237), 0.16, 0.065)
    )
    aa = world(*a, height)
    bb = world(*b, height)
    dx = bb[0] - aa[0]
    dy = bb[1] - aa[1]
    length = math.hypot(dx, dy)
    ax = dx / length
    ay = dy / length
    rows = []
    for t, w, h, inner in [
        (0, width * 0.85, height * 0.65, False),
        (length * 0.45, width, height, False),
        (length, width * 0.93, height * 0.8, False),
        (length - 0.003, width * 0.88, height * 0.72, True),
        (0.025, width * 0.70, height * 0.45, True),
    ]:
        crosssection = outline(w, h, min(w, h) * 0.30)
        rows.append(
            [
                (aa[0] + ax * t - ay * x, aa[1] + ay * t + ax * x, height + y)
                for x, y in crosssection
            ]
        )
    # The lower outer panel rests on the floor; the opening retains a separate inner floor.
    minimum = min(p[2] for row in rows[:3] for p in row)
    rows = [
        [
            (
                x,
                y,
                (
                    0
                    if i <= 2 and z - minimum < 0.015
                    else 0.003 if i >= 3 and z - minimum < 0.02 else z - minimum
                ),
            )
            for x, y, z in row
        ]
        for i, row in enumerate(rows)
    ]
    m = Mesh()
    capface(m, rows[0], "packet", True)
    capface(m, rows[-1], "inner")
    for j, (ra, rb) in enumerate(zip(rows, rows[1:])):
        for k in range(len(ra)):
            m.face(
                [ra[k], ra[(k + 1) % len(ra)], rb[(k + 1) % len(rb)], rb[k]],
                "inner" if j >= 3 else "packet",
            )
    region = (
        [(38, 217), (49, 210), (66, 216), (72, 231), (57, 238), (38, 227)]
        if index == 13
        else [(74, 222), (89, 217), (103, 225), (98, 236), (81, 240), (72, 231)]
    )
    finish(m, images, source, name, "snack", region)
    out = Mesh()
    add(out, m)
    if index == 13:
        mask = Image.new("L", source.size)
        mask.putdata(
            [
                (
                    255
                    if p[3] >= 64 and max(p[:3]) - min(p[:3]) < 35 and max(p[:3]) > 35
                    else 0
                )
                for p in source.getdata()
            ]
        )
        for j, ring in enumerate(simple_rings(mask)):
            if _area(ring) < 0:
                continue
            sheet = prism(ring, 0.003, "paper")
            finish(sheet, images, source, name, "whitepaper" + str(j), ring)
            add(out, sheet)
    mask = Image.new("L", source.size)
    for v in range(b[1] - 1, 256):
        for u in range(128):
            r, g, bl, al = source.getpixel((u, v))
            if al >= 64 and r > g * 1.10 and g > bl * 1.25 and max(r, g, bl) > 70:
                mask.putpixel((u, v), 255)
    for j, ring in enumerate(simple_rings(mask)):
        if _area(ring) < 0:
            continue
        chip = prism(ring, 0.009, "chip")
        finish(chip, images, source, name, "brownchip" + str(j), ring)
        add(out, chip)
    return out


CAPS = {
    24: [(98, 196)],
    25: [(27, 196)],
    26: [(54, 179)],
    27: [(70, 176)],
    28: [(77, 206)],
    29: [(53, 198)],
    30: [(110, 195)],
    31: [(20, 195)],
    32: [(54, 168), (62, 184)],
    33: [(72, 168), (63, 184)],
    34: [(95, 194)],
    35: [(31, 194)],
    36: [(61, 195)],
    37: [(65, 195)],
    38: [(106, 195), (94, 206)],
    39: [(20, 195), (32, 206)],
}


def wrapper(ring, height):
    from raccoon_rpd_police_badge import _area

    if _area(ring) < 0:
        ring = ring[::-1]
    top = [world(u, v, 0.002) for u, v in ring]
    bottom = [(x, y, 0) for x, y, z in top]
    center = (
        sum(p[0] for p in top) / len(top),
        sum(p[1] for p in top) / len(top),
        height,
    )
    m = Mesh()
    m.face(bottom[::-1], "wrapper")
    for j in range(len(ring)):
        k = (j + 1) % len(ring)
        m.face([top[j], top[k], center], "wrapper")
        m.face([bottom[j], bottom[k], top[k], top[j]], "wrapper")
    return m


def open_paper_bag(u, v, rx, ry, height):
    origin = world(u, v)
    rows = []
    for sx, sy, z, inside in [
        (0.70, 0.70, 0, False),
        (1, 1, height, False),
        (0.90, 0.86, height - 0.004, True),
        (0.58, 0.56, 0.018, True),
    ]:
        rows.append(
            [
                (
                    origin[0] + side_x * rx * sx,
                    origin[1] + side_y * ry * sy,
                    z + (height * 0.15 * (1 if j % 2 else -1) if z > 0.025 else 0),
                )
                for j, (side_x, side_y) in enumerate(
                    [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                )
            ]
        )
    m = Mesh()
    m.face(rows[0][::-1], "paper")
    m.face(rows[-1], "baginside")
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(4):
            aa, ab, bb, ba = a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]
            m.face([aa, ab, bb], "baginside" if j == 2 else "paper")
            m.face([aa, bb, ba], "baginside" if j == 2 else "paper")
    return m
