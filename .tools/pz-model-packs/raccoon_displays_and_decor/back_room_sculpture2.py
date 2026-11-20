"""Small bronze figure on a low oval plinth, modeled from the assigned sprite."""

import math
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd7_69"
PREFIX = "back_room_sculpture2_"
VIEW = (0.519615, 0.69282, 0.5)
Q_CENTER = -0.016
R_CENTER = 0.724


def world(q, r, z):
    return ((q + r) * 0.5, (r - q) * 0.5, z * 0.965)


def source_canvas(source_art):
    values, art = source_art[NAME]
    _, _, _, _, ox, oy, width, height = values
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def object_uv(point):
    x, y, z = point
    return (0.5 + 1.4 * (x - y), 0.06 + 0.62 * z)


def sampled(images, key, source, rect, fallback, size=(64, 64)):
    if key not in images:
        crop = source.crop(rect).convert("RGBA")
        base = Image.new("RGBA", crop.size, fallback + (255,))
        base.alpha_composite(crop)
        images[key] = base.resize(size, Image.Resampling.BICUBIC)
    return key


def face_normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(value * value for value in n))
    return tuple(value / length for value in n) if length else (0, 0, 0)


def face(mesh, points, side_material, art_material, smooth=None):
    normal = face_normal(points)
    if sum(normal[i] * VIEW[i] for i in range(3)) > 0.12:
        mesh.face(points, art_material, [source_uv(point) for point in points], smooth)
    else:
        mesh.face(points, side_material, [object_uv(point) for point in points], smooth)


def lathe(mesh, rings, n, side_material, art_material, folds=0, fold_strength=0.0):
    rows, normals = [], []
    for z, rq, rr, cq, cr in rings:
        row, nrow = [], []
        for j in range(n):
            angle = j * math.tau / n
            ripple = (
                1 + fold_strength * math.cos(folds * angle + z * 3.1) if folds else 1
            )
            q, r = (
                cq + rq * math.cos(angle) * ripple,
                cr + rr * math.sin(angle) * ripple,
            )
            row.append(world(q, r, z))
            nq = math.cos(angle) / max(rq, 0.01)
            nr = math.sin(angle) / max(rr, 0.01)
            length = math.sqrt(nq * nq + nr * nr + 1)
            nq, nr = nq / length, nr / length
            normals_world = (nq + nr, -nq + nr, 1 / length)
            norm_len = math.sqrt(sum(value * value for value in normals_world))
            nrow.append(tuple(value / norm_len for value in normals_world))
        rows.append(row)
        normals.append(nrow)
    for lower, upper, nlow, nhigh in zip(rows, rows[1:], normals, normals[1:]):
        for j in range(n):
            k = (j + 1) % n
            pts = (lower[j], lower[k], upper[k], upper[j])
            smooth = (nlow[j], nlow[k], nhigh[k], nhigh[j])
            face(mesh, pts, side_material, art_material, smooth)
    face(mesh, tuple(reversed(rows[0])), side_material, art_material)
    face(mesh, tuple(rows[-1]), side_material, art_material)


def ellipsoid(mesh, center, radii, side_material, art_material, n=12, bands=6):
    cq, cr, cz = center
    rq, rr, rz = radii
    rings = []
    for i in range(1, bands):
        phi = -math.pi / 2 + i * math.pi / bands
        scale = math.cos(phi)
        rings.append((cz + rz * math.sin(phi), rq * scale, rr * scale, cq, cr))
    lathe(mesh, rings, n, side_material, art_material)


