"""Finite, source-projected two-cell timber barricade for shisan_wasteland_8..11."""

import math
from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh


PREFIX = "wasteland_discard_obstacle6_"
NAMES = {f"shisan_wasteland_{i}" for i in range(8, 12)}
S_CELLS = ((0, 0), (1, 0))
E_CELLS = ((0, 1), (0, 0))


def source_canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (100, 72, 45, 255))
    overlay = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    overlay.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    canvas.alpha_composite(overlay)
    return canvas


def sampled_material(images, image, key, predicate, fallback):
    name = PREFIX + key
    if name in images:
        return name
    source = image.convert("RGBA")
    samples = [
        source.getpixel((x, y))[:3]
        for y in range(source.height)
        for x in range(source.width)
        if source.getpixel((x, y))[3] > 160 and predicate(source.getpixel((x, y))[:3])
    ]
    if not samples:
        samples = [fallback]
    avg = tuple(round(sum(p[c] for p in samples) / len(samples)) for c in range(3))
    tile = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            grain = (x * 17 + y * 11 + x * y * 3) % 13 - 6
            tile.putpixel(
                (x, y), tuple(max(0, min(255, c + grain)) for c in avg) + (255,)
            )
    images[name] = tile
    return name


def source_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return max(0.0, min(1.0, (px - 0.5) / 127)), max(0.0, min(1.0, (py - 0.5) / 255))


def front_face(mesh, polygon, yfront, yback, source_key, side_key):
    front = [(x, yfront, z) for x, z in polygon]
    back = [(x, yback, z) for x, z in reversed(polygon)]
    mesh.face(front, source_key, [source_uv(p) for p in front])
    mesh.face(back, side_key)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face(
            [front[i], back[len(back) - 1 - i], back[len(back) - 1 - j], front[j]],
            side_key,
        )


def beam(mesh, a, b, width, yfront, yback, frontmat, sidemat):
    dx, dz = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dz)
    if length < 1e-8:
        raise ValueError("zero-length timber beam")
    nx, nz = -dz * width / (2 * length), dx * width / (2 * length)
    poly = [
        (a[0] - nx, a[1] - nz),
        (b[0] - nx, b[1] - nz),
        (b[0] + nx, b[1] + nz),
        (a[0] + nx, a[1] + nz),
    ]
    # The X/Z polygon is ordered to face +Y.
    poly.reverse()
    front_face(mesh, poly, yfront, yback, frontmat, sidemat)


def board(mesh, x0, x1, z0, z1, yfront, yback, frontmat, sidemat, lean=0.0, broken=0.0):
    mid = (x0 + x1) * 0.5
    poly = [
        (x0, z0),
        (x0 + lean, z1 - broken * 0.35),
        (mid - lean * 0.15, z1),
        (x1 - lean, z1 - broken),
        (x1, z0),
    ]
    front_face(mesh, poly, yfront, yback, frontmat, sidemat)


def timber(mesh, x, y, z0, z1, width, depth, side):
    mesh.box(x - width / 2, x + width / 2, y - depth / 2, y + depth / 2, z0, z1, side)


def add_sign(mesh, center, radius, front_y, frontmat, side):
    x, z = center
    back_y = front_y - 0.045
    n = 24
    front = [
        (
            x + radius * math.cos(i * math.tau / n),
            front_y,
            z + radius * math.sin(i * math.tau / n),
        )
        for i in range(n)
    ]
    back = [(px, back_y, pz) for px, py, pz in front]
    mesh.face(front[::-1], frontmat, [source_uv(p) for p in front[::-1]])
    mesh.face(back, side)
    for i in range(n):
        j = (i + 1) % n
        mesh.face([front[i], front[j], back[j], back[i]], side)
    # A pair of short brackets overlaps the disk back and the support board.
    for sign in (-1, 1):
        mesh.segment(
            (x, back_y - 0.025, z + sign * radius * 0.45),
            (x + sign * radius * 0.7, back_y + 0.02, z + sign * radius * 0.45),
            0.012,
            side,
            6,
        )


