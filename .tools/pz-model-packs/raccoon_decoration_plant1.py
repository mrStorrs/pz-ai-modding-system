"""Source-traced finite variegated foliage, pale pot and four-legged dark stand."""

import math
from pathlib import Path

if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path.cwd() / ".tools/pz-model-packs"))
from PIL import Image, ImageFilter
from model_geometry import Mesh

NAME = "shisan_livingroom_22"
PREFIX = "decoration_plant1_"
CAMERA = (0.612372, 0.612372, 0.5)
ANCHOR = (0.0234375, -0.0234375)
# Each traced centerline has measured half-widths and its own depth/pose.
LEAVES = [
    (
        -0.1,
        [
            (45, 84, 0.4),
            (48, 66, 5),
            (47, 45, 7),
            (48, 27, 8),
            (50, 12, 5),
            (52, 1.7, 0.08),
        ],
    ),
    (-0.38, [(46, 85, 0.4), (53, 62, 5), (57, 43, 6), (59, 29, 5), (57, 20, 0.08)]),
    (
        -0.55,
        [
            (43, 80, 0.4),
            (38, 57, 3),
            (32, 37, 5),
            (24, 25, 5),
            (16, 19, 4),
            (9, 20, 0.08),
        ],
    ),
    (
        0.45,
        [
            (45, 91, 0.4),
            (40, 65, 3),
            (35, 47, 6),
            (29, 34, 7),
            (20, 28, 5),
            (9, 25, 0.08),
        ],
    ),
    (
        0.6,
        [
            (43, 97, 0.4),
            (34, 77, 2.5),
            (27, 56, 4),
            (21, 44, 6),
            (13, 43, 5),
            (5, 47, 3),
            (2, 50.5, 0.08),
        ],
    ),
    (
        0.35,
        [
            (44, 99, 0.4),
            (36, 83, 2),
            (29, 69, 4),
            (21, 61, 5),
            (13, 61, 4),
            (6, 65, 0.08),
        ],
    ),
    (
        0.3,
        [
            (45, 83, 0.4),
            (48, 65, 3),
            (54, 54, 6),
            (62, 45, 7),
            (69, 37, 4),
            (73, 34, 0.08),
        ],
    ),
    (
        -0.6,
        [
            (46, 92, 0.4),
            (52, 72, 3),
            (60, 57, 6),
            (69, 50, 6),
            (77, 51, 4),
            (85, 56, 0.08),
        ],
    ),
    (
        0.55,
        [
            (47, 90, 0.4),
            (49, 68, 2),
            (54, 56, 4),
            (62, 55, 4),
            (69, 58, 3),
            (74, 61, 0.08),
        ],
    ),
    (
        0.7,
        [
            (46, 95, 0.4),
            (51, 77, 3),
            (60, 67, 6),
            (68, 68, 7),
            (76, 75, 5),
            (80, 88, 0.08),
        ],
    ),
    (
        -0.5,
        [
            (46, 93, 0.4),
            (56, 70, 4),
            (66, 63, 6),
            (75, 67, 6),
            (83, 77, 4),
            (88.5, 87, 0.08),
        ],
    ),
    (
        -0.65,
        [
            (46, 104, 0.4),
            (55, 94, 3),
            (64, 88, 5),
            (74, 91, 5),
            (81, 100, 3),
            (84, 108, 0.08),
        ],
    ),
    (0.4, [(45, 105, 0.4), (54, 98, 3), (63, 97, 4), (70, 104, 3), (76, 117, 0.08)]),
    (
        0.2,
        [
            (45, 101, 0.4),
            (45, 94, 3),
            (49, 94, 5),
            (54, 102, 6),
            (56, 111, 4),
            (55, 119, 0.08),
        ],
    ),
    (0.3, [(44, 100, 0.4), (36, 87, 2), (30, 81, 4), (27, 75, 0.08)]),
    (0.5, [(44, 100, 0.4), (37, 92, 3), (31, 96, 5), (25, 104, 3), (22, 111, 0.08)]),
    (-0.2, [(44, 99, 0.4), (36, 90, 2), (29, 86, 3), (24, 86, 2), (20, 88, 0.08)]),
    (-0.45, [(46, 100, 0.4), (54, 90, 2), (62, 82, 4), (69, 82, 4), (76, 88, 0.08)]),
    (-0.35, [(45, 104, 0.3), (41, 94, 3), (39, 85, 4), (41, 76, 0.08)]),
    (-0.42, [(46, 105, 0.3), (51, 96, 3), (55, 87, 4), (59, 80, 0.08)]),
]


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


