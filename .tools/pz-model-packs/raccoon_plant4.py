"""Source-shaped split foliage, connected stems and a finite ribbed planter."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_plant_41"
NAMES = {NAME}
PREFIX = "plant4_"
K = 78.383666
CAMERA = (0.612372, 0.612372, 0.5)
CX = -0.0078125
CY = -0.0234375
DEPTH = CX + CY
POT_TOP = 44 / K
SOIL = 42 / K
TWISTS = [0.010, -0.018, 0.016, -0.015, 0.019, -0.022, 0.015]
LEAVES = [
    (
        -0.15,
        [
            (64, 174, 0.5),
            (61, 162, 5),
            (61, 152, 9),
            (61, 146, 9),
            (59, 135, 10),
            (60, 124, 10),
            (64, 117, 10),
            (65, 112, 0.5),
        ],
    ),
    (
        0.08,
        [
            (65, 173, 0.6),
            (67, 165, 3),
            (68, 154, 6),
            (70, 142, 7),
            (72, 132, 7),
            (74, 122, 0.10),
        ],
    ),
    (
        -0.22,
        [
            (51.5, 154.5, 1.5),
            (48, 149, 9),
            (41, 143, 12),
            (35, 138, 11),
            (34, 135, 0.10),
        ],
    ),
    (
        0.30,
        [
            (54.5, 166.5, 6),
            (47, 164, 8.5),
            (39, 167, 9.5),
            (33, 174, 8),
            (27, 183, 0.6),
        ],
    ),
    (
        0.40,
        [(65, 174, 0.45), (73, 175, 8.5), (77, 179, 8), (79, 184, 4), (80, 188, 0.3)],
    ),
    (
        0.15,
        [
            (66, 173, 0.6),
            (72, 168, 4),
            (80, 161, 8.5),
            (91, 156, 8.5),
            (102, 157, 8),
            (114, 160, 5),
            (123, 165, 0.10),
        ],
    ),
    (
        -0.25,
        [
            (66, 165, 0.4),
            (72, 156, 5),
            (80, 148, 5),
            (84, 145, 4),
            (96, 140, 2.5),
            (108, 139, 1),
            (112, 139, 0.10),
        ],
    ),
]


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    length = math.sqrt(sum(q * q for q in a))
    return tuple(q / length for q in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def unproject(x, y, depth):
    d = (x - 64) / 64
    return ((depth + d) / 2, (depth - d) / 2, (224 + 32 * depth - y) / K)


def project(p):
    return (64 * (p[0] - p[1]) + 64, 224 + 32 * (p[0] + p[1]) - K * p[2])


def tri(m, ps, key, uv=None, normals=None):
    if (
        dot(
            cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])),
            cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])),
        )
        < 1e-18
    ):
        return
    m.face(ps, key, uv or [(0, 1), (1, 1), (1, 0)], normals)


def quad(m, ps, key, uv):
    tri(m, ps[:3], key, uv[:3])
    tri(m, [ps[0], ps[2], ps[3]], key, [uv[0], uv[2], uv[3]])


def smooth(m, keys):
    m.smooth(keys)
    for i, (ps, key, uv) in enumerate(m.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if i not in m.face_normals or any(dot(n, v) <= 0 for v in m.face_normals[i]):
            m.face_normals[i] = [n] * 3


def curve(nodes):
    out = []
    for i in range(len(nodes) - 1):
        a, b, c, d = (
            nodes[max(0, i - 1)],
            nodes[i],
            nodes[i + 1],
            nodes[min(len(nodes) - 1, i + 2)],
        )
        count = max(1, math.ceil(math.dist(b[:2], c[:2]) / 5))
        for j in range(count):
            t = j / count
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[q])
                        + (-a[q] + c[q]) * t
                        + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t
                        + (-a[q] + 3 * b[q] - 3 * c[q] + d[q]) * t * t * t
                    )
                    for q in range(3)
                )
            )
    out.append(nodes[-1])
    return [(x, y, max(0.10, w)) for x, y, w in out]


def leaf_shape(index):
    depth, nodes = LEAVES[index]
    path = curve(nodes)
    rows = []
    screens = []
    base_depth = DEPTH + (depth - DEPTH) * 0.20
    for j, (x, y, width) in enumerate(path):
        a, b = path[max(0, j - 1)], path[min(len(path) - 1, j + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        length = math.hypot(tx, ty)
        nx, ny = -ty / length, tx / length
        f = j / (len(path) - 1)
        dd = base_depth + (depth - base_depth) * math.sin(f * math.pi / 2)
        row = []
        screen = []
        for side in (-1, 0, 1):
            xx = x + side * width * nx
            yy = y + side * width * ny
            dep = dd + side * width * TWISTS[index] + (0.014 if side == 0 else 0)
            row.append(unproject(xx, yy, dep))
            screen.append((xx, yy))
        rows.append(row)
        screens.append(screen)
    backs = []
    for j, row in enumerate(rows):
        tangent = sub(rows[min(len(rows) - 1, j + 1)][1], rows[max(0, j - 1)][1])
        normal = unit(cross(tangent, sub(row[-1], row[0])))
        if dot(normal, CAMERA) < 0:
            normal = tuple(-v for v in normal)
        backs.append([tuple(p[q] - 0.0025 * normal[q] for q in range(3)) for p in row])
    xs = [p[0] for row in screens for p in row]
    ys = [p[1] for row in screens for p in row]
    crop = (
        max(0, math.floor(min(xs)) - 2),
        max(0, math.floor(min(ys)) - 2),
        min(128, math.ceil(max(xs)) + 3),
        min(256, math.ceil(max(ys)) + 3),
    )
    w, h = crop[2] - crop[0], crop[3] - crop[1]
    coord = lambda a, b: (
        (screens[a][b][0] - crop[0] - 0.5) / (w - 1),
        (screens[a][b][1] - crop[1] - 0.5) / (h - 1),
    )
    m = Mesh()
    edges = {}
    for j in range(len(rows) - 1):
        for k in range(2):
            ids = [(j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1)]
            if (
                dot(
                    cross(
                        sub(rows[ids[1][0]][ids[1][1]], rows[ids[0][0]][ids[0][1]]),
                        sub(rows[ids[2][0]][ids[2][1]], rows[ids[0][0]][ids[0][1]]),
                    ),
                    CAMERA,
                )
                < 0
            ):
                ids.reverse()
            uv = [coord(a, b) for a, b in ids]
            quad(m, [rows[a][b] for a, b in ids], PREFIX + "leaf" + str(index), uv)
            quad(
                m,
                [backs[a][b] for a, b in ids[::-1]],
                PREFIX + "under" + str(index),
                uv[::-1],
            )
            for a, b in zip(ids, ids[1:] + ids[:1]):
                edges.setdefault(tuple(sorted((a, b))), []).append((a, b))
    for pairs in edges.values():
        if len(pairs) != 1:
            continue
        a, b = pairs[0]
        quad(
            m,
            [rows[b[0]][b[1]], rows[a[0]][a[1]], backs[a[0]][a[1]], backs[b[0]][b[1]]],
            PREFIX + "under" + str(index),
            [coord(*b), coord(*a), coord(*a), coord(*b)],
        )
    smooth(m, {PREFIX + "leaf" + str(index), PREFIX + "under" + str(index)})
    return m, rows, crop


def foliage_pixel(p):
    r, g, b, a = p
    return (
        a > 0
        and g > 20
        and (
            (g >= r * 0.97 and g > b * 1.08)
            or (min(r, g, b) > 140 and max(r, g, b) - min(r, g, b) < 55)
        )
    )


def leaf_texture(index, shape, source, images):
    front = PREFIX + "leaf" + str(index)
    under = PREFIX + "under" + str(index)
    if front in images:
        return
    mesh, rows, crop = shape
    w, h = crop[2] - crop[0], crop[3] - crop[1]
    shade = [0.84] * (w * h)
    depth = [-1e9] * (w * h)
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if dot(n, CAMERA) <= 0:
            continue
        vs = []
        for p, nn in zip(ps, mesh.face_normals[fi]):
            x, y = project(p)
            vs.append(
                (
                    x - crop[0],
                    y - crop[1],
                    dot(p, CAMERA),
                    0.65 + 0.35 * max(0, dot(nn, (0.3, 0.4, 0.8660254))),
                )
            )
        a, b, c = vs
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-10:
            continue
        for y in range(
            max(0, math.floor(min(p[1] for p in vs))),
            min(h, math.ceil(max(p[1] for p in vs)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(p[0] for p in vs))),
                min(w, math.ceil(max(p[0] for p in vs)) + 1),
            ):
                u = (
                    (b[1] - c[1]) * (x + 0.5 - c[0]) + (c[0] - b[0]) * (y + 0.5 - c[1])
                ) / den
                v = (
                    (c[1] - a[1]) * (x + 0.5 - c[0]) + (a[0] - c[0]) * (y + 0.5 - c[1])
                ) / den
                t = 1 - u - v
                if min(u, v, t) < -1e-8:
                    continue
                z = u * a[2] + v * b[2] + t * c[2]
                q = y * w + x
                if z > depth[q]:
                    depth[q] = z
                    shade[q] = u * a[3] + v * b[3] + t * c[3]
    tex = Image.new("RGBA", (w, h))
    valid = []
    for y in range(h):
        for x in range(w):
            p = source.getpixel((x + crop[0], y + crop[1]))
            a = (
                p[3]
                if depth[y * w + x] > -1e8 and y + crop[1] <= 189 and foliage_pixel(p)
                else 0
            )
            rgb = tuple(min(255, round(c / shade[y * w + x])) for c in p[:3])
            tex.putpixel((x, y), rgb + (a,))
            if a > 128:
                valid.append((x, y))
    if not valid:
        raise ValueError("Leaf has no observed foliage")
    from collections import deque

    queue = deque(valid)
    known = set(valid)
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and (xx, yy) not in known:
                known.add((xx, yy))
                p = tex.getpixel((xx, yy))
                if p[3] == 0:
                    tex.putpixel((xx, yy), tex.getpixel((x, y))[:3] + (0,))
                queue.append((xx, yy))
    images[front] = tex
    back = tex.copy()
    back.putdata(
        [
            tuple(round(c * f) for c, f in zip(p[:3], (0.86, 0.91, 0.83))) + (p[3],)
            for p in tex.getdata()
        ]
    )
    images[under] = back


def pot_field(source):
    x0, x1, y0, y1 = 51, 79, 173, 229
    rows = {}
    out = Image.new("RGBA", (x1 - x0, y1 - y0))
    for x in range(x0, x1):
        vals = []
        for y in range(y0, y1):
            r, g, b, a = source.getpixel((x, y))
            valid = (
                a >= 200
                and max(r, g, b) > 35
                and (r > g * 1.04 and g > b * 1.2 if y < 190 else True)
            )
            if valid:
                vals.append((y, (r, g, b)))
        if vals:
            rows[x] = vals
    for x in range(x0, x1):
        values = rows[min(rows, key=lambda q: abs(q - x))]
        for y in range(y0, y1):
            out.putpixel(
                (x - x0, y - y0), min(values, key=lambda p: abs(p[0] - y))[1] + (255,)
            )
    return out


def materials(images, source):
    if PREFIX + "pot" in images:
        return
    field = pot_field(source)
    tex = Image.new("RGBA", (128, 64))
    for u in range(128):
        theta = math.tau * u / 127
        sample = theta
        if math.cos(theta) + math.sin(theta) < 0:
            sample = (theta + math.pi) % math.tau
        radius = 0.136 + 0.0045 * math.cos(24 * sample)
        dr = -0.0045 * 24 * math.sin(24 * sample)
        normal = unit(
            (
                radius * math.cos(sample) + dr * math.sin(sample),
                radius * math.sin(sample) - dr * math.cos(sample),
                0,
            )
        )
        light = 0.65 + 0.35 * max(0, dot(normal, (0.3, 0.4, 0.8660254)))
        for v in range(64):
            z = POT_TOP * (1 - v / 63)
            x, y = project(
                (CX + radius * math.cos(sample), CY + radius * math.sin(sample), z)
            )
            p = field.getpixel(
                (
                    max(0, min(field.width - 1, round(x - 51))),
                    max(0, min(field.height - 1, round(y - 173))),
                )
            )
            tex.putpixel(
                (u, v), tuple(min(255, round(c / light)) for c in p[:3]) + (255,)
            )
    images[PREFIX + "pot"] = tex
    candidates = [
        source.getpixel((x, y))
        for x in range(62, 66)
        for y in range(160, 177)
        if foliage_pixel(source.getpixel((x, y)))
    ]
    stem = tuple(
        round(sum(p[q] for p in candidates) / len(candidates) / 0.84) for q in range(3)
    )
    for key, rgb in [("inner", (54, 37, 16)), ("soil", (5, 6, 1)), ("stem", stem)]:
        images[PREFIX + key] = Image.new("RGBA", (8, 8), rgb + (255,))


def planter():
    m = Mesh()
    count = 96
    profile = [
        (0, 0),
        (0.126, 0),
        (0.133, 0.010),
        (0.136, POT_TOP - 0.015),
        (0.139, POT_TOP),
        (0.116, POT_TOP),
        (0.113, POT_TOP - 0.018),
        (0.105, 0.025),
        (0, 0.025),
    ]
    rows = []
    for j, (r, z) in enumerate(profile):
        rows.append(
            [(CX, CY, z)]
            if r == 0
            else [
                (
                    CX
                    + (
                        r
                        + (
                            0.0045 * math.cos(24 * i * math.tau / count)
                            if 1 <= j <= 4
                            else 0
                        )
                    )
                    * math.cos(i * math.tau / count),
                    CY
                    + (
                        r
                        + (
                            0.0045 * math.cos(24 * i * math.tau / count)
                            if 1 <= j <= 4
                            else 0
                        )
                    )
                    * math.sin(i * math.tau / count),
                    z,
                )
                for i in range(count)
            ]
        )
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        key = PREFIX + "pot" if 1 <= j <= 4 else PREFIX + "inner"
        for i in range(count):
            n = (i + 1) % count
            uv = [
                (i / count, 1 - profile[j][1] / POT_TOP),
                ((i + 1) / count, 1 - profile[j][1] / POT_TOP),
                ((i + 1) / count, 1 - profile[j + 1][1] / POT_TOP),
                (i / count, 1 - profile[j + 1][1] / POT_TOP),
            ]
            if len(a) == 1:
                tri(m, [a[0], b[n], b[i]], key)
            elif len(b) == 1:
                tri(m, [a[i], a[n], b[0]], key)
            else:
                quad(m, [a[i], a[n], b[n], b[i]], key, uv)
    soil = Mesh()
    soil.frustum(CX, CY, 0.025, 0.100, 0.111, SOIL - 0.025, PREFIX + "soil", 32)
    for ps, key, uv in soil.faces:
        for j in range(1, len(ps) - 1):
            tri(m, [ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    smooth(m, {PREFIX + "pot", PREFIX + "inner", PREFIX + "soil"})
    return m


def pot_observed(mesh, images, source):
    target = PREFIX + "pot_observed"
    crop = (51, 173, 79, 229)
    w, h = crop[2] - crop[0], crop[3] - crop[1]
    if target not in images:
        field = pot_field(source)
        shade = [None] * (w * h)
        depth = [-1e9] * (w * h)
        for fi, (ps, key, uv) in enumerate(mesh.faces):
            n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
            if key != PREFIX + "pot" or dot(n, CAMERA) <= 0:
                continue
            vs = []
            for p, nn in zip(ps, mesh.face_normals[fi]):
                x, y = project(p)
                vs.append(
                    (
                        x - crop[0],
                        y - crop[1],
                        dot(p, CAMERA),
                        0.65 + 0.35 * max(0, dot(nn, (0.3, 0.4, 0.8660254))),
                    )
                )
            a, b, c = vs
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(p[1] for p in vs))),
                min(h, math.ceil(max(p[1] for p in vs)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(p[0] for p in vs))),
                    min(w, math.ceil(max(p[0] for p in vs)) + 1),
                ):
                    u = (
                        (b[1] - c[1]) * (x + 0.5 - c[0])
                        + (c[0] - b[0]) * (y + 0.5 - c[1])
                    ) / den
                    v = (
                        (c[1] - a[1]) * (x + 0.5 - c[0])
                        + (a[0] - c[0]) * (y + 0.5 - c[1])
                    ) / den
                    t = 1 - u - v
                    if min(u, v, t) < -1e-8:
                        continue
                    z = u * a[2] + v * b[2] + t * c[2]
                    q = y * w + x
                    if z > depth[q]:
                        depth[q] = z
                        shade[q] = u * a[3] + v * b[3] + t * c[3]
        from collections import deque

        queue = deque(q for q, n in enumerate(shade) if n is not None)
        while queue:
            q = queue.popleft()
            x, y = q % w, q // w
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                j = yy * w + xx
                if 0 <= xx < w and 0 <= yy < h and shade[j] is None:
                    shade[j] = shade[q]
                    queue.append(j)
        for y in range(h):
            for x in range(w):
                field.putpixel(
                    (x, y),
                    tuple(
                        min(255, round(c / shade[y * w + x]))
                        for c in field.getpixel((x, y))[:3]
                    )
                    + (255,),
                )
        images[target] = field
    for fi, (ps, key, uv) in enumerate(mesh.faces):
        n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if key != PREFIX + "pot" or dot(n, CAMERA) <= 0.06:
            continue
        coords = []
        for p in ps:
            x, y = project(p)
            coords.append(
                (
                    max(0, min(1, (x - crop[0] - 0.5) / (w - 1))),
                    max(0, min(1, (y - crop[1] - 0.5) / (h - 1))),
                )
            )
        mesh.faces[fi] = (ps, target, coords)


def add_segment(mesh, a, b, radius):
    axis = unit(sub(b, a))
    aa = tuple(a[q] - 0.003 * axis[q] for q in range(3))
    bb = tuple(b[q] + 0.003 * axis[q] for q in range(3))
    part = Mesh()
    part.segment(aa, bb, radius, PREFIX + "stem", 6)
    for ps, key, uv in part.faces:
        for j in range(1, len(ps) - 1):
            tri(mesh, [ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])


def stems(mesh, shapes):
    main = [(CX, CY, SOIL - 0.015)] + [
        unproject(x, y, DEPTH - i * 0.015)
        for i, (x, y) in enumerate([(64, 174), (64, 170), (65, 161), (65, 151)])
    ]
    contacts = {
        "root": main[0],
        "main_nodes": main,
        "main_segments": [],
        "branches": [],
    }
    for i, (a, b) in enumerate(zip(main, main[1:])):
        start = len(mesh.faces)
        add_segment(mesh, a, b, 0.0075 - i * 0.0008)
        contacts["main_segments"].append((start, len(mesh.faces)))
    starts = [1, 1, 1, 1, 1, 1, 2]
    middle = [[], [], [(59, 164), (54, 158)], [(60, 171)], [], [], [(65, 167)]]
    for index, shape in enumerate(shapes):
        rows = shape[1]
        attach = main[starts[index]]
        target = rows[0][1]
        start_depth = attach[0] + attach[1]
        end_depth = target[0] + target[1]
        path = [attach]
        for j, (x, y) in enumerate(middle[index]):
            path.append(
                unproject(
                    x,
                    y,
                    start_depth
                    + (end_depth - start_depth) * (j + 1) / (len(middle[index]) + 1),
                )
            )
        path.extend([target, rows[1][1]])
        ranges = []
        for a, b in zip(path, path[1:]):
            start = len(mesh.faces)
            add_segment(mesh, a, b, 0.0065)
            ranges.append((start, len(mesh.faces)))
        contacts["branches"].append(
            {
                "leaf": index,
                "attach_node": starts[index],
                "path": path,
                "segments": ranges,
            }
        )
    smooth(mesh, {PREFIX + "stem"})
    return contacts


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    materials(images, source)
    shapes = [leaf_shape(i) for i in range(len(LEAVES))]
    for i, shape in enumerate(shapes):
        leaf_texture(i, shape, source, images)
    m = planter()
    pot_observed(m, images, source)
    stems(m, shapes)
    for shape in shapes:
        m.add(shape[0])
    return (
        m,
        "Seven source-traced curved finite split leaves with original foliage masks and pale veins, connected stems, opaque soil and an open ribbed brown/gold cylindrical floor planter",
    )
