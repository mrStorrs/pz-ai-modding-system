"""Finite Ro-Miku MB-CM counter fitted to the four original views."""

import math
import statistics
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
    x, y, z = _rotate((point[0] + ANCHOR[0], point[1] + ANCHOR[1], point[2]), yaw)
    return (x, y, z)


def _uv(point):
    x, y, z = point
    return (
        max(0, min(1, (64 + 64 * (x - y)) / 127)),
        max(0, min(1, (224 + 32 * (x + y) - K * z) / 255)),
    )


def _record(mesh, label, start):
    mesh.components.append((label, start, len(mesh.faces)))


def _field(images, key, source, base, classify, gain=1.0):
    fullkey = PREFIX + key
    if fullkey not in images:
        out = Image.new("RGBA", (128, 256), tuple(base) + (255,))
        dst = out.load()
        src = source.convert("RGBA").load()
        for y in range(256):
            for x in range(128):
                p = src[x, y]
                if p[3] >= 128 and classify(p[:3]):
                    dst[x, y] = tuple(min(255, round(c * gain)) for c in p[:3]) + (255,)
        images[fullkey] = out
    return fullkey


def _gain(yaw, normal):
    n = _rotate(normal, yaw)
    light = (0.3, 0.4, 0.8660254)
    shade = 0.65 + 0.35 * max(0, sum(n[i] * light[i] for i in range(3)))
    return 1 / shade


def _materials(name, source, images, yaw, facing):
    white_match = lambda c: min(c) > 135 and max(c) - min(c) < 38 and c[2] > 145
    warm_match = lambda c: (
        c[0] > c[1] + 7 and c[1] > c[2] + 5 and c[0] > 135 and c[1] > 105
    )
    visible_side = {"S": (1, 0, 0), "E": (-1, 0, 0), "N": (-1, 0, 0), "W": (1, 0, 0)}
    paint = {
        "front": _field(
            images,
            name + "_paint_front",
            source,
            (222, 220, 207),
            white_match,
            _gain(yaw, (0, 1, 0)),
        ),
        "side": _field(
            images,
            name + "_paint_side",
            source,
            (222, 220, 207),
            white_match,
            _gain(yaw, visible_side[facing]),
        ),
        "rear": _field(
            images,
            name + "_paint_rear",
            source,
            (222, 220, 207),
            white_match,
            _gain(yaw, (0, -1, 0)),
        ),
    }
    warm = []
    pixels = source.convert("RGBA").load()
    for y in range(256):
        for x in range(128):
            p = pixels[x, y]
            if p[3] >= 128 and warm_match(p[:3]):
                warm.append((x, y, p[:3]))
    edge_pixels = []
    if warm:
        edge_y = max(y for _, y, _ in warm)
        edge_pixels = [
            rgb for _, y, rgb in warm if edge_y - 8 <= y <= edge_y + 4 and rgb[0] < 205
        ]
    if not edge_pixels:
        edge_pixels = [(139, 113, 79)]
    edge_rgb = tuple(
        min(
            255,
            round(
                statistics.median([p[i] for p in edge_pixels]) * _gain(yaw, (0, 1, 0))
            ),
        )
        for i in range(3)
    )
    edge = PREFIX + name + "_top_edge_flat"
    if edge not in images:
        images[edge] = Image.new("RGBA", (8, 8), edge_rgb + (255,))
    wood = _field(
        images,
        name + "_countertop",
        source,
        (201, 184, 151),
        warm_match,
        _gain(yaw, (0, 0, 1)),
    )
    hidden = PREFIX + "hidden_paint"
    if hidden not in images:
        images[hidden] = Image.new("RGBA", (8, 8), (255, 253, 240, 255))
    return paint, wood, edge, hidden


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


def _visible_faces(yaw):
    camera = (0.519615, 0.69282, 0.5)
    normals = {
        "front": (0, -1, 0),
        "back": (0, 1, 0),
        "left": (-1, 0, 0),
        "right": (1, 0, 0),
    }
    return {
        side
        for side, n in normals.items()
        if sum(_rotate(n, yaw)[i] * camera[i] for i in range(3)) > 0
    }


def _full(values, image):
    result = Image.new("RGBA", tuple(values[6:8]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), tuple(values[4:6]))
    if result.size != (128, 256):
        raise ValueError(f"unexpected original canvas size: {result.size}")
    return result


def _make(name, props, values, image, images):
    facing = props.get("Facing")
    if facing not in YAW:
        raise ValueError(f"unexpected facing {facing!r}")
    source = _full(values, image)
    yaw = YAW[facing]
    paint, wood, edge, hidden = _materials(name, source, images, yaw, facing)
    brass = PREFIX + "brass"
    if brass not in images:
        images[brass] = Image.new("RGBA", (8, 8), (205, 177, 126, 255))
    mesh = Mesh()
    mesh.components = []
    # The solid carcass extends to the floor; all four exposed sides are closed.
    visible = _visible_faces(yaw)
    carcass = {
        "top": hidden,
        "bottom": hidden,
        "front": hidden,
        "back": hidden,
        "left": hidden,
        "right": hidden,
    }
    for side in visible:
        carcass[side] = (
            paint["front"]
            if side == "back"
            else paint["rear"]
            if side == "front"
            else paint["side"]
        )
    _box(
        mesh,
        (-0.57, 0.57, -0.22, 0.22, 0, 0.83),
        carcass,
        yaw,
        project_faces=tuple(visible),
        label="carcass",
    )
    # The thick countertop overhangs the cabinet and uses its observed stone/wood field.
    _box(
        mesh,
        (-0.595, 0.595, -0.23, 0.23, 0.83, 0.90),
        {
            "top": wood,
            "front": edge,
            "back": edge,
            "left": edge,
            "right": edge,
            "bottom": hidden,
        },
        yaw,
        project_faces=("top",),
        label="countertop",
    )
    # Two real front door slabs carry the pale source finish and separate pulls.
    door_front = 0.238
    door_back = 0.22
    for x0, x1 in ((-0.515, -0.012), (0.012, 0.515)):
        door = {
            "back": paint["front"] if "back" in visible else hidden,
            "front": hidden,
            "left": hidden,
            "right": hidden,
            "top": hidden,
            "bottom": hidden,
        }
        _box(
            mesh,
            (x0, x1, door_back, door_front, 0.065, 0.765),
            door,
            yaw,
            project_faces=("back",) if "back" in visible else (),
            label="door",
        )
    # Paired brass pulls are near the meeting stile, as painted in both door facings.
    for x in (-0.036, 0.036):
        _knob(mesh, x, 0.238, 0.262, 0.635, 0.015, brass, yaw)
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
        _make(name, props, values, image, images),
        "Floor-supported Ro-Miku MB-CM cabinet counter with a thick overhanging top, two front doors and paired brass pulls.",
    )
