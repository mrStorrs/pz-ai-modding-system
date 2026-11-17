"""Worn white vending cabinet with original Japanese display and a finite pickup cup."""

import math
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh

NAMES = {"shisan_furniture_3_22", "shisan_furniture_3_23"}
PREFIX = "vending_machine4_"
GROUPS = {"S": ("shisan_furniture_3_22",), "E": ("shisan_furniture_3_23",)}
XL, XR, YF, YB, H = -0.55, 0.5, 0.09, -0.47, 1.86


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def simplify(points, eps):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = math.hypot(dx, dy)
    ds = [
        (
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
            if length
            else math.dist(a, p)
        )
        for p in points[1:-1]
    ]
    i = max(range(len(ds)), key=ds.__getitem__) + 1
    if ds[i - 1] <= eps:
        return [a, b]
    return simplify(points[: i + 1], eps)[:-1] + simplify(points[i:], eps)


def inside(p, poly):
    result = False
    x, y = p
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    poly = list(outer)
    for hole in holes:
        candidates = []
        for i, o in enumerate(poly):
            for j, h in enumerate(hole):
                mid = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
                if not inside(mid, outer) or any(inside(mid, q) for q in holes):
                    continue
                intersects = False
                for ring in [poly] + [list(q) for q in holes]:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (o, h) or b in (o, h):
                            continue
                        if (
                            cross(o, h, a) * cross(o, h, b) < -1e-10
                            and cross(a, b, o) * cross(a, b, h) < -1e-10
                        ):
                            intersects = True
                            break
                    if intersects:
                        break
                if not intersects:
                    candidates.append((math.dist(o, h), i, j))
        if not candidates:
            raise ValueError("No valid membrane hole bridge")
        _, i, j = min(candidates)
        chain = list(hole[j:]) + list(hole[:j]) + [hole[j]]
        poly = poly[: i + 1] + chain + [poly[i]] + poly[i + 1 :]
    active = list(range(len(poly)))
    result = []
    while len(active) > 3:
        for j, b in enumerate(active):
            a, c = active[j - 1], active[(j + 1) % len(active)]
            if cross(poly[a], poly[b], poly[c]) < 1e-9:
                continue
            if any(
                all(
                    cross(poly[x], poly[y], poly[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if poly[q] not in (poly[a], poly[b], poly[c])
            ):
                continue
            result.append((a, b, c))
            del active[j]
            break
        else:
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            poly[active[j - 1]],
                            poly[b],
                            poly[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    break
            else:
                raise ValueError("Cannot triangulate source membrane")
    if len(active) == 3 and abs(cross(*(poly[i] for i in active))) > 1e-9:
        result.append(tuple(active))
    expected = area(list(outer)) + sum(area(list(h)) for h in holes)
    actual = sum(cross(poly[a], poly[b], poly[c]) / 2 for a, b, c in result)
    assert abs(expected - actual) < 1e-5, (expected, actual)
    return poly, result


def orient_point(p, face):
    x, y, z = p
    return p if face == "S" else (y + 0.02, -x - 0.04, z)


def project(p, face):
    x, y, z = orient_point(p, face)
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def canvas_for(art, face):
    values, image = art[GROUPS[face][0]]
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    return canvas


def rounded(x0, x1, z0, z1, r, sides=4):
    points = []
    for x, z, start in (
        (x1 - r, z0 + r, -90),
        (x1 - r, z1 - r, 0),
        (x0 + r, z1 - r, 90),
        (x0 + r, z0 + r, 180),
    ):
        for i in range(sides):
            a = math.radians(start + 90 * i / (sides - 1))
            points.append((x + r * math.cos(a), z + r * math.sin(a)))
    return points


def footprint(poly, face, y=YF):
    return [project((x, y, z), face) for x, z in poly]


def rectangle(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


PARTS = {
    "case": rectangle(XL, XR, 0, H),
    "menu": rectangle(-0.48, 0.235, 0.79, 1.65),
    "header": rectangle(-0.46, 0.43, 1.66, 2.015),
    "poster": rectangle(-0.55, 0.31, 0.465, 0.81),
    "control": rectangle(0.235, 0.485, 0.66, 1.60),
    "return": rectangle(0.345, 0.46, 0.45, 0.57),
    "pickup": rectangle(-0.465, 0.205, 0.16, 0.325),
}


def part_polygon(label, face):
    return [
        (x + (0.025 if label == "header" and face == "E" else 0), z)
        for x, z in PARTS[label]
    ]


def material(images, label, rgb):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def paint(images, label, canvas, roi, gain, exclude=()):
    key = PREFIX + label
    pad = 12 if label.endswith("_pickup") else 8
    bounds = (
        math.floor(min(p[0] for p in roi)) - pad,
        math.floor(min(p[1] for p in roi)) - pad,
        math.ceil(max(p[0] for p in roi)) + pad + 1,
        math.ceil(max(p[1] for p in roi)) + pad + 1,
    )
    if key in images:
        return key, bounds
    mask = Image.new("L", canvas.size)
    d = ImageDraw.Draw(mask)
    d.polygon(roi, fill=255)
    for polygon in exclude:
        exclusion = Image.new("L", canvas.size)
        ImageDraw.Draw(exclusion).polygon(polygon, fill=255)
        if label.endswith("_top"):
            exclusion = exclusion.filter(ImageFilter.MaxFilter(5))
        mask.paste(0, (0, 0), exclusion)
    x0, y0, x1, y1 = bounds
    field = Image.new("RGBA", (x1 - x0, y1 - y0))
    seeds = []
    for y in range(max(0, y0), min(canvas.height, y1)):
        for x in range(max(0, x0), min(canvas.width, x1)):
            if label.endswith("_pickup") and max(canvas.getpixel((x, y))[:3]) > 105:
                continue
            if mask.getpixel((x, y)) and canvas.getpixel((x, y))[3] > 245:
                field.putpixel((x - x0, y - y0), canvas.getpixel((x, y)))
                seeds.append((x - x0, y - y0))
    if not seeds:
        raise ValueError("No own-surface finish seeds: " + label)
    todo = deque(seeds)
    seen = set(seeds)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < field.width and 0 <= q[1] < field.height and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                todo.append(q)
    field = field.point(lambda v: min(255, round(v * gain)))
    field.putalpha(255)
    images[key] = field
    return key, bounds


def assets(images, art, face):
    canvases = {f: canvas_for(art, f) for f in ("S", "E")}
    fields = {}
    frontgain = 1 / (0.79 if face == "S" else 0.755)
    for label in PARTS:
        poly = part_polygon(label, face)
        y = 0.096 if label == "header" else 0.098 if label == "poster" else YF
        roi = footprint(poly, face, y)
        excluded = []
        if label == "case":
            excluded = [
                footprint(part_polygon(k, face), face)
                for k in ("menu", "header", "poster", "control", "return", "pickup")
            ]
        if label in ("menu", "control"):
            excluded = [footprint(PARTS["poster"], face, 0.098)]
        fields[label] = paint(
            images, face + "_" + label, canvases[face], roi, frontgain, excluded
        )
    for side, which, x in (("right", "S", XR), ("left", "E", XL)):
        roi = [
            project(p, which) for p in ((x, YF, 0), (x, YB, 0), (x, YB, H), (x, YF, H))
        ]
        fields[side] = paint(
            images, side, canvases[which], roi, 1 / (0.755 if side == "right" else 0.79)
        )
    top = [
        project(p, face) for p in ((XL, YF, H), (XR, YF, H), (XR, YB, H), (XL, YB, H))
    ]
    fields["top"] = paint(
        images,
        face + "_top",
        canvases[face],
        top,
        1 / (0.65 + 0.35 * 0.8660254),
        [footprint(part_polygon("header", face), face, 0.096)],
    )
    # Hidden metal continues clean observed side paint; the pickup uses only its actual dark interior.
    for label, point, source in (
        ("rear", (107, 176), "S"),
        ("white", (26, 181), "S"),
        ("dark", (45, 202), "S"),
        ("rim", (30, 188), "S"),
    ):
        p = canvases[source].getpixel(point)
        assert p[3] > 245
        material(
            images,
            label,
            (
                tuple(min(255, round(v / 0.79)) for v in p[:3])
                if label == "rim"
                else p[:3]
            ),
        )
    return fields


def painted(mesh, points, label, fields, face):
    key, b = fields[label]
    f = "S" if label == "right" else "E" if label == "left" else face
    x0, y0, x1, y1 = b
    uv = [
        (
            (project(p, f)[0] - x0 - 0.5) / (x1 - x0 - 1),
            (project(p, f)[1] - y0 - 0.5) / (y1 - y0 - 1),
        )
        for p in points
    ]
    mesh.face(points, key, uv)


def front_region(mesh, outer, holes, y, label, fields, face):
    poly, tris = triangulate(outer, [h[::-1] if area(h) > 0 else h for h in holes])
    for ids in tris:
        painted(
            mesh, [(poly[i][0], y, poly[i][1]) for i in ids[::-1]], label, fields, face
        )


def recess(mesh, outer, inner, y0, y1, yback, label, fields, face, pickup=False):
    a = [(x, y0, z) for x, z in outer]
    b = [(x, y1, z) for x, z in inner]
    c = [(x, yback, z) for x, z in inner]
    for i in range(len(a)):
        j = (i + 1) % len(a)
        if pickup:
            mesh.face([a[i], b[i], b[j], a[j]], PREFIX + "rim")
        else:
            painted(mesh, [a[i], b[i], b[j], a[j]], "case", fields, face)
        points = [b[j], b[i], c[i], c[j]]
        if pickup:
            mesh.face(points, PREFIX + "dark")
        else:
            painted(mesh, points, label, fields, face)
    poly, tris = triangulate(inner, [])
    for ids in tris:
        points = [c[i] for i in ids[::-1]]
        if pickup:
            painted(mesh, points, "pickup", fields, face)
        else:
            painted(mesh, points, label, fields, face)


def cabinet(mesh, fields, face):
    pickup = rounded(-0.49, 0.23, 0.135, 0.35, 0.037)
    pickup_in = rounded(-0.465, 0.205, 0.16, 0.325, 0.024)
    menu = rounded(-0.48, 0.235, 0.79, 1.65, 0.055)
    menu_in = rounded(-0.463, 0.218, 0.807, 1.633, 0.038)
    front_region(mesh, PARTS["case"], [pickup, menu], YF, "case", fields, face)
    # Complete finite walls surround the real front recesses.
    painted(
        mesh,
        [(XR, YF, 0), (XR, YB, 0), (XR, YB, H), (XR, YF, H)][::-1],
        "right",
        fields,
        face,
    )
    painted(
        mesh,
        [(XL, YB, 0), (XL, YF, 0), (XL, YF, H), (XL, YB, H)][::-1],
        "left",
        fields,
        face,
    )
    painted(
        mesh,
        [(XL, YF, H), (XR, YF, H), (XR, YB, H), (XL, YB, H)][::-1],
        "top",
        fields,
        face,
    )
    mesh.face(
        [(XL, YB, 0), (XR, YB, 0), (XR, YF, 0), (XL, YF, 0)][::-1], PREFIX + "rear"
    )
    mesh.face(
        [(XR, YB, 0), (XL, YB, 0), (XL, YB, H), (XR, YB, H)][::-1], PREFIX + "rear"
    )
    recess(mesh, pickup, pickup_in, YF, 0.102, -0.045, "case", fields, face, True)
    recess(mesh, menu, menu_in, YF, 0.093, 0.074, "menu", fields, face)


def slab(mesh, x0, x1, z0, z1, yback, yfront, label, fields, face):
    front = [(x0, yfront, z0), (x0, yfront, z1), (x1, yfront, z1), (x1, yfront, z0)]
    back = [(x, yback, z) for x, y, z in front]
    painted(mesh, front, label, fields, face)
    mesh.face(back[::-1], PREFIX + "white")
    for i in range(4):
        j = (i + 1) % 4
        (
            painted(mesh, [front[j], front[i], back[i], back[j]], label, fields, face)
            if label == "control"
            else mesh.face([front[j], front[i], back[i], back[j]], PREFIX + "white")
        )


def module(mesh, x0, x1, z0, z1, yback, yrim, yinside, label, fields, face):
    outer = rounded(x0, x1, z0, z1, 0.006, 3)
    inner = rounded(x0 + 0.008, x1 - 0.008, z0 + 0.008, z1 - 0.008, 0.003, 3)
    front_region(mesh, outer, [inner], yrim, label, fields, face)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        x, z = outer[i]
        xx, zz = outer[j]
        painted(
            mesh,
            [(x, yrim, z), (xx, yrim, zz), (xx, yback, zz), (x, yback, z)],
            label,
            fields,
            face,
        )
    poly, tris = triangulate(outer, [])
    for ids in tris:
        mesh.face([(poly[i][0], yback, poly[i][1]) for i in ids], PREFIX + "white")
    # Recessed device face and its walls belong to the same closed fixture.
    for i in range(len(inner)):
        j = (i + 1) % len(inner)
        x, z = inner[i]
        xx, zz = inner[j]
        painted(
            mesh,
            [(xx, yrim, zz), (x, yrim, z), (x, yinside, z), (xx, yinside, zz)],
            label,
            fields,
            face,
        )
    front_region(mesh, inner, [], yinside, label, fields, face)


def controls(mesh, fields, face):
    slab(mesh, 0.235, 0.485, 0.66, 1.60, 0.087, 0.092, "control", fields, face)
    module(mesh, 0.29, 0.455, 1.25, 1.405, 0.091, 0.104, 0.096, "control", fields, face)
    module(
        mesh, 0.315, 0.415, 1.125, 1.205, 0.091, 0.100, 0.094, "control", fields, face
    )
    module(mesh, 0.345, 0.46, 0.45, 0.57, 0.087, 0.096, 0.092, "return", fields, face)
    for row in range(4):
        for col in range(4):
            x0 = 0.253 + col * 0.053
            z0 = 0.683 + row * 0.073
            x1 = x0 + 0.039
            if z0 < 0.81:
                x0 = max(x0, 0.312)
            if x0 < x1:
                slab(
                    mesh, x0, x1, z0, z0 + 0.054, 0.091, 0.096, "control", fields, face
                )
    for x in (0.285, 0.415):
        start = len(mesh.faces)
        mesh.segment((x, 0.091, 1.06), (x, 0.099, 1.06), 0.013, PREFIX + "white", 12)
        for i in range(start, len(mesh.faces)):
            points, mat, uv = mesh.faces[i]
            key, b = fields["control"]
            f = face
            x0, y0, x1, y1 = b
            mesh.faces[i] = (
                points,
                key,
                [
                    (
                        (project(p, f)[0] - x0 - 0.5) / (x1 - x0 - 1),
                        (project(p, f)[1] - y0 - 0.5) / (y1 - y0 - 1),
                    )
                    for p in points
                ],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Vending Machine4 requires both original facings")
    face = props["Facing"]
    fields = assets(images, source_art, face)
    m = Mesh()
    cabinet(m, fields, face)
    controls(m, fields, face)
    shift = 0.025 if face == "E" else 0
    slab(
        m,
        -0.46 + shift,
        0.43 + shift,
        1.66,
        2.015,
        0.085,
        0.096,
        "header",
        fields,
        face,
    )
    slab(m, -0.55, 0.31, 0.465, 0.81, 0.089, 0.098, "poster", fields, face)
    m.smooth({PREFIX + "rim"})
    # Every fixture rear embeds in the observed front wall; the actual cabinet base is the floor support.
    if face == "E":
        m = m.transformed(270, dx=0.02, dy=-0.04)
    out = Mesh()
    for fi, (points, mat, uv) in enumerate(m.faces):
        for i in range(1, len(points) - 1):
            ids = (0, i, i + 1)
            normals = m.face_normals.get(fi)
            out.face(
                [points[j] for j in ids],
                mat,
                [uv[j] for j in ids],
                [normals[j] for j in ids] if normals else None,
            )
    return (
        out,
        "Worn white Japanese vending cabinet with original selection/header/poster graphics, recessed product panel, finite payment and keypad fixtures, true deep rounded pickup cup and grounded cabinet base; known opposite side finishes preserved",
    )
