"""Supported wood planter with a finite climbing trellis and flowering vine."""

import hashlib
import math

from PIL import Image
from authored_models import project_front
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = ("HavenFall-f_wallvines-02_74", "HavenFall-f_wallvines-02_75")
VALUES = {
    NAMES[0]: (928, 133, 77, 110, 13, 127, 128, 256),
    NAMES[1]: (825, 231, 77, 110, 40, 127, 128, 256),
}
HASHES = {
    NAMES[0]: "a90721bcf64a9b537c433029305e07e01c68baf5b6e9ada2283d7afe2f992c72",
    NAMES[1]: "2ae16dce2b650e895886b531d08ccb53fccc31fdcf6c7d5f5176c09e56dfc4d1",
}
PROPERTIES = {
    NAMES[0]: {
        "BlocksPlacement": "",
        "CustomName": "case",
        "Facing": "E",
        "GroupName": "ESHF_flower bad06",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "20",
    },
    NAMES[1]: {
        "BlocksPlacement": "",
        "CustomName": "case",
        "Facing": "S",
        "GroupName": "ESHF_flower bad06",
        "IsLow": "",
        "IsMoveAble": "",
        "PickUpWeight": "20",
        "solidtrans": "",
    },
}
PREFIX = "havenfall_f_wallvines02_74_"
CAMERA_N = (1 / math.sqrt(3),) * 3


def _mat(images, key, rgb):
    name = PREFIX + key
    images.setdefault(name, Image.new("RGBA", (8, 8), tuple(rgb) + (255,)))
    return name


def _source_point(u, v, depth_sum):
    a = (u - 64) / 64
    x = (a + depth_sum) / 2
    y = (depth_sum - a) / 2
    z = (224 + 32 * depth_sum - v) / 78.383666
    return x, y, z


def _joined_segment(mesh, start, end, radius, material, sides=6, overlap=0.003):
    axis = tuple(end[k] - start[k] for k in range(3))
    length = math.sqrt(sum(value * value for value in axis))
    direction = tuple(value / length for value in axis)
    a = tuple(start[k] - overlap * direction[k] for k in range(3))
    b = tuple(end[k] + overlap * direction[k] for k in range(3))
    mesh.segment(a, b, radius, material, sides)


def _leaf(mesh, points, width, material, depth_splay=0.55):
    adjusted = []
    for index, (u, v, depth) in enumerate(points):
        if index and v >= 210:
            depth = max(depth, 0.35)
        elif index and v >= 205:
            depth = max(depth, 0.20)
        if index == 0:
            angle = len(mesh.faces) * 2.399963229728653
            u += 0.18 * math.cos(angle)
            v += 0.18 * math.sin(angle)
            depth += 0.001
        adjusted.append((u, v, depth))
    centers = [_source_point(*point) for point in adjusted]
    shape = (0.07, 0.64, 1.0, 0.66, 0.06)
    rows = []
    sides = 5
    for index, fullness in enumerate(shape):
        t = index / (len(shape) - 1) * (len(centers) - 1)
        lo = int(t)
        hi = min(len(centers) - 1, lo + 1)
        f = t - lo
        center = tuple(centers[lo][k] * (1 - f) + centers[hi][k] * f for k in range(3))
        before, after = centers[max(0, lo - 1)], centers[min(len(centers) - 1, hi + 1)]
        axis = tuple(after[k] - before[k] for k in range(3))
        length = math.sqrt(sum(value * value for value in axis))
        axis = tuple(value / length for value in axis)
        across = (
            axis[1] * CAMERA_N[2] - axis[2] * CAMERA_N[1],
            axis[2] * CAMERA_N[0] - axis[0] * CAMERA_N[2],
            axis[0] * CAMERA_N[1] - axis[1] * CAMERA_N[0],
        )
        norm = math.sqrt(sum(value * value for value in across))
        across = tuple(value / norm for value in across)
        across = tuple(
            (across[k] + depth_splay * CAMERA_N[k]) / math.sqrt(1 + depth_splay**2)
            for k in range(3)
        )
        thick = (
            axis[1] * across[2] - axis[2] * across[1],
            axis[2] * across[0] - axis[0] * across[2],
            axis[0] * across[1] - axis[1] * across[0],
        )
        row = []
        for j in range(sides):
            phi = j * math.tau / sides
            row.append(
                tuple(
                    center[k]
                    + width * 1.18 * fullness * across[k] * math.cos(phi) / 2
                    + 0.010 * thick[k] * math.sin(phi) / 2
                    for k in range(3)
                )
            )
        rows.append(row)
    mesh.face(list(reversed(rows[0])), material)
    mesh.face(rows[-1], material)
    for low, high in zip(rows, rows[1:]):
        for j in range(sides):
            nxt = (j + 1) % sides
            mesh.face([low[j], low[nxt], high[nxt], high[j]], material)


