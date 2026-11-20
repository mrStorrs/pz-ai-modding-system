"""Two source-matched back-room cabinets: a horn gramophone and record stack."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd7_77", "shisan_rpd7_78"}
PREFIX = "back_room_cabinet2_"


def _crop_texture(images, key, source, box, size=(64, 64), darken=1.0):
    key = PREFIX + key
    if key not in images:
        image = source.convert("RGBA").crop(box)
        pixels = image.load()
        valid = [
            (x, y)
            for y in range(image.height)
            for x in range(image.width)
            if pixels[x, y][3] >= 160
        ]
        if not valid:
            raise ValueError("Source finish crop has no visible pixels")
        for y in range(image.height):
            for x in range(image.width):
                r, g, b, a = pixels[x, y]
                if a < 160:
                    px, py = min(
                        valid,
                        key=lambda point: (point[0] - x) ** 2 + (point[1] - y) ** 2,
                    )
                    r, g, b, _ = pixels[px, py]
                pixels[x, y] = (
                    round(r * darken),
                    round(g * darken),
                    round(b * darken),
                    255,
                )
        images[key] = image.resize(size, Image.Resampling.LANCZOS)
    return key


def _opaque_surface_texture(images, key, source, box, size=(64, 64)):
    key = PREFIX + key
    if key in images:
        return key
    crop = source.convert("RGBA").crop(box)
    alpha = crop.getchannel("A")
    bbox = alpha.point(lambda value: 255 if value >= 160 else 0).getbbox()
    if bbox is None:
        raise ValueError("Source finish has no visible pixels")
    crop = crop.crop(bbox)
    pixels = crop.load()
    valid = [
        (x, y)
        for y in range(crop.height)
        for x in range(crop.width)
        if pixels[x, y][3] >= 160
    ]
    for y in range(crop.height):
        for x in range(crop.width):
            if pixels[x, y][3] < 160:
                near = min(
                    valid, key=lambda point: (point[0] - x) ** 2 + (point[1] - y) ** 2
                )
                pixels[x, y] = pixels[near[0], near[1]]
            else:
                pixels[x, y] = (*pixels[x, y][:3], 255)
    images[key] = crop.resize(size, Image.Resampling.LANCZOS)
    return key


def _sampled_color(images, key, source, box, predicate, fallback):
    key = PREFIX + key
    if key not in images:
        samples = [
            p[:3]
            for p in source.convert("RGBA").crop(box).getdata()
            if p[3] >= 160 and predicate(p[:3])
        ]
        if samples:
            samples.sort(key=lambda p: (sum(p), p))
            color = samples[len(samples) // 2]
        else:
            color = fallback
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _box(mesh, bounds, material, front=None, top=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    x0, x1, y0, y1, z0, z1 = bounds
    for i in range(start, len(mesh.faces)):
        points, old, uv = mesh.faces[i]
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda j: abs(n[j]))
        if axis == 2:
            ua, va = 0, 1
        elif axis == 1:
            ua, va = 0, 2
        else:
            ua, va = 1, 2
        lo = (x0, y0, z0)
        hi = (x1, y1, z1)
        u0, v0 = lo[ua], lo[va]
        uspan, vspan = hi[ua] - u0, hi[va] - v0
        mat = front if front and n[1] > 0 else top if top and n[2] > 0 else material
        mesh.faces[i] = (
            points,
            mat,
            [((p[ua] - u0) / uspan, (p[va] - v0) / vspan) for p in points],
        )


def _cylinder(mesh, x, y, z0, z1, radius, material, sides=24):
    lower = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    upper = [(px, py, z1) for px, py, pz in lower]
    mesh.face(list(reversed(lower)), material)
    mesh.face(upper, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [lower[i], lower[j], upper[j], upper[i]],
            material,
            [
                (i / sides, 0),
                ((i + 1) / sides, 0),
                ((i + 1) / sides, 1),
                (i / sides, 1),
            ],
        )


def _annular_record(
    mesh, x, y, z, radius, hole, thickness, material, label, sides=32, top_texture=None
):
    outer0, outer1, inner0, inner1 = [], [], [], []
    for i in range(sides):
        angle = i * math.tau / sides
        ca, sa = math.cos(angle), math.sin(angle)
        outer0.append((x + radius * ca, y + radius * sa, z))
        outer1.append((x + radius * ca, y + radius * sa, z + thickness))
        inner0.append((x + hole * ca, y + hole * sa, z))
        inner1.append((x + hole * ca, y + hole * sa, z + thickness))
    for i in range(sides):
        j = (i + 1) % sides
        top_points = [outer1[i], outer1[j], inner1[j], inner1[i]]
        if top_texture:
            uv = [
                (0.5 + (p[0] - x) / (2 * radius), 0.5 + (p[1] - y) / (2 * radius))
                for p in top_points
            ]
            mesh.face(top_points, top_texture, uv)
        else:
            mesh.face(top_points, material)
        mesh.face([outer0[j], outer0[i], inner0[i], inner0[j]], material)
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], material)
        mesh.face([inner0[j], inner0[i], inner1[i], inner1[j]], material)
    # A dark center bushing sits below, leaving each record's spindle hole real.
    _cylinder(mesh, x, y, z - 0.012, z + thickness + 0.004, hole * 0.72, label, sides)


def _basis(axis):
    length = math.sqrt(sum(v * v for v in axis))
    w = tuple(v / length for v in axis)
    ref = (0, 1, 0) if abs(w[1]) < 0.9 else (1, 0, 0)
    u = (
        w[1] * ref[2] - w[2] * ref[1],
        w[2] * ref[0] - w[0] * ref[2],
        w[0] * ref[1] - w[1] * ref[0],
    )
    length = math.sqrt(sum(v * v for v in u))
    u = tuple(v / length for v in u)
    v = (
        w[1] * u[2] - w[2] * u[1],
        w[2] * u[0] - w[0] * u[2],
        w[0] * u[1] - w[1] * u[0],
    )
    return u, v, w


def _horn(mesh, base, direction, profiles, outer, inner, sides=20):
    u, v, axis = _basis(direction)
    rings = []
    for distance, radius in profiles:
        center = tuple(base[k] + axis[k] * distance for k in range(3))
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    for r in range(len(rings) - 1):
        lo, hi = rings[r], rings[r + 1]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [lo[i], lo[j], hi[j], hi[i]],
                outer,
                [
                    (i / sides, r / (len(rings) - 1)),
                    ((i + 1) / sides, r / (len(rings) - 1)),
                    ((i + 1) / sides, (r + 1) / (len(rings) - 1)),
                    (i / sides, (r + 1) / (len(rings) - 1)),
                ],
            )
    # A smaller reversed shell forms the open horn throat and inner bell.
    inner_rings = []
    for distance, radius in profiles:
        center = tuple(base[k] + axis[k] * distance for k in range(3))
        inner_rings.append(
            [
                tuple(
                    center[k]
                    + max(0.012, radius - 0.018)
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    for r in range(len(inner_rings) - 1):
        lo, hi = inner_rings[r], inner_rings[r + 1]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([hi[i], hi[j], lo[j], lo[i]], inner)
    # The rim joins the outside and inside; it leaves the mouth unobstructed.
    out, inr = rings[-1], inner_rings[-1]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([out[i], out[j], inr[j], inr[i]], outer)
        mesh.face(
            [rings[0][j], rings[0][i], inner_rings[0][i], inner_rings[0][j]], outer
        )


def _oriented_torus(mesh, center, axis, radius, tube, material, sides=20, rings=6):
    u, v, w = _basis(axis)
    rows = []
    for i in range(sides):
        theta = i * math.tau / sides
        radial = tuple(
            u[k] * math.cos(theta) + v[k] * math.sin(theta) for k in range(3)
        )
        rows.append([])
        for j in range(rings):
            phi = j * math.tau / rings
            rows[-1].append(
                tuple(
                    center[k]
                    + (radius + tube * math.cos(phi)) * radial[k]
                    + tube * math.sin(phi) * w[k]
                    for k in range(3)
                )
            )
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            mesh.face([rows[i][j], rows[ni][j], rows[ni][nj], rows[i][nj]], material)


def _materials(name, source, images):
    if name.endswith("_77"):
        wood = _crop_texture(images, "wood77", source, (3, 70, 62, 119), (64, 64), 1.18)
        side = _crop_texture(
            images, "wood_side77", source, (8, 73, 31, 116), (32, 64), 0.82
        )
        top = _sampled_color(
            images,
            "marble77",
            source,
            (4, 36, 88, 68),
            lambda c: min(c) > 168 and max(c) - min(c) < 65,
            (218, 213, 197),
        )
        case = _crop_texture(
            images, "phono_case", source, (20, 13, 64, 49), (64, 64), 0.8
        )
        return {"wood": wood, "side": side, "top": top, "case": case}
    wood = _crop_texture(images, "wood78", source, (2, 47, 54, 101), (64, 64), 1.18)
    side = _crop_texture(images, "wood_side78", source, (4, 56, 30, 97), (32, 64), 0.82)
    top = _crop_texture(images, "wood_top78", source, (6, 28, 78, 46), (64, 32), 1.08)
    return {"wood": wood, "side": side, "top": top}


def _carcass(mesh, props, mats):
    # One closed freestanding cabinet carcass per source cell, on a real toe plinth.
    _box(mesh, (-0.490, 0.490, -0.39, 0.39, 0, 0.075), mats["side"])
    _box(mesh, (-0.494, 0.494, -0.37, 0.37, 0.055, 0.825), mats["side"], mats["wood"])
    # Narrow bottom rail and upper face rail are source-visible joinery.
    _box(mesh, (-0.493, 0.493, 0.366, 0.389, 0.073, 0.125), mats["wood"])
    _box(mesh, (-0.491, 0.491, 0.363, 0.389, 0.795, 0.828), mats["wood"])
    left, right = (
        (-0.52, 0.497) if props.get("SpriteGridPos") == "0,0" else (-0.497, 0.52)
    )
    if props.get("SpriteGridPos") == "0,0":
        _box(mesh, (left, right, -0.41, 0.41, 0.805, 0.865), mats["top"], mats["top"])
    else:
        _box(mesh, (left, right, -0.41, 0.41, 0.805, 0.865), mats["top"], mats["wood"])


def _gramophone(mesh, mats, source, images):
    wood = mats["case"]
    black = _sampled_color(
        images, "vinyl", source, (45, 4, 90, 50), lambda c: max(c) < 105, (28, 27, 25)
    )
    brass = _sampled_color(
        images,
        "brass",
        source,
        (0, 0, 80, 62),
        lambda c: c[0] > c[1] * 1.06 and c[1] > c[2] * 1.1 and c[0] > 100,
        (163, 131, 67),
    )
    ivory = _sampled_color(
        images,
        "horn",
        source,
        (0, 0, 40, 55),
        lambda c: min(c) > 150 and max(c) - min(c) < 105,
        (216, 207, 175),
    )
    inner = PREFIX + "horn_inner"
    if inner not in images:
        color = images[brass].getpixel((4, 4))[:3]
        images[inner] = Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.50) for c in color) + (255,)
        )
    label = _sampled_color(
        images,
        "label",
        source,
        (36, 18, 88, 62),
        lambda c: max(c) > 150 and c[0] > c[1] * 1.02,
        (191, 163, 88),
    )
    # Polished phonograph case rests on the marble; its platter and tone arm are real parts.
    _box(mesh, (-0.27, 0.22, -0.13, 0.22, 0.858, 1.12), wood)
    _box(mesh, (-0.28, 0.23, -0.14, 0.23, 1.105, 1.135), wood)
    _cylinder(mesh, -0.035, 0.035, 1.134, 1.148, 0.145, brass, 24)
    _annular_record(mesh, -0.035, 0.035, 1.145, 0.123, 0.018, 0.012, black, label, 32)
    # The visible center label and spindle meet the platter.
    _cylinder(mesh, -0.035, 0.035, 1.155, 1.161, 0.036, label, 20)
    _cylinder(mesh, -0.035, 0.035, 1.159, 1.167, 0.008, brass, 12)
    # The acoustic horn flares upward and back, with a real open mouth and inner wall.
    _cylinder(mesh, -0.185, -0.035, 1.13, 1.21, 0.024, brass, 12)
    horn_base = (-0.185, -0.035, 1.19)
    horn_axis = (0.12, 0.72, 0.68)
    _horn(
        mesh,
        horn_base,
        horn_axis,
        [(0, 0.024), (0.07, 0.030), (0.18, 0.068), (0.32, 0.112)],
        ivory,
        inner,
        20,
    )
    _, _, horn_w = _basis(horn_axis)
    horn_mouth = tuple(horn_base[k] + horn_w[k] * 0.32 for k in range(3))
    _oriented_torus(mesh, horn_mouth, horn_axis, 0.112, 0.011, ivory, 20, 6)
    # Pivot, bent brass arm, and needle head touch the record's outer groove.
    _cylinder(mesh, 0.16, -0.075, 1.13, 1.17, 0.035, brass, 12)
    mesh.segment((0.16, -0.075, 1.17), (0.16, 0.04, 1.18), 0.012, brass, 8)
    mesh.segment((0.16, 0.04, 1.18), (0.075, 0.065, 1.18), 0.010, brass, 8)
    mesh.ellipsoid(0.07, 0.065, 1.174, 0.022, 0.026, 0.012, brass, 10, 4)
    mesh.segment((0.07, 0.065, 1.168), (0.055, 0.053, 1.149), 0.004, brass, 6)
    # A small folded sleeve sits beside the player on the white worktop.
    _box(mesh, (0.27, 0.44, 0.12, 0.30, 0.859, 0.883), wood)
    _box(mesh, (0.275, 0.435, 0.125, 0.295, 0.881, 0.887), label)


def _record_stack(mesh, mats, source, images):
    _sampled_color(
        images,
        "stack_vinyl",
        source,
        (12, 4, 84, 55),
        lambda c: max(c) < 115,
        (38, 38, 36),
    )
    sleeve = _sampled_color(
        images,
        "record_sleeve",
        source,
        (6, 28, 78, 53),
        lambda c: max(c) < 160 and max(c) - min(c) < 35 and min(c) > 18,
        (67, 64, 58),
    )
    _sampled_color(
        images,
        "record_label",
        source,
        (15, 20, 86, 55),
        lambda c: min(c) > 105 and max(c) - min(c) < 90,
        (145, 139, 119),
    )
    # A shallow hardwood tray holds a slightly uneven stack of actual annular LPs.
    _box(mesh, (-0.39, 0.39, -0.28, 0.28, 0.859, 0.91), sleeve)
    _box(mesh, (-0.389, -0.36, -0.282, 0.280, 0.906, 0.985), mats["wood"])
    _box(mesh, (0.36, 0.389, -0.28, 0.282, 0.907, 0.985), mats["wood"])
    _box(mesh, (-0.364, 0.364, -0.28, -0.25, 0.904, 0.984), mats["wood"])
    _box(mesh, (-0.365, 0.365, 0.25, 0.28, 0.904, 0.984), mats["wood"])
    # Individual sleeves make the dark top pile irregular instead of a solid lump.
    top_texture = _opaque_surface_texture(
        images, "record_surface", source, (12, 4, 73, 38), (64, 64)
    )
    sleeve_offsets = [
        (-0.035, 0.014, -4),
        (0.025, -0.016, 3),
        (-0.012, 0.025, -2),
        (0.032, 0.006, 5),
        (-0.022, -0.023, -3),
        (0.014, 0.018, 2),
        (-0.008, -0.008, 0),
    ]
    for i, (dx, dy, angle) in enumerate(sleeve_offsets):
        z = 0.906 + i * 0.0155
        layer = Mesh()
        _box(layer, (-0.32, 0.32, -0.21, 0.21, z, z + 0.018), sleeve, top=top_texture)
        mesh.add(layer.transformed(angle, dx=dx, dy=dy))


def _scale_footprint(mesh, sx=0.805, sy=0.70):
    mesh.faces = [
        ([(x * sx, y * sy, z) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Cabinet2" or props.get("Facing") != "S":
        raise ValueError("Unexpected Cabinet2 source metadata")
    if source_art is None or name not in source_art:
        raise ValueError("Cabinet2 source art is required")
    source = source_art[name][1].convert("RGBA")
    mats = _materials(name, source, images)
    mesh = Mesh()
    _carcass(mesh, props, mats)
    if name.endswith("_77"):
        _gramophone(mesh, mats, source, images)
        detail = "white-topped wood cabinet with a brass-horn gramophone, turntable, tone arm and sleeve"
    else:
        _record_stack(mesh, mats, source, images)
        detail = "wood cabinet with a warm wood top, shallow tray and uneven stack of dark record sleeves"
    mesh = _scale_footprint(mesh)
    dx, dy = (0.125, 0.219) if props.get("SpriteGridPos") == "0,0" else (-0.070, 0.227)
    mesh = mesh.transformed(dx=dx, dy=dy)
    return mesh, "Source-matched two-cell back-room cabinet family: " + detail
