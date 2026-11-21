"""Source-shaped, two-cell Ro-Miku MF-LCT counter sections."""

import statistics
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_furniture01_{i}" for i in range(32, 40)}
PREFIX = "estate_counter_lct_"
K = 78.383666
Z0, Z1 = 0.0, 0.5102

BODY_BOUNDS = {
    "robin_furniture01_32": (-0.2258657, 0.3344657, -0.4753966, 0.4847966),
    "robin_furniture01_33": (-0.2257657, 0.3345657, -0.3944966, 0.5656967),
    "robin_furniture01_34": (-0.3944, 0.5656, -0.2231, 0.3369),
    "robin_furniture01_35": (-0.4713, 0.4887, -0.2231, 0.3369),
    "robin_furniture01_36": (-0.2258657, 0.3344657, -0.4753966, 0.4847966),
    "robin_furniture01_37": (-0.2257657, 0.3345657, -0.3944966, 0.5656967),
    "robin_furniture01_38": (-0.3944, 0.5656, -0.2231, 0.3369),
    "robin_furniture01_39": (-0.4713, 0.4887, -0.2231, 0.3369),
}

DOOR_LAYOUTS = {
    "robin_furniture01_32": [
        (-0.4233, -0.0483, 0.2508, 0.3592),
        (-0.4233, -0.0483, 0.1360, 0.2317),
        (0.0142, 0.4048, 0.1360, 0.3592),
    ],
    "robin_furniture01_33": [
        (-0.2514, 0.1079, 0.1360, 0.3592),
        (0.1392, 0.5298, 0.1360, 0.3592),
    ],
    "robin_furniture01_34": [
        (-0.2803, 0.0791, 0.1252, 0.3484),
        (0.1103, 0.5010, 0.1252, 0.3484),
    ],
    "robin_furniture01_35": [
        (-0.4522, -0.0772, 0.2400, 0.3484),
        (-0.4522, -0.0772, 0.1252, 0.2209),
        (-0.0147, 0.3760, 0.1252, 0.3484),
    ],
    "robin_furniture01_36": [(-0.4389, 0.4361, 0.1041, 0.3911)],
    "robin_furniture01_37": [(-0.2827, 0.5454, 0.1041, 0.3911)],
    "robin_furniture01_38": [(-0.3115, 0.5166, 0.0933, 0.3803)],
    "robin_furniture01_39": [(-0.4678, 0.4072, 0.0933, 0.3803)],
}

HANDLE_LAYOUTS = {
    "robin_furniture01_32": [(0.053, 0.229)],
    "robin_furniture01_33": [(0.038, 0.222), (0.179, 0.229)],
    "robin_furniture01_34": [(0.009, 0.211), (0.149, 0.218)],
    "robin_furniture01_35": [(0.024, 0.217)],
    "robin_furniture01_36": [
        (-0.384, 0.350),
        (-0.384, 0.145),
        (0.397, 0.350),
        (0.397, 0.145),
    ],
    "robin_furniture01_37": [
        (-0.259, 0.350),
        (-0.259, 0.145),
        (0.491, 0.350),
        (0.491, 0.145),
    ],
    "robin_furniture01_38": [
        (-0.288, 0.338),
        (-0.288, 0.134),
        (0.462, 0.338),
        (0.462, 0.134),
    ],
    "robin_furniture01_39": [
        (-0.413, 0.338),
        (-0.413, 0.134),
        (0.368, 0.338),
        (0.368, 0.134),
    ],
}