def build_whole(frontmat, wood, dark, nail, rubble, sign_data):
    m = Mesh()
    # Thin shared runners and rails support the rough plank skin without a solid backing slab.
    front_y, rear_y = 0.14, 0.045
    beam(
        m,
        (-0.47, 0.081),
        (2.018, 0.081),
        0.162,
        front_y + 0.045,
        rear_y - 0.009,
        frontmat,
        wood,
    )
    beam(m, (-0.36, 1.22), (1.55, 1.22), 0.14, front_y + 0.04, rear_y, frontmat, wood)
    beam(m, (-0.36, 0.65), (1.50, 0.65), 0.11, front_y + 0.045, rear_y, frontmat, wood)

    # Uneven, gapped boards make the actual openings visible between the planks.
    widths = (
        0.13,
        0.18,
        0.11,
        0.16,
        0.14,
        0.19,
        0.12,
        0.17,
        0.14,
        0.19,
        0.12,
        0.16,
        0.14,
        0.18,
        0.13,
    )
    x = -0.49
    for i, width in enumerate(widths):
        x0, x1 = x, x + width
        height = (
            1.42,
            1.65,
            1.30,
            1.51,
            1.36,
            1.62,
            1.40,
            1.47,
            1.30,
            1.66,
            1.38,
            1.51,
            1.34,
            1.58,
            1.43,
        )[i]
        lean = (-1 if i % 2 else 1) * (0.012 + (i % 3) * 0.009)
        board(
            m,
            x0,
            x1,
            0.10,
            height,
            0.101,
            0.017,
            frontmat,
            wood,
            lean,
            0.025 if i % 4 == 0 else 0.0,
        )
        x = x1 + 0.015

    # Deep posts rise above the irregular board tops and carry the rails.
    for px, height, w in (
        (-0.43, 1.88, 0.065),
        (0.50, 1.74, 0.075),
        (1.42, 2.02, 0.085),
    ):
        timber(m, px, 0.055, 0.0, height, w, 0.11, wood)
    for px, height in ((-0.10, 1.56), (0.92, 1.48)):
        board(
            m, px - 0.04, px + 0.04, 0, height, 0.146, 0.038, frontmat, wood, 0.02, 0.0
        )

    # Two diagonals brace each cell into its uprights and horizontal rails.
    beam(m, (-0.40, 0.16), (0.42, 1.20), 0.105, 0.215, 0.065, frontmat, wood)
    beam(m, (0.57, 1.17), (1.40, 0.14), 0.105, 0.215, 0.065, frontmat, wood)
    beam(m, (0.48, 0.16), (1.39, 1.17), 0.10, 0.22, 0.065, frontmat, wood)

    # Framed, boarded inserts are raised panels rather than invented open windows.
    for cx, cz in ((0.08, 1.47), (1.12, 1.46)):
        w, h = 0.30, 0.29
        board(
            m,
            cx - w / 2,
            cx + w / 2,
            cz - h / 2,
            cz + h / 2,
            0.155,
            0.08,
            frontmat,
            dark,
        )
        beam(
            m,
            (cx - w / 2, cz - h / 2),
            (cx + w / 2, cz - h / 2),
            0.03,
            0.235,
            0.12,
            frontmat,
            wood,
        )
        beam(
            m,
            (cx - w / 2, cz + h / 2),
            (cx + w / 2, cz + h / 2),
            0.03,
            0.235,
            0.12,
            frontmat,
            wood,
        )
        beam(
            m,
            (cx - w / 2, cz - h / 2),
            (cx - w / 2, cz + h / 2),
            0.03,
            0.235,
            0.12,
            frontmat,
            wood,
        )
        beam(
            m,
            (cx + w / 2, cz - h / 2),
            (cx + w / 2, cz + h / 2),
            0.03,
            0.235,
            0.12,
            frontmat,
            wood,
        )
        beam(
            m,
            (cx - w * 0.35, cz),
            (cx + w * 0.35, cz),
            0.03,
            0.24,
            0.12,
            frontmat,
            wood,
        )

    # Small dark nail heads mark the actual cross-beam and post joints.
    for px in (0.50,):
        for pz in (0.65, 1.22):
            m.ellipsoid(px, 0.151, pz, 0.017, 0.0175, 0.018, nail, 8, 4)

    if sign_data:
        center, radius, y = sign_data
        x, z = center
        # Backing is mounted across multiple boards; the disk brackets intersect it.
        board(
            m,
            x - radius * 1.12,
            x + radius * 1.12,
            z - radius * 1.12,
            z + radius * 1.12,
            y - 0.02,
            y - 0.10,
            frontmat,
            wood,
        )
        m.box(
            x - 0.032,
            x + 0.032,
            0.075,
            y + 0.012,
            z - radius * 0.61,
            z + radius * 0.24,
            wood,
        )
        add_sign(m, center, radius, y, frontmat, wood)

    # Broken timber and stone at the base are separate grounded finite pieces.
    for px, py, scale in ((-0.43, 0.18, 0.12), (0.23, -0.16, 0.10), (1.42, 0.17, 0.13)):
        m.frustum(px, py, 0, scale * 0.58, scale * 0.34, scale * 0.72, rubble, 8)
    return m


def scale_height(mesh, factor):
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        out.face(
            [(x, y, z * factor) for x, y, z in points],
            material,
            uv,
            mesh.face_normals.get(index),
        )
    return out