def tube(mesh, start, end, radius, material, art_material, sides=8):
    before = len(mesh.faces)
    mesh.segment(world(*start), world(*end), radius, material, sides=sides)
    for index in range(before, len(mesh.faces)):
        points, _, _ = mesh.faces[index]
        normal = face_normal(points)
        if sum(normal[i] * VIEW[i] for i in range(3)) > 0.12:
            uv = [source_uv(point) for point in points]
            mesh.faces[index] = (points, art_material, uv)
        else:
            mesh.faces[index] = (
                points,
                material,
                [object_uv(point) for point in points],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("verified Back Room Sculpture2 source is required")
    if props.get("CustomName") != "sculpture2" or props.get("GroupName") != "back room":
        raise ValueError("unexpected Sculpture2 metadata")
    source = source_canvas(source_art)
    art = PREFIX + "source_pixel_center_surface_projection"
    if art not in images:
        projection = Image.new("RGBA", source.size, (47, 39, 23, 255))
        projection.alpha_composite(source)
        images[art] = projection
    bronze = sampled(
        images, PREFIX + "bronze_patina", source, (52, 170, 73, 203), (68, 57, 28)
    )
    bronze_lit = sampled(
        images, PREFIX + "bronze_highlights", source, (58, 159, 70, 177), (119, 99, 52)
    )
    oxidized = sampled(
        images, PREFIX + "verdigris", source, (61, 172, 69, 185), (50, 67, 53)
    )
    dark = sampled(
        images, PREFIX + "bronze_shadow", source, (46, 176, 54, 195), (35, 31, 20)
    )
    stone = sampled(
        images, PREFIX + "plinth_stone", source, (50, 239, 74, 249), (76, 72, 58)
    )
    mesh = Mesh()
    q0, r0 = Q_CENTER, R_CENTER

    # A thin, rounded oval stone footing; its flat lower face contacts the floor.
    lathe(
        mesh,
        (
            (0.0, 0.30, 0.266, q0, 0.55),
            (0.018, 0.31, 0.29, q0, 0.55),
            (0.055, 0.31, 0.30, q0, 0.55),
            (0.092, 0.29, 0.28, q0, 0.55),
            (0.102, 0.26, 0.25, q0, 0.55),
        ),
        24,
        stone,
        art,
    )

    # The figure's long garment and torso are one closed folded shell.
    body_rings = (
        (0.53, 0.118, 0.074, q0 + 0.010, r0),
        (0.56, 0.124, 0.070, q0 + 0.006, r0),
        (0.67, 0.142, 0.078, q0 + 0.004, r0),
        (0.76, 0.16, 0.066, q0, r0),
        (0.82, 0.17, 0.071, q0, r0),
        (0.91, 0.17, 0.079, q0, r0),
        (1.00, 0.142, 0.078, q0, r0),
        (1.052, 0.142, 0.078, q0, r0),
        (1.117, 0.16, 0.078, q0 + 0.020, r0),
        (1.152, 0.18, 0.073, q0 + 0.030, r0),
        (1.202, 0.19, 0.068, q0 + 0.025, r0),
        (1.242, 0.18, 0.060, q0 + 0.010, r0),
        (1.287, 0.15, 0.050, q0, r0),
    )
    lathe(mesh, body_rings, 16, bronze, art, folds=8, fold_strength=0.055)

    # Separate garment legs open below the waist and connect into the visible calves.
    leg_centers = ((q0 - 0.053, r0 - 0.010), (q0 + 0.086, r0 + 0.014))
    for q, r in leg_centers:
        ellipsoid(mesh, (q, r, 0.42), (0.060, 0.074, 0.14), bronze, art, n=14, bands=8)

    # An oxidized waist band follows the narrow robe/torso transition.
    lathe(
        mesh,
        (
            (0.755, 0.158, 0.066, q0, r0),
            (0.775, 0.158, 0.066, q0, r0),
            (0.795, 0.16, 0.071, q0, r0),
        ),
        16,
        oxidized,
        art,
    )

    # Separate lower legs and small feet remain visible below the hem.
    for q, ankle_r, knee_r in (
        (q0 - 0.053, r0 - 0.010, r0 - 0.018),
        (q0 + 0.086, r0 + 0.014, r0 + 0.005),
    ):
        tube(
            mesh,
            (q, ankle_r, 0.132),
            (q + (0.010 if q > q0 else -0.006), knee_r, 0.53),
            0.034,
            bronze,
            art,
            10,
        )
        ellipsoid(
            mesh,
            (q - 0.004, ankle_r + 0.025, 0.102 + math.sin(math.pi * 0.3) * 0.027),
            (0.052, 0.034, 0.027),
            bronze_lit,
            art,
            n=10,
            bands=5,
        )

    # Neck and rounded head, with a small rear bun inferred from the hair contour.
    ellipsoid(
        mesh, (q0 - 0.006, r0, 1.16), (0.040, 0.041, 0.070), bronze, art, n=12, bands=6
    )
    ellipsoid(
        mesh,
        (q0 - 0.010, r0 - 0.004, 1.285),
        (0.080, 0.060, 0.074),
        bronze_lit,
        art,
        n=14,
        bands=7,
    )
    ellipsoid(
        mesh,
        (q0 - 0.052, r0 - 0.012, 1.29),
        (0.030, 0.034, 0.055),
        dark,
        art,
        n=10,
        bands=5,
    )

    # Arms bend inward and meet across the chest; small closed joints and hands
    # preserve the source's compact, clasped-arm silhouette.
    arms = (
        (
            (q0 - 0.135, r0 + 0.014, 1.287),
            (q0 - 0.12, r0 + 0.075, 1.08),
            (q0 + 0.070, r0 + 0.135, 0.855),
        ),
        (
            (q0 + 0.135, r0 + 0.014, 1.287),
            (q0 + 0.12, r0 + 0.075, 1.08),
            (q0 - 0.025, r0 + 0.145, 0.895),
        ),
    )
    for shoulder, elbow, wrist in arms:
        tube(mesh, shoulder, elbow, 0.028, bronze, art, 9)
        tube(mesh, elbow, wrist, 0.024, bronze_lit, art, 9)
        ellipsoid(mesh, elbow, (0.030, 0.030, 0.030), bronze, art, n=10, bands=5)
        ellipsoid(mesh, wrist, (0.027, 0.027, 0.030), bronze_lit, art, n=10, bands=5)
    ellipsoid(
        mesh,
        (q0, r0 + 0.155, 0.875),
        (0.042, 0.031, 0.035),
        bronze_lit,
        art,
        n=10,
        bands=5,
    )

    return (
        mesh,
        "small patinated bronze standing figure with crossed arms, long pleated garment, separated lower legs and low oval stone plinth",
    )
