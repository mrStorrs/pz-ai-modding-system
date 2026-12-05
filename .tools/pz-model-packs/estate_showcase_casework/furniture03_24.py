"""Sectioned SGT-TR counter with drawers, service bay and perforated backboard."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_furniture03_{i}" for i in (24, 26, 28, 30)}
PREFIX = "estate_furniture03_24_"
BOUNDS = {
    "robin_furniture03_24": (-0.4699, 0.1587, -0.4819, 0.4665),
    "robin_furniture03_26": (-0.4699, 0.1587, -0.4510, 0.5799),
    "robin_furniture03_28": (-0.4487085, 0.5868111, -0.4700674, 0.1588674),
    "robin_furniture03_30": (-0.4816085, 0.4670085, -0.4700637, 0.1588637),
}
BOARD_Q = {
    "robin_furniture03_24": (-0.422, 0.389),
    "robin_furniture03_26": (-0.287, 0.578),
    "robin_furniture03_28": (-0.280, 0.5815),
    "robin_furniture03_30": (-0.4185, 0.388),
}
BOARD_D = (-0.409, -0.344)
SOURCE_PAD = 8


def solid(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def sampled(images, art, name, role, predicate, fallback, gain=1.0):
    key = PREFIX + name + "_" + role
    if key not in images:
        pixels = [
            p[:3]
            for p in art[name][1].convert("RGBA").getdata()
            if p[3] > 200 and predicate(p[:3])
        ]
        if pixels:
            pixels.sort()
            rgb = tuple(pixels[len(pixels) // 2][i] for i in range(3))
        else:
            rgb = fallback
        exposed = tuple(min(255, round(channel * gain)) for channel in rgb)
        images[key] = Image.new("RGBA", (8, 8), exposed + (255,))
    return key


def painted_panel(images, source_art):
    key = PREFIX + "painted_panel"
    if key in images:
        return key
    image = source_art["robin_furniture03_24"][1].convert("RGBA")
    # A continuous patch retains the stipple and scuffs of the exposed cabinet end.
    pixels = image.load()
    size = 12
    patches = []
    for y in range(0, image.height - size, 2):
        for x in range(0, image.width - size, 2):
            colors = [pixels[x+i, y+j] for j in range(size) for i in range(size)]
            if all(a > 248 and g > r*1.35 and b > r*1.2 for r,g,b,a in colors):
                patches.append((len(set(colors)), x, y))
    _, x, y = max(patches)
    patch = image.crop((x,y,x+size,y+size))
    finish = Image.new("RGBA", (48,48))
    for j in range(4):
        for i in range(4):
            finish.paste(patch, (size*i,size*j))
    images[key] = finish
    return key


def texture(images, image, name, values):
    key = PREFIX + name + "_source"
    if key not in images:
        width, height = values[6] + SOURCE_PAD * 2, values[7] + SOURCE_PAD * 2
        canvas = Image.new("RGBA", (width, height))
        image = image.convert("RGBA").copy()
        if name.endswith(("_24", "_30")):
            original = image.copy()
            for cx, cy, width, height in source_handle_pixels({name:(values,image)}, name):
                for y in range(math.floor(cy-height/2)-1, math.ceil(cy+height/2)+1):
                    for x in range(math.floor(cx-width/2)-1, math.ceil(cx+width/2)+1):
                        r,g,b,a = original.getpixel((x,y))
                        if a and r > g*1.12 and g > b*1.06:
                            candidates = [original.getpixel((x,y+d)) for d in (-2,2,-3,3,-4,4)]
                            paint = next((c for c in candidates if c[3]>245 and max(c[:3])-min(c[:3])<24), None)
                            if paint is not None:
                                image.putpixel((x,y),paint)
        canvas.alpha_composite(
            image.convert("RGBA"), (values[4] + SOURCE_PAD, values[5] + SOURCE_PAD)
        )
        images[key] = canvas
    return key


def source_uv(point, values):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - 78.383666 * z
    w, h = values[6] + SOURCE_PAD * 2, values[7] + SOURCE_PAD * 2
    u = (sx + SOURCE_PAD - 0.5) / max(1, w - 1)
    v = (sy + SOURCE_PAD - 0.5) / max(1, h - 1)
    if not 0 <= u <= 1 or not 0 <= v <= 1:
        raise ValueError(f"Source projection outside crop: {point} -> {(u, v)}")
    return u, v


def source_handle_pixels(art, name):
    image = art[name][1].convert("RGBA")
    pixels = image.load()
    width, height = image.size
    seen = set()
    components = []
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if (
                a <= 128
                or r <= 130
                or g <= 50
                or r <= g * 1.3
                or g <= b * 1.15
                or (x, y) in seen
            ):
                continue
            stack, points = [(x, y)], []
            seen.add((x, y))
            while stack:
                px, py = stack.pop()
                points.append((px, py))
                for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    if not (0 <= nx < width and 0 <= ny < height) or (nx, ny) in seen:
                        continue
                    cr, cg, cb, ca = pixels[nx, ny]
                    if (
                        ca > 128
                        and cr > 130
                        and cg > 50
                        and cr > cg * 1.3
                        and cg > cb * 1.15
                    ):
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if len(points) >= 10:
                xs, ys = zip(*points)
                components.append(
                    (
                        (min(xs) + max(xs) + 1) / 2,
                        (min(ys) + max(ys) + 1) / 2,
                        max(xs) - min(xs) + 1,
                        max(ys) - min(ys) + 1,
                    )
                )
    return components


def handle_world(component, values, is_east, front):
    sx, sy, width, height = component
    sx, sy = sx + values[4], sy + values[5]
    if is_east:
        x, q = front, front - (sx - 64) / 64
    else:
        q, y = (sx - 64) / 64 + front, front
        x = q
    if is_east:
        y = q
    z = (224 + 32 * (x + y) - sy) / 78.383666
    half = max(0.025, width / 128 * 0.72)
    radius = max(0.005, min(0.010, height / 78.383666 * 0.18))
    return q, z, half, radius


def add_handle(mesh, is_east, front, q, z, half, radius, material):
    outer = front + 0.027
    inner = front - 0.003
    if is_east:
        a, b = (outer, q - half, z), (outer, q + half, z)
        for end in (q - half * 0.7, q + half * 0.7):
            line(mesh, (inner, end, z), (outer, end, z), radius * 0.65, material, 6)
    else:
        a, b = (q - half, outer, z), (q + half, outer, z)
        for end in (q - half * 0.7, q + half * 0.7):
            line(mesh, (end, inner, z), (end, outer, z), radius * 0.65, material, 6)
    line(mesh, a, b, radius, material, 8)


def box(mesh, bounds, material, source_faces=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for face_index, tex in (source_faces or {}).items():
        points, _, _ = mesh.faces[start + face_index]
        mesh.faces[start + face_index] = (points, tex, [(0.5, 0.5)] * len(points))


def map_sources(mesh, values, source_keys):
    for i, (points, material, _) in enumerate(mesh.faces):
        if material in source_keys:
            uv = [source_uv(point, values) for point in points]
            mesh.faces[i] = (points, material, uv)


def line(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def axis_point(axis, depth, q, z):
    return (depth, q, z) if axis == "x" else (q, depth, z)


def face_map(axis, high=True):
    if axis == "x":
        return 5 if high else 4
    return 3 if high else 2


def lattice(mesh, plane_axis, plane, q0, q1, z0, z1, material, step=0.075):
    qspan, zspan = q1 - q0, z1 - z0
    d = -zspan
    while d <= qspan:
        a, b = max(0.0, -d), min(qspan, zspan - d)
        if b > a:
            p0, p1 = (
                axis_point(plane_axis, plane, q0 + a, z0 + a + d),
                axis_point(plane_axis, plane, q0 + b, z0 + b + d),
            )
            line(mesh, p0, p1, 0.0022, material, 6)
        d += step
    d = 0.0
    while d <= qspan + zspan:
        a, b = max(0.0, d - zspan), min(qspan, d)
        if b > a:
            p0, p1 = (
                axis_point(plane_axis, plane, q0 + a, z0 - a + d),
                axis_point(plane_axis, plane, q0 + b, z0 - b + d),
            )
            line(mesh, p0, p1, 0.0022, material, 6)
        d += step


def perforated_board(
    mesh,
    plane_axis,
    front_d,
    back_d,
    q0,
    q1,
    z0,
    z1,
    columns,
    rows,
    hole_radius,
    board_mat,
    dark_mat,
    values,
    shared_low=False,
    shared_high=False,
):
    start = len(mesh.faces)
    dq, dz = (q1 - q0) / columns, (z1 - z0) / rows
    front_positive = plane_axis == "x"

    def convert(qz, depth):
        q, z = qz
        return axis_point(plane_axis, depth, q, z)

    def board_face(coords, depth, material, reverse=False):
        pts = [convert(p, depth) for p in coords]
        if reverse:
            pts.reverse()
        uv = (
            [source_uv(p, values) for p in pts]
            if material == board_mat
            else [(0.5, 0.5)] * len(pts)
        )
        mesh.face(pts, material, uv)

    # Each annular panel tile shares its outer edges with its neighbors. The
    # aperture walls connect front and rear rings, leaving genuine perforations.
    for col in range(columns):
        for row in range(rows):
            ql, qr = q0 + col * dq, q0 + (col + 1) * dq
            zb, zt = z0 + row * dz, z0 + (row + 1) * dz
            cx, cz = (ql + qr) / 2, (zb + zt) / 2
            r = min(hole_radius, dq * 0.18, dz * 0.18)
            corner_angle = math.atan2(dz, dq)
            angles = (
                0,
                corner_angle,
                math.pi / 2,
                math.pi - corner_angle,
                math.pi,
                math.pi + corner_angle,
                3 * math.pi / 2,
                2 * math.pi - corner_angle,
            )
            ring = [
                (cx + r * math.cos(angle), cz + r * math.sin(angle)) for angle in angles
            ]
            outer = []
            for angle in angles:
                vx, vz = math.cos(angle), math.sin(angle)
                scale = min(
                    (qr - cx) / vx
                    if vx > 1e-9
                    else (ql - cx) / vx
                    if vx < -1e-9
                    else float("inf"),
                    (zt - cz) / vz
                    if vz > 1e-9
                    else (zb - cz) / vz
                    if vz < -1e-9
                    else float("inf"),
                )
                outer.append((cx + vx * scale, cz + vz * scale))
            # Convex quads tessellate each square annulus without fan-inverting
            # the concave polygon that results from joining a rectangle to a hole.
            for k in range(8):
                j = (k + 1) % 8
                coords = [outer[k], outer[j], ring[j], ring[k]]
                board_face(coords, front_d, board_mat, reverse=not front_positive)
                board_face(coords, back_d, board_mat, reverse=front_positive)
            ring_front = [convert(p, front_d) for p in ring]
            ring_back = [convert(p, back_d) for p in ring]
            if not front_positive:
                ring_front.reverse()
                ring_back.reverse()
            for k in range(8):
                j = (k + 1) % 8
                mesh.face(
                    [ring_front[k], ring_front[j], ring_back[j], ring_back[k]], dark_mat
                )

    # Only the outer perimeter has a side wall; cell boundaries stay shared once.
    qsteps = [q0 + i * dq / 2 for i in range(columns * 2 + 1)]
    zsteps = [z0 + i * dz / 2 for i in range(rows * 2 + 1)]
    front_ring = (
        [(q, z0) for q in qsteps]
        + [(q1, z) for z in zsteps[1:]]
        + [(q, z1) for q in reversed(qsteps[:-1])]
        + [(q0, z) for z in reversed(zsteps[1:-1])]
    )
    for a, b in zip(front_ring, front_ring[1:] + front_ring[:1]):
        if (
            shared_low
            and abs(a[0] - q0) < 1e-8
            and abs(b[0] - q0) < 1e-8
            or shared_high
            and abs(a[0] - q1) < 1e-8
            and abs(b[0] - q1) < 1e-8
        ):
            continue
        pa, pb = convert(a, front_d), convert(b, front_d)
        qa, qb = convert(a, back_d), convert(b, back_d)
        wall = [pa, qa, qb, pb]
        if not front_positive:
            wall.reverse()
        mesh.face(wall, dark_mat)
    return start, len(mesh.faces)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("GroupName") != "Ro-Miku SGT-TR"
        or props.get("CustomName") != "Counter"
    ):
        raise ValueError(f"Unexpected identity for {name}")
    if props.get("SpriteGridPos") not in ("0,0", "0,1", "1,0"):
        raise ValueError(
            f"Unexpected grid cell for {name}: {props.get('SpriteGridPos')}"
        )

    source_key = texture(images, image, name, values)
    teal = painted_panel(images, source_art)
    ivory = sampled(
        images,
        source_art,
        name,
        "ivory",
        lambda c: min(c) > 143 and max(c) - min(c) < 55,
        (194, 185, 166),
    )
    dark = solid(images, name + "_dark", (41, 45, 43))
    slat = solid(images, name + "_slat", (74, 69, 61))
    brace = solid(images, name + "_frame", (134, 136, 126))
    gold = solid(images, name + "_pull", (180, 138, 77))
    x0, x1, y0, y1 = BOUNDS[name]
    is_east = props["Facing"] == "E"
    axis = "x" if is_east else "y"
    is_drawer = name.endswith(("_24", "_30"))
    if is_east:
        d0, d1 = x0, x1
        q0, q1 = (-0.450, y1) if is_drawer else (y0, 0.549)
    else:
        d0, d1 = y0, y1
        q0, q1 = (-0.445, x1) if is_drawer else (x0, 0.553)
    m = Mesh()

    def piece(near, far, lo, hi, base, top, color, source_face=None):
        bounds = (
            (near, far, lo, hi, base, top)
            if is_east
            else (lo, hi, near, far, base, top)
        )
        box(
            m,
            bounds,
            color,
            {source_face: source_key} if source_face is not None else None,
        )

    front = 5 if is_east else 3
    side = 3 if is_east else 5
    piece(d0, d1, q0, q1, 0, 0.091, teal, side)
    if is_drawer:
        piece(d0 + 0.004, d1 - 0.016, q0 + 0.004, q1 - 0.004, 0.075, 0.842, teal, side)
        for lo, hi in ((0.108, 0.337), (0.349, 0.559), (0.573, 0.808)):
            piece(d1 - 0.023, d1 + 0.010, q0 + 0.050, q1 - 0.045, lo, hi, ivory, front)
    else:
        piece(d0 + 0.003, d0 + 0.052, q0 + 0.003, q1 - 0.003, 0.080, 0.844, teal, side)
        for lo in (q0 + 0.003, q1 - 0.050):
            piece(d0 + 0.026, d1 - 0.003, lo, lo + 0.048, 0.079, 0.842, teal, side)
        piece(d0 + 0.039, d1 - 0.033, q0 + 0.041, q1 - 0.040, 0.274, 0.313, ivory)
        piece(d1 - 0.031, d1 - 0.006, q0 + 0.042, q1 - 0.041, 0.407, 0.763, dark)
        piece(d0 + 0.035, d1 - 0.019, q0 + 0.034, q1 - 0.035, 0.755, 0.798, dark)
        # Louvers climb toward the far end of the service door in both facings.
        panel_lo, panel_hi = q0 + 0.055, q1 - 0.052
        rise, run = 0.30, 0.17
        for index in range(12):
            start = panel_lo - run + index * 0.095
            left, right = max(panel_lo, start), min(panel_hi, start + run)
            if right <= left:
                continue
            def louver_point(q):
                z = 0.435 + rise * (q - start) / run
                pos = panel_hi + panel_lo - q if is_east else q
                return axis_point(axis, d1 - 0.004, pos, z)
            line(m, louver_point(left), louver_point(right), 0.009, slat, 4)
    piece(d0 - 0.003, d1 + 0.006, q0, q1, 0.833, 0.892, ivory, 1)
    for point in source_handle_pixels(source_art, name):
        q, z, half, radius = handle_world(point, values, is_east, d1 + 0.004)
        add_handle(m, is_east, d1 + (0.010 if is_drawer else -0.006), q, z, half, radius, gold)

    bq0, bq1 = BOARD_Q[name]
    bq0 += 0.001 if is_drawer else 0
    bq1 -= 0.001 if not is_drawer else 0
    board_d0, board_d1 = BOARD_D
    perforated_board(
        m,
        axis,
        board_d1,
        board_d0,
        bq0,
        bq1,
        0.920,
        1.797,
        3,
        4,
        0.009,
        source_key,
        dark,
        values,
        False,
        False,
    )
    for index, q in enumerate((bq0 + 0.032, bq1 - 0.032)):
        piece(
            board_d0 - 0.028,
            board_d0 + 0.024,
            q - 0.016,
            q + 0.016,
            0.884,
            1.790 - index * 0.003,
            brace,
        )
    map_sources(m, values, {source_key})
    return (
        m,
        "Joined workshop counter section with supported drawer or service bay and a perforated upright pegboard",
    )
