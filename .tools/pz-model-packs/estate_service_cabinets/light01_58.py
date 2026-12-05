"""Source-shaped VAX-P appliance frame, control pad and folded linens."""

from __future__ import annotations

import math

import hashlib

from PIL import Image
import numpy as np

from model_geometry import Mesh

PREFIX = "estate_vaxp_dec_"
NAMES = {"robin_furniture_light01_58", "robin_furniture_light01_59"}
BASE_Z = 34 / 96 * math.sqrt(6)
TOP_Z = 1.2303
OUTER = (-0.3028, 0.1228, -0.4419, 0.4829)
EXPECTED = {
    "robin_furniture_light01_58": (
        (0, 899, 88, 66, 13, 106, 128, 256),
        "20ec5c02a1ce2696b16842652aef57ec8b7c2d34aea7857cd86f7b347845cc1c",
    ),
    "robin_furniture_light01_59": (
        (404, 919, 88, 66, 25, 106, 128, 256),
        "e9267f2aab40894136cd453efa2622f470babdbcc14ab46c04dcc8a9bbbae59b",
    ),
}


def _hash(values, image):
    import json

    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _sample(image, bounds, predicate):
    pixels = np.asarray(image.crop(bounds)).copy()
    mask = np.array([[p[3] > 180 and predicate(tuple(map(int, p[:3]))) for p in row] for row in pixels])
    if not mask.any():
        raise ValueError(f"No qualifying VAX-P finish in {bounds}")
    side = min(6, *mask.shape)
    counts = np.lib.stride_tricks.sliding_window_view(mask, (side, side)).sum(axis=(-1,-2))
    y,x = np.unravel_index(counts.argmax(), counts.shape)
    patch = pixels[y:y+side,x:x+side,:3].copy()
    patch[~mask[y:y+side,x:x+side]] = np.median(pixels[mask,:3],axis=0)
    return patch


def _material(images, image, key, bounds, predicate, exposure=1.0):
    name = PREFIX + key
    if name not in images:
        patch = _sample(image, bounds, predicate)
        images[name] = Image.fromarray(np.clip(patch * exposure,0,255).astype(np.uint8)).convert("RGBA")
    return name


def _box(mesh, bounds, mat):
    if isinstance(mat, str):
        mesh.box(*bounds, mat)
        return
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, key in (
        ((a, d, c, b), "bottom"),
        ((e, f, g, h), "top"),
        ((a, b, f, e), "south"),
        ((d, h, g, c), "north"),
        ((a, e, h, d), "west"),
        ((b, c, g, f), "east"),
    ):
        material = mat[key]
        uv = (
            [_project_uv(point) for point in points]
            if material.startswith(PREFIX + "projected_")
            else None
        )
        mesh.face(points, material, uv)


def _project_uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 127
    v = (224 + 32 * (x + y) - 78.383666 * z) / 255
    return min(1.0, max(0.0, u)), min(1.0, max(0.0, v))