def _planter(mesh, wood, darkwood, soil):
    cx, cy = 0.0, -0.20
    x0, x1, y0, y1 = cx - 0.395, cx + 0.395, cy - 0.20, cy + 0.20
    thickness = 0.045
    ix0, ix1, iy0, iy1 = x0 + thickness, x1 - thickness, y0 + thickness, y1 - thickness
    zbase, zfloor, ztop = 0.11, 0.155, 0.40
    shell = Mesh()
    outer = (
        ((x0, y0), (x1, y0)),
        ((x1, y1), (x0, y1)),
        ((x0, y1), (x0, y0)),
        ((x1, y0), (x1, y1)),
    )
    bands = (zbase, 0.20, 0.21, 0.29, 0.30, ztop)
    for row, material in enumerate((wood, darkwood, wood, darkwood, wood)):
        for (ax, ay), (bx, by) in outer:
            shell.face(
                [
                    (ax, ay, bands[row]),
                    (bx, by, bands[row]),
                    (bx, by, bands[row + 1]),
                    (ax, ay, bands[row + 1]),
                ],
                material,
            )
    shell.face(
        [(x0, y1, zbase), (x1, y1, zbase), (x1, y0, zbase), (x0, y0, zbase)], darkwood
    )
    shell.face(
        [
            (ix0, iy0, zfloor),
            (ix1, iy0, zfloor),
            (ix1, iy1, zfloor),
            (ix0, iy1, zfloor),
        ],
        darkwood,
    )
    for face in (
        [(ix0, iy0, zfloor), (ix0, iy0, ztop), (ix1, iy0, ztop), (ix1, iy0, zfloor)],
        [(ix1, iy1, zfloor), (ix1, iy1, ztop), (ix0, iy1, ztop), (ix0, iy1, zfloor)],
        [(ix0, iy1, zfloor), (ix0, iy1, ztop), (ix0, iy0, ztop), (ix0, iy0, zfloor)],
        [(ix1, iy0, zfloor), (ix1, iy0, ztop), (ix1, iy1, ztop), (ix1, iy1, zfloor)],
    ):
        shell.face(face, darkwood)
    for face in (
        [(x0, y0, ztop), (x1, y0, ztop), (ix1, iy0, ztop), (ix0, iy0, ztop)],
        [(x1, y1, ztop), (x0, y1, ztop), (ix0, iy1, ztop), (ix1, iy1, ztop)],
        [(x1, y0, ztop), (x1, y1, ztop), (ix1, iy1, ztop), (ix1, iy0, ztop)],
        [(x0, y1, ztop), (x0, y0, ztop), (ix0, iy0, ztop), (ix0, iy1, ztop)],
    ):
        shell.face(face, wood)
    mesh.add(shell)

    for x in (x0 + 0.075, x1 - 0.075):
        for y in (y0 + 0.055, y1 - 0.055):
            foot = Mesh()
            foot.box(
                x - 0.032, x + 0.032, y - 0.032, y + 0.032, 0.0, zbase + 0.025, darkwood
            )
            mesh.add(foot)
    fill = Mesh()
    fill.box(ix0, ix1, iy0, iy1, zfloor - 0.001, ztop - 0.014, soil)
    mesh.add(fill)


