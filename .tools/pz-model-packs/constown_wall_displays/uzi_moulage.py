"""Source-fitted wall display with a finite wood backing and Uzi form."""

import math
from collections import defaultdict

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
PREFIX = "constown_uzi_moulage_"
K = 78.383666
BOARD_THICKNESS = 0.018
GUN_THICKNESS = 0.038
BOARD_FRONT = -0.482
GUN_BACK = -0.458
GUN_FRONT = GUN_BACK + GUN_THICKNESS
CONTOUR_TOLERANCE = 0.35
SPECS = {
    "pineville_tiles_01_12": {
        "facing": "S",
        "values": (908, 506, 58, 113, 63, 88, 128, 256),
    },
    "pineville_tiles_01_13": {
        "facing": "E",
        "values": (257, 378, 107, 112, 7, 89, 128, 256),
    },
}
NORMAL = {"S": (0.0, 1.0, 0.0), "E": (1.0, 0.0, 0.0)}


def area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def is_wood(pixel):
    r, g, b, a = pixel
    return a >= 16 and r > g * 1.08 and g > b * 1.06 and r > 40


def components(pixels):
    remaining = set(pixels)
    result = []
    while remaining:
        seed = remaining.pop()
        found, stack = {seed}, [seed]
        while stack:
            x, y = stack.pop()
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in remaining:
                    remaining.remove(p)
                    found.add(p)
                    stack.append(p)
        result.append(found)
    return result


def point_in_poly(point, poly):
    x, y = point
    inside = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            inside = not inside
    return inside


def point_on_segment(point, a, b):
    x, y = point
    dx, dy = b[0] - a[0], b[1] - a[1]
    cross = dx * (y - a[1]) - dy * (x - a[0])
    return (
        abs(cross) <= 1e-7
        and min(a[0], b[0]) - 1e-7 <= x <= max(a[0], b[0]) + 1e-7
        and min(a[1], b[1]) - 1e-7 <= y <= max(a[1], b[1]) + 1e-7
    )


def inside_or_boundary(point, poly):
    return point_in_poly(point, poly) or any(
        point_on_segment(point, a, b) for a, b in zip(poly, poly[1:] + poly[:1])
    )


def simplify(points, epsilon):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    distances = [
        abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
        if length
        else math.dist(a, p)
        for p in points[1:-1]
    ]
    split = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[split - 1] <= epsilon:
        return [a, b]
    return simplify(points[: split + 1], epsilon)[:-1] + simplify(
        points[split:], epsilon
    )