def _projection_field(source, exposure, fallback):
    field = Image.new("RGBA", (128, 256), tuple(fallback) + (255,))
    field.alpha_composite(source)
    pixels = field.load()
    for y in range(field.height):
        for x in range(field.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (
                min(255, round(r * exposure)),
                min(255, round(g * exposure)),
                min(255, round(b * exposure)),
                255,
            )
    return field


def _oriented(mesh, facing):
    if facing not in ("E", "S"):
        raise ValueError(f"Unsupported VAX-P facing: {facing}")
    if facing == "E":
        return mesh
    reflected = Mesh()
    for points, material, uv in mesh.faces:
        transformed = [(p[1], p[0], p[2]) for p in points]
        if material.startswith(PREFIX + "projected_"):
            uv = [_project_uv(point) for point in transformed]
        reflected.face(transformed, material, uv)
    return reflected


def _closed_positive(mesh):
    edges = {}
    for face_i, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            edge = tuple(sorted((a, b)))
            edges.setdefault(edge, []).append((face_i, 1 if (a, b) == edge else -1))
    bad = [(edge, uses) for edge, uses in edges.items() if len(uses) != 2]
    if bad:
        raise ValueError(
            f"VAX-P contains open or nonmanifold component edges: {bad[:5]}"
        )
    graph = {i: [] for i in range(len(mesh.faces))}
    for uses in edges.values():
        (a, da), (b, db) = uses
        same = da == db
        graph[a].append((b, same))
        graph[b].append((a, same))
    flips, components = {}, []
    for start in graph:
        if start in flips:
            continue
        flips[start] = False
        stack, component = [start], []
        while stack:
            a = stack.pop()
            component.append(a)
            for b, needed in graph[a]:
                expected = flips[a] ^ needed
                if b not in flips:
                    flips[b] = expected
                    stack.append(b)
                elif flips[b] != expected:
                    raise ValueError("VAX-P component is non-orientable")
        components.append(component)
    for i, flip in flips.items():
        if flip:
            pts, mat, uv = mesh.faces[i]
            mesh.faces[i] = (pts[::-1], mat, uv[::-1])
    for component in components:
        volume = 0.0
        for i in component:
            pts = mesh.faces[i][0]
            for j in range(1, len(pts) - 1):
                a, b, c = pts[0], pts[j], pts[j + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if volume < 0:
            for i in component:
                pts, mat, uv = mesh.faces[i]
                mesh.faces[i] = (pts[::-1], mat, uv[::-1])


def _canonical(image, source, name, images):
    frame_top = _material(
        images,
        image,
        "frame_top",
        (28, 119, 70, 144),
        lambda c: min(c) > 160 and max(c) - min(c) < 20,
    )
    frame_side = _material(
        images,
        image,
        "frame_side",
        (20, 130, 62, 165),
        lambda c: 105 < sum(c) // 3 < 175 and max(c) - min(c) < 20,
        1.08,
    )
    black = _material(
        images, image, "panel_underside", (68, 132, 88, 150), lambda c: max(c) < 25
    )
    graphite = _material(
        images, image, "graphite_screen", (43, 108, 64, 126),
        lambda c: 35 < min(c) and max(c) < 115 and max(c) - min(c) < 16,
    )
    teal = _material(
        images,
        image,
        "cyan_controls",
        (68, 120, 84, 140),
        lambda c: c[1] > c[0] * 2 and c[2] > c[0] * 2,
        1.22,
    )
    linen = _material(
        images,
        image,
        "folded_linen",
        (18, 145, 47, 171),
        lambda c: min(c) > 190 and max(c) - min(c) < 35,
    )
    seam = _material(
        images,
        image,
        "linen_seams",
        (19, 153, 51, 170),
        lambda c: 150 < sum(c) // 3 < 205 and max(c) - min(c) < 30,
    )
    projected_top = PREFIX + "projected_top_" + name
    projected_side = PREFIX + "projected_side_" + name
    images.setdefault(projected_top, _projection_field(source, 1.08, (192, 192, 192)))
    images.setdefault(projected_side, _projection_field(source, 1.10, (192, 192, 192)))

    mesh = Mesh()
    x0, x1, y0, y1 = OUTER
    # Side housings and the far bridge form the load-bearing outer chassis.
    chassis = {
        "bottom": frame_side,
        "top": projected_top,
        "south": frame_side,
        "north": projected_side,
        "west": frame_side,
        "east": projected_side,
    }
    _box(mesh, (x0, x0 + 0.095, y0 + 0.06, 0.335, BASE_Z, TOP_Z), chassis)
    # The visible side housing has a real recessed service aperture under its pad.
    _box(mesh, (x1 - 0.095, x1, y0 + 0.06, 0.335, BASE_Z, 1.02), chassis)
    _box(mesh, (x1 - 0.095, x1, y0 + 0.06, 0.335, 1.10, TOP_Z), chassis)
    _box(mesh, (x1 - 0.095, x1, y0 + 0.06, -0.225, 1.015, 1.105), chassis)
    _box(mesh, (x1 - 0.095, x1, -0.085, 0.335, 1.015, 1.105), chassis)
    _box(mesh, (x0 + 0.005, x1 - 0.005, y0, y0 + 0.115, BASE_Z, TOP_Z), chassis)
    _box(mesh, (x0 + 0.085, x1 - 0.085, 0.295, 0.335, 1.166, TOP_Z), chassis)
    # The charcoal pad is a finite body with an inset top and a black lower gap.
    _box(mesh, (x0 + 0.09, x1 - 0.09, y0 + 0.105, 0.22, 1.035, 1.195), black)
    _box(
        mesh,
        (x0 + 0.10, x1 - 0.02, y0 + 0.115, 0.205, 1.195, 1.220),
        {
            "bottom": black,
            "top": graphite,
            "south": black,
            "north": graphite,
            "west": black,
            "east": graphite,
        },
    )
    outer = ((x0 + 0.119, y0 + 0.13), (x1 - 0.054, y0 + 0.13),
             (x1 - 0.054, 0.186), (x0 + 0.119, 0.186))
    inner = ((x0 + 0.132, y0 + 0.143), (x1 - 0.067, y0 + 0.143),
             (x1 - 0.067, 0.173), (x0 + 0.132, 0.173))
    low, high = 1.219, 1.226
    for i in range(4):
        j = (i + 1) % 4
        a, b, c, d = outer[i], outer[j], inner[j], inner[i]
        mesh.face([(*a, high), (*b, high), (*c, high), (*d, high)], black)
        mesh.face([(*d, low), (*c, low), (*b, low), (*a, low)], black)
        mesh.face([(*a, low), (*b, low), (*b, high), (*a, high)], black)
        mesh.face([(*c, low), (*d, low), (*d, high), (*c, high)], black)
    # The near control brow has three cyan switches; the central slot below stays open.
    for y in (0.25, 0.28, 0.31):
        _box(mesh, (x1 - 0.001, x1 + 0.002, y, y + 0.014, 1.16, 1.18), teal)
    _box(mesh, (x0 + 0.13, x1 - 0.13, -0.265, -0.235, 1.220, 1.228), teal)
    # Dark inner surfaces sit behind the actual lower-front aperture.
    _box(mesh, (x1 - 0.085, x1 - 0.065, -0.23, -0.08, 1.02, 1.10), black)
    # Two under-pad cross rails connect the dark body to the chassis sides.
    for y in (y0 + 0.15, 0.22):
        _box(mesh, (x0 + 0.075, x1 - 0.075, y, y + 0.025, 0.985, 1.045), frame_side)
    # A narrow ledge sits below the service opening without filling it.
    _box(mesh, (x0 + 0.092, x1 - 0.092, 0.265, 0.31, 0.97, 0.995), frame_top)
    # Paired folded cloth blocks rest on the same Surface=34 support datum.
    for xa, xb in ((x0 + 0.005, x0 + 0.198), (x0 + 0.207, x1 - 0.005)):
        _box(mesh, (xa, xb, 0.345, y1, BASE_Z, 0.903), linen)
        _box(mesh, (xa + 0.004, xb - 0.004, 0.35, y1 - 0.004, 0.903, 0.932), linen)
        _box(mesh, (xa + 0.008, xb - 0.008, 0.355, y1 - 0.008, 0.932, 0.958), seam)
        _box(mesh, (xa + 0.012, xb - 0.012, 0.36, y1 - 0.012, 0.958, 0.986), linen)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    expected, digest = EXPECTED[name]
    if tuple(values) != expected or _hash(values, image) != digest:
        raise ValueError(f"VAX-P source art drift: {name}")
    if props.get("GroupName") != "Ro-Miku VAX-P" or props.get("CustomName") != "Dec":
        raise ValueError(f"Unexpected VAX-P identity: {name} {props}")
    if props.get("Facing") not in ("E", "S") or props.get("Surface") != "34":
        raise ValueError(
            f"Unexpected VAX-P orientation/support metadata: {name} {props}"
        )
    if source_art is not None:
        for other in NAMES:
            other_values, other_image = source_art[other]
            other_expected, other_hash = EXPECTED[other]
            if (
                tuple(other_values) != other_expected
                or _hash(other_values, other_image) != other_hash
            ):
                raise ValueError(f"VAX-P paired source art drift: {other}")
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    canonical_art = canvas
    if source_art and "robin_furniture_light01_58" in source_art:
        source_values, source_crop = source_art["robin_furniture_light01_58"]
        canonical_art = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canonical_art.alpha_composite(source_crop, (source_values[4], source_values[5]))
    mesh = _oriented(_canonical(canonical_art, canvas, name, images), props["Facing"])
    _closed_positive(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"VAX-P triangle budget exceeded: {name}")
    return (
        mesh,
        "Source-shaped VAX-P decor appliance with raised light frame, inset charcoal panel, cyan controls, open service slot, and paired folded linens",
    )