def _trellis(mesh, wood):
    center_x, y = 0.0, -0.25
    x0, x1 = center_x - 0.386, center_x + 0.386
    for z0, z1 in ((0.65, 0.67), (0.90, 0.92)):
        rail = Mesh()
        rail.box(x0, x1, y - 0.012, y + 0.012, z0, z1, wood)
        mesh.add(rail)
    for i in range(6):
        x = x0 + (x1 - x0) * i / 5
        _joined_segment(mesh, (x, y, 0.32), (x, y, 0.95), 0.0065, wood, 5)


def _plant(mesh, images):
    dark = _mat(images, "leaf_dark", (65, 76, 28))
    mid = _mat(images, "leaf_mid", (112, 132, 59))
    light = _mat(images, "leaf_light", (166, 173, 104))
    stems = _mat(images, "stems", (86, 79, 48))
    leaves = (
        (((75, 187, -0.20), (65, 180, -0.22), (55, 174, -0.25)), 0.075, 1),
        (((75, 184, -0.20), (84, 177, -0.17), (96, 170, -0.12)), 0.085, 2),
        (((72, 184, -0.20), (61, 179, -0.24), (49, 176, -0.29)), 0.078, 1),
        (((78, 183, -0.18), (89, 181, -0.13), (103, 178, -0.08)), 0.086, 2),
        (((72, 190, -0.21), (60, 191, -0.15), (49, 189, -0.10)), 0.080, 0),
        (((76, 190, -0.20), (88, 190, -0.14), (101, 188, -0.08)), 0.090, 1),
        (((69, 188, -0.20), (62, 197, -0.18), (52, 201, -0.14)), 0.082, 2),
        (((81, 187, -0.20), (91, 195, -0.15), (103, 200, -0.09)), 0.090, 1),
        (((67, 182, -0.22), (57, 173, -0.25), (53, 164, -0.24)), 0.070, 1),
        (((84, 181, -0.18), (94, 173, -0.12), (98, 164, -0.08)), 0.075, 2),
        (((73, 178, -0.22), (70, 168, -0.20), (68, 159, -0.18)), 0.070, 0),
        (((79, 180, -0.18), (83, 171, -0.13), (87, 163, -0.08)), 0.075, 1),
        (((64, 190, -0.23), (53, 187, -0.18), (45, 182, -0.12)), 0.075, 2),
        (((87, 188, -0.16), (99, 188, -0.10), (108, 184, -0.04)), 0.074, 0),
        (((70, 176, -0.22), (63, 169, -0.21), (60, 160, -0.19)), 0.064, 1),
        (((82, 177, -0.18), (91, 169, -0.11), (94, 160, -0.06)), 0.064, 2),
    )
    paths = (
        ((75, 187, -0.20), (74, 179, -0.20), (72, 169, -0.20), (68, 158, -0.18)),
        ((73, 188, -0.21), (64, 181, -0.24), (57, 173, -0.25), (54, 164, -0.24)),
        ((77, 187, -0.19), (86, 180, -0.16), (94, 171, -0.12), (98, 162, -0.08)),
        ((72, 189, -0.22), (61, 192, -0.16), (51, 191, -0.10)),
        ((79, 189, -0.18), (91, 191, -0.12), (104, 188, -0.06)),
        ((75, 185, -0.20), (81, 176, -0.16), (87, 168, -0.10)),
    )
    segments = []
    for path in paths:
        coords = [_source_point(*point) for point in path]
        for a, b in zip(coords, coords[1:]):
            _joined_segment(mesh, a, b, 0.0045, stems, 5)
            segments.append((a, b))
    for points, width, color in leaves:
        base = _source_point(*points[0])
        closest, best = None, math.inf
        for a, b in segments:
            axis = tuple(b[k] - a[k] for k in range(3))
            length2 = sum(value * value for value in axis)
            t = max(
                0.0,
                min(1.0, sum((base[k] - a[k]) * axis[k] for k in range(3)) / length2),
            )
            point = tuple(a[k] + t * axis[k] for k in range(3))
            distance = math.sqrt(sum((base[k] - point[k]) ** 2 for k in range(3)))
            if distance < best:
                closest, best = point, distance
        if best > 0.18:
            raise ValueError(
                f"Leaf petiole misses every branch by {best:.3f} world units"
            )
        if best > 0.008:
            _joined_segment(mesh, closest, base, 0.004, stems, 3)
        _leaf(mesh, points, width, (dark, mid, light)[color])

    cream = _mat(images, "flower_cream", (223, 222, 172))
    pollen = _mat(images, "flower_center", (190, 164, 77))
    flower = _source_point(76, 168, -0.15)
    base = _source_point(77, 180, -0.18)
    nearest, best = None, math.inf
    for a, b in segments:
        axis = tuple(b[k] - a[k] for k in range(3))
        length2 = sum(value * value for value in axis)
        t = max(
            0.0, min(1.0, sum((base[k] - a[k]) * axis[k] for k in range(3)) / length2)
        )
        point = tuple(a[k] + t * axis[k] for k in range(3))
        distance = math.sqrt(sum((base[k] - point[k]) ** 2 for k in range(3)))
        if distance < best:
            nearest, best = point, distance
    _joined_segment(mesh, nearest, base, 0.0035, stems, 4)
    _joined_segment(mesh, base, flower, 0.0035, stems, 4)
    for i in range(5):
        angle = i * math.tau / 5
        petal = Mesh()
        petal.ellipsoid(
            flower[0] + 0.015 * math.cos(angle),
            flower[1] + 0.015 * math.sin(angle),
            flower[2],
            0.022,
            0.015,
            0.010,
            cream,
            6,
            3,
        )
        mesh.add(petal)
    core = Mesh()
    core.ellipsoid(*flower, 0.009, 0.009, 0.008, pollen, 6, 3)
    mesh.add(core)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or dict(props) != PROPERTIES[name]:
        raise ValueError("Unexpected audited sprite metadata or packing")
    if hashlib.sha256(image.convert("RGBa").tobytes()).hexdigest() != HASHES[name]:
        raise ValueError("Approved source crop changed")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("The complete approved source-art map is required")
    for source_name in NAMES:
        if tuple(source_art[source_name][0]) != VALUES[source_name]:
            raise ValueError("Approved source-art packing changed")
    if source_art[name][1].tobytes() != image.tobytes():
        raise ValueError("Passed art differs from the audited source")

    wood = _mat(images, "wood", (132, 111, 88))
    darkwood = _mat(images, "darkwood", (92, 68, 48))
    soil = _mat(images, "soil", (39, 31, 21))
    mesh = Mesh()
    _planter(mesh, wood, darkwood, soil)
    _trellis(mesh, _mat(images, "trellis_wood", (142, 115, 72)))
    _plant(mesh, images)
    mesh = mesh.transformed(dx=0.015625, dy=-0.0078125)
    if props["Facing"] == "E":
        mesh = mesh.transformed(270)
    mesh = mesh.transformed(dx=0.03125, dy=0.03125)
    mesh = project_front(mesh, name, values, image, images)
    mesh.faces = [
        (
            points,
            material,
            [
                (
                    min(1.0, u * image.width / (image.width - 1)),
                    min(1.0, v * image.height / (image.height - 1)),
                )
                for u, v in uv
            ]
            if material in (name, name + "_opaque")
            else uv,
        )
        for points, material, uv in mesh.faces
    ]
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "single-cell raised wooden planter, soil-supported climbing vine, and finite slatted trellis",
    )
