"""Finite floor-supported HavenFall flowering shrub in an open timber planter."""

import hashlib
import math

from PIL import Image
from authored_models import project_front
from model_geometry import Mesh

OWNER = "HavenFall"
NAME = "HavenFall-f_wallvines-02_32"
VALUES = (757, 0, 114, 137, 4, 119, 128, 256)
HASH = "45b5f1894f3cd8f1b08f0917a717e48234df48b2a206175ee818624e814f1dca"
PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "ESHF_flower bad03",
    "IsLow": "",
    "IsMoveAble": "",
    "PickUpWeight": "20",
    "solidtrans": "",
}
PREFIX = "havenfall_fwallvines02_32_"
CAMERA_N = (1 / math.sqrt(3),) * 3


def _mat(images, name, color):
    key = PREFIX + name
    images.setdefault(key, Image.new("RGBA", (8, 8), tuple(color) + (255,)))
    return key


def _source_point(u, v, depth_sum):
    a = (u - 64) / 64
    b = (v - 224 + 78.383666 * 0) / 32
    x = (a + depth_sum) / 2
    y = (depth_sum - a) / 2
    z = (224 + 32 * depth_sum - v) / 78.383666
    return (x, y, z)


def _leaf(mesh, points, width, thickness, material, sides=8, depth_splay=0.0):
    points = tuple(
        (
            u,
            v,
            max(depth, 0.35)
            if index and v >= 210
            else max(depth, 0.20)
            if index and v >= 205
            else depth,
        )
        for index, (u, v, depth) in enumerate(points)
    )
    centers = [_source_point(u, v, depth) for u, v, depth in points]
    if len(centers) < 2:
        raise ValueError("A leaf needs a finite centerline")
    rows = []
    shape = (0.07, 0.62, 1.0, 0.68, 0.08)
    for index in range(5):
        t = index / 4 * (len(centers) - 1)
        lo = int(t)
        hi = min(len(centers) - 1, lo + 1)
        f = t - lo
        center = tuple(centers[lo][k] * (1 - f) + centers[hi][k] * f for k in range(3))
        before = centers[max(0, lo - 1)]
        after = centers[min(len(centers) - 1, hi + 1)]
        axis = tuple(after[k] - before[k] for k in range(3))
        length = math.sqrt(sum(v * v for v in axis))
        axis = tuple(v / length for v in axis)
        ref = CAMERA_N
        across = (
            ref[1] * axis[2] - ref[2] * axis[1],
            ref[2] * axis[0] - ref[0] * axis[2],
            ref[0] * axis[1] - ref[1] * axis[0],
        )
        norm = math.sqrt(sum(v * v for v in across))
        if norm < 1e-6:
            ref = (1, 0, 0)
            across = (
                ref[1] * axis[2] - ref[2] * axis[1],
                ref[2] * axis[0] - ref[0] * axis[2],
                ref[0] * axis[1] - ref[1] * axis[0],
            )
            norm = math.sqrt(sum(v * v for v in across))
        across = tuple(v / norm for v in across)
        if depth_splay:
            across = tuple(
                (across[k] + depth_splay * CAMERA_N[k]) / math.sqrt(1 + depth_splay**2)
                for k in range(3)
            )
        thick_axis = (
            axis[1] * across[2] - axis[2] * across[1],
            axis[2] * across[0] - axis[0] * across[2],
            axis[0] * across[1] - axis[1] * across[0],
        )
        half_width = width * shape[index] / 2
        half_thickness = thickness * shape[index] / 2
        rows.append(
            [
                tuple(
                    center[k]
                    + half_width * across[k] * math.cos(j * math.tau / sides)
                    + half_thickness * thick_axis[k] * math.sin(j * math.tau / sides)
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    mesh.face(list(reversed(rows[0])), material)
    mesh.face(rows[-1], material)
    for lower, upper in zip(rows, rows[1:]):
        for j in range(sides):
            nxt = (j + 1) % sides
            mesh.face([lower[j], lower[nxt], upper[nxt], upper[j]], material)


def _planter(mesh, wood_light, wood_dark, soil):
    x0, x1 = -0.49, 0.41
    y0, y1 = -0.44, 0.46
    t = 0.05
    ix0, ix1 = x0 + t, x1 - t
    iy0, iy1 = y0 + t, y1 - t
    z0, zf, zh = 0.0, 0.04, 0.30
    wall = Mesh()
    outer_faces = (
        ((x0, y0), (x1, y0)),
        ((x1, y1), (x0, y1)),
        ((x0, y1), (x0, y0)),
        ((x1, y0), (x1, y1)),
    )
    for (ax, ay), (bx, by) in outer_faces:
        wall.face([(ax, ay, z0), (bx, by, z0), (bx, by, zh), (ax, ay, zh)], wood_light)
    wall.face([(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], wood_dark)
    wall.face(
        [(ix0, iy0, zf), (ix1, iy0, zf), (ix1, iy1, zf), (ix0, iy1, zf)], wood_dark
    )
    inner_faces = (
        [(ix0, iy0, zf), (ix0, iy0, zh), (ix1, iy0, zh), (ix1, iy0, zf)],
        [(ix1, iy1, zf), (ix1, iy1, zh), (ix0, iy1, zh), (ix0, iy1, zf)],
        [(ix0, iy1, zf), (ix0, iy1, zh), (ix0, iy0, zh), (ix0, iy0, zf)],
        [(ix1, iy0, zf), (ix1, iy0, zh), (ix1, iy1, zh), (ix1, iy1, zf)],
    )
    for face in inner_faces:
        wall.face(face, wood_dark)
    wall.face([(x0, y0, zh), (x1, y0, zh), (ix1, iy0, zh), (ix0, iy0, zh)], wood_light)
    wall.face([(x1, y1, zh), (x0, y1, zh), (ix0, iy1, zh), (ix1, iy1, zh)], wood_light)
    wall.face([(x1, y0, zh), (x1, y1, zh), (ix1, iy1, zh), (ix1, iy0, zh)], wood_light)
    wall.face([(x0, y1, zh), (x0, y0, zh), (ix0, iy0, zh), (ix0, iy1, zh)], wood_light)
    mesh.add(wall)
    fill = Mesh()
    fill.box(ix0, ix1, iy0, iy1, zf - 0.001, 0.285, soil)
    mesh.add(fill)


def _joined_segment(mesh, start, end, radius, material, sides=8, overlap=0.003):
    axis = tuple(end[k] - start[k] for k in range(3))
    length = math.sqrt(sum(value * value for value in axis))
    direction = tuple(value / length for value in axis)
    a = tuple(start[k] - overlap * direction[k] for k in range(3))
    b = tuple(end[k] + overlap * direction[k] for k in range(3))
    mesh.segment(a, b, radius, material, sides)


def _plant(mesh, images):
    greens = (
        _mat(images, "leaf_shadow", (43, 58, 39)),
        _mat(images, "leaf_mid", (66, 94, 57)),
        _mat(images, "leaf_light", (120, 152, 95)),
        _mat(images, "leaf_sage", (93, 133, 78)),
    )
    stems = greens[0]
    paths = (
        ((60, 202, 0.00), (60, 188, 0.00), (60, 170, 0.00), (60, 145, 0.00)),
        ((60, 181, 0.00), (45, 160, 0.08), (27, 140, 0.13)),
        ((60, 181, 0.00), (75, 160, 0.08), (94, 140, 0.13)),
        ((60, 190, 0.00), (35, 178, 0.13), (8, 170, 0.24)),
        ((60, 190, 0.00), (85, 178, 0.13), (114, 170, 0.24)),
        ((60, 198, 0.00), (34, 197, 0.13), (6, 198, 0.24)),
        ((60, 198, 0.00), (86, 197, 0.13), (118, 198, 0.24)),
        ((60, 201, 0.00), (42, 211, 0.14), (27, 220, 0.25)),
        ((60, 201, 0.00), (78, 211, 0.14), (96, 220, 0.25)),
    )
    stem_segments = []
    for path in paths:
        coords = [_source_point(*p) for p in path]
        for a, b in zip(coords, coords[1:]):
            _joined_segment(mesh, a, b, 0.009, stems, 7)
            stem_segments.append((a, b))

    leaves = (
        (((60, 181, 0.00), (45, 166, 0.08), (34, 151, 0.12)), 0.075, 0),
        (((45, 160, 0.08), (34, 146, 0.10), (23, 136, 0.14)), 0.065, 2),
        (((45, 160, 0.08), (42, 173, 0.10), (31, 179, 0.15)), 0.070, 1),
        (((27, 140, 0.13), (34, 132, 0.14), (38, 127, 0.14)), 0.050, 3),
        (((60, 181, 0.00), (75, 166, 0.08), (86, 151, 0.12)), 0.075, 2),
        (((75, 160, 0.08), (87, 146, 0.10), (98, 136, 0.14)), 0.065, 1),
        (((75, 160, 0.08), (78, 173, 0.10), (89, 179, 0.15)), 0.070, 3),
        (((94, 140, 0.13), (87, 132, 0.14), (82, 127, 0.14)), 0.050, 0),
        (((60, 188, 0.00), (47, 177, 0.10), (35, 169, 0.15)), 0.080, 1),
        (((35, 178, 0.13), (24, 165, 0.18), (12, 159, 0.20)), 0.065, 2),
        (((35, 178, 0.13), (21, 182, 0.18), (8, 185, 0.22)), 0.065, 0),
        (((8, 170, 0.24), (5, 177, 0.25), (7, 184, 0.25)), 0.050, 3),
        (((60, 188, 0.00), (73, 177, 0.10), (85, 169, 0.15)), 0.080, 0),
        (((85, 178, 0.13), (97, 165, 0.18), (108, 159, 0.20)), 0.065, 3),
        (((85, 178, 0.13), (99, 182, 0.18), (114, 185, 0.22)), 0.065, 1),
        (((114, 170, 0.24), (117, 177, 0.25), (115, 184, 0.25)), 0.050, 2),
        (((60, 195, 0.00), (44, 194, 0.10), (28, 192, 0.17)), 0.075, 2),
        (((34, 197, 0.13), (21, 192, 0.19), (7, 193, 0.24)), 0.060, 1),
        (((34, 197, 0.13), (20, 204, 0.19), (11, 211, 0.23)), 0.060, 0),
        (((60, 195, 0.00), (76, 194, 0.10), (92, 192, 0.17)), 0.075, 1),
        (((86, 197, 0.13), (99, 192, 0.19), (113, 193, 0.24)), 0.060, 3),
        (((86, 197, 0.13), (101, 204, 0.19), (110, 211, 0.23)), 0.060, 2),
        (((60, 201, 0.00), (51, 211, 0.14), (43, 221, 0.24)), 0.065, 0),
        (((42, 211, 0.14), (35, 216, 0.19), (28, 220, 0.25)), 0.055, 2),
        (((60, 201, 0.00), (69, 211, 0.14), (78, 221, 0.24)), 0.065, 1),
        (((78, 211, 0.14), (88, 216, 0.19), (96, 220, 0.25)), 0.055, 3),
    )
    leaf_index = 0
    for points, width, color_index in leaves:
        u, v, depth = points[0]
        angle = leaf_index * 2.399963229728653
        points = (
            (
                u + 0.18 * math.cos(angle),
                v + 0.18 * math.sin(angle),
                depth + 0.001 * (leaf_index % 3 - 1),
            ),
        ) + points[1:]
        leaf_index += 1
        _leaf(mesh, points, width, 0.010, greens[color_index], 5)

    layered_leaves = (
        (
            (60, 181, 0.00),
            ((60, 181, 0.00), (48, 169, -0.12), (34, 159, -0.18)),
            0.092,
            1,
        ),
        (
            (60, 181, 0.00),
            ((60, 181, 0.00), (72, 168, 0.18), (87, 157, 0.24)),
            0.090,
            2,
        ),
        (
            (45, 160, 0.08),
            ((45, 160, 0.08), (30, 153, 0.26), (17, 147, 0.34)),
            0.085,
            3,
        ),
        (
            (45, 160, 0.08),
            ((45, 160, 0.08), (48, 172, -0.16), (35, 180, -0.22)),
            0.090,
            0,
        ),
        (
            (75, 160, 0.08),
            ((75, 160, 0.08), (90, 151, -0.12), (104, 143, -0.18)),
            0.084,
            1,
        ),
        (
            (75, 160, 0.08),
            ((75, 160, 0.08), (77, 172, 0.27), (91, 180, 0.34)),
            0.090,
            3,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (18, 168, -0.18), (5, 164, -0.24)),
            0.090,
            2,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (27, 188, 0.34), (14, 193, 0.40)),
            0.096,
            1,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (46, 184, -0.26), (53, 193, -0.32)),
            0.088,
            0,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (101, 168, 0.30), (116, 164, 0.36)),
            0.091,
            3,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (94, 189, -0.15), (108, 194, -0.22)),
            0.092,
            2,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (73, 184, 0.35), (66, 193, 0.42)),
            0.087,
            1,
        ),
        ((34, 197, 0.13), ((34, 197, 0.13), (19, 190, 0.38), (6, 188, 0.44)), 0.092, 0),
        (
            (34, 197, 0.13),
            ((34, 197, 0.13), (29, 207, -0.17), (17, 214, -0.23)),
            0.088,
            3,
        ),
        (
            (34, 197, 0.13),
            ((34, 197, 0.13), (46, 203, 0.37), (54, 211, 0.44)),
            0.090,
            2,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (101, 190, -0.15), (114, 188, -0.22)),
            0.092,
            1,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (91, 207, 0.37), (103, 214, 0.44)),
            0.088,
            0,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (74, 203, -0.17), (66, 211, -0.23)),
            0.090,
            3,
        ),
        (
            (60, 201, 0.00),
            ((60, 201, 0.00), (47, 209, 0.38), (37, 220, 0.46)),
            0.086,
            1,
        ),
        (
            (60, 201, 0.00),
            ((60, 201, 0.00), (74, 209, -0.15), (85, 220, -0.22)),
            0.086,
            2,
        ),
        (
            (60, 188, 0.00),
            ((60, 188, 0.00), (51, 179, 0.20), (39, 173, 0.30)),
            0.086,
            0,
        ),
        (
            (60, 188, 0.00),
            ((60, 188, 0.00), (69, 179, -0.14), (81, 173, -0.20)),
            0.086,
            3,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (22, 175, 0.37), (10, 175, 0.43)),
            0.082,
            1,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (98, 175, -0.12), (111, 175, -0.18)),
            0.082,
            2,
        ),
        (
            (34, 197, 0.13),
            ((34, 197, 0.13), (21, 199, -0.19), (11, 204, -0.25)),
            0.082,
            3,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (99, 199, 0.37), (109, 204, 0.43)),
            0.082,
            0,
        ),
        (
            (60, 201, 0.00),
            ((60, 201, 0.00), (58, 211, 0.33), (58, 219, 0.41)),
            0.080,
            1,
        ),
        (
            (45, 160, 0.08),
            ((45, 160, 0.08), (39, 153, -0.18), (29, 149, -0.24)),
            0.080,
            2,
        ),
        (
            (45, 160, 0.08),
            ((45, 160, 0.08), (54, 165, 0.32), (61, 174, 0.39)),
            0.078,
            0,
        ),
        (
            (75, 160, 0.08),
            ((75, 160, 0.08), (66, 153, 0.34), (55, 148, 0.41)),
            0.080,
            1,
        ),
        (
            (75, 160, 0.08),
            ((75, 160, 0.08), (87, 163, -0.16), (98, 157, -0.22)),
            0.078,
            3,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (22, 172, 0.42), (11, 169, 0.48)),
            0.082,
            0,
        ),
        (
            (35, 178, 0.13),
            ((35, 178, 0.13), (45, 181, -0.18), (54, 186, -0.24)),
            0.082,
            2,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (98, 172, -0.14), (109, 169, -0.21)),
            0.082,
            1,
        ),
        (
            (85, 178, 0.13),
            ((85, 178, 0.13), (75, 181, 0.40), (66, 186, 0.47)),
            0.082,
            3,
        ),
        ((34, 197, 0.13), ((34, 197, 0.13), (20, 193, 0.40), (8, 190, 0.47)), 0.082, 2),
        (
            (34, 197, 0.13),
            ((34, 197, 0.13), (30, 207, -0.18), (19, 213, -0.25)),
            0.080,
            1,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (100, 193, -0.16), (113, 190, -0.23)),
            0.082,
            0,
        ),
        (
            (86, 197, 0.13),
            ((86, 197, 0.13), (90, 207, 0.39), (101, 213, 0.46)),
            0.080,
            3,
        ),
        (
            (60, 201, 0.00),
            ((60, 201, 0.00), (49, 206, -0.17), (39, 214, -0.24)),
            0.078,
            2,
        ),
        (
            (60, 201, 0.00),
            ((60, 201, 0.00), (71, 206, 0.35), (82, 214, 0.42)),
            0.078,
            0,
        ),
        (
            (42, 211, 0.14),
            ((42, 211, 0.14), (35, 215, -0.17), (26, 220, -0.23)),
            0.074,
            1,
        ),
        (
            (78, 211, 0.14),
            ((78, 211, 0.14), (86, 215, 0.34), (96, 220, 0.41)),
            0.074,
            3,
        ),
        (
            (60, 188, 0.00),
            ((60, 188, 0.00), (54, 178, 0.38), (49, 168, 0.45)),
            0.078,
            0,
        ),
        (
            (60, 188, 0.00),
            ((60, 188, 0.00), (66, 178, -0.16), (72, 168, -0.23)),
            0.078,
            2,
        ),
        (
            (60, 181, 0.00),
            ((60, 181, 0.00), (58, 168, 0.35), (57, 156, 0.42)),
            0.076,
            1,
        ),
        (
            (60, 181, 0.00),
            ((60, 181, 0.00), (63, 168, -0.16), (66, 157, -0.23)),
            0.076,
            3,
        ),
    )
    for root, points, width, color_index in layered_leaves:
        if root != points[0]:
            _joined_segment(
                mesh, _source_point(*root), _source_point(*points[0]), 0.006, stems, 6
            )
        u, v, depth = points[0]
        angle = leaf_index * 2.399963229728653
        points = (
            (
                u + 0.18 * math.cos(angle),
                v + 0.18 * math.sin(angle),
                depth + 0.001 * (leaf_index % 3 - 1),
            ),
        ) + points[1:]
        leaf_index += 1
        _leaf(
            mesh, points, width * 1.56, 0.014, greens[color_index], 5, depth_splay=1.2
        )

    pink = _mat(images, "pink_bud", (148, 74, 97))
    flowers = (
        (52, 147, 0.06),
        (73, 151, 0.08),
        (91, 159, 0.13),
        (30, 160, 0.12),
        (13, 173, 0.22),
        (105, 173, 0.22),
        (19, 187, 0.20),
        (102, 187, 0.20),
        (37, 198, 0.18),
        (84, 198, 0.18),
        (55, 181, 0.05),
        (65, 189, 0.08),
    )
    for u, v, depth in flowers:
        center = _source_point(u, v, depth)
        base = _source_point(u, v, depth - 0.035)
        closest = None
        best_distance = math.inf
        for a, b in stem_segments:
            axis = tuple(b[k] - a[k] for k in range(3))
            length2 = sum(value * value for value in axis)
            t = max(
                0.0,
                min(1.0, sum((base[k] - a[k]) * axis[k] for k in range(3)) / length2),
            )
            point = tuple(a[k] + t * axis[k] for k in range(3))
            distance = math.sqrt(sum((base[k] - point[k]) ** 2 for k in range(3)))
            if distance < best_distance:
                closest, best_distance = point, distance
        if best_distance > 0.28:
            raise ValueError(
                f"Flower stalk is detached from the shrub: {best_distance:.3f} world units"
            )
        _joined_segment(mesh, closest, base, 0.0035, stems, 3)
        mesh.segment(base, center, 0.0045, stems, 5)
        mesh.ellipsoid(*center, 0.014, 0.012, 0.017, pink, 7, 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES or dict(props) != PROPERTIES:
        raise ValueError("Unexpected audited sprite metadata or packing")
    if hashlib.sha256(image.convert("RGBa").tobytes()).hexdigest() != HASH:
        raise ValueError("Approved source crop changed")
    if source_art is None or name not in source_art:
        raise ValueError("The complete approved source-art map is required")
    if (
        source_art[name][0] != values
        or source_art[name][1].tobytes() != image.tobytes()
    ):
        raise ValueError("Passed source art differs from the audited sprite")
    wood_light = _mat(images, "wood_light", (193, 166, 125))
    wood_dark = _mat(images, "wood_dark", (150, 121, 81))
    soil = _mat(images, "soil", (48, 39, 28))
    mesh = Mesh()
    _planter(mesh, wood_light, wood_dark, soil)
    _plant(mesh, images)
    mesh = project_front(mesh, name, values, image, images)
    # Match projected integer pixel centers to Atlas.uv()'s half-texel mapping.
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
        raise ValueError("Triangle budget exceeded")
    return (
        mesh,
        "open square wooden planter filled with soil, supporting a many-leaved flowering shrub",
    )
