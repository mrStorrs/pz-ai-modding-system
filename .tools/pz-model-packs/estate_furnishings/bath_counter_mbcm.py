"""Finite Ro-Miku MB-CM counter fitted to the four original views."""

import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_furniture02_{i}" for i in range(4)}
PREFIX = "estate_bath_counter_mbcm_"
K = 78.383666
YAW = {"S": 0, "E": -90, "N": 180, "W": 90}
ANCHOR = (-0.01, -0.17)


def _rotate(point, yaw):
    x, y, z = point
    a = math.radians(yaw)
    c = math.cos(a)
    s = math.sin(a)
    return (x * c - y * s, x * s + y * c, z)


def _transform(point, yaw):
    x, y, z = _rotate(
        (point[0] * 0.87 + ANCHOR[0], point[1] * 1.26 + ANCHOR[1], point[2]), yaw
    )
    return (x, y, z)


def _uv(point):
    x, y, z = point
    return (
        max(0, min(1, (64 + 64 * (x - y)) / 127)),
        max(0, min(1, (224 + 32 * (x + y) - K * z) / 255)),
    )


def _record(mesh, label, start):
    mesh.components.append((label, start, len(mesh.faces)))


def _face(mesh, points, material, yaw, projected=False):
    world = [_transform(p, yaw) for p in points]
    mesh.face(world, material, [_uv(p) for p in world] if projected else None)


def _box(mesh, bounds, materials, yaw, project_faces=(), omit_faces=(), label="box"):
    start = len(mesh.faces)
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        ("bottom", [a, d, c, b]),
        ("top", [e, f, g, h]),
        ("front", [a, b, f, e]),
        ("back", [d, h, g, c]),
        ("left", [a, e, h, d]),
        ("right", [b, c, g, f]),
    )
    for side, points in faces:
        if side in omit_faces:
            continue
        mat = (
            materials.get(side, materials.get("*"))
            if isinstance(materials, dict)
            else materials
        )
        _face(mesh, points, mat, yaw, side in project_faces)
    if not omit_faces:
        _record(mesh, label, start)


def _target_face(mesh, points, material, yaw, target):
    p = [_transform(v, yaw) for v in points]
    target = _rotate(target, yaw)
    a, b, c = p[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    if sum(n[i] * target[i] for i in range(3)) < 0:
        p.reverse()
    mesh.face(p, material)


def _knob(mesh, x, y0, y1, z, radius, material, yaw):
    start = len(mesh.faces)
    sides = 10
    low = [
        (
            x + radius * math.cos(math.tau * i / sides),
            y0,
            z + radius * math.sin(math.tau * i / sides),
        )
        for i in range(sides)
    ]
    high = [(px, y1, pz) for px, _, pz in low]
    _target_face(mesh, list(reversed(low)), material, yaw, (0, -1, 0))
    _target_face(mesh, high, material, yaw, (0, 1, 0))
    for i in range(sides):
        j = (i + 1) % sides
        _target_face(
            mesh,
            [low[i], low[j], high[j], high[i]],
            material,
            yaw,
            (
                math.cos(math.tau * (i + 0.5) / sides),
                0,
                math.sin(math.tau * (i + 0.5) / sides),
            ),
        )
    _record(mesh, "knob", start)


def _make(name, props, values, image, images, source_art):
    yaw = YAW[props["Facing"]]
    front = source_art["robin_furniture02_2"][1].copy()
    rear = source_art["robin_furniture02_0"][1]
    # Replace both painted handles with adjacent door paint before adding the physical pulls.
    for x, y in ((25, 51), (35, 55)):
        front.paste(front.crop((x - 3, y + 6, x + 4, y + 13)), (x - 3, y - 3))
    surfaces = {
        "door_l": (front, (6, 36, 6, 78, 29, 90, 29, 48)),
        "door_r": (front, (32, 49, 32, 91, 58, 104, 58, 62)),
        "rear": (rear, (2, 28, 2, 85, 62, 115, 62, 58)),
        "side": (front, (67, 59, 67, 115, 100, 98, 100, 42)),
        "wood": (front, (37, 2, 3, 19, 64, 49, 98, 32)),
        "edge": (front, (5, 23, 5, 25, 60, 52, 60, 50)),
        "reveal": (front, (5, 80, 5, 81, 27, 92, 27, 91)),
    }
    for label, (src, quad) in surfaces.items():
        key = PREFIX + label
        if key not in images:
            images[key] = (
                src.transform(
                    (64, 32), Image.Transform.QUAD, quad, Image.Resampling.NEAREST
                )
                .convert("RGB")
                .convert("RGBA")
            )
    brass = PREFIX + "brass"
    if brass not in images:
        images[brass] = Image.new("RGBA", (8, 8), (205, 177, 126, 255))
    mesh = Mesh()
    mesh.components = []
    # The solid carcass extends to the floor; all four exposed sides are closed.
    for bounds, finish, part in (
        (
            (-0.584, 0.584, -0.225, 0.222, 0, 0.83),
            {"*": "rear", "right": "side", "left": "side"},
            "carcass",
        ),
        (
            (-0.595, 0.595, -0.23, 0.23, 0.83, 70 / K),
            {"*": "edge", "top": "wood", "bottom": "rear"},
            "countertop",
        ),
        ((-0.548, -0.006, 0.222, 0.230, 0.055, 0.799), {"*": "reveal"}, "door rebate"),
        ((0.006, 0.548, 0.222, 0.230, 0.055, 0.799), {"*": "reveal"}, "door rebate"),
        (
            (-0.544, -0.009, 0.228, 0.241, 0.07, 0.79),
            {"*": "rear", "back": "door_l"},
            "door",
        ),
        (
            (0.009, 0.544, 0.228, 0.241, 0.07, 0.79),
            {"*": "rear", "back": "door_r"},
            "door",
        ),
    ):
        first = len(mesh.faces)
        _box(mesh, bounds, {k: PREFIX + v for k, v in finish.items()}, yaw, label=part)
        for idx in range(first, len(mesh.faces)):
            points, key, _ = mesh.faces[idx]
            local = [_rotate(p, -yaw) for p in points]
            spans = [
                max(p[k] for p in local) - min(p[k] for p in local) for k in range(3)
            ]
            axes = (0, 1) if spans[2] < 1e-7 else ((0 if spans[0] > spans[1] else 1), 2)
            uv = []
            for p in local:
                u, v = [
                    (p[k] - min(q[k] for q in local)) / max(spans[k], 1e-8)
                    for k in axes
                ]
                uv.append((u, 1 - v))
            mesh.faces[idx] = (points, key, uv)
    for x in (-0.078, 0.078):
        _knob(mesh, x, 0.239, 0.27, 0.635, 0.021, brass, yaw)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = {
        "GroupName": "Ro-Miku MB-CM",
        "CustomName": "Counter",
        "Material": "Wood",
        "Surface": "35",
    }
    for key, value in expected.items():
        if props.get(key) != value:
            raise ValueError(f"unexpected {key} for {name}: {props.get(key)!r}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"unexpected source scale for {name}: {values[6:8]}")
    return (
        _make(name, props, values, image, images, source_art),
        "Floor-supported Ro-Miku MB-CM cabinet counter with a thick overhanging top, two front doors and paired brass pulls.",
    )