def conform_mesh(mesh):
    vertices = {
        tuple(round(value, 7) for value in point)
        for points, material, uv in mesh.faces
        for point in points
    }
    out = Mesh()
    for points, material, uv in mesh.faces:
        perimeter = []
        changed = False
        for index, start in enumerate(points):
            end = points[(index + 1) % len(points)]
            a = tuple(round(value, 7) for value in start)
            b = tuple(round(value, 7) for value in end)
            perimeter.append((a, uv[index]))
            direction = tuple(b[i] - a[i] for i in range(3))
            length2 = sum(value * value for value in direction)
            if length2 < 1e-14:
                continue
            between = []
            for candidate in vertices:
                if candidate == a or candidate == b:
                    continue
                t = (
                    sum((candidate[i] - a[i]) * direction[i] for i in range(3))
                    / length2
                )
                if t <= 1e-7 or t >= 1 - 1e-7:
                    continue
                error2 = sum(
                    (candidate[i] - a[i] - t * direction[i]) ** 2 for i in range(3)
                )
                if error2 <= 1e-12:
                    between.append((t, candidate))
            if between:
                changed = True
                for t, candidate in sorted(between):
                    mapped = tuple(
                        uv[index][j] + t * (uv[(index + 1) % len(uv)][j] - uv[index][j])
                        for j in range(2)
                    )
                    perimeter.append((candidate, mapped))
        if not changed:
            out.face(points, material, uv)
            continue
        center = tuple(
            sum(point[i] for point, _ in perimeter) / len(perimeter) for i in range(3)
        )
        center_uv = tuple(
            sum(pair[i] for _, pair in perimeter) / len(perimeter) for i in range(2)
        )
        for index, (point, texcoord) in enumerate(perimeter):
            nxt, next_uv = perimeter[(index + 1) % len(perimeter)]
            out.face([center, point, nxt], material, [center_uv, texcoord, next_uv])
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    source = source_canvas(values, image)
    frontmat = PREFIX + name + "_source_front"
    images.setdefault(frontmat, source)
    wood = sampled_material(
        images,
        image,
        "wood_side_" + name,
        lambda c: c[0] > c[2] * 1.15 and c[1] > c[2] * 1.08,
        (104, 75, 47),
    )
    dark = sampled_material(
        images, image, "dark_wood_" + name, lambda c: max(c) < 90, (42, 34, 27)
    )
    nail = sampled_material(
        images, image, "iron_" + name, lambda c: max(c) < 78, (35, 34, 30)
    )
    rubble = sampled_material(
        images,
        image,
        "rubble_" + name,
        lambda c: max(c) - min(c) < 55 and min(c) > 70,
        (100, 91, 71),
    )

    sign_data = None
    sign_name = "shisan_wasteland_8" if facing == "S" else "shisan_wasteland_10"
    sign_values, sign_image = (source_art or {}).get(sign_name, (values, image))
    # The source shows one small red-ring sign on the first section in each facing.
    # Manually measured centers avoid the noisy wood pixels that defeated red masking.
    if facing == "S":
        u, v, yfront = 78.0, 165.0, 0.14
        px = (u - 64) / 64 + yfront
        pz = (224 + 32 * (px + yfront) - v) / 78.383666
        # Pre-compensate the measured whole-object camera registration below.
        sign_data = ((px + 0.18, pz / 1.02), 0.16, yfront + 0.012 + 0.26)
    elif name == "shisan_wasteland_10":
        u, v, xfront = 60.0, 168.0, 0.15
        py = xfront - (u - 64) / 64
        pz = (224 + 32 * (xfront + py) - v) / 78.383666
        # Invert the E quarter-turn, its one-cell origin, and camera registration.
        sign_data = ((-(py - 0.125), pz / 0.918), 0.16, xfront + 0.367)

    whole = build_whole(frontmat, wood, dark, nail, rubble, sign_data)
    if facing == "E":
        # Register U/V extents from source-canvas corners while preserving z=0 support.
        whole = whole.transformed(270, dx=-0.367, dy=1.125)
        whole = scale_height(whole, 0.918)
    else:
        whole = whole.transformed(dx=-0.18, dy=-0.26)
        whole = scale_height(whole, 1.02)
    cells = S_CELLS if facing == "S" else E_CELLS
    local_whole = whole.transformed(dx=-grid[0], dy=-grid[1])
    partition_props = dict(props, _GridCells=cells)
    section = partition(local_whole, partition_props)
    section.faces = [
        (points, frontmat, [source_uv(p) for p in points])
        if material == frontmat
        else (points, material, uv)
        for points, material, uv in section.faces
    ]
    section = conform_mesh(section)
    description = (
        f"Discard Obstacle6 {facing} cell: shared two-cell broken timber barricade section, "
        "gapped vertical planks, raised rails, diagonal braces, framed boarded inserts"
        + (", red-ring warning sign" if sign_data else "")
    )
    return section, description