def _screen(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _dark_finish(images, name, image):
    key = PREFIX + "dark_" + name
    if key not in images:
        pixels = [
            pixel[:3]
            for pixel in image.convert("RGBA").getdata()
            if pixel[3] >= 128 and max(pixel[:3]) < 90
        ]
        if pixels:
            color = tuple(
                round(min(255, statistics.median(pixel[i] for pixel in pixels) / 0.65))
                for i in range(3)
            )
        else:
            color = (54, 55, 54)
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _source_material(images, name, values, crop, dark):
    key = PREFIX + "art_" + name
    if key not in images:
        w, h = values[6:8]
        canvas = Image.new("RGBA", (w, h), tuple(dark) + (255,))
        canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
        canvas.putalpha(255)
        images[key] = canvas
    return key


def _source_uv(point, size):
    u, v = _screen(point)
    width, height = size
    return (
        min(1, max(0, (u - 0.5) / (width - 1))),
        min(1, max(0, (v - 0.5) / (height - 1))),
    )


def _face(mesh, points, material, size=None, uv=None):
    if uv is None and size is not None:
        uv = [_source_uv(point, size) for point in points]
    mesh.face(points, material, uv)


def _normal_face(mesh, points, material, normal, size=None):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    cross = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(cross[i] * normal[i] for i in range(3)) < 0:
        points = list(reversed(points))
    _face(mesh, points, material, size)


def _box(mesh, b, face_materials, source, size):
    x0, x1, y0, y1, z0, z1 = b
    vent = (
        face_materials["front_x"]
        if face_materials["front_x"] in ("VENT_X", "VENT_Y")
        else face_materials["front_y"]
        if face_materials["front_y"] in ("VENT_X", "VENT_Y")
        else None
    )
    if vent:
        vent_x = vent == "VENT_X"
        start, end = (y0, y1) if vent_x else (x0, x1)
        count, width, margin = 12, 0.014, 0.034
        gap = (end - start - 2 * margin - count * width) / (count - 1)
        slots = [
            (
                start + margin + i * (width + gap),
                start + margin + i * (width + gap) + width,
            )
            for i in range(count)
        ]
        cuts = [start] + [edge for slot in slots for edge in slot] + [end]
        cuts = sorted(set(cuts))
        zcuts = [z0, 0.055, 0.455, z1]

        def patch(points, material, normal, mapped=False):
            _normal_face(mesh, points, material, normal, size if mapped else None)

        if vent_x:
            for x, key, normal in (
                (x0, "left", (-1, 0, 0)),
                (x1, "front_x", (1, 0, 0)),
            ):
                for ylo, yhi in zip(cuts, cuts[1:]):
                    for zlo, zhi in zip(zcuts, zcuts[1:]):
                        is_slot = (
                            x == x1
                            and zlo == 0.055
                            and zhi == 0.455
                            and any(
                                abs(ylo - a) < 1e-8 and abs(yhi - c) < 1e-8
                                for a, c in slots
                            )
                        )
                        if is_slot:
                            continue
                        patch(
                            [
                                (x, ylo, zlo),
                                (x, yhi, zlo),
                                (x, yhi, zhi),
                                (x, ylo, zhi),
                            ],
                            face_materials[key] if key != "front_x" else source,
                            normal,
                            key == "front_x",
                        )
            for y, key, normal in (
                (y0, "back", (0, -1, 0)),
                (y1, "front_y", (0, 1, 0)),
            ):
                for zlo, zhi in zip(zcuts, zcuts[1:]):
                    patch(
                        [(x0, y, zlo), (x0, y, zhi), (x1, y, zhi), (x1, y, zlo)],
                        face_materials[key],
                        normal,
                        key == "front_y" and face_materials[key] == source,
                    )
            for ylo, yhi in zip(cuts, cuts[1:]):
                for z, key, normal in (
                    (z0, "bottom", (0, 0, -1)),
                    (z1, "top", (0, 0, 1)),
                ):
                    patch(
                        [(x0, ylo, z), (x1, ylo, z), (x1, yhi, z), (x0, yhi, z)],
                        face_materials[key],
                        normal,
                        face_materials[key] == source,
                    )
        else:
            for x, key, normal in (
                (x0, "left", (-1, 0, 0)),
                (x1, "front_x", (1, 0, 0)),
            ):
                for zlo, zhi in zip(zcuts, zcuts[1:]):
                    patch(
                        [(x, y0, zlo), (x, y0, zhi), (x, y1, zhi), (x, y1, zlo)],
                        face_materials[key],
                        normal,
                        key == "front_x" and face_materials[key] == source,
                    )
            for y, key, normal in (
                (y0, "back", (0, -1, 0)),
                (y1, "front_y", (0, 1, 0)),
            ):
                for xlo, xhi in zip(cuts, cuts[1:]):
                    for zlo, zhi in zip(zcuts, zcuts[1:]):
                        is_slot = (
                            y == y1
                            and zlo == 0.055
                            and zhi == 0.455
                            and any(
                                abs(xlo - a) < 1e-8 and abs(xhi - c) < 1e-8
                                for a, c in slots
                            )
                        )
                        if is_slot:
                            continue
                        patch(
                            [
                                (xlo, y, zlo),
                                (xlo, y, zhi),
                                (xhi, y, zhi),
                                (xhi, y, zlo),
                            ],
                            face_materials[key] if key != "front_y" else source,
                            normal,
                            key == "front_y",
                        )
            for xlo, xhi in zip(cuts, cuts[1:]):
                for z, key, normal in (
                    (z0, "bottom", (0, 0, -1)),
                    (z1, "top", (0, 0, 1)),
                ):
                    patch(
                        [(xlo, y0, z), (xhi, y0, z), (xhi, y1, z), (xlo, y1, z)],
                        face_materials[key],
                        normal,
                        face_materials[key] == source,
                    )

        for a, c in slots:
            back = (x1 - 0.022) if vent_x else (y1 - 0.022)
            if vent_x:
                walls = [
                    (
                        [
                            (x1, a, 0.055),
                            (back, a, 0.055),
                            (back, a, 0.455),
                            (x1, a, 0.455),
                        ],
                        (0, 1, 0),
                    ),
                    (
                        [
                            (x1, c, 0.055),
                            (x1, c, 0.455),
                            (back, c, 0.455),
                            (back, c, 0.055),
                        ],
                        (0, -1, 0),
                    ),
                    (
                        [
                            (x1, a, 0.055),
                            (x1, c, 0.055),
                            (back, c, 0.055),
                            (back, a, 0.055),
                        ],
                        (0, 0, 1),
                    ),
                    (
                        [
                            (x1, a, 0.455),
                            (back, a, 0.455),
                            (back, c, 0.455),
                            (x1, c, 0.455),
                        ],
                        (0, 0, -1),
                    ),
                    (
                        [
                            (back, a, 0.055),
                            (back, c, 0.055),
                            (back, c, 0.455),
                            (back, a, 0.455),
                        ],
                        (1, 0, 0),
                    ),
                ]
            else:
                walls = [
                    (
                        [
                            (a, y1, 0.055),
                            (a, back, 0.055),
                            (a, back, 0.455),
                            (a, y1, 0.455),
                        ],
                        (1, 0, 0),
                    ),
                    (
                        [
                            (c, y1, 0.055),
                            (c, y1, 0.455),
                            (c, back, 0.455),
                            (c, back, 0.055),
                        ],
                        (-1, 0, 0),
                    ),
                    (
                        [
                            (a, y1, 0.055),
                            (c, y1, 0.055),
                            (c, back, 0.055),
                            (a, back, 0.055),
                        ],
                        (0, 0, 1),
                    ),
                    (
                        [
                            (a, y1, 0.455),
                            (a, back, 0.455),
                            (c, back, 0.455),
                            (c, y1, 0.455),
                        ],
                        (0, 0, -1),
                    ),
                    (
                        [
                            (a, back, 0.055),
                            (c, back, 0.055),
                            (c, back, 0.455),
                            (a, back, 0.455),
                        ],
                        (0, 1, 0),
                    ),
                ]
            for points, normal in walls:
                patch(points, face_materials["dark"], normal)
        return
    a, c, d, e = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    f, g, h, i = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ("bottom", (a, e, d, c), (0, 0, -1)),
        ("top", (f, g, h, i), (0, 0, 1)),
        ("back", (a, c, g, f), (0, -1, 0)),
        ("front_y", (e, i, h, d), (0, 1, 0)),
        ("left", (a, f, i, e), (-1, 0, 0)),
        ("front_x", (c, d, h, g), (1, 0, 0)),
    ]
    for name, points, normal in faces:
        material = face_materials[name]
        _normal_face(
            mesh, list(points), material, normal, size if material == source else None
        )


