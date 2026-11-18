"""Offline geometric model of the Raccoon City police-station water cooler."""

import math
import statistics
import heapq
from PIL import Image
from model_geometry import Mesh

PREFIX = "police_water_dispenser_"


def sampled_texture(images, key, image, box, gain=1.0):
    name = PREFIX + key
    if name not in images:
        crop = image.crop(box).convert("RGBA")
        if any(a != 255 for a in crop.getchannel("A").getdata()):
            raise ValueError(f"Finish sample includes non-opaque pixels: {key} {box}")
        scale = min(16 / crop.width, 32 / crop.height)
        crop = crop.resize(
            (round(crop.width * scale), round(crop.height * scale)),
            Image.Resampling.BILINEAR,
        )
        crop = Image.eval(crop, lambda value: min(255, round(value * gain)))
        crop.putalpha(Image.new("L", crop.size, 255))
        images[name] = crop
    return name


def sampled_tint(images, key, image, box, alpha_floor=64, gain=1.0):
    name = PREFIX + key
    if name not in images:
        pixels = [p for p in image.crop(box).getdata() if p[3] >= alpha_floor]
        if not pixels:
            raise ValueError(f"No source-visible pixels for finish: {key} {box}")
        rgb = tuple(
            max(0, min(255, round(statistics.median(p[i] for p in pixels) * gain)))
            for i in range(3)
        )
        images[name] = Image.new("RGBA", (16, 16), rgb + (255,))
    return name


def cuboid(mesh, x0, x1, y0, y1, z0, z1, material):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for points, uv in faces:
        mesh.face(points, material, uv)