def contours(pixels):
    edges = defaultdict(set)
    for x, y in sorted(pixels):
        for neighbor, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in pixels:
                edges[a].add(b)
    loops = []
    while edges:
        start = min(edges)
        current, previous, ring = start, (start[0] - 1, start[1]), []
        while True:
            ring.append(current)
            dx, dy = current[0] - previous[0], current[1] - previous[1]

            def rank(p):
                ex, ey = p[0] - current[0], p[1] - current[1]
                cross, dot = dx * ey - dy * ex, dx * ex + dy * ey
                return (0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3, p)

            choices = edges[current]
            following = min(choices, key=rank)
            choices.remove(following)
            if not choices:
                del edges[current]
            previous, current = current, following
            if current == start:
                break
        if len(ring) >= 3:
            far = max(range(len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
            compact = (
                simplify(ring[: far + 1], CONTOUR_TOLERANCE)[:-1]
                + simplify(ring[far:] + [ring[0]], CONTOUR_TOLERANCE)[:-1]
            )
            if len(compact) >= 3:
                loops.append(compact)
    return loops


def convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Backing panel needs at least three source points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for point in points:
        while len(lower) > 1 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) > 1 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def triangulate(poly):
    orientation = 1 if area(poly) > 0 else -1
    remaining = list(range(len(poly)))
    triangles = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def in_triangle(p, a, b, c):
        return all(
            orientation * cross(x, y, p) >= -1e-8 for x, y in ((a, b), (b, c), (c, a))
        )

    while len(remaining) > 3:
        found = False
        for pos, index in enumerate(remaining):
            prev, nxt = remaining[pos - 1], remaining[(pos + 1) % len(remaining)]
            a, b, c = poly[prev], poly[index], poly[nxt]
            if orientation * cross(a, b, c) <= 1e-8:
                continue
            if any(
                in_triangle(poly[j], a, b, c)
                for j in remaining
                if j not in (prev, index, nxt)
            ):
                continue
            triangles.append((prev, index, nxt))
            del remaining[pos]
            found = True
            break
        if not found:
            raise ValueError(
                "Source contour is self-intersecting or cannot be triangulated"
            )
    triangles.append(tuple(remaining))
    return triangles


def map_uv(facing, u, v, depth):
    if facing == "S":
        x, y = (u - 64.0) / 64.0 + depth, depth
    else:
        x, y = depth, depth - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return (x, y, z)


def project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def oriented(mesh, points, material, uv, desired):
    if dot(normal(*points[:3]), desired) < 0:
        points, uv = list(reversed(points)), list(reversed(uv))
    mesh.face(points, material, uv)


def local_uv(point, image):
    return (
        max(0.0, min(1.0, (point[0] - 0.5) / max(image.width - 1, 1))),
        max(0.0, min(1.0, (point[1] - 0.5) / max(image.height - 1, 1))),
    )


def edge_outward(facing, a, b, poly):
    du, dv = b[0] - a[0], b[1] - a[1]
    length = math.hypot(du, dv)
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    candidates = ((dv / length, -du / length), (-dv / length, du / length))
    out2d = next(
        (
            d
            for d in candidates
            if not point_in_poly((mid[0] + d[0] * 0.1, mid[1] + d[1] * 0.1), poly)
        ),
        candidates[0],
    )
    p = map_uv(facing, mid[0], mid[1], GUN_FRONT)
    q = map_uv(facing, mid[0] + out2d[0], mid[1] + out2d[1], GUN_FRONT)
    return tuple(q[i] - p[i] for i in range(3))


def add_shell(
    mesh,
    ring,
    image,
    facing,
    uoff,
    voff,
    front_depth,
    thickness,
    front_key,
    back_key,
    edge_key,
):
    normal_front = NORMAL[facing]
    front = [map_uv(facing, uoff + p[0], voff + p[1], front_depth) for p in ring]
    back = [
        tuple(front[i][j] - normal_front[j] * thickness for j in range(3))
        for i in range(len(ring))
    ]
    for tri in triangulate(ring):
        fpoints = [front[i] for i in tri]
        fuv = [local_uv(ring[i], image) for i in tri]
        oriented(mesh, fpoints, front_key, fuv, normal_front)
        bpoints = [back[i] for i in reversed(tri)]
        buv = [local_uv(ring[i], image) for i in reversed(tri)]
        oriented(mesh, bpoints, back_key, buv, tuple(-x for x in normal_front))
    for i, a in enumerate(ring):
        j = (i + 1) % len(ring)
        quad = [front[i], front[j], back[j], back[i]]
        edge_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        desired = edge_outward(
            facing,
            (uoff + a[0], voff + a[1]),
            (uoff + ring[j][0], voff + ring[j][1]),
            [(uoff + p[0], voff + p[1]) for p in ring],
        )
        oriented(mesh, quad, edge_key, edge_uv, desired)


def nearest_color(image, seeds, x, y):
    px, py = min(seeds, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
    return image.getpixel((px, py))


def make_board_texture(image, board_ring, wood_pixels, gun_pixels):
    texture = Image.new("RGBA", image.size, (0, 0, 0, 0))
    for y in range(image.height):
        for x in range(image.width):
            if not inside_or_boundary((x + 0.5, y + 0.5), board_ring):
                continue
            src = image.getpixel((x, y))
            if (x, y) in wood_pixels or (
                src[3] > 0 and (x, y) not in gun_pixels and not is_wood(src)
            ):
                rgb = src[:3]
                alpha = src[3] if src[3] > 0 else 255
            else:
                rgb = nearest_color(image, wood_pixels, x, y)[:3]
                alpha = 255
            texture.putpixel((x, y), rgb + (alpha,))
    return texture


def make_gun_texture(image, gun_pixels, ring):
    colors = [image.getpixel(p)[:3] for p in gun_pixels]
    base = tuple(
        round(sorted(color[i] for color in colors)[len(colors) // 2]) for i in range(3)
    )
    texture = Image.new("RGBA", image.size, base + (255,))
    for y in range(image.height):
        for x in range(image.width):
            if not inside_or_boundary((x + 0.5, y + 0.5), ring):
                continue
            r, g, b, alpha = image.getpixel((x, y))
            if alpha > 0 and not is_wood((r, g, b, alpha)):
                rgb = tuple(
                    round((c * alpha + base[i] * (255 - alpha)) / 255)
                    for i, c in enumerate((r, g, b))
                )
                coverage = alpha
            else:
                rgb = nearest_color(image, gun_pixels, x, y)[:3]
                coverage = 255
            texture.putpixel((x, y), rgb + (coverage,))
    return texture


def hull_texture_sample(image, pixels, factor=1.0):
    chans = [sorted(image.getpixel(p)[i] for p in pixels) for i in range(3)]
    base = tuple(round(ch[len(ch) // 2] * factor) for ch in chans)
    return Image.new("RGBA", (8, 8), base + (255,))


def source_masks(image):
    wood = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if is_wood(image.getpixel((x, y)))
    }
    if len(wood) < 20:
        raise ValueError("Could not recover the source wood backing")
    board = convex_hull([(x + 0.5, y + 0.5) for x, y in wood])
    gray = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if (lambda p: p[3] >= 16 and max(p[:3]) - min(p[:3]) < 35 and max(p[:3]) < 185)(
            image.getpixel((x, y))
        )
    }
    gun_components = sorted(components(gray), key=len, reverse=True)
    gun = gun_components[0]
    for component in gun_components[1:]:
        if any(max(abs(x - u), abs(y - v)) <= 1 for x, y in component for u, v in gun):
            gun |= component
    rings = contours(gun)
    outer = max(
        (ring for ring in rings if area(ring) > 0), key=lambda ring: abs(area(ring))
    )
    holes = [ring for ring in rings if area(ring) < 0]
    if len(outer) < 8:
        raise ValueError("The source Uzi profile is unexpectedly small")
    return wood, board, gun, outer, holes


def choose_supports(image, wood_pixels, board_ring, gun_pixels, ring, values, facing):
    # Choose well-interior gun points whose wall-normal feet land on the board.
    normal = NORMAL[facing]
    candidates = []
    for x, y in gun_pixels:
        if not all(
            (x + dx, y + dy) in gun_pixels for dx in range(-2, 3) for dy in range(-2, 3)
        ):
            continue
        local = (x + 0.5, y + 0.5)
        if not inside_or_boundary(local, board_ring):
            continue
        u, v = values[4] + local[0], values[5] + local[1]
        front = map_uv(facing, u, v, GUN_FRONT)
        back = tuple(front[i] - normal[i] * GUN_THICKNESS for i in range(3))
        base = tuple(back[i] - normal[i] * (GUN_BACK - BOARD_FRONT) for i in range(3))
        bu, bv = project(base)
        board_local = (bu - values[4], bv - values[5])
        if inside_or_boundary(board_local, board_ring):
            candidates.append((local, back, base))
    if len(candidates) < 2:
        raise ValueError(f"Could not place two supported backing brackets for {facing}")
    # Spread the two joints along the visible firearm while favoring deep interior points.
    bounds = (
        min(p[0] for p, _, _ in candidates),
        min(p[1] for p, _, _ in candidates),
        max(p[0] for p, _, _ in candidates),
        max(p[1] for p, _, _ in candidates),
    )
    desired = (
        (
            bounds[0] + (bounds[2] - bounds[0]) * 0.34,
            bounds[1] + (bounds[3] - bounds[1]) * 0.36,
        ),
        (
            bounds[0] + (bounds[2] - bounds[0]) * 0.68,
            bounds[1] + (bounds[3] - bounds[1]) * 0.62,
        ),
    )
    selected = []
    for target in desired:
        candidate = min(
            (
                c
                for c in candidates
                if all(math.dist(c[0], s[0]) >= 6 for s in selected)
            ),
            key=lambda c: math.dist(c[0], target),
        )
        selected.append(candidate)
    return selected


def barrel_axis(name, values, facing):
    if facing == "S":
        return (
            (values[4] + 2.0, values[5] + 10.0),
            (values[4] + 18.0, values[5] + 17.0),
        )
    return ((values[4] + 52.0, values[5] + 6.5), (values[4] + 36.0, values[5] + 15.0))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    expected = {
        "CustomName": "moulage",
        "Facing": spec["facing"],
        "GroupName": "UZI",
        "IsHigh": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        "attachedN": "" if spec["facing"] == "S" else None,
        "attachedS": "" if spec["facing"] == "S" else None,
        "attachedW": "" if spec["facing"] == "E" else None,
    }
    expected = {key: value for key, value in expected.items() if value is not None}
    if (
        props != expected
        or tuple(values) != spec["values"]
        or image.size != tuple(values[2:4])
    ):
        raise ValueError(
            f"Uzi source metadata, atlas packing or source dimensions changed for {name}"
        )
    if source_art is None or set(SPECS) - set(source_art):
        raise ValueError(
            "Both original Uzi facings are required for source verification"
        )

    wood, board_ring, gun, gun_ring, hole_rings = source_masks(image)
    key = PREFIX + name
    keys = {
        part: key + "_" + part
        for part in (
            "board_front",
            "board_edge",
            "board_back",
            "gun_front",
            "gun_edge",
            "gun_back",
            "barrel",
            "mount",
        )
    }
    if keys["board_front"] not in images:
        images[keys["board_front"]] = make_board_texture(image, board_ring, wood, gun)
        images[keys["gun_front"]] = make_gun_texture(image, gun, gun_ring)
        images[keys["board_edge"]] = hull_texture_sample(image, wood, 0.75)
        images[keys["board_back"]] = hull_texture_sample(image, wood, 0.62)
        images[keys["gun_edge"]] = hull_texture_sample(image, gun, 0.68)
        images[keys["gun_back"]] = hull_texture_sample(image, gun, 0.55)
        images[keys["barrel"]] = hull_texture_sample(image, gun, 0.78)
        images[keys["mount"]] = hull_texture_sample(image, gun, 0.48)

    mesh = Mesh()
    add_shell(
        mesh,
        board_ring,
        image,
        spec["facing"],
        values[4],
        values[5],
        BOARD_FRONT,
        BOARD_THICKNESS,
        keys["board_front"],
        keys["board_back"],
        keys["board_edge"],
    )
    add_shell(
        mesh,
        gun_ring,
        image,
        spec["facing"],
        values[4],
        values[5],
        GUN_FRONT,
        GUN_THICKNESS,
        keys["gun_front"],
        keys["gun_back"],
        keys["gun_edge"],
    )

    supports = choose_supports(
        image, wood, board_ring, gun, gun_ring, values, spec["facing"]
    )
    for _, back, base in supports:
        mesh.segment(base, back, 0.006, keys["mount"], sides=8)

    a2, b2 = barrel_axis(name, values, spec["facing"])
    barrel_a = map_uv(spec["facing"], *a2, GUN_FRONT + 0.003)
    barrel_b = map_uv(spec["facing"], *b2, GUN_FRONT + 0.003)
    mesh.segment(barrel_a, barrel_b, 0.006, keys["barrel"], sides=8)
    if mesh.triangles() > 5000:
        raise ValueError(f"Uzi model exceeds 5,000 triangles: {mesh.triangles()}")

    opening_note = (
        f"{len(hole_rings)} enclosed source openings preserved as real contour holes"
        if hole_rings
        else "no enclosed transparent opening appears in the neutral source mask; the visible trigger area remains an open-sided source-profile notch"
    )
    desc = (
        f"Source-fitted wall display: a {len(board_ring)}-corner wood backing panel touches the Facing {spec['facing']} wall plane at depth -0.5; "
        f"the {len(gun_ring)}-corner finite Uzi shell has {GUN_THICKNESS:.3f}m thickness, a modeled barrel tube and two wall-normal mounting posts with flush panel/gun-end contacts. "
        f"{opening_note}."
    )
    return mesh, desc
