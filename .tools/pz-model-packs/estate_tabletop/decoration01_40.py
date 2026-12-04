"""Finite tabletop still life fitted to Estate 39 Ro-Miku MD-FP art."""

import hashlib
import json
import math
import numpy as np
from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_decoration01_40_"
NAMES = {f"robin_decoration01_{i}" for i in range(40, 44)}
K = 78.383666
BASE = 34 / 96 * math.sqrt(6)
SOURCE = {
    "robin_decoration01_40": {
        "values": [795, 957, 63, 59, 24, 111, 128, 256],
        "facing": "E",
        "hash": "c3fb1e760ab2b14d6dc61fdc3cb0a3832c9a8abd901677325eaf49e6061f28aa",
    },
    "robin_decoration01_41": {
        "values": [864, 909, 63, 59, 39, 111, 128, 256],
        "facing": "S",
        "hash": "b4d4ae5ab19cbece845b14783330be3b4b006978aee7283679b4aa12989aaaa1",
    },
    "robin_decoration01_42": {
        "values": [935, 791, 63, 59, 46, 122, 128, 256],
        "facing": "W",
        "hash": "99bacf38e32ee018156f47fab820c027a4e5c9d89c5ea1c927896c9fc5891510",
    },
    "robin_decoration01_43": {
        "values": [935, 852, 63, 59, 17, 122, 128, 256],
        "facing": "N",
        "hash": "f9169ef9141d53da44303fee44c3fcc6e7a0753dd9e9b4a57cfba17191826f1f",
    },
}

# Crop-local source regions: bottles, fruit, serving bowls, dessert and cups.
REGIONS = {
    "bottle_teal": (0, 12, 7, 50),
    "bottle_rose": (5, 5, 15, 48),
    "leaf": (0, 42, 7, 50),
    "pear": (12, 6, 29, 28),
    "citrus_slice": (24, 13, 41, 30),
    "red_fruit": (33, 1, 49, 18),
    "strawberry": (47, 1, 62, 20),
    "bowl_leaves": (24, 0, 36, 8),
    "grapes": (37, 10, 58, 36),
    "main_bowl": (12, 15, 63, 49),
    "dessert": (12, 37, 31, 49),
    "dessert_bowl": (10, 43, 31, 59),
    "cup_rose": (30, 35, 40, 51),
    "cup_tan": (39, 34, 50, 51),
}