def lathe(mesh, profile, material_for, sides=12, radius_scale=1.0):
    # profile is ordered from the closed lower end to the closed upper end.
    rows = []
    low_z, high_z = profile[0][0], profile[-1][0]
    for z, r in profile:
        rows.append(
            [
                (
                    r * radius_scale * math.cos(i * math.tau / sides),
                    r * radius_scale * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(
        list(reversed(rows[0])),
        material_for(0),
        [
            (
                0.5 + 0.5 * math.cos(i * math.tau / sides),
                0.5 + 0.5 * math.sin(i * math.tau / sides),
            )
            for i in reversed(range(sides))
        ],
    )
    for k, (low, high) in enumerate(zip(rows, rows[1:])):
        mat = material_for(k + 1)
        v0 = (profile[k][0] - low_z) / (high_z - low_z)
        v1 = (profile[k + 1][0] - low_z) / (high_z - low_z)
        for i in range(sides):
            j = (i + 1) % sides
            slope = (
                (profile[k + 1][1] - profile[k][1])
                * radius_scale
                / (profile[k + 1][0] - profile[k][0])
            )
            length = math.sqrt(1 + slope * slope)
            ns = [
                (
                    math.cos(t * math.tau / sides) / length,
                    math.sin(t * math.tau / sides) / length,
                    -slope / length,
                )
                for t in (i, j, j, i)
            ]
            mesh.face(
                [low[i], low[j], high[j], high[i]],
                mat,
                [(i / sides, v0), (j / sides, v0), (j / sides, v1), (i / sides, v1)],
                ns,
            )
    mesh.face(
        rows[-1],
        material_for(len(profile)),
        [
            (
                0.5 + 0.5 * math.cos(i * math.tau / sides),
                0.5 + 0.5 * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ],
    )


def brace(mesh, a, b, material, radius=0.008):
    mesh.segment(a, b, radius, material, 6)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ("shisan_rpd6_86", "shisan_rpd6_87"):
        return None
    facing = props.get("Facing", "N")
    if facing == "N":
        bodybox = (12, 55, 18, 61)
        metalbox = (2, 88, 12, 111)
    else:
        bodybox = (11, 56, 17, 62)
        metalbox = (2, 91, 15, 120)
    body = sampled_texture(images, "body_" + facing, image, bodybox, 1.22)
    bodylight = sampled_texture(images, "body_light_" + facing, image, bodybox, 1.37)
    seam = sampled_texture(images, "seam_" + facing, image, bodybox, 0.7)
    jug = sampled_texture(images, "jug_" + facing, image, (11, 23, 19, 39), 1.15)
    juglight = sampled_tint(
        images, "jug_rib_" + facing, image, (10, 30, 20, 40), 128, 1.40
    )
    jugcap = sampled_tint(
        images, "jug_cap_" + facing, image, (11, 12, 17, 16), 128, 1.25
    )
    steel = sampled_tint(images, "stand_" + facing, image, metalbox, 32, 1.2)
    darksteel = sampled_tint(images, "darkstand_" + facing, image, metalbox, 32, 0.45)
    tapmat = sampled_tint(
        images,
        "tap_" + facing,
        image,
        (20, 72, 31, 91) if facing == "N" else (7, 79, 18, 96),
        32,
        0.95,
    )

    m = Mesh()
    # Four tapered steel legs flare outward to four grounded feet.
    top_corners = [(-0.19, -0.155), (0.19, -0.155), (0.19, 0.155), (-0.19, 0.155)]
    foot_corners = [(-0.245, -0.205), (0.245, -0.205), (0.245, 0.205), (-0.245, 0.205)]
    for (tx, ty), (fx, fy) in zip(top_corners, foot_corners):
        brace(m, (fx, fy, 0.012), (tx, ty, 0.445), steel, 0.010)
        m.frustum(fx, fy, 0.0, 0.018, 0.012, 0.020, darksteel, 8)
    # Top frame rails seat the cooler case directly on the stand.
    for i in range(4):
        a = top_corners[i]
        b = top_corners[(i + 1) % 4]
        brace(m, (a[0], a[1], 0.425), (b[0], b[1], 0.425), steel, 0.010)

    # Every diagonal terminates on the interpolated centerline of its actual leg.
    def leg_point(index, z):
        t = (z - 0.012) / (0.445 - 0.012)
        foot = foot_corners[index]
        top = top_corners[index]
        return (foot[0] + (top[0] - foot[0]) * t, foot[1] + (top[1] - foot[1]) * t, z)

    for i, j in ((0, 1), (3, 2)):
        brace(m, leg_point(i, 0.10), leg_point(j, 0.36), steel, 0.007)
        brace(m, leg_point(j, 0.10), leg_point(i, 0.36), steel, 0.007)
    for i, j in ((0, 1), (3, 2)):
        brace(m, leg_point(i, 0.08), leg_point(j, 0.08), steel, 0.007)
    stand_mesh = m
    m = Mesh()
    # The source cooler is a round tank; a rounded cabinet misreads its silhouette.
    rx, ry = (0.285, 0.245) if facing == "N" else (0.315, 0.275)
    case_profile = [
        (0.43, 0.96),
        (0.445, 1.0),
        (0.465, 1.0),
        (0.49, 1.0),
        (0.85, 1.0),
        (0.87, 1.0),
        (0.89, 1.0),
        (0.92, 0.98),
        (0.94, 0.90),
    ]
    case = Mesh()

    def case_material(k):
        return (
            seam
            if k == 3 or (facing == "E" and k == 6)
            else bodylight if k in (0, 1, 8, 9) else body
        )

    lathe(case, case_profile, case_material, 24)
    for fi, (ps, mat, uv) in enumerate(case.faces):
        ns = case.face_normals.get(fi)
        if ns:
            ns = [(nx / rx, ny / ry, nz) for nx, ny, nz in ns]
            ns = [tuple(q / math.sqrt(sum(v * v for v in n)) for q in n) for n in ns]
        m.face([(x * rx, y * ry, z) for x, y, z in ps], mat, uv, ns)
    case_face_count = len(m.faces)
    # Bottle seat and neck support, embedded in the case top.
    m.frustum(0, 0, 0.91, 0.100, 0.100, 0.065, bodylight, 12)
    m.torus(0, 0, 0.975, 0.095, 0.010, seam, 12, 4)
    # Inverted water jug: closed neck, shoulders, ribbed dark bottle wall, rounded end.
    bottle_scale = 0.89 if facing == "N" else 1.00
    profile = [
        (0.91, 0.070),
        (0.925, 0.085),
        (0.95, 0.115),
        (0.98, 0.180),
        (1.015, 0.215),
    ]
    rib_faces = set()
    for z in [1.035 + i * 0.040 for i in range(12)]:
        profile.extend([(z, 0.215), (z + 0.004, 0.221), (z + 0.008, 0.215)])
        rib_faces.add(len(profile) - 1)
    profile.extend([(1.505, 0.215), (1.520, 0.207), (1.530, 0.195)])
    profile = [
        (1.015 + (z - 1.015) * (0.475 / 0.515) if z > 1.015 else z, r)
        for z, r in profile
    ]

    def bottle_material(k):
        return jugcap if k == len(profile) else juglight if k in rib_faces else jug

    lathe(m, profile, bottle_material, 24, bottle_scale)
    m.torus(0, 0, 1.489, 0.165 * bottle_scale, 0.0045, jugcap, 24, 4)
    tap_first = len(m.faces)
    # Small tap on the source-observed side, with a real lever and hollow outlet.
    ztap = 0.63
    tap_y = 0.08 if facing == "N" else 0.19
    brace(
        m,
        (-0.12 if facing == "E" else -0.20, tap_y, ztap),
        (-0.39, tap_y, ztap),
        tapmat,
        0.018,
    )
    m.ellipsoid(-0.395, tap_y, ztap, 0.032, 0.027, 0.023, tapmat, 8, 4)
    brace(m, (-0.32, tap_y, ztap + 0.018), (-0.32, tap_y, ztap + 0.075), steel, 0.008)
    brace(m, (-0.32, tap_y, ztap + 0.072), (-0.265, tap_y, ztap + 0.072), steel, 0.008)
    # Outlet runs vertically; its lower annulus remains genuinely open.
    sides = 8
    ox, oy = -0.395, tap_y
    outer, inner = 0.014, 0.006
    ztop, zb = ztap - 0.005, ztap - 0.040
    out_top = [
        (
            ox + outer * math.cos(i * math.tau / sides),
            oy + outer * math.sin(i * math.tau / sides),
            ztop,
        )
        for i in range(sides)
    ]
    out_bottom = [
        (
            ox + outer * math.cos(i * math.tau / sides),
            oy + outer * math.sin(i * math.tau / sides),
            zb,
        )
        for i in range(sides)
    ]
    in_top = [
        (
            ox + inner * math.cos(i * math.tau / sides),
            oy + inner * math.sin(i * math.tau / sides),
            ztop,
        )
        for i in range(sides)
    ]
    in_bottom = [
        (
            ox + inner * math.cos(i * math.tau / sides),
            oy + inner * math.sin(i * math.tau / sides),
            zb,
        )
        for i in range(sides)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        m.face(
            [out_bottom[i], out_bottom[j], out_top[j], out_top[i]],
            steel,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [in_bottom[j], in_bottom[i], in_top[i], in_top[j]],
            darksteel,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [out_top[i], out_top[j], in_top[j], in_top[i]],
            steel,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        m.face(
            [out_bottom[j], out_bottom[i], in_bottom[i], in_bottom[j]],
            steel,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    if facing == "E":
        for fi in range(tap_first, len(m.faces)):
            ps, mat, uv = m.faces[fi]
            m.faces[fi] = ([(y - 0.46, -x, z) for x, y, z in ps], mat, uv)

    # Canonical S object rotated to the actual source facing; source art anchor differs by facing.
    rotation = {"S": 0, "E": 270, "N": 180, "W": 90}.get(facing, 180)
    stand_mesh = stand_mesh.transformed(rotation)
    m = m.transformed(rotation)
    xy_scale = {"N": 0.564, "E": 0.50}.get(facing, 0.564)
    zscale = {"N": 0.82, "E": 0.85}.get(facing, 0.82)
    dx, dy = {"N": (-0.004, 0.004), "E": (0.07435, 0.01965)}.get(
        facing, (-0.004, 0.004)
    )
    top_dx, top_dy = (0.0, 0.0) if facing == "N" else (-0.02, 0.02)
    fitted = Mesh()
    for source_mesh, ox, oy in ((stand_mesh, 0.0, 0.0), (m, top_dx, top_dy)):
        for fi, (points, material, uv) in enumerate(source_mesh.faces):
            ns = source_mesh.face_normals.get(fi)
            if ns:
                ns = [(nx / xy_scale, ny / xy_scale, nz / zscale) for nx, ny, nz in ns]
                ns = [
                    tuple(q / math.sqrt(sum(v * v for v in n)) for q in n) for n in ns
                ]
            width_scale = 0.92 if source_mesh is stand_mesh else 1.0
            fitted.face(
                [
                    (
                        dx + ox + x * xy_scale * width_scale,
                        dy + oy + y * xy_scale * width_scale,
                        z * zscale,
                    )
                    for x, y, z in points
                ],
                material,
                uv,
                ns,
            )

    def project(p):
        x, y, z = p
        return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)

    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    source_pixels = canvas.load()
    reference = [p for p in image.crop(bodybox).getdata() if p[3] > 128]
    fallback = tuple(
        round(statistics.median(p[c] for p in reference)) for c in range(3)
    ) + (255,)
    tap_points = [
        project(p)
        for ps, _, _ in fitted.faces[len(stand_mesh.faces) + tap_first :]
        for p in ps
    ]
    tap_box = (
        min(p[0] for p in tap_points) - 1,
        min(p[1] for p in tap_points) - 1,
        max(p[0] for p in tap_points) + 1,
        max(p[1] for p in tap_points) + 1,
    )
    case_points = [
        project(p)
        for ps, _, _ in fitted.faces[
            len(stand_mesh.faces) : len(stand_mesh.faces) + case_face_count
        ]
        for p in ps
    ]
    paint_box = (
        math.floor(min(p[0] for p in case_points)),
        math.floor(min(p[1] for p in case_points)),
        math.ceil(max(p[0] for p in case_points)),
        math.ceil(max(p[1] for p in case_points)),
    )
    seeds = [
        (x, y, source_pixels[x, y])
        for y in range(max(0, paint_box[1]), min(256, paint_box[3]))
        for x in range(max(0, paint_box[0]), min(128, paint_box[2]))
        if source_pixels[x, y][3] > 128
        and sum(source_pixels[x, y][:3]) >= 195
        and not (tap_box[0] <= x <= tap_box[2] and tap_box[1] <= y <= tap_box[3])
    ]
    assert seeds
    filled = {}

    def own_paint(px, py):
        if (px, py) not in filled:
            near = heapq.nsmallest(
                4, seeds, key=lambda p: (p[0] - px) ** 2 + (p[1] - py) ** 2
            )
            filled[px, py] = tuple(
                round(sum(p[2][c] for p in near) / len(near)) for c in range(3)
            ) + (255,)
        return filled[px, py]

    raw_case_faces = {
        i: fitted.faces[i]
        for i in range(len(stand_mesh.faces), len(stand_mesh.faces) + case_face_count)
    }
    for index in range(len(stand_mesh.faces), len(stand_mesh.faces) + case_face_count):
        ps, mat, uv = fitted.faces[index]
        if mat != body:
            continue
        ns = fitted.face_normals[index]
        n = tuple(sum(p[c] for p in ns) / len(ns) for c in range(3))
        if n[0] + n[1] <= 0 or abs(n[2]) > 0.2:
            continue
        light = 0.65 + 0.35 * max(0, n[0] * 0.3 + n[1] * 0.4 + n[2] * 0.8660254)
        coords = [project(p) for p in ps]
        x0 = math.floor(min(p[0] for p in coords)) - 1
        y0 = math.floor(min(p[1] for p in coords)) - 1
        x1 = math.ceil(max(p[0] for p in coords)) + 1
        y1 = math.ceil(max(p[1] for p in coords)) + 1
        key = PREFIX + f"observed_case_{facing}_{index}"
        patch = Image.new("RGBA", (x1 - x0, y1 - y0))
        data = []
        for py in range(y0, y1):
            for px in range(x0, x1):
                color = (
                    source_pixels[px, py]
                    if 0 <= px < 128 and 0 <= py < 256
                    else fallback
                )
                if (
                    color[3] < 128
                    or sum(color[:3]) < 195
                    or (
                        tap_box[0] <= px <= tap_box[2]
                        and tap_box[1] <= py <= tap_box[3]
                    )
                ):
                    color = own_paint(px, py)
                gain = min(1 / light, 255 / max(*color[:3], 1))
                data.append(tuple(round(c * gain) for c in color[:3]) + (255,))
        patch.putdata(data)
        images[key] = patch
        fitted.faces[index] = (
            ps,
            key,
            [
                ((u - x0 - 0.5) / (x1 - x0 - 1), (v - y0 - 0.5) / (y1 - y0 - 1))
                for u, v in coords
            ],
        )
    # Continue label-free rear paint between the two actual observed finish seams.
    bands = {}
    for index, (ps, mat, uv) in raw_case_faces.items():
        if mat != body or len(ps) != 4 or abs(fitted.face_normals[index][0][2]) > 0.2:
            continue
        band = tuple(
            round(v, 7) for v in (min(p[2] for p in ps), max(p[2] for p in ps))
        )
        bands.setdefault(band, []).append((uv[0][0] * math.tau, index))
    for (lo, hi), entries in bands.items():
        entries.sort()
        count = len(entries)
        visible = [
            fitted.faces[index][1].startswith(PREFIX + "observed_case_")
            for angle, index in entries
        ]
        left = next(
            i for i in range(count) if visible[i] and not visible[(i - 1) % count]
        )
        right = next(
            i for i in range(count) if visible[i] and not visible[(i + 1) % count]
        )
        start = entries[(right + 1) % count][0]
        end = entries[left][0]
        while end <= start:
            end += math.tau

        def edge_color(entry, side, height):
            key = fitted.faces[entry[1]][1]
            uv = fitted.faces[entry[1]][2]
            a, b = (1, 2) if side == "right" else (0, 3)
            u = uv[a][0] + height * (uv[b][0] - uv[a][0])
            v = uv[a][1] + height * (uv[b][1] - uv[a][1])
            im = images[key]
            return im.getpixel((round(u * (im.width - 1)), round(v * (im.height - 1))))[
                :3
            ]

        for item, (theta, index) in enumerate(entries):
            if visible[item]:
                continue
            ps, mat, old_uv = fitted.faces[index]
            key = PREFIX + f"inferred_case_{facing}_{index}"
            height = max(2, round((hi - lo) * 156.767332) + 1)
            patch = Image.new("RGBA", (4, height))
            data = []
            theta_end = theta + math.tau / count
            for row in range(height):
                fraction = row / (height - 1)
                a = edge_color(entries[right], "right", fraction)
                b = edge_color(entries[left], "left", fraction)
                for col in range(4):
                    angle = theta + (theta_end - theta) * col / 3
                    while angle < start - 1e-7:
                        angle += math.tau
                    t = max(0.0, min(1.0, (angle - start) / (end - start)))
                    data.append(
                        tuple(round(a[c] * (1 - t) + b[c] * t) for c in range(3))
                        + (255,)
                    )
            patch.putdata(data)
            images[key] = patch
            fitted.faces[index] = (ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m = fitted
    return (
        m,
        f"grounded water cooler with ribbed inverted water jug, molded casing, side spigot, and braced metal stand; facing={facing}",
    )
