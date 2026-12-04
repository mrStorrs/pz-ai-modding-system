"""Finite, source-fitted espresso machine for the two Ro-Miku facings."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
PREFIX = "estate_robin_deluxe_espresso_"
NAMES = ("robin_decoration01_16", "robin_decoration01_17")
BASE = 34 / 96 * 2.4494896
K = 78.383666
BOUNDS = (-0.3845, 0.1505, -0.195, 0.305)
TOP = 1.525
BODY_FRONT = -0.10
FASCIA_BOTTOM = 1.335
BASE_FRONT = 0.055
BASE_SIDE = 0.36
BASE_SKIRT_TOP = 1.0


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _screen_uv(point):
    sx, sy = _project(point)
    return (min(1, max(0, (sx - 0.5) / 127)), min(1, max(0, (sy - 0.5) / 255)))


def _solid(images, source, name, label, color):
    key = PREFIX + name + "_" + label
    if key not in images:
        pixels = np.asarray(source.convert("RGBA")).astype(float)
        patches = np.lib.stride_tricks.sliding_window_view(pixels, (4, 4), axis=(0, 1))
        score = np.abs(patches[:, :, :3] - np.asarray(color)[:, None, None]).mean(
            axis=(2, 3, 4)
        )
        score += (255 - patches[:, :, 3].min(axis=(2, 3))) * 4
        y, x = np.unravel_index(score.argmin(), score.shape)
        patch = pixels[y : y + 4, x : x + 4, :3]
        rgb = np.asarray(color) + np.clip(patch - patch.mean(axis=(0, 1)), -12, 12)
        images[key] = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert(
            "RGBA"
        )
    return key


def _source_page(images, name, image, values, face):
    key = PREFIX + name + "_source_" + face
    if key in images:
        return key
    rgba = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    opaque = rgba[:, :, 3] >= 220
    base = (
        np.median(rgba[opaque, :3], axis=0)
        if np.any(opaque)
        else np.array((40, 40, 40))
    )
    page = np.empty((256, 128, 4), dtype=np.uint8)
    page[:, :, :3] = np.rint(base).astype(np.uint8)
    page[:, :, 3] = 255
    alpha = rgba[:, :, 3:4].astype(np.float32) / 255
    crop = rgba[:, :, :3].astype(np.float32) * alpha + base * (1 - alpha)
    gain = {"x": 1 / 0.755, "y": 1 / 0.79, "z": 1 / 0.95310889}[face]
    x, y = values[4:6]
    page[y : y + image.height, x : x + image.width, :3] = np.clip(
        np.rint(crop * gain), 0, 255
    ).astype(np.uint8)
    images[key] = Image.fromarray(page, "RGBA")
    return key


def _face(mesh, points, material, expected, projected=False):
    points = list(points)
    a, b, c = map(np.asarray, points[:3])
    if np.cross(b - a, c - a) @ np.asarray(expected) < 0:
        points.reverse()
    if projected:
        uv = [_screen_uv(p) for p in points]
    else:
        uv = [
            (
                0.5 + 0.42 * math.cos(i * math.tau / len(points)),
                0.5 + 0.42 * math.sin(i * math.tau / len(points)),
            )
            for i in range(len(points))
        ]
    mesh.face(points, material, uv)


def _split_t_junctions(faces):
    vertices = sorted({tuple(point) for points, _, _ in faces for point in points})
    result = []
    for points, material, uv in faces:
        new_points, new_uv = [], []
        for index, a in enumerate(points):
            b = points[(index + 1) % len(points)]
            ua, ub = uv[index], uv[(index + 1) % len(uv)]
            direction = np.asarray(b, dtype=float) - a
            length2 = float(direction @ direction)
            interior = []
            if length2 > 1e-18:
                for candidate in vertices:
                    offset = np.asarray(candidate, dtype=float) - a
                    t = float(offset @ direction) / length2
                    if (
                        1e-8 < t < 1 - 1e-8
                        and np.linalg.norm(offset - t * direction) < 1e-7
                    ):
                        interior.append((t, candidate))
            new_points.append(a)
            new_uv.append(ua)
            for t, candidate in sorted(interior):
                new_points.append(candidate)
                new_uv.append(
                    (ua[0] + t * (ub[0] - ua[0]), ua[1] + t * (ub[1] - ua[1]))
                )
        center = tuple(np.mean(np.asarray(new_points, dtype=float), axis=0))
        center_uv = tuple(np.mean(np.asarray(new_uv, dtype=float), axis=0))
        for index, a in enumerate(new_points):
            following = (index + 1) % len(new_points)
            result.append(
                (
                    [center, a, new_points[following]],
                    material,
                    [center_uv, new_uv[index], new_uv[following]],
                )
            )
    return result


def _box(mesh, bounds, images, source, solid, prefix="dark"):
    x0, x1, y0, y1, z0, z1 = bounds
    mesh.box(x0, x1, y0, y1, z0, z1, solid[prefix])


def _shell(mesh, source, solid):
    x0, xcap, y0, y1 = BOUNDS
    xbody = BODY_FRONT
    z0, zfac, zfascia, ztop = BASE, FASCIA_BOTTOM, 1.395, TOP
    ya, yb = -0.12, 0.245
    za, zb = 1.105, 1.335
    cavity_back = xbody - 0.14
    dark = solid["dark"]

    _face(
        mesh,
        [
            (x0, y0, z0),
            (BASE_FRONT, y0, z0),
            (BASE_FRONT, ya, z0),
            (BASE_FRONT, yb, z0),
            (BASE_FRONT, BASE_SIDE, z0),
            (x0, BASE_SIDE, z0),
        ],
        dark,
        (0, 0, -1),
    )
    _face(
        mesh,
        [(x0, y0, ztop), (x0, y1, ztop), (xcap, y1, ztop), (xcap, y0, ztop)],
        source["z"],
        (0, 0, 1),
        True,
    )

    for y, normal, low_material, fascia_material, head_material, low_projected in (
        (y0, (0, -1, 0), solid["black"], dark, solid["white"], False),
        (y1, (0, 1, 0), source["y"], dark, solid["white"], True),
    ):
        ybase = BASE_SIDE if y == y1 else y0
        _face(
            mesh,
            [
                (x0, ybase, z0),
                (BASE_FRONT, ybase, z0),
                (xbody, y, BASE_SKIRT_TOP),
                (x0, y, BASE_SKIRT_TOP),
            ],
            low_material,
            normal,
            low_projected,
        )
        _face(
            mesh,
            [
                (x0, y, BASE_SKIRT_TOP),
                (xbody, y, BASE_SKIRT_TOP),
                (xbody, y, zfac),
                (x0, y, zfac),
            ],
            low_material,
            normal,
            low_projected,
        )
        _face(
            mesh,
            [(x0, y, zfac), (xbody, y, zfac), (xcap, y, zfascia), (x0, y, zfascia)],
            fascia_material,
            normal,
        )
        _face(
            mesh,
            [(x0, y, zfascia), (xcap, y, zfascia), (xcap, y, ztop), (x0, y, ztop)],
            head_material,
            normal,
        )

    _face(
        mesh,
        [
            (x0, y0, z0),
            (x0, BASE_SIDE, z0),
            (x0, y1, BASE_SKIRT_TOP),
            (x0, y0, BASE_SKIRT_TOP),
        ],
        solid["black"],
        (-1, 0, 0),
    )
    _face(
        mesh,
        [
            (x0, y0, BASE_SKIRT_TOP),
            (x0, y1, BASE_SKIRT_TOP),
            (x0, y1, zfac),
            (x0, y0, zfac),
        ],
        solid["black"],
        (-1, 0, 0),
    )
    _face(
        mesh,
        [(x0, y0, zfac), (x0, y1, zfac), (x0, y1, zfascia), (x0, y0, zfascia)],
        solid["dark"],
        (-1, 0, 0),
    )
    _face(
        mesh,
        [(x0, y0, zfascia), (x0, y1, zfascia), (x0, y1, ztop), (x0, y0, ztop)],
        solid["white"],
        (-1, 0, 0),
    )

    _face(
        mesh,
        [
            (BASE_FRONT, y0, z0),
            (BASE_FRONT, BASE_SIDE, z0),
            (xbody, y1, BASE_SKIRT_TOP),
            (xbody, y0, BASE_SKIRT_TOP),
        ],
        source["x"],
        (1, 0, 0),
        True,
    )
    for low, high, top in (
        (y0, ya, zfac),
        (yb, y1, zfac),
        (ya, yb, za),
    ):
        _face(
            mesh,
            [
                (xbody, low, BASE_SKIRT_TOP),
                (xbody, high, BASE_SKIRT_TOP),
                (xbody, high, top),
                (xbody, low, top),
            ],
            source["x"],
            (1, 0, 0),
            True,
        )
    if zb < zfac - 1e-9:
        _face(
            mesh,
            [(xbody, ya, zb), (xbody, yb, zb), (xbody, yb, zfac), (xbody, ya, zfac)],
            source["x"],
            (1, 0, 0),
            True,
        )

    _face(
        mesh,
        [
            (xbody, y0, zfac),
            (xbody, y1, zfac),
            (xcap, y1, zfascia),
            (xcap, y0, zfascia),
        ],
        source["x"],
        (1, 0, 0),
        True,
    )
    _face(
        mesh,
        [(xcap, y0, zfascia), (xcap, y1, zfascia), (xcap, y1, ztop), (xcap, y0, ztop)],
        source["x"],
        (1, 0, 0),
        True,
    )

    _face(
        mesh,
        [
            (cavity_back, ya, za),
            (cavity_back, yb, za),
            (cavity_back, yb, zb),
            (cavity_back, ya, zb),
        ],
        source["x"],
        (1, 0, 0),
        True,
    )
    _face(
        mesh,
        [
            (cavity_back, ya, za),
            (xbody, ya, za),
            (xbody, ya, zb),
            (cavity_back, ya, zb),
        ],
        dark,
        (0, 1, 0),
    )
    _face(
        mesh,
        [
            (cavity_back, yb, za),
            (cavity_back, yb, zb),
            (xbody, yb, zb),
            (xbody, yb, za),
        ],
        dark,
        (0, -1, 0),
    )
    _face(
        mesh,
        [
            (cavity_back, ya, za),
            (xbody, ya, za),
            (xbody, yb, za),
            (cavity_back, yb, za),
        ],
        dark,
        (0, 0, 1),
    )
    _face(
        mesh,
        [
            (cavity_back, ya, zb),
            (cavity_back, yb, zb),
            (xbody, yb, zb),
            (xbody, ya, zb),
        ],
        dark,
        (0, 0, -1),
    )
    mesh.faces[:] = _split_t_junctions(mesh.faces)


def _segment(mesh, a, b, radius, material, sides=10):
    mesh.segment(a, b, radius, material, sides)


def _machine(name, image, values, images):
    source = {
        face: _source_page(images, name, image, values, face)
        for face in ("x", "y", "z")
    }
    solid = {
        "dark": _solid(images, image, name, "dark", (34, 33, 34)),
        "black": _solid(images, image, name, "black", (27, 25, 22)),
        "metal": _solid(images, image, name, "metal", (122, 122, 122)),
        "grate_cross": _solid(images, image, name, "grate_cross", (92, 92, 93)),
        "bright_metal": _solid(images, image, name, "bright_metal", (180, 180, 180)),
        "white": _solid(images, image, name, "white", (216, 216, 216)),
        "teal": _solid(images, image, name, "teal", (58, 155, 150)),
        "pink": _solid(images, image, name, "pink", (146, 75, 125)),
        "tan": _solid(images, image, name, "tan", (126, 112, 78)),
    }
    mesh = Mesh()
    _shell(mesh, source, solid)
    for i, (points, material, uv) in enumerate(mesh.faces):
        if (
            material == source["x"]
            and max(p[2] for p in points) <= FASCIA_BOTTOM + 1e-8
        ):
            mesh.faces[i] = (points, solid["dark"], uv)

    x0, x1, y0, y1 = BOUNDS
    z_body = 1.395

    tx0, tx1, ty0, ty1 = -0.20, 0.145, -0.145, 0.37
    grate_z, grate_rise = 1.093, 0.006
    # The lower plinth carries the projecting drip tray down to the counter.
    mesh.box(
        BASE_FRONT + 0.0002,
        x1 - 0.038,
        ty0 + 0.015,
        ty1 - 0.015,
        BASE,
        0.946,
        solid["black"],
    )
    rail = 0.012
    mesh.box(
        BODY_FRONT - 0.025,
        x1 - 0.010,
        ty0 + rail,
        ty1 - rail,
        0.94,
        grate_z - 0.032,
        solid["black"],
    )
    for y in (ty0, ty1 - rail):
        mesh.box(
            BODY_FRONT - 0.025,
            x1 - 0.010,
            y,
            y + rail,
            0.939,
            grate_z - 0.008,
            solid["teal"],
        )

    mesh.box(tx0, tx1, ty0, ty1, grate_z - 0.033, grate_z - 0.020, solid["dark"])
    for y in (ty0, ty1 - rail):
        mesh.box(tx0, tx1, y, y + rail, grate_z - 0.021, grate_z, solid["metal"])
    for x in (tx0, tx1 - rail):
        mesh.box(
            x,
            x + rail,
            ty0 + 0.001,
            ty1 - 0.001,
            grate_z - 0.022,
            grate_z,
            solid["metal"],
        )
    for index in range(7):
        x = tx0 + rail + 0.013 + index * ((tx1 - tx0 - 2 * rail - 0.026) / 6)
        mesh.box(
            x,
            x + 0.008,
            ty0 + rail - 0.006,
            ty1 - rail + 0.006,
            grate_z - 0.008,
            grate_z + grate_rise,
            solid["metal"],
        )
    for index in range(9):
        y = ty0 + rail + 0.012 + index * ((ty1 - ty0 - 2 * rail - 0.024) / 8)
        mesh.box(
            tx0 + rail - 0.006,
            tx1 - rail + 0.006,
            y,
            y + 0.006,
            grate_z - 0.012,
            grate_z + grate_rise - 0.004,
            solid["grate_cross"],
        )

    # The wide front lip encloses the tray and carries the source lettering.
    face_x = x1 + 0.005
    lip_y0, lip_y1 = ty0, ty1
    _box(
        mesh,
        (x1 - 0.012, face_x, lip_y0, lip_y1, 0.925, grate_z - 0.003),
        images,
        source,
        solid,
        "dark",
    )
    points, _, _ = mesh.faces[-1]
    crop = (
        image if name == NAMES[0] else image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    )
    lettering = crop.transform(
        (42, 7),
        Image.Transform.QUAD,
        (30, 77, 30, 84, 67, 65, 67, 58),
        Image.Resampling.NEAREST,
    )
    key = PREFIX + name + "_tray_lettering"
    fascia = images[solid["dark"]].resize((42, 13), Image.Resampling.NEAREST)
    fascia.paste(lettering.convert("RGB"), (0, 3))
    images[key] = fascia
    mesh.faces[-1] = (points, key, [(1, 1), (0, 1), (0, 0), (1, 0)])
    for yy in (lip_y0, lip_y1 - 0.008):
        _box(
            mesh,
            (face_x, face_x + 0.006, yy, yy + 0.008, 0.925, grate_z),
            images,
            source,
            solid,
            "teal",
        )

    # Group head, outlet and the supported portafilter handle sit in the real bay.
    _segment(
        mesh,
        (BODY_FRONT - 0.14, 0.055, 1.275),
        (BODY_FRONT + 0.015, 0.055, 1.275),
        0.035,
        solid["bright_metal"],
        12,
    )
    _segment(
        mesh,
        (BODY_FRONT - 0.10, 0.055, 1.252),
        (BODY_FRONT + 0.040, 0.055, 1.252),
        0.012,
        solid["metal"],
        8,
    )
    _segment(
        mesh,
        (BODY_FRONT - 0.085, 0.055, 1.245),
        (BODY_FRONT + 0.105, 0.055, 1.225),
        0.008,
        solid["pink"],
        8,
    )
    _segment(
        mesh,
        (BODY_FRONT + 0.095, 0.055, 1.225),
        (BODY_FRONT + 0.135, 0.055, 1.218),
        0.013,
        solid["pink"],
        8,
    )

    # Three physical controls and four indicator lamps are attached to the head fascia.
    control_x = x1 - 0.006
    for y, z, radius, material in (
        (-0.105, 1.435, 0.020, solid["white"]),
        (0.005, 1.427, 0.022, solid["bright_metal"]),
        (0.112, 1.435, 0.019, solid["white"]),
    ):
        _segment(
            mesh, (control_x, y, z), (control_x + 0.018, y, z), radius, material, 10
        )
    for index in range(4):
        yy = 0.15 + index * 0.025
        _box(
            mesh,
            (control_x, control_x + 0.008, yy, yy + 0.009, 1.421, 1.463),
            images,
            source,
            solid,
            "pink",
        )

    # The top vent is already printed at its measured location. The rear
    # service plate and vents give the hidden casing a separate finish.
    mesh.box(
        x0 - 0.003, x0 + 0.002, y0 + 0.035, y1 - 0.037, 1.015, 1.372, solid["dark"]
    )
    for row in range(5):
        z = 1.290 + row * 0.012
        mesh.box(
            x0 - 0.004, x0 - 0.002, y0 + 0.086, y1 - 0.083, z, z + 0.004, solid["black"]
        )
    mesh.box(
        x0 - 0.004, x0 + 0.001, y0 + 0.036, y1 - 0.038, 1.014, 1.025, solid["teal"]
    )
    mesh.box(
        x0 + 0.035,
        BODY_FRONT + 0.002,
        y0 - 0.003,
        y0 + 0.002,
        1.020,
        1.340,
        solid["dark"],
    )
    for x in (-0.32, -0.27, -0.22, -0.17):
        mesh.box(x, x + 0.014, y0 - 0.004, y0 - 0.002, 1.306, 1.350, solid["teal"])

    # Cyan seam accents are narrow attached strips at the head/body joint.
    strip_z0, strip_z1 = z_body - 0.006, z_body + 0.004
    _box(
        mesh,
        (x1 - 0.004, x1 + 0.003, y0, y1, strip_z0, strip_z1),
        images,
        source,
        solid,
        "teal",
    )
    _box(
        mesh,
        (x0, x1, y1 - 0.004, y1 + 0.003, strip_z0, strip_z1),
        images,
        source,
        solid,
        "teal",
    )
    return mesh


def _mirror_s(mesh):
    result = Mesh()
    for points, material, uv in mesh.faces:
        mirrored = [(y - 0.015625, x + 0.015625, z) for x, y, z in points]
        mirrored.reverse()
        normal = None
        for i in range(1, len(mirrored) - 1):
            candidate = np.cross(
                np.asarray(mirrored[i]) - mirrored[0],
                np.asarray(mirrored[i + 1]) - mirrored[0],
            )
            if np.linalg.norm(candidate) > 1e-12:
                normal = candidate
                break
        if normal is None:
            if material.startswith(PREFIX) and "_source_" in material:
                raise ValueError("Cannot mirror a degenerate source-facing face")
            result.face(mirrored, material, list(reversed(uv)))
            continue
        length = np.linalg.norm(normal)
        if length < 1e-12:
            raise ValueError("Cannot mirror a degenerate source-facing face")
        normal /= length
        if normal[0] > 0.7:
            target = "x"
        elif normal[1] > 0.7:
            target = "y"
        elif normal[2] > 0.7:
            target = "z"
        else:
            target = None
        if material.startswith(PREFIX) and "_source_" in material and target:
            material = material.rsplit("_", 1)[0] + "_" + target
            projected = [_screen_uv(p) for p in mirrored]
            result.face(mirrored, material, projected)
        else:
            result.face(mirrored, material, list(reversed(uv)))
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_facing = "E" if name == NAMES[0] else "S"
    if props.get("Facing") != expected_facing:
        raise ValueError(f"{name} has an unexpected facing")
    if props.get("CustomName") != "Deluxe" or props.get("GroupName") != "Ro-Miku MCM":
        raise ValueError(f"{name} has unexpected moveable metadata")
    if (
        props.get("Surface") != "34"
        or "IsSurfaceOffset" not in props
        or "IsTableTop" not in props
    ):
        raise ValueError(f"{name} is missing its native Surface=34 offset flags")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both verified facing sources are required")
    mesh = _machine(name, image, values, images)
    if expected_facing == "S":
        mesh = _mirror_s(mesh)
    support = 0.909 if expected_facing == "E" else 35 * math.sqrt(6) / 96
    mesh = mesh.transformed(dz=support - BASE)
    return (
        mesh,
        f"Finite espresso machine with open brew bay, low-profile grate, rear service panel, source-matched surfaces and counter contact at {support:.9f}",
    )