def unit(v):
    length = math.sqrt(sum(q * q for q in v))
    return tuple(q / length for q in v)


def unproject(x, y, depth):
    difference = (x - 47) / 64
    return (
        (depth + difference) / 2,
        (depth - difference) / 2,
        (224 + 32 * depth - y - 75) / 78.383666,
    )


def sample_curve(nodes):
    out = []
    for i in range(len(nodes) - 1):
        a, b, c, d = (
            nodes[max(0, i - 1)],
            nodes[i],
            nodes[i + 1],
            nodes[min(len(nodes) - 1, i + 2)],
        )
        count = max(1, math.ceil(math.dist(b[:2], c[:2]) / 5))
        for t in [j / count for j in range(count)]:
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[j])
                        + (-a[j] + c[j]) * t
                        + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                        + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                    )
                    for j in range(3)
                )
            )
    out.append(nodes[-1])
    return [(x, y, max(0.06, w)) for x, y, w in out]


def leaf_shape(index, source):
    depth, nodes = LEAVES[index]
    curve = sample_curve(nodes)
    top = []
    screen = []
    for j, (x, y, width) in enumerate(curve):
        a, b = curve[max(0, j - 1)], curve[min(len(curve) - 1, j + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        length = math.hypot(tx, ty)
        px, py = -ty / length, tx / length
        left = right = width
        if width > 0.8:
            samples = []
            for step in range(math.ceil(width * 10) + 1):
                shift = -width * 1.25 + step * 0.25
                xx = round(x + shift * px)
                yy = round(y + shift * py)
                if 0 <= xx < source.width and 0 <= yy < source.height:
                    r, g, b, alpha = source.getpixel((xx, yy))
                    valid = alpha >= 128 and g > r * 1.04 and g > b * 1.05
                else:
                    valid = False
                samples.append((shift, valid))
            groups = []
            current = []
            for shift, valid in samples:
                if valid:
                    current.append(shift)
                elif current:
                    groups.append(current)
                    current = []
            if current:
                groups.append(current)
            if groups:
                chosen = min(
                    groups,
                    key=lambda group: (
                        0
                        if group[0] <= 0 <= group[-1]
                        else min(abs(group[0]), abs(group[-1]))
                    ),
                )
                if min(abs(q) for q in chosen) < width * 0.8:
                    shift = (
                        0
                        if chosen[0] <= 0 <= chosen[-1]
                        else (chosen[0] + chosen[-1]) / 2
                    )
                    x += shift * px
                    y += shift * py
                    left = max(0.06, -chosen[0] + shift + 0.10)
                    right = max(0.06, chosen[-1] - shift + 0.10)
        fraction = j / (len(curve) - 1)
        center_depth = -0.045 + (depth + 0.045) * math.sin(fraction * math.pi / 2)
        row = []
        projections = []
        for across in (-1, 0, 1):
            extent = left if across < 0 else right
            xx = x + across * extent * px
            yy = y + across * extent * py
            dd = (
                center_depth
                + across * extent * 0.026 * math.sin(index * 1.7 + 0.8)
                + (0.020 if across == 0 else 0)
            )
            row.append(unproject(xx, yy, dd))
            projections.append((xx, yy, dd))
        top.append(row)
        screen.append(projections)
    mesh = Mesh()
    under = []
    for j, row in enumerate(top):
        tangent = sub(top[min(len(top) - 1, j + 1)][1], top[max(0, j - 1)][1])
        across = sub(row[-1], row[0])
        normal = unit(cross(tangent, across))
        if sum(a * b for a, b in zip(normal, CAMERA)) < 0:
            normal = tuple(-v for v in normal)
        under.append([tuple(p[q] - 0.003 * normal[q] for q in range(3)) for p in row])
    top_faces = []
    for j in range(len(top) - 1):
        for k in range(2):
            ids = [(j, k), (j + 1, k), (j + 1, k + 1), (j, k + 1)]
            ps = [top[a][b] for a, b in ids]
            normal = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
            if sum(a * b for a, b in zip(normal, CAMERA)) < 0:
                ids.reverse()
            uv = [(b / 2, a / (len(top) - 1)) for a, b in ids]
            mesh.face([top[a][b] for a, b in ids], PREFIX + "leaf" + str(index), uv)
            mesh.face(
                [under[a][b] for a, b in ids[::-1]],
                PREFIX + "under" + str(index),
                uv[::-1],
            )
            top_faces.append(ids)
    edges = {}
    for ids in top_faces:
        for a, b in zip(ids, ids[1:] + ids[:1]):
            key = tuple(sorted((a, b)))
            edges.setdefault(key, []).append((a, b))
    for pairs in edges.values():
        if len(pairs) != 1:
            continue
        a, b = pairs[0]
        mesh.face(
            [top[b[0]][b[1]], top[a[0]][a[1]], under[a[0]][a[1]], under[b[0]][b[1]]],
            PREFIX + "under" + str(index),
        )
    return mesh, curve, screen


def texture_leaves(images, source, shapes):
    owner = [[-1] * source.width for _ in range(source.height)]
    depthbuffer = [[-1e9] * source.width for _ in range(source.height)]
    for index, (mesh, curve, screen) in enumerate(shapes):
        for j in range(len(screen) - 1):
            for k in range(2):
                quad = [
                    screen[j][k],
                    screen[j + 1][k],
                    screen[j + 1][k + 1],
                    screen[j][k + 1],
                ]
                for a, b, c in (
                    (quad[0], quad[1], quad[2]),
                    (quad[0], quad[2], quad[3]),
                ):
                    den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                    if abs(den) < 1e-8:
                        continue
                    for yy in range(
                        max(0, math.floor(min(a[1], b[1], c[1]))),
                        min(source.height, math.ceil(max(a[1], b[1], c[1])) + 1),
                    ):
                        for xx in range(
                            max(0, math.floor(min(a[0], b[0], c[0]))),
                            min(source.width, math.ceil(max(a[0], b[0], c[0])) + 1),
                        ):
                            u = (
                                (b[1] - c[1]) * (xx + 0.5 - c[0])
                                + (c[0] - b[0]) * (yy + 0.5 - c[1])
                            ) / den
                            v = (
                                (c[1] - a[1]) * (xx + 0.5 - c[0])
                                + (a[0] - c[0]) * (yy + 0.5 - c[1])
                            ) / den
                            w = 1 - u - v
                            if min(u, v, w) < 0:
                                continue
                            dd = u * a[2] + v * b[2] + w * c[2]
                            if dd > depthbuffer[yy][xx]:
                                depthbuffer[yy][xx] = dd
                                owner[yy][xx] = index
    if PREFIX + "leaf0" in images:
        return owner
    for index, (mesh, curve, screen) in enumerate(shapes):
        length = sum(math.dist(a[:2], b[:2]) for a, b in zip(curve, curve[1:]))
        height = 128 if length > 65 else 64
        width = 16
        pixels = {}
        observed = []
        for yy in range(height):
            f = yy / (height - 1) * (len(screen) - 1)
            j = min(len(screen) - 2, int(f))
            t = f - j
            for xx in range(width):
                u = xx / (width - 1)
                side = 0 if u < 0.5 else 1
                v = u * 2 - side
                a = tuple(
                    screen[j][side][q] * (1 - v) + screen[j][side + 1][q] * v
                    for q in range(3)
                )
                b = tuple(
                    screen[j + 1][side][q] * (1 - v) + screen[j + 1][side + 1][q] * v
                    for q in range(3)
                )
                x = round(a[0] * (1 - t) + b[0] * t)
                y = round(a[1] * (1 - t) + b[1] * t)
                if (
                    not (0 <= x < source.width and 0 <= y < source.height)
                    or owner[y][x] != index
                ):
                    continue
                r, g, b, alpha = source.getpixel((x, y))
                if alpha < 160 or g < r * 1.06 or g < b * 1.10:
                    continue
                rgb = tuple(min(255, round(c * 1.10)) for c in (r, g, b))
                pixels[xx, yy] = rgb
                observed.append(rgb)
        fallback = (
            tuple(round(sum(c[q] for c in observed) / len(observed)) for q in range(3))
            if observed
            else (68, 94, 35)
        )
        texture = Image.new("RGBA", (width, height))
        columns = {xx: [y for x, y in pixels if x == xx] for xx in range(width)}
        for yy in range(height):
            for xx in range(width):
                candidates = columns[xx]
                rgb = (
                    pixels[xx, min(candidates, key=lambda y: abs(y - yy))]
                    if candidates
                    else fallback
                )
                texture.putpixel((xx, yy), rgb + (255,))
        texture = texture.filter(ImageFilter.GaussianBlur(0.70))
        images[PREFIX + "leaf" + str(index)] = texture
        images[PREFIX + "under" + str(index)] = Image.blend(
            texture, Image.new("RGBA", texture.size, fallback + (255,)), 0.65
        )
    return owner


def lathe(mesh, x, y, profile, key, sides=32):
    rows = [
        (
            [
                (
                    x + r * math.cos(i * math.tau / sides),
                    y + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            if r
            else [(x, y, z)]
        )
        for r, z in profile
    ]
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            n = (i + 1) % sides
            if len(a) == 1:
                mesh.face([a[0], b[n], b[i]], key)
            elif len(b) == 1:
                mesh.face([a[i], a[n], b[0]], key)
            else:
                mesh.face(
                    [a[i], a[n], b[n], b[i]],
                    key,
                    [
                        (i / sides, 0),
                        ((i + 1) / sides, 0),
                        ((i + 1) / sides, 1),
                        (i / sides, 1),
                    ],
                )


def finishes(images, source):
    if PREFIX + "pot" in images:
        return
    for key, box in [
        ("pot", (50, 125, 56, 134)),
        ("soil", (42, 108, 45, 110)),
        ("stem", (45, 100, 46, 101)),
        ("stand", (44, 146, 45, 151)),
    ]:
        patch = source.crop(box).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 235:
            raise ValueError("Source finish crossed alpha boundary: " + key)
        patch.putalpha(255)
        images[PREFIX + key] = patch.resize((12, 12), Image.Resampling.BILINEAR)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    finishes(images, image)
    pot = PREFIX + "pot"
    soil = PREFIX + "soil"
    stem = PREFIX + "stem"
    stand = PREFIX + "stand"
    m = Mesh()
    cx, cy = ANCHOR
    lathe(
        m,
        cx,
        cy,
        [
            (r * 0.95, z)
            for r, z in [
                (0, 0.200),
                (0.122, 0.200),
                (0.130, 0.208),
                (0.133, 0.225),
                (0.135, 0.500),
                (0.137, 0.515),
                (0.133, 0.521),
                (0.123, 0.521),
                (0.120, 0.507),
                (0.115, 0.235),
                (0, 0.235),
            ]
        ],
        pot,
    )
    m.frustum(cx, cy, 0.235, 0.1085, 0.1135, 0.265, soil, 32)
    for angle in (72, 162, 252, 342):
        a = math.radians(angle)
        x = cx + 0.134 * math.cos(a)
        y = cy + 0.134 * math.sin(a)
        m.segment((x, y, 0), (x, y, 0.540), 0.0105, stand, 6)
    m.torus(cx, cy, 0.201, 0.137, 0.006, stand, 24, 4)
    for angle in (72, 162):
        a = math.radians(angle)
        dx = 0.130 * math.cos(a)
        dy = 0.130 * math.sin(a)
        m.segment((cx - dx, cy - dy, 0.199), (cx + dx, cy + dy, 0.199), 0.005, stand, 6)
    mains = []
    for positions in [
        [(45, 109), (43, 92), (39, 73), (35, 54)],
        [(46, 109), (46, 90), (44, 73), (42, 54)],
        [(47, 109), (49, 91), (50, 74), (51, 54)],
        [(44, 109), (40, 94), (36, 80), (29, 59)],
    ]:
        path = [
            unproject(x, y, -0.045 - i * 0.025) for i, (x, y) in enumerate(positions)
        ]
        path[0] = (path[0][0], path[0][1], 0.489)
        mains.extend(path)
        for i, (a, b) in enumerate(zip(path, path[1:])):
            m.segment(a, b, 0.008 - i * 0.0015, stem, 6)
    shapes = [leaf_shape(i, image) for i in range(len(LEAVES))]
    owners = texture_leaves(images, image, shapes)
    petioles = set()
    for index, (mesh, curve, screen) in enumerate(shapes):
        first = screen[0][1]
        target = unproject(first[0], first[1], first[2])
        attach = min(mains, key=lambda p: math.dist(p, target))
        key = tuple(sorted((attach, target)))
        if key not in petioles:
            m.segment(attach, target, 0.005, stem, 6)
            petioles.add(key)
        m.add(mesh)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    out.smooth(set(images))
    for i, (ps, key, uv) in enumerate(out.faces):
        normal = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if any(sum(a * b for a, b in zip(normal, n)) <= 0 for n in out.face_normals[i]):
            out.face_normals[i] = [normal] * 3
    photo = PREFIX + "observed_front"
    if photo not in images:
        from collections import deque

        sampled = Image.new("RGBA", image.size)
        queue = deque()
        known = set()
        for yy in range(image.height):
            for xx in range(image.width):
                r, g, b, a = image.getpixel((xx, yy))
                if a >= 128 and g > r * 1.04 and g > b * 1.05:
                    sampled.putpixel(
                        (xx, yy),
                        tuple(min(255, round(c * 1.10)) for c in (r, g, b)) + (255,),
                    )
                    queue.append((xx, yy))
                    known.add((xx, yy))
        while queue:
            x, y = queue.popleft()
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= xx < image.width
                    and 0 <= yy < image.height
                    and (xx, yy) not in known
                ):
                    known.add((xx, yy))
                    sampled.putpixel((xx, yy), sampled.getpixel((x, y)))
                    queue.append((xx, yy))
        images[photo] = sampled
    for i, (ps, key, uv) in enumerate(out.faces):
        if not key.startswith(PREFIX + "leaf"):
            continue
        leaf = int(key[len(PREFIX + "leaf") :])
        coords = []
        for x, y, z in ps:
            coords.append(
                (
                    64 * (x - y) + 64 - values[4],
                    224 + 32 * (x + y) - 78.383666 * z - values[5],
                )
            )
        xx = round(sum(p[0] for p in coords) / 3)
        yy = round(sum(p[1] for p in coords) / 3)
        if 0 <= xx < image.width and 0 <= yy < image.height and owners[yy][xx] == leaf:
            out.faces[i] = (
                ps,
                photo,
                [
                    (
                        max(0, min(1, x / (image.width - 1))),
                        max(0, min(1, y / (image.height - 1))),
                    )
                    for x, y in coords
                ],
            )
    pot_photo = PREFIX + "pot_observed"
    crop = (37, 103, 64, 140)
    if pot_photo not in images:
        sampled = Image.new("RGBA", (crop[2] - crop[0], crop[3] - crop[1]))
        rows = {}
        for yy in range(crop[1], crop[3]):
            row = []
            for xx in range(crop[0], crop[2]):
                r, g, b, a = image.getpixel((xx, yy))
                if (
                    a >= 230
                    and min(r, g, b) > 80
                    and abs(r - g) < 12
                    and g - b < 18
                    and r - b < 22
                ):
                    row.append((xx, (r, g, b)))
            if row:
                rows[yy] = row
        for yy in range(crop[1], crop[3]):
            row = rows[min(rows, key=lambda y: abs(y - yy))]
            for xx in range(crop[0], crop[2]):
                left = max(
                    (p for p in row if p[0] <= xx), default=row[0], key=lambda p: p[0]
                )
                right = min(
                    (p for p in row if p[0] >= xx), default=row[-1], key=lambda p: p[0]
                )
                t = (xx - left[0]) / (right[0] - left[0]) if right[0] != left[0] else 0
                rgb = tuple(
                    min(255, round((left[1][q] * (1 - t) + right[1][q] * t) * 1.10))
                    for q in range(3)
                )
                sampled.putpixel((xx - crop[0], yy - crop[1]), rgb + (255,))
        images[pot_photo] = sampled
    for i, (ps, key, uv) in enumerate(out.faces):
        if key != pot:
            continue
        normal = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
        if (
            abs(normal[2]) > 0.5
            or sum(a * b for a, b in zip(normal, CAMERA)) < 0.2
            or normal[0] + normal[1] < 0.1
        ):
            continue
        coords = []
        for x, y, z in ps:
            coords.append(
                (
                    (64 * (x - y) + 64 - values[4] - crop[0]) / (crop[2] - crop[0] - 1),
                    (224 + 32 * (x + y) - 78.383666 * z - values[5] - crop[1])
                    / (crop[3] - crop[1] - 1),
                )
            )
        if all(0 <= v <= 1 for p in coords for v in p):
            out.faces[i] = (ps, pot_photo, coords)
    return (
        out,
        "Variegated broad arched green foliage with finite curved blades and stems, pale cylindrical open pot, soil and four-legged dark stand",
    )


if __name__ == "__main__":
    from review_family import review

    root = Path(__file__).resolve().parent
    workspace = Path.cwd()
    review(
        Path(__file__).resolve(),
        [NAME],
        root / "review-final",
        workspace / ".runtime/begonia-model-quality/worktrees/cjsRaccoonCity3DModels",
        workspace / "mods" / "cjsRaccoonCity3DModels",
    )