def _digest(values, image):
    return hashlib.sha256(
        json.dumps(list(values[2:])).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _pixel_xy(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _roi_image(image, box, key, images):
    patch = image.crop(box).convert("RGBA")
    pixels = list(patch.getdata())
    opaque = [p for p in pixels if p[3] >= 128]
    if not opaque:
        raise ValueError(f"source region is transparent: {key}")
    # Extend the nearest source color into crop transparency so modeled solids stay opaque.
    width, height = patch.size
    points = [i for i, p in enumerate(pixels) if p[3] >= 128]
    for i, pixel in enumerate(pixels):
        if pixel[3] >= 128:
            continue
        x, y = i % width, i // width
        nearest = min(
            points, key=lambda j: (j % width - x) ** 2 + (j // width - y) ** 2
        )
        p = pixels[nearest]
        pixels[i] = p[0], p[1], p[2], 255
    patch.putdata([(r, g, b, 255) for r, g, b, _ in pixels])
    images.setdefault(key, patch)
    return key


def _finish_swatch(image, color, size=4):
    pixels = np.asarray(image.convert("RGBA")).astype(float)
    size = min(size, image.width, image.height)
    patches = np.lib.stride_tricks.sliding_window_view(
        pixels, (size, size), axis=(0, 1)
    )
    error = np.abs(patches[:, :, :3] - np.asarray(color)[:, None, None]).mean(
        axis=(2, 3, 4)
    )
    error += (255 - patches[:, :, 3].min(axis=(2, 3))) * 4
    y, x = np.unravel_index(error.argmin(), error.shape)
    patch = pixels[y : y + size, x : x + size, :3]
    rgb = np.clip(
        np.asarray(color) + np.clip(patch - patch.mean(axis=(0, 1)), -24, 24), 0, 255
    )
    return Image.fromarray(rgb.astype(np.uint8)).convert("RGBA")


def _sample(image, box, key, images):
    crop = image.crop(box).convert("RGBA")
    rows = [p[:3] for p in crop.getdata() if p[3] >= 128]
    if not rows:
        raise ValueError(f"no opaque source finish for {key}")
    rgb = tuple(sorted(row[c] for row in rows)[len(rows) // 2] for c in range(3))
    images.setdefault(key, _finish_swatch(image.crop(box), rgb))
    return key


def _wood(image, box, key, images, dark=False):
    pixels = [p[:3] for p in image.crop(box).convert("RGBA").getdata()]
    brown = [p for p in pixels if p[0] > p[1] + 12 and p[1] > p[2] + 8]
    if dark:
        brown = [p for p in brown if p[0] < 150]
    if not brown:
        return _sample(image, box, key, images)
    rgb = tuple(sorted(row[c] for row in brown)[len(brown) // 2] for c in range(3))
    images.setdefault(key, _finish_swatch(image.crop(box), rgb))
    return key


def _region(name, mirror):
    x0, y0, x1, y1 = REGIONS[name]
    return (63 - x1, y0, 63 - x0, y1) if mirror else (x0, y0, x1, y1)


def _smooth_normal(point, center, radii):
    raw = tuple((point[i] - center[i]) / (radii[i] ** 2) for i in range(3))
    length = math.sqrt(sum(v * v for v in raw))
    return tuple(v / length for v in raw)


def _source_ellipsoid(
    mesh,
    image,
    values,
    name,
    box,
    zcenter,
    images,
    rings=4,
    sides=8,
    sum_hint=None,
    bottom_z=None,
    rz_override=None,
    flat_bottom_z=None,
    key_prefix=None,
    rear_color=None,
):
    x0, y0, x1, y1 = box
    width, height = x1 - x0, y1 - y0
    rx = width / (128 * math.sqrt(2))
    vertical_plane_radius = width / 4
    rz = math.sqrt(max((height / 2) ** 2 - vertical_plane_radius**2, 1.5**2)) / K
    if rz_override is not None:
        rz = rz_override
    if flat_bottom_z is not None:
        zcenter = flat_bottom_z + rz * 0.75
    material = _roi_image(
        image, box, (key_prefix or PREFIX) + name + "_" + str(values[0]), images
    )
    cu = values[4] + (x0 + x1) / 2
    cv = values[5] + (y0 + y1) / 2
    if sum_hint is None:
        cx, cy = _pixel_xy(cu, cv, zcenter)
    else:
        difference = (cu - 64) / 64
        cx, cy = (sum_hint + difference) / 2, (sum_hint - difference) / 2
        zcenter = (224 + 32 * sum_hint - cv) / K
    if bottom_z is not None:
        zcenter = bottom_z + rz
    center = (cx, cy, zcenter)
    radii = (rx, rx, rz)

    def vertex(phi, theta):
        return (
            cx + rx * math.cos(phi) * math.cos(theta),
            cy + rx * math.cos(phi) * math.sin(theta),
            zcenter + rz * math.sin(phi),
        )

    def uv(point):
        pu, pv = _project(point)
        local_u = pu - values[4] - x0
        local_v = pv - values[5] - y0
        return (
            max(0.0, min(1.0, (local_u - 0.5) / max(1, width - 1))),
            max(0.0, min(1.0, (local_v - 0.5) / max(1, height - 1))),
        )

    rear_material = material + "_back"
    if rear_color is not None:
        images.setdefault(rear_material, Image.new("RGBA", (8, 8), (*rear_color, 255)))

    def face(points, normals):
        visibility = sum(
            n[0] * 0.612372 + n[1] * 0.612372 + n[2] * 0.5 for n in normals
        ) / len(normals)
        if rear_color is None or visibility > 0.17:
            mesh.face(points, material, [uv(p) for p in points], normals)
        else:
            mesh.face(points, rear_material, normals=normals)

    if flat_bottom_z is None:
        rows = [
            [
                vertex(-math.pi / 2 + j * math.pi / rings, i * math.tau / sides)
                for i in range(sides)
            ]
            for j in range(1, rings)
        ]
    else:
        phi_min = math.asin((flat_bottom_z - zcenter) / rz)
        rows = [
            [
                vertex(
                    phi_min + j * (math.pi / 2 - phi_min) / rings, i * math.tau / sides
                )
                for i in range(sides)
            ]
            for j in range(rings)
        ]
    for i in range(sides):
        nxt = (i + 1) % sides
        high_pole = (cx, cy, zcenter + rz)
        upper = [rows[-1][i], rows[-1][nxt], high_pole]
        if flat_bottom_z is None:
            low_pole = (cx, cy, zcenter - rz)
            lower = [low_pole, rows[0][nxt], rows[0][i]]
            face(lower, [_smooth_normal(p, center, radii) for p in lower])
        else:
            lower_center = (cx, cy, flat_bottom_z)
            lower = [lower_center, rows[0][nxt], rows[0][i]]
            face(lower, [(0, 0, -1)] * 3)
        face(upper, [_smooth_normal(p, center, radii) for p in upper])
        for a, b in zip(rows, rows[1:]):
            points = [a[i], a[nxt], b[nxt], b[i]]
            face(points, [_smooth_normal(p, center, radii) for p in points])
    return (cx, cy, zcenter, rx, rz)


def _citrus_disc(mesh, image, values, box, sum_hint, images, name):
    x0, y0, x1, y1 = box
    radius = min(x1 - x0, y1 - y0) / (2 * 90.7)
    thickness = 0.024
    crop = _roi_image(image, box, PREFIX + name + "_face_" + str(values[0]), images)
    edge = _sample(image, box, PREFIX + name + "_rind_" + str(values[0]), images)
    u, v = values[4] + (x0 + x1) / 2, values[5] + (y0 + y1) / 2
    difference = (u - 64) / 64
    cx, cy = (sum_hint + difference) / 2, (sum_hint - difference) / 2
    z = (224 + 32 * sum_hint - v) / K
    projection_scale = math.sqrt(2 * 32**2 + K**2)
    inv_sqrt_two = math.sqrt(0.5)
    horizontal = (inv_sqrt_two, -inv_sqrt_two, 0.0)
    vertical = (-32 / projection_scale, -32 / projection_scale, K / projection_scale)
    cam = (
        K * inv_sqrt_two / projection_scale,
        K * inv_sqrt_two / projection_scale,
        32 * math.sqrt(2) / projection_scale,
    )
    # Rest the slice against the near side of the fruit pile.
    center = tuple(value + 0.12 * axis for value, axis in zip((cx, cy, z), cam))
    count = 16

    def point(angle, side):
        offset = thickness * 0.5 * side
        return tuple(
            center[k]
            + radius * (horizontal[k] * math.cos(angle) + vertical[k] * math.sin(angle))
            + cam[k] * offset
            for k in range(3)
        )

    front_center = tuple(center[k] + cam[k] * thickness * 0.5 for k in range(3))
    back_center = tuple(center[k] - cam[k] * thickness * 0.5 for k in range(3))

    def uv(p):
        pu, pv = _project(p)
        return (
            max(0.0, min(1.0, (pu - values[4] - x0 - 0.5) / max(1, x1 - x0 - 1))),
            max(0.0, min(1.0, (pv - values[5] - y0 - 0.5) / max(1, y1 - y0 - 1))),
        )

    rear = [point(i * math.tau / count, -1) for i in range(count)]
    front = [point(i * math.tau / count, 1) for i in range(count)]
    for i in range(count):
        nxt = (i + 1) % count
        front_face = [front_center, front[nxt], front[i]]
        mesh.face(front_face, crop, [uv(p) for p in front_face], [cam] * 3)
        back_face = [back_center, rear[i], rear[nxt]]
        mesh.face(
            back_face, crop, [uv(p) for p in back_face], [tuple(-x for x in cam)] * 3
        )
        side = [front[i], front[nxt], rear[nxt], rear[i]]
        expected = tuple(
            horizontal[k] * math.cos((i + 0.5) * math.tau / count)
            + vertical[k] * math.sin((i + 0.5) * math.tau / count)
            for k in range(3)
        )
        a, b, c = side[:3]
        ab = tuple(b[k] - a[k] for k in range(3))
        ac = tuple(c[k] - a[k] for k in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[k] * expected[k] for k in range(3)) < 0:
            side.reverse()
        mesh.face(side, edge)


def _lathe(
    mesh, cx, cy, zbase, profile, material_keys, images, sides=14, top_fill=None
):
    rings = []
    for radius, height in profile:
        rings.append(
            [
                (
                    cx + radius * math.cos(i * math.tau / sides),
                    cy + radius * math.sin(i * math.tau / sides),
                    zbase + height,
                )
                for i in range(sides)
            ]
        )
    outer_count = next(
        (i for i, p in enumerate(profile) if i and p[0] < profile[i - 1][0]),
        len(profile),
    )
    # The open profile runs from the underside edge, over the rim, to the inner floor.
    for ridx, (a, b) in enumerate(zip(rings, rings[1:])):
        key = material_keys[min(ridx, len(material_keys) - 1)]
        for i in range(sides):
            nxt = (i + 1) % sides
            points = [a[i], a[nxt], b[nxt], b[i]]
            if ridx < outer_count:
                desired = (
                    math.cos((i + 0.5) * math.tau / sides),
                    math.sin((i + 0.5) * math.tau / sides),
                    0,
                )
            elif ridx == outer_count:
                desired = (0, 0, 1)
            else:
                desired = (
                    -math.cos((i + 0.5) * math.tau / sides),
                    -math.sin((i + 0.5) * math.tau / sides),
                    0,
                )
            va = tuple(points[1][k] - points[0][k] for k in range(3))
            vb = tuple(points[2][k] - points[0][k] for k in range(3))
            normal = (
                va[1] * vb[2] - va[2] * vb[1],
                va[2] * vb[0] - va[0] * vb[2],
                va[0] * vb[1] - va[1] * vb[0],
            )
            if sum(normal[k] * desired[k] for k in range(3)) < 0:
                points.reverse()
            mesh.face(points, key)
    # Separate caps close the underside and cavity floor without a nonmanifold bottom ring.
    outer = rings[0]
    inner = rings[-1]
    for ring, material, reverse in (
        (outer, material_keys[0], True),
        (inner, material_keys[-1], False),
    ):
        center = (cx, cy, zbase + (profile[0][1] if reverse else profile[-1][1]))
        for i in range(sides):
            nxt = (i + 1) % sides
            tri = (
                [center, ring[nxt], ring[i]]
                if reverse
                else [center, ring[i], ring[nxt]]
            )
            mesh.face(tri, material)


def _closed_vessel(mesh, cx, cy, zbase, profile, material, sides=10, top_material=None):
    rings = [
        [
            (
                cx + radius * math.cos(i * math.tau / sides),
                cy + radius * math.sin(i * math.tau / sides),
                zbase + height,
            )
            for i in range(sides)
        ]
        for radius, height in profile
    ]
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            va = tuple(points[1][k] - points[0][k] for k in range(3))
            vb = tuple(points[2][k] - points[0][k] for k in range(3))
            normal = (
                va[1] * vb[2] - va[2] * vb[1],
                va[2] * vb[0] - va[0] * vb[2],
                va[0] * vb[1] - va[1] * vb[0],
            )
            midx = (points[0][0] + points[1][0]) / 2 - cx
            midy = (points[0][1] + points[1][1]) / 2 - cy
            if normal[0] * midx + normal[1] * midy < 0:
                points.reverse()
            mesh.face(points, material)
    for ring, height, reverse, cap_material in (
        (rings[0], profile[0][1], True, material),
        (rings[-1], profile[-1][1], False, top_material or material),
    ):
        center = (cx, cy, zbase + height)
        for i in range(sides):
            j = (i + 1) % sides
            face = [center, ring[j], ring[i]] if reverse else [center, ring[i], ring[j]]
            mesh.face(face, cap_material)


def _center_from_box(box, values, z):
    x0, y0, x1, y1 = box
    return _pixel_xy(values[4] + (x0 + x1) / 2, values[5] + (y0 + y1) / 2, z)


def _add_lathed_bowl(
    mesh,
    image,
    values,
    name,
    outer_box,
    radius,
    height,
    images,
    mirror=False,
    key_prefix=None,
):
    cx, cy = _center_from_box(outer_box, values, BASE + height / 2)
    wood_box = _region("main_bowl", mirror)
    prefix = key_prefix or PREFIX
    wood = _wood(image, wood_box, prefix + name + "_wood", images)
    dark = _wood(image, wood_box, prefix + name + "_inside", images, dark=True)
    rim = _wood(image, wood_box, prefix + name + "_rim", images)
    profile = [
        (radius * 0.48, 0.00),
        (radius * 0.63, height * 0.14),
        (radius * 0.86, height * 0.45),
        (radius, height * 0.96),
        (radius * 0.98, height),
        (radius * 0.90, height),
        (radius * 0.71, height * 0.43),
        (radius * 0.25, height * 0.23),
    ]
    _lathe(
        mesh,
        cx,
        cy,
        BASE,
        profile,
        [wood, wood, wood, rim, rim, dark, dark, dark],
        images,
        sides=16,
    )
    return cx, cy


def _build(name, props, values, image, images):
    facing = SOURCE[name]["facing"]
    mirror = facing in ("S", "N")
    mesh = Mesh()
    parts = []
    crop = image.convert("RGBA")

    # The broad open wooden serving bowl supports a low, source-matched fruit cluster.
    main_bowl_box = _region("main_bowl", mirror)
    bowl = Mesh()
    bowl_xy = _add_lathed_bowl(
        bowl,
        crop,
        values,
        "main",
        main_bowl_box,
        0.235,
        0.19,
        images,
        mirror,
        PREFIX + name + "_",
    )
    bowl_sum = sum(bowl_xy)
    mesh.add(bowl)
    parts.append(("main serving bowl", bowl))

    # Bottles are separate supported vessels; their sources show colored glass and raised necks.
    for label, region_name, body_height, shade in (
        ("teal bottle", "bottle_teal", 0.49, "teal"),
        ("rose bottle", "bottle_rose", 0.54, "rose"),
    ):
        box = _region(region_name, mirror)
        bcx, bcy = _center_from_box(box, values, BASE + body_height / 2)
        width = box[2] - box[0]
        radius = width / (128 * math.sqrt(2))
        glass = _sample(crop, box, PREFIX + name + "_" + shade + "_glass", images)
        profile = [
            (radius * 0.68, 0.0),
            (radius * 0.88, body_height * 0.08),
            (radius, body_height * 0.22),
            (radius * 0.96, body_height * 0.60),
            (radius * 0.62, body_height * 0.76),
            (radius * 0.35, body_height * 0.82),
            (radius * 0.32, body_height * 0.96),
            (radius * 0.46, body_height * 0.98),
            (radius * 0.46, body_height),
        ]
        vessel = Mesh()
        _closed_vessel(vessel, bcx, bcy, BASE, profile, glass, sides=10)
        front = _roi_image(
            crop, box, PREFIX + name + "_" + shade + "_bottle_front", images
        )
        for i, (points, _, _) in enumerate(vessel.faces):
            if len(points) != 4 or sum(x - bcx + y - bcy for x, y, z in points) <= 0:
                continue
            uv = []
            for point in points:
                u, v = _project(point)
                uv.append(
                    (
                        max(0, min(1, (u - values[4] - box[0]) / (box[2] - box[0]))),
                        max(0, min(1, (v - values[5] - box[1]) / (box[3] - box[1]))),
                    )
                )
            vessel.faces[i] = (points, front, uv)
        mesh.add(vessel)
        parts.append((label, vessel))

    # A thin green leaf cluster is source-visible beside the bottle bases.
    leaf_box = _region("leaf", mirror)
    leaf_z = BASE + math.sqrt((12 / 2) ** 2 - (12 / 4) ** 2) / K
    leaf_mesh = Mesh()
    _source_ellipsoid(
        leaf_mesh,
        crop,
        values,
        "leaf",
        leaf_box,
        leaf_z,
        images,
        rings=4,
        sides=8,
        flat_bottom_z=BASE,
        key_prefix=PREFIX + name + "_",
    )
    mesh.add(leaf_mesh)
    parts.append(("green leaf cluster", leaf_mesh))

    bowl_leaf = Mesh()
    bowl_leaf_box = _region("bowl_leaves", mirror)
    _source_ellipsoid(
        bowl_leaf,
        crop,
        values,
        "fruit_leaf",
        bowl_leaf_box,
        BASE + 0.2,
        images,
        rings=4,
        sides=8,
        sum_hint=bowl_sum - 0.08,
        key_prefix=PREFIX + name + "_",
    )
    bowl_leaf = bowl_leaf.transformed(dz=-0.046)
    mesh.add(bowl_leaf)
    parts.append(("fruit leaves", bowl_leaf))

    # Small pink serving bowl and its pink topping remain a separate supported set.
    dessert_bowl = Mesh()
    dessert_box = _region("dessert_bowl", mirror)
    dcx, dcy = _center_from_box(dessert_box, values, BASE + 0.075)
    small_wood = _wood(crop, dessert_box, PREFIX + name + "_dessert_wood", images)
    small_inner = _sample(
        crop, _region("dessert", mirror), PREFIX + name + "_dessert_inside", images
    )
    small_rim = _sample(
        crop, _region("dessert_bowl", mirror), PREFIX + name + "_dessert_rim", images
    )
    profile = [
        (0.045, 0.00),
        (0.083, 0.05),
        (0.115, 0.12),
        (0.098, 0.12),
        (0.072, 0.055),
        (0.027, 0.035),
    ]
    _lathe(
        dessert_bowl,
        dcx,
        dcy,
        BASE,
        profile,
        [small_wood, small_wood, small_rim, small_rim, small_inner, small_inner],
        images,
        sides=8,
    )
    mesh.add(dessert_bowl)
    parts.append(("small dessert bowl", dessert_bowl))
    sweet = Mesh()
    sweet_box = _region("dessert", mirror)
    dessert_sum = sum(_center_from_box(dessert_box, values, BASE + 0.075))
    _source_ellipsoid(
        sweet,
        crop,
        values,
        "pink_dessert",
        sweet_box,
        BASE + 0.175,
        images,
        rings=4,
        sides=8,
        sum_hint=dessert_sum,
        bottom_z=BASE + 0.025,
        rz_override=0.07,
        key_prefix=PREFIX + name + "_",
    )
    mesh.add(sweet)
    parts.append(("pink dessert", sweet))

    # The two white cups have visible tinted contents; their bodies are closed finite vessels.
    for label, region_name, tint_region, height in (
        ("rose cup", "cup_rose", (30, 34, 41, 42), 0.20),
        ("tan cup", "cup_tan", (39, 33, 51, 42), 0.20),
    ):
        box = _region(region_name, mirror)
        tint_box = (
            (63 - tint_region[2], tint_region[1], 63 - tint_region[0], tint_region[3])
            if mirror
            else tint_region
        )
        ccx, ccy = _center_from_box(box, values, BASE + height / 2)
        w = box[2] - box[0]
        r = w / (128 * math.sqrt(2)) * 0.86
        ceramic_box = _region("cup_rose", mirror)
        body = _sample(
            crop,
            ceramic_box,
            PREFIX + name + "_" + label.replace(" ", "_") + "_body",
            images,
        )
        interior = _sample(
            crop,
            tint_box,
            PREFIX + name + "_" + label.replace(" ", "_") + "_fill",
            images,
        )
        cup = Mesh()
        wall = [
            (r * 0.72, 0.0),
            (r * 0.92, 0.025),
            (r, height),
            (r * 0.83, height),
            (r * 0.70, 0.04),
            (r * 0.32, 0.025),
        ]
        _lathe(
            cup, ccx, ccy, BASE, wall, [body, body, body, body, body], images, sides=10
        )
        mesh.add(cup)
        parts.append((label, cup))
        fill = Mesh()
        fill_z = BASE + height * 0.78
        fill_radius = r * 0.82
        _closed_vessel(
            fill,
            ccx,
            ccy,
            fill_z - 0.004,
            [(fill_radius, 0.0), (fill_radius, 0.008)],
            interior,
            sides=10,
        )
        mesh.add(fill)
        parts.append((label + " contents", fill))

    lower_fruit = (
        (-0.067, 0.022, 0.105, (171, 118, 58)),
        (0.059, 0.067, 0.105, (153, 73, 42)),
        (0.037, -0.073, 0.087, (186, 142, 62)),
        (-0.064, -0.082, 0.081, (111, 126, 52)),
    )
    for i, (dx, dy, radius, color) in enumerate(lower_fruit):
        mat = PREFIX + name + f"_lower_fruit_{i}"
        images[mat] = Image.new("RGBA", (2, 2), (*color, 255))
        fruit = Mesh()
        # Extend each fruit to the sloping bowl floor while supporting the layer above.
        depth = radius * 0.91 * (0.238, 0.203, 0.365, 0.374)[i]
        fruit.ellipsoid(
            bowl_xy[0] + dx,
            bowl_xy[1] + dy,
            BASE + 0.189 - depth,
            radius,
            radius * 0.91,
            radius * 0.91 + depth,
            mat,
            9,
            4,
        )
        mesh.add(fruit)
        parts.append((f"lower fruit {i}", fruit))

    # Separate rounded fruit forms sit within and overlap the serving bowl rim.
    fruit_data = [
        ("yellow pear", "pear", BASE + 0.31, -0.07, (212, 170, 87)),
        ("red fruit", "red_fruit", BASE + 0.36, -0.10, (170, 88, 56)),
        ("strawberry", "strawberry", BASE + 0.34, 0.06, (183, 62, 47)),
    ]
    for label, region_name, z, depth, color in fruit_data:
        box = _region(region_name, mirror)
        fruit = Mesh()
        _source_ellipsoid(
            fruit,
            crop,
            values,
            label.replace(" ", "_"),
            box,
            z,
            images,
            rings=4,
            sides=8,
            sum_hint=bowl_sum + depth,
            rear_color=color,
            key_prefix=PREFIX + name + "_",
        )
        if label == "red fruit":
            fruit = fruit.transformed(dz=-0.006)
        mesh.add(fruit)
        parts.append((label, fruit))

    citrus = Mesh()
    citrus_box = _region("citrus_slice", mirror)
    _citrus_disc(citrus, crop, values, citrus_box, bowl_sum, images, name)
    mesh.add(citrus)
    parts.append(("citrus wheel", citrus))

    # Individual grapes preserve the source cluster's many rounded berries.
    grape_centers = [
        (40, 13),
        (46, 12),
        (52, 14),
        (39, 19),
        (45, 18),
        (51, 20),
        (56, 20),
        (38, 25),
        (44, 25),
        (50, 26),
        (55, 27),
        (40, 31),
        (46, 32),
        (51, 32),
    ]
    for index, (u, v) in enumerate(grape_centers):
        if mirror:
            u = 62.5 - u
        rbox = (max(0, u - 4), max(0, v - 4), min(63, u + 5), min(59, v + 5))
        grape = Mesh()
        _source_ellipsoid(
            grape,
            crop,
            values,
            f"grape{index:02d}",
            rbox,
            BASE + 0.285,
            images,
            rings=3,
            sides=5,
            sum_hint=bowl_sum + 0.09 + (index % 3) * 0.032,
            rear_color=(53 + (index % 4) * 3, 47, 84 + (index % 3) * 4),
            key_prefix=PREFIX + name + "_",
        )
        mesh.add(grape)
        parts.append((f"grape {index + 1}", grape))

    mesh.components = parts
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = SOURCE[name]
    if list(values) != spec["values"] or props.get("Facing") != spec["facing"]:
        raise ValueError("source metadata changed for " + name)
    if props.get("GroupName") != "Ro-Miku MD-FP" or props.get("CustomName") != "Dec":
        raise ValueError("unexpected movable identity for " + name)
    if props.get("Surface") != "34" or not all(
        props.get(key) == ""
        for key in ("IsTableTop", "IsSurfaceOffset", "BlocksPlacement", "IsMoveAble")
    ):
        raise ValueError("tabletop placement metadata changed for " + name)
    if _digest(values, image) != spec["hash"]:
        raise ValueError("source pixels changed for " + name)
    mesh = _build(name, props, values, image, images)
    for key in {key for _, key, _ in mesh.faces}:
        if key.endswith("_back") or "_lower_fruit_" in key:
            color = images[key].getpixel((0, 0))[:3]
            images[key] = _finish_swatch(image, color)
    # The mapped service sits on the raised 47-unit kitchen counter.
    rise = (47 - 34) * math.sqrt(6) / 96
    parts = mesh.components
    mesh = mesh.transformed(dz=rise)
    mesh.components = [(label, part.transformed(dz=rise)) for label, part in parts]
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Finite source-finished tabletop fruit-and-dessert service with open bowls, cups, bottles and individually modeled fruit; rests on the 47-unit kitchen counter",
    )