def _door_box(mesh, axis, bounds, front, material, dark, size):
    lo, hi, z0, z1 = bounds
    thickness = 0.012
    if axis == "x":
        box = (lo, hi, front - 0.002, front + thickness, z0, z1)
        front_key = "front_y"
    else:
        box = (front - 0.002, front + thickness, lo, hi, z0, z1)
        front_key = "front_x"
    x0, x1, y0, y1, zz0, zz1 = box
    p = [
        (x0, y0, zz0),
        (x1, y0, zz0),
        (x1, y1, zz0),
        (x0, y1, zz0),
        (x0, y0, zz1),
        (x1, y0, zz1),
        (x1, y1, zz1),
        (x0, y1, zz1),
    ]
    faces = [
        ([p[0], p[3], p[2], p[1]], "bottom", (0, 0, -1)),
        ([p[4], p[5], p[6], p[7]], "top", (0, 0, 1)),
        ([p[0], p[1], p[5], p[4]], "back", (0, -1, 0)),
        ([p[3], p[7], p[6], p[2]], "front_y", (0, 1, 0)),
        ([p[0], p[4], p[7], p[3]], "left", (-1, 0, 0)),
        ([p[1], p[2], p[6], p[5]], "front_x", (1, 0, 0)),
    ]
    for points, key, normal in faces:
        _normal_face(
            mesh,
            points,
            material if key == front_key else dark,
            normal,
            size if key == front_key else None,
        )


