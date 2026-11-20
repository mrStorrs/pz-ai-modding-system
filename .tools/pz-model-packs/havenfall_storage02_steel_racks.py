"""Finite empty steel shelving, with original section ownership and source finishes."""

from hashlib import sha256
from itertools import product
from statistics import median

from PIL import Image

from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

OWNER = "HavenFall"
PREFIX = "havenfall_steel_racks_"
NAMES = (
    "HavenFall-Storage-02_48",
    "HavenFall-Storage-02_49",
    "HavenFall-Storage-02_56",
    "HavenFall-Storage-02_57",
    "HavenFall-Storage-02_58",
    "HavenFall-Storage-02_59",
    "HavenFall-Storage-02_64",
    "HavenFall-Storage-02_65",
    "HavenFall-Storage-02_66",
    "HavenFall-Storage-02_67",
    "HavenFall-Storage-02_72",
    "HavenFall-Storage-02_73",
    "HavenFall-Storage-02_74",
    "HavenFall-Storage-02_75",
    "HavenFall-Storage-02_80",
    "HavenFall-Storage-02_81",
)
AUDITED = {
    "HavenFall-Storage-02_48": (
        (711, 0, 103, 211, 13, 37, 128, 256),
        "7a64d8d2ece67783fc1b230af83c1fed311eed53a524eee15b3d1f96ef38fdf3",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal02",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_49": (
        (599, 212, 102, 211, 14, 37, 128, 256),
        "84e959e0007df9e743cf226742b52a84ee07292e15038ffeecdc366d7f304f13",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal02",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_56": (
        (452, 255, 103, 188, 13, 60, 128, 256),
        "96273cf16407c9ff6133109169206f4de4f3440aaa2569709f13e1902375236c",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_57": (
        (0, 186, 112, 212, 0, 37, 128, 256),
        "fbe7cd68a019641aa3a891c7ecc3cfc336f30d5a15c2916a948d6fa14ad5a003",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_58": (
        (228, 221, 110, 213, 18, 37, 128, 256),
        "d6e6e9148b5b204b88342efeb90c7a0bd35fdaec0f86a9dcabd3cce73e06b4bd",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_59": (
        (816, 0, 102, 187, 14, 60, 128, 256),
        "7352dd74e27157575e87cec1ec62840e10254141025c9a308a8a67ffdd1dfe89",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal01",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "1,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_64": (
        (476, 0, 103, 188, 13, 60, 128, 256),
        "96273cf16407c9ff6133109169206f4de4f3440aaa2569709f13e1902375236c",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal03",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_65": (
        (250, 0, 112, 212, 0, 37, 128, 256),
        "6d041197c3d0c03c1b3fe3862109712bde853c69f6aeee31dc6587b37bfcb937",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal03",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_66": (
        (129, 208, 110, 213, 18, 37, 128, 256),
        "e6a7aa3c1f5c647d1b3a299bb192890ba6d80dedab8fc799342e6699b4c3cd3a",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal03",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_67": (
        (555, 190, 102, 187, 14, 60, 128, 256),
        "7352dd74e27157575e87cec1ec62840e10254141025c9a308a8a67ffdd1dfe89",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal03",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "1,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_72": (
        (581, 0, 103, 188, 13, 60, 128, 256),
        "96273cf16407c9ff6133109169206f4de4f3440aaa2569709f13e1902375236c",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal04",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,1",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_73": (
        (0, 258, 112, 212, 0, 37, 128, 256),
        "e18417a4ba0a95df46e35db3b27b754ec09116200a8fce8fd8c2942ecc027ff6",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal04",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_74": (
        (364, 0, 110, 213, 18, 37, 128, 256),
        "9964332da935e58b09046c01babb56a42a984a9a8f84d25eb65365bf4d01ab80",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal04",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "0,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_75": (
        (790, 0, 102, 187, 14, 60, 128, 256),
        "7352dd74e27157575e87cec1ec62840e10254141025c9a308a8a67ffdd1dfe89",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal04",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "SpriteGridPos": "1,0",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_80": (
        (241, 214, 103, 211, 13, 37, 128, 256),
        "7a64d8d2ece67783fc1b230af83c1fed311eed53a524eee15b3d1f96ef38fdf3",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "E",
            "GroupName": "ESHF_Metal05",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
    "HavenFall-Storage-02_81": (
        (451, 215, 102, 211, 14, 37, 128, 256),
        "84e959e0007df9e743cf226742b52a84ee07292e15038ffeecdc366d7f304f13",
        {
            "BlocksPlacement": "",
            "CanScrap": "",
            "ContainerCapacity": "100",
            "CustomName": "Shelves",
            "Facing": "S",
            "GroupName": "ESHF_Metal05",
            "IsMoveAble": "",
            "Material": "MetalPlates",
            "Material2": "MetalBars",
            "MaterialType": "Metal_Light",
            "PickUpWeight": "50",
            "container": "metal_shelves",
            "solidtrans": "",
        },
    ),
}
SOURCE_ALIAS = {64: 56, 67: 59, 72: 56, 75: 59, 80: 48, 81: 49}
SECOND_CELL = {57, 59, 65, 67, 73, 75}
NARROW_YAW = {"E": 0, "S": 270}
NARROW_OFFSET = {"E": (-0.039, -0.008), "S": (0, -0.047)}
HALF_WIDTH = 0.324
HALF_DEPTH = 0.4415
POST = 0.030
LIP_H = 0.014
SHELVES = ((0.039, 0.075), (0.875, 0.910), (1.735, 1.770))
TOP = 2.0412


def _add_member(boxes, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    if not (x0 < x1 and y0 < y1 and z0 < z1):
        raise ValueError(f"Degenerate shelf member: {bounds}")
    bounds = tuple(round(value, 7) for value in bounds)
    boxes.append((bounds, material))


def _narrow_union(boxes):
    coordinates = [
        sorted(
            {bounds[i] for bounds, _ in boxes} | {bounds[i + 1] for bounds, _ in boxes}
        )
        for i in (0, 2, 4)
    ]
    xs, ys, zs = coordinates
    occupied = {}
    for i, j, k in product(range(len(xs) - 1), range(len(ys) - 1), range(len(zs) - 1)):
        center = (
            (xs[i] + xs[i + 1]) / 2,
            (ys[j] + ys[j + 1]) / 2,
            (zs[k] + zs[k + 1]) / 2,
        )
        owners = [
            material
            for (x0, x1, y0, y1, z0, z1), material in boxes
            if x0 < center[0] < x1 and y0 < center[1] < y1 and z0 < center[2] < z1
        ]
        if owners:
            occupied[i, j, k] = owners[0]

    mesh = Mesh()
    sides = (
        (
            (-1, 0, 0),
            lambda i, j, k: [
                (xs[i], ys[j], zs[k]),
                (xs[i], ys[j], zs[k + 1]),
                (xs[i], ys[j + 1], zs[k + 1]),
                (xs[i], ys[j + 1], zs[k]),
            ],
        ),
        (
            (1, 0, 0),
            lambda i, j, k: [
                (xs[i + 1], ys[j], zs[k]),
                (xs[i + 1], ys[j + 1], zs[k]),
                (xs[i + 1], ys[j + 1], zs[k + 1]),
                (xs[i + 1], ys[j], zs[k + 1]),
            ],
        ),
        (
            (0, -1, 0),
            lambda i, j, k: [
                (xs[i], ys[j], zs[k]),
                (xs[i + 1], ys[j], zs[k]),
                (xs[i + 1], ys[j], zs[k + 1]),
                (xs[i], ys[j], zs[k + 1]),
            ],
        ),
        (
            (0, 1, 0),
            lambda i, j, k: [
                (xs[i], ys[j + 1], zs[k]),
                (xs[i], ys[j + 1], zs[k + 1]),
                (xs[i + 1], ys[j + 1], zs[k + 1]),
                (xs[i + 1], ys[j + 1], zs[k]),
            ],
        ),
        (
            (0, 0, -1),
            lambda i, j, k: [
                (xs[i], ys[j], zs[k]),
                (xs[i], ys[j + 1], zs[k]),
                (xs[i + 1], ys[j + 1], zs[k]),
                (xs[i + 1], ys[j], zs[k]),
            ],
        ),
        (
            (0, 0, 1),
            lambda i, j, k: [
                (xs[i], ys[j], zs[k + 1]),
                (xs[i + 1], ys[j], zs[k + 1]),
                (xs[i + 1], ys[j + 1], zs[k + 1]),
                (xs[i], ys[j + 1], zs[k + 1]),
            ],
        ),
    )
    for (i, j, k), material in occupied.items():
        for (di, dj, dk), points in sides:
            if (i + di, j + dj, k + dk) not in occupied:
                mesh.face(points(i, j, k), material)
    return mesh


def _shelf(boxes, bottom, top, plate, rail):
    _add_member(
        boxes, (-HALF_WIDTH, HALF_WIDTH, -HALF_DEPTH, HALF_DEPTH, bottom, top), plate
    )
    # The raised folded lips follow the source tray perimeter and meet the end posts.
    _add_member(
        boxes,
        (-HALF_WIDTH, HALF_WIDTH, -HALF_DEPTH, -HALF_DEPTH + POST, top, top + LIP_H),
        rail,
    )
    _add_member(
        boxes,
        (-HALF_WIDTH, HALF_WIDTH, HALF_DEPTH - POST, HALF_DEPTH, top, top + LIP_H),
        rail,
    )
    _add_member(
        boxes,
        (-HALF_WIDTH, -HALF_WIDTH + POST, -HALF_DEPTH, HALF_DEPTH, top, top + LIP_H),
        rail,
    )
    _add_member(
        boxes,
        (HALF_WIDTH - POST, HALF_WIDTH, -HALF_DEPTH, HALF_DEPTH, top, top + LIP_H),
        rail,
    )


def _narrow_rack(plate, frame, rim, facing):
    boxes = []
    for bottom, top in SHELVES:
        _shelf(boxes, bottom, top, plate, rim)
    for y0, y1 in ((-HALF_DEPTH, -HALF_DEPTH + POST), (HALF_DEPTH - POST, HALF_DEPTH)):
        for x0, x1 in (
            (-HALF_WIDTH, -HALF_WIDTH + POST),
            (HALF_WIDTH - POST, HALF_WIDTH),
        ):
            _add_member(boxes, (x0, x1, y0, y1, 0, TOP), frame)
        _add_member(boxes, (-HALF_WIDTH, HALF_WIDTH, y0, y1, TOP - 0.034, TOP), frame)
    dx, dy = NARROW_OFFSET[facing]
    return _narrow_union(boxes).transformed(NARROW_YAW[facing], dx, dy)


def _face(mesh, points, material, u_axis, v_axis, bounds):
    lo = (bounds[u_axis][0], bounds[v_axis][0])
    hi = (bounds[u_axis][1], bounds[v_axis][1])
    du = max(hi[0] - lo[0], 1e-7)
    dv = max(hi[1] - lo[1], 1e-7)
    uv = [
        (
            (point[u_axis] - lo[0]) / du,
            (point[v_axis] - lo[1]) / dv,
        )
        for point in points
    ]
    mesh.face(points, material, uv)


def _cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _triangulate_profile(points):
    remaining = list(range(len(points)))
    triangles = []
    while len(remaining) > 3:
        ear = None
        for position, current in enumerate(remaining):
            previous = remaining[position - 1]
            following = remaining[(position + 1) % len(remaining)]
            if _cross2(points[previous], points[current], points[following]) <= 1e-9:
                continue
            inside = False
            for other in remaining:
                if other in (previous, current, following):
                    continue
                signs = (
                    _cross2(points[previous], points[current], points[other]),
                    _cross2(points[current], points[following], points[other]),
                    _cross2(points[following], points[previous], points[other]),
                )
                if min(signs) >= -1e-9:
                    inside = True
                    break
            if not inside:
                ear = position, (previous, current, following)
                break
        if ear is None:
            raise ValueError("Shelf tray profile could not be triangulated")
        position, triangle = ear
        triangles.append(triangle)
        remaining.pop(position)
    triangles.append(tuple(remaining))
    return triangles


def _tray(mesh, bounds, z, thickness, top, edge, underside, end_materials):
    x0, x1, y0, y1 = bounds
    front_width, rear_width = 0.022, 0.018
    front_lip, rear_lip = 0.027, 0.018
    deck_top = z + thickness
    profile = [
        (y0, z),
        (y1, z),
        (y1, deck_top + rear_lip),
        (y1 - rear_width, deck_top + rear_lip),
        (y1 - rear_width, deck_top),
        (y0 + front_width, deck_top),
        (y0 + front_width, deck_top + front_lip),
        (y0, deck_top + front_lip),
    ]
    span = (
        (x0, x1),
        (min(p[0] for p in profile), max(p[0] for p in profile)),
        (min(p[1] for p in profile), max(p[1] for p in profile)),
    )
    topspan = ((x0, x1), (y0 + front_width, y1 - rear_width), (deck_top, deck_top))
    end_faces = _triangulate_profile(profile)
    for reverse, x, material in (
        (True, x0, end_materials[0]),
        (False, x1, end_materials[1]),
    ):
        for triangle in end_faces:
            ids = tuple(reversed(triangle)) if reverse else triangle
            _face(
                mesh,
                [(x, profile[i][0], profile[i][1]) for i in ids],
                material,
                1,
                2,
                span,
            )

    side_materials = (underside, edge, edge, edge, top, edge, edge, edge)
    for index, first in enumerate(profile):
        following = profile[(index + 1) % len(profile)]
        points = [
            (x0, first[0], first[1]),
            (x0, following[0], following[1]),
            (x1, following[0], following[1]),
            (x1, first[0], first[1]),
        ]
        if index == 4:
            _face(mesh, points, top, 0, 1, topspan)
        elif abs(first[1] - following[1]) <= 1e-9:
            _face(mesh, points, side_materials[index], 0, 1, span)
        else:
            _face(mesh, points, side_materials[index], 0, 2, span)


def _u_frame(mesh, x0, x1, y0, y1, post_width, top_z, bar_height, material):
    profile = [
        (y0, 0.0),
        (y0, top_z),
        (y1, top_z),
        (y1, 0.0),
        (y1 - post_width, 0.0),
        (y1 - post_width, top_z - bar_height),
        (y0 + post_width, top_z - bar_height),
        (y0 + post_width, 0.0),
    ]
    area = sum(
        profile[i][0] * profile[(i + 1) % len(profile)][1]
        - profile[(i + 1) % len(profile)][0] * profile[i][1]
        for i in range(len(profile))
    )
    if area < 0:
        profile.reverse()
    span = ((x0, x1), (y0, y1), (0.0, top_z))
    triangles = _triangulate_profile(profile)
    for reverse, x in ((True, x0), (False, x1)):
        for triangle in triangles:
            ids = tuple(reversed(triangle)) if reverse else triangle
            _face(
                mesh,
                [(x, profile[i][0], profile[i][1]) for i in ids],
                material,
                1,
                2,
                span,
            )
    for index, first in enumerate(profile):
        following = profile[(index + 1) % len(profile)]
        points = [
            (x0, first[0], first[1]),
            (x0, following[0], following[1]),
            (x1, following[0], following[1]),
            (x1, first[0], first[1]),
        ]
        v_axis = 2 if abs(first[0] - following[0]) <= 1e-9 else 1
        _face(mesh, points, material, 0, v_axis, span)


def _wide_rack(side, facing, plate, frame, rim):
    mesh = Mesh()
    # The sections meet at the source cell plane with no overlapping deck surface.
    x0, x1 = (-0.400, 0.500) if side < 0 else (-0.500, 0.400)
    y0, y1 = -0.375, 0.375
    for deck in (0.202, 0.970, 1.738):
        _tray(
            mesh,
            (x0, x1, y0, y1),
            deck - 0.045,
            0.045,
            plate,
            rim,
            frame,
            (rim, rim),
        )
    post_center = side * 0.365
    _u_frame(
        mesh,
        post_center - 0.017,
        post_center + 0.017,
        y0 - 0.006,
        y1 + 0.006,
        0.034,
        2.067,
        0.035,
        frame,
    )
    return mesh.transformed(270) if facing == "E" else mesh


def _sample_finish(image, role):
    pixels = [p[:3] for p in image.getdata() if p[3] >= 220]
    if not pixels:
        raise ValueError("Source rack contains no usable metal color samples")
    pixels.sort(key=sum)
    steel = pixels[len(pixels) * 8 // 20 : len(pixels) * 17 // 20]
    tone = tuple(median(p[c] for p in steel) for c in range(3))
    exposure = {"plate": 1.04, "frame": 0.98, "rim": 1.20}[role]
    finish = Image.new("RGBA", (24, 24))
    colors = []
    for y in range(24):
        for x in range(24):
            picked = steel[(x * 131 + y * 929 + x * y * 19) % len(steel)]
            grain = (x * 13 + y * 17 + x * y * 5) % 19 - 9
            color = (
                min(255, round((base * 0.46 + sample * 0.54) * exposure + grain * 0.65))
                for base, sample in zip(tone, picked)
            )
            colors.append(tuple(color) + (255,))
    finish.putdata(colors)
    return finish


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    record, digest, expected = AUDITED[name]
    found = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if found != expected:
        raise ValueError(f"Audited HavenFall metal rack props changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact HavenFall metal rack artwork is required: {name}")
    for source_values, crop in ((values, image), source_art[name]):
        if (
            tuple(source_values) != record
            or crop.mode != "RGBA"
            or crop.size != record[2:4]
            or sha256(crop.tobytes()).hexdigest() != digest
        ):
            raise ValueError(f"Audited HavenFall metal rack artwork changed: {name}")
    number = int(name.rsplit("_", 1)[1])
    alias = SOURCE_ALIAS.get(number, number)
    alias_record, alias_digest, _ = AUDITED[f"HavenFall-Storage-02_{alias}"]
    if (alias_record[2:], alias_digest) != (record[2:], digest):
        raise ValueError(f"Metal rack visual alias drift: {name}")
    base = f"{PREFIX}{alias}_"
    plate, frame, rim = (base + part for part in ("plate", "frame", "rim"))
    for key, role in ((plate, "plate"), (frame, "frame"), (rim, "rim")):
        if key not in images:
            images[key] = _sample_finish(image, role)
    facing = props["Facing"]
    if alias in (48, 49):
        mesh = _narrow_rack(plate, frame, rim, facing)
        description = (
            "One-cell three-tier steel rack with two end guards and folded tray lips."
        )
    else:
        mesh = _wide_rack(1 if number in SECOND_CELL else -1, facing, plate, frame, rim)
        description = "Section of a two-cell three-tier steel rack with pressed-metal shelf lips and an end frame."
    # Sample metal paint on the deck without projecting baked leg shadows
    # across it. The rim and frame retain their own small matte fields.
    canvas = Image.new("RGBA", record[-2:])
    canvas.alpha_composite(image, record[4:6])
    sample_tone = sum(images[plate].getpixel((12, 12))[:3]) / 3

    def usable_finish(key, pixel):
        red, green, blue, alpha = pixel
        luma = (red + green + blue) / 3
        if key.endswith(plate):
            return (
                alpha >= 220
                and abs(luma - sample_tone) <= 21
                and max(pixel[:3]) - min(pixel[:3]) <= 39
            )
        return alpha >= 224 and 0.54 * sample_tone <= luma <= 1.42 * sample_tone

    finish_source_surfaces(
        mesh,
        canvas,
        images,
        base,
        accept_source_pixel=usable_finish,
        uniform_materials={frame, rim},
    )
    return mesh, description