def _handle(mesh, axis, center, z, front, source, dark, size, bolt=False):
    width = 0.022 if bolt else 0.036
    height = 0.022 if bolt else 0.034
    depth = 0.016
    p = center
    if axis == "x":
        b = (
            p - width / 2,
            p + width / 2,
            front + 0.006,
            front + 0.006 + depth,
            z - height / 2,
            z + height / 2,
        )
        frontkey = "front_y"
    else:
        b = (
            front + 0.006,
            front + 0.006 + depth,
            p - width / 2,
            p + width / 2,
            z - height / 2,
            z + height / 2,
        )
        frontkey = "front_x"
    _box(
        mesh,
        b,
        {
            "bottom": dark,
            "top": dark,
            "back": dark,
            "front_y": source if frontkey == "front_y" else dark,
            "left": dark,
            "front_x": source if frontkey == "front_x" else dark,
            "dark": dark,
        },
        source,
        size,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("all eight original section sources are required")
    facing = props.get("Facing")
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    axis = "x" if facing in ("S", "N") else "y"
    x0, x1, y0, y1 = BODY_BOUNDS[name]
    if axis == "x":
        # Source grid cells meet at the actual shared section plane.
        if gx == 0:
            x1 = 0.5287
        else:
            x0 -= 0.001
        y0 += 0.035
        front = y1
    else:
        if gy == 0:
            y1 = 0.5246
        else:
            y0 -= 0.001
        x0 += 0.035
        front = x1
    source = _source_material(images, name, values, image, (35, 35, 33))
    dark = _dark_finish(images, name, image)
    bounds = (x0, x1, y0, y1, Z0, Z1)
    positive_grid = gx == 1 if axis == "x" else gy == 1
    materials = {
        "bottom": dark,
        "top": source,
        "back": dark,
        "front_y": source if axis == "x" else dark,
        "front_x": source if axis == "y" else dark,
        "left": dark,
        "dark": dark,
    }
    if positive_grid:
        materials["front_x" if axis == "x" else "front_y"] = (
            "VENT_X" if axis == "x" else "VENT_Y"
        )
    m = Mesh()
    _box(m, bounds, materials, source, tuple(values[6:8]))
    for door in DOOR_LAYOUTS[name]:
        adjusted = (door[0] + 0.004, door[1] - 0.004, door[2] + 0.004, door[3] - 0.004)
        _door_box(m, axis, adjusted, front, source, dark, tuple(values[6:8]))
    bolt = name in {
        "robin_furniture01_36",
        "robin_furniture01_37",
        "robin_furniture01_38",
        "robin_furniture01_39",
    }
    for center, z in HANDLE_LAYOUTS[name]:
        _handle(m, axis, center, z, front, source, dark, tuple(values[6:8]), bolt=bolt)
    return (
        m,
        f"Ro-Miku MF-LCT two-cell counter section; {facing} facing, grid {gx},{gy}, source-textured ribbed cap and cabinet face, {len(DOOR_LAYOUTS[name])} finite door panels, {12 if positive_grid else 0} recessed vent slots at positive end.",
    )
