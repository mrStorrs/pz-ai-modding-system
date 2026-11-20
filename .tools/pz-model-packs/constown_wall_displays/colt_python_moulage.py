"""Source-fitted Colt Python tabletop display with an opaque firearm shell."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
PREFIX = "constown_colt_python_moulage_"
BOARD_TOP = 0.018
BOARD_DEPTH = 0.018
GUN_DEPTH = 0.025
CAMERA = (0.6123724357, 0.6123724357, 0.5)
CONTOUR_TOLERANCE = 0.5
SPECS = {
    "pineville_tiles_01_14": {
        "facing": "N",
        "values": (973, 71, 43, 48, 49, 122, 128, 256),
        "guard_center": (24.75, 32.5),
    },
    "pineville_tiles_01_15": {
        "facing": "W",
        "values": (74, 457, 44, 35, 37, 135, 128, 256),
        "guard_center": (19.0, 19.0),
    },
}


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def components(pixels):
    remaining = set(pixels)
    result = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        stack, found = [seed], {seed}
        while stack:
            x, y = stack.pop()
            for point in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if point in remaining:
                    remaining.remove(point)
                    found.add(point)
                    stack.append(point)
        result.append(found)
    return result


def contours(pixels):
    edges = {}
    for x, y in sorted(pixels):
        for neighbor, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in pixels:
                edges.setdefault(a, set()).add(b)
    loops = []
    while edges:
        start = min(edges)
        current, previous = start, (start[0] - 1, start[1])
        ring = []
        while True:
            ring.append(current)
            dx, dy = current[0] - previous[0], current[1] - previous[1]
            choices = edges[current]

            def rank(point):
                ex, ey = point[0] - current[0], point[1] - current[1]
                cross = dx * ey - dy * ex
                dot = dx * ex + dy * ey
                return (
                    0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3,
                    point,
                )

            following = min(choices, key=rank)
            choices.remove(following)
            if not choices:
                del edges[current]
            previous, current = current, following
            if current == start:
                break
        if len(ring) >= 3:
            far = max(range(len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
            simple = (
                simplify(ring[: far + 1], CONTOUR_TOLERANCE)[:-1]
                + simplify(ring[far:] + [ring[0]], CONTOUR_TOLERANCE)[:-1]
            )
            if len(simple) >= 3:
                loops.append(simple)
    return loops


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


def triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    polygon = list(outer)
    for hole in holes:
        choices = []
        for i, outer_point in enumerate(polygon):
            for j, hole_point in enumerate(hole):
                midpoint = (
                    (outer_point[0] + hole_point[0]) / 2,
                    (outer_point[1] + hole_point[1]) / 2,
                )
                if not point_in_poly(midpoint, outer) or any(
                    point_in_poly(midpoint, other) for other in holes
                ):
                    continue
                intersects = False
                for ring in [polygon] + [list(r) for r in holes]:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (outer_point, hole_point) or b in (
                            outer_point,
                            hole_point,
                        ):
                            continue
                        if (
                            cross(outer_point, hole_point, a)
                            * cross(outer_point, hole_point, b)
                            < -1e-10
                            and cross(a, b, outer_point) * cross(a, b, hole_point)
                            < -1e-10
                        ):
                            intersects = True
                            break
                    if intersects:
                        break
                if not intersects:
                    choices.append((math.dist(outer_point, hole_point), i, j))
        if not choices:
            raise ValueError("No valid bridge to observed firearm opening")
        _, i, j = min(choices)
        chain = list(hole[j:]) + list(hole[:j]) + [hole[j]]
        polygon = polygon[: i + 1] + chain + [polygon[i]] + polygon[i + 1 :]

    active = list(range(len(polygon)))
    result = []
    while len(active) > 3:
        for j, b in enumerate(active):
            a, c = active[j - 1], active[(j + 1) % len(active)]
            if cross(polygon[a], polygon[b], polygon[c]) < 1e-9:
                continue
            if any(
                all(
                    cross(polygon[x], polygon[y], polygon[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if polygon[q] not in (polygon[a], polygon[b], polygon[c])
            ):
                continue
            result.append((a, b, c))
            del active[j]
            break
        else:
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            polygon[active[j - 1]],
                            polygon[b],
                            polygon[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    break
            else:
                raise ValueError("Cannot triangulate simplified source contour")
    if len(active) == 3 and abs(cross(*(polygon[i] for i in active))) > 1e-9:
        result.append(tuple(active))
    expected = area(outer) + sum(area(ring) for ring in holes)
    actual = sum(cross(polygon[a], polygon[b], polygon[c]) / 2 for a, b, c in result)
    if abs(expected - actual) > 1e-5:
        raise ValueError(
            f"Contour opening triangulation area mismatch: {expected} vs {actual}"
        )
    return polygon, result


def is_wood(pixel):
    r, g, b, a = pixel
    return a >= 32 and r > g * 1.08 and g > b * 1.06 and r > 40


def source_uv(point, image):
    return (
        max(0.0, min(1.0, (point[0] - 0.5) / max(image.width - 1, 1))),
        max(0.0, min(1.0, (point[1] - 0.5) / max(image.height - 1, 1))),
    )


def plane_point(point, values, z):
    u, v = values[4] + point[0], values[5] + point[1]
    dx = (u - 64) / 64
    dy = (v - 224 + 78.383666 * z) / 32
    return (0.5 * (dx + dy), 0.5 * (dy - dx), z)


def projected_outward(a, b):
    du, dv = b[0] - a[0], b[1] - a[1]
    nu, nv = dv, -du
    return (nu / 128 + nv / 64, -nu / 128 + nv / 64, 0)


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


def oriented(mesh, points, material, uv, sign):
    if normal(*points)[2] * sign < 0:
        points, uv = list(reversed(points)), list(reversed(uv))
    mesh.face(points, material, uv)


def fill_board(image, board_ring, board_pixels, gun_pixels):
    inside_board = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if point_in_poly((x + 0.5, y + 0.5), board_ring)
    }
    if not board_pixels:
        raise ValueError("No source-owned wood pixels for the tabletop base")
    result = Image.new("RGBA", image.size)
    for y in range(image.height):
        for x in range(image.width):
            p = image.getpixel((x, y))
            q = min(board_pixels, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2)
            base = image.getpixel(q)[:3]
            if (x, y) in inside_board and (x, y) not in gun_pixels and p[3] > 0:
                rgb = tuple(
                    round((p[i] * p[3] + base[i] * (255 - p[3])) / 255)
                    for i in range(3)
                )
            else:
                rgb = base
            result.putpixel((x, y), rgb + (255,))
    return result


def point_in_poly(point, poly):
    result = False
    x, y = point
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def point_on_boundary(point, poly, tolerance=1e-7):
    x, y = point
    for a, b in zip(poly, poly[1:] + poly[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        den = dx * dx + dy * dy
        t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / den)) if den else 0
        if math.hypot(x - (a[0] + t * dx), y - (a[1] + t * dy)) <= tolerance:
            return True
    return False


def inside_or_boundary(point, poly):
    return point_in_poly(point, poly) or point_on_boundary(point, poly)


def add_board_shell(mesh, outer, values, image, front, edge, back):
    inset_v = 78.383666 * BOARD_DEPTH / 32
    top_ring = [(u, v - inset_v) for u, v in outer]
    _, triangles = triangulate(outer, ())
    top_points = [plane_point(point, values, BOARD_TOP) for point in top_ring]
    bottom_points = [plane_point(point, values, 0) for point in outer]
    for tri in triangles:
        top_uv = [source_uv(top_ring[index], image) for index in tri]
        bottom_uv = [source_uv(outer[index], image) for index in reversed(tri)]
        oriented(mesh, [top_points[index] for index in tri], front, top_uv, 1)
        oriented(
            mesh, [bottom_points[index] for index in reversed(tri)], back, bottom_uv, -1
        )
    for index, a in enumerate(outer):
        following = (index + 1) % len(outer)
        b = outer[following]
        points = [
            bottom_points[index],
            bottom_points[following],
            top_points[following],
            top_points[index],
        ]
        outward = projected_outward(a, b)
        uv = [(0, 0.5), (1, 0.5), (1, 0.5), (0, 0.5)]
        if dot(normal(points[0], points[1], points[2]), outward) < 0:
            points, uv = list(reversed(points)), list(reversed(uv))
        mesh.face(points, edge, uv)


def camera_point(point, values, depth):
    u, v = values[4] + point[0], values[5] + point[1]
    horizontal = (u - 64) / 64
    screen_v = v - 224
    axis_sum = (depth + 0.5 * screen_v / 78.383666) / 0.8164965809
    x = (axis_sum + horizontal) / 2
    y = (axis_sum - horizontal) / 2
    z = (32 * axis_sum - screen_v) / 78.383666
    return x, y, z


def camera_depth(outer, values):
    base_min = min(camera_point(point, values, 0)[2] for point in outer)
    return 2 * (BOARD_TOP + CAMERA[2] * GUN_DEPTH - base_min)


def camera_outward(a, b):
    du, dv = b[0] - a[0], b[1] - a[1]
    out_u, out_v = dv, -du
    horizontal = out_u / 64
    sum_delta = 0.5 * out_v / (78.383666 * 0.8164965809)
    return (
        (sum_delta + horizontal) / 2,
        (sum_delta - horizontal) / 2,
        (32 * sum_delta - out_v) / 78.383666,
    )


def add_camera_shell(
    mesh, outer, holes, values, image, depth, thickness, front, edge, back
):
    polygon, cap_triangles = triangulate(outer, holes)
    front_points = [camera_point(point, values, depth) for point in polygon]
    back_points = [
        tuple(point[i] - CAMERA[i] * thickness for i in range(3))
        for point in front_points
    ]
    for triangle in cap_triangles:
        uv = [source_uv(polygon[index], image) for index in triangle]
        points = [front_points[index] for index in triangle]
        if dot(normal(*points), CAMERA) < 0:
            points, uv = list(reversed(points)), list(reversed(uv))
        mesh.face(points, front, uv)
        points = [back_points[index] for index in reversed(triangle)]
        uv = [source_uv(polygon[index], image) for index in reversed(triangle)]
        if dot(normal(*points), CAMERA) > 0:
            points, uv = list(reversed(points)), list(reversed(uv))
        mesh.face(points, back, uv)
    for ring in [outer] + list(holes):
        front_ring = [camera_point(point, values, depth) for point in ring]
        back_ring = [
            tuple(point[i] - CAMERA[i] * thickness for i in range(3))
            for point in front_ring
        ]
        for i, a in enumerate(ring):
            j = (i + 1) % len(ring)
            b = ring[j]
            fa, fb, ba, bb = front_ring[i], front_ring[j], back_ring[i], back_ring[j]
            uv_a, uv_b = source_uv(a, image), source_uv(b, image)
            outward = camera_outward(a, b)
            for points, uv in (
                ([fa, fb, bb], [uv_a, uv_b, uv_b]),
                ([fa, bb, ba], [uv_a, uv_b, uv_a]),
            ):
                if dot(normal(*points), outward) < 0:
                    points, uv = list(reversed(points)), list(reversed(uv))
                mesh.face(points, edge, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    expected = {
        "BlocksPlacement": "",
        "CustomName": "moulage",
        "Facing": spec["facing"],
        "GroupName": "Colt Python",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "PickUpWeight": "10",
        "Surface": "34",
    }
    if (
        props != expected
        or tuple(values) != spec["values"]
        or image.size != tuple(values[2:4])
    ):
        raise ValueError(
            f"Colt Python source metadata/packing changed: {name} {props} {values}"
        )

    width, height = image.size
    wood_pixels = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if is_wood(image.getpixel((x, y)))
    }
    board_pixels = max(components(wood_pixels), key=len)
    board_contours = contours(board_pixels)
    board_ring = max(
        (ring for ring in board_contours if area(ring) > 0),
        key=lambda ring: abs(area(ring)),
    )
    candidates = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if image.getpixel((x, y))[3] >= 32 and (x, y) not in board_pixels
    }
    gun_pixels = max(components(candidates), key=len)
    if not gun_pixels:
        raise ValueError(f"No connected source firearm pixels in {name}")

    gun_contours = contours(gun_pixels)
    gun_outer = max(
        (ring for ring in gun_contours if area(ring) > 0),
        key=lambda ring: abs(area(ring)),
    )
    cx, cy = spec["guard_center"]
    if image.getpixel((int(cx), int(cy)))[3] < 200:
        raise ValueError(
            f"Guard recess is not backed by opaque source pixels in {name}"
        )

    key = PREFIX + name
    board_front = key + "_board_front"
    board_edge = key + "_board_edge"
    board_back = key + "_board_back"
    gun_front = key + "_gun_front"
    gun_side = key + "_gun_side"
    gun_back = key + "_gun_back"
    if board_front not in images:
        board_texture = fill_board(image, board_ring, board_pixels, gun_pixels)
        images[board_front] = board_texture
        edge_color = tuple(
            round(
                sum(image.getpixel(p)[i] for p in board_pixels)
                / len(board_pixels)
                * 0.82
            )
            for i in range(3)
        ) + (255,)
        images[board_edge] = Image.new("RGBA", (4, 4), edge_color)
        board_back_color = tuple(
            round(
                sum(image.getpixel(p)[i] for p in board_pixels)
                / len(board_pixels)
                * 0.62
            )
            for i in range(3)
        ) + (255,)
        images[board_back] = Image.new("RGBA", (4, 4), board_back_color)
        top_pixels = {
            (x, y)
            for y in range(height)
            for x in range(width)
            if point_in_poly((x + 0.5, y + 0.5), gun_outer)
        }
        gun_texture = board_texture.copy()
        for x, y in top_pixels:
            r, g, b, a = image.getpixel((x, y))
            base = board_texture.getpixel((x, y))[:3]
            rgb = tuple(
                round((c * a + bc * (255 - a)) / 255) for c, bc in zip((r, g, b), base)
            )
            gun_texture.putpixel((x, y), rgb + (255,))
        images[gun_front] = gun_texture
        gun_values = [image.getpixel(p)[:3] for p in gun_pixels]
        gun_side_color = tuple(
            round(sorted(c[i] for c in gun_values)[len(gun_values) // 2] * 0.68)
            for i in range(3)
        ) + (255,)
        images[gun_side] = Image.new("RGBA", (4, 4), gun_side_color)
        gun_back_color = tuple(
            round(sorted(c[i] for c in gun_values)[len(gun_values) // 2] * 0.55)
            for i in range(3)
        ) + (255,)
        images[gun_back] = Image.new("RGBA", (4, 4), gun_back_color)

    mesh = Mesh()
    add_board_shell(
        mesh, board_ring, values, image, board_front, board_edge, board_back
    )
    gun_depth = camera_depth(gun_outer, values)
    add_camera_shell(
        mesh,
        gun_outer,
        (),
        values,
        image,
        gun_depth,
        GUN_DEPTH,
        gun_front,
        gun_side,
        gun_back,
    )
    if mesh.triangles() > 5000:
        raise ValueError(
            f"Colt Python candidate exceeds triangle budget: {mesh.triangles()}"
        )

    board_area = abs(area(board_ring))
    inset_v = 78.383666 * BOARD_DEPTH / 32
    board_top_ring = [(u, v - inset_v) for u, v in board_ring]
    board_world = [
        (point[0], point[1])
        for point in [plane_point(q, values, BOARD_TOP) for q in board_top_ring]
    ]
    profile = [camera_point(p, values, gun_depth) for p in gun_outer]
    back_profile = [
        tuple(p[i] - CAMERA[i] * GUN_DEPTH for i in range(3)) for p in profile
    ]
    lowest = min(p[2] for p in back_profile)
    support = [p for p in back_profile if abs(p[2] - lowest) < 1e-7]
    supported = sum(inside_or_boundary((p[0], p[1]), board_world) for p in support)
    if abs(lowest - BOARD_TOP) > 1e-6 or supported < 1:
        raise ValueError(
            f"Firearm grip does not make stable board contact in {name}: z={lowest:.6f}, supported={supported}/{len(support)} lower-edge points"
        )
    tabletop = 0.87
    shift = 78.383666 * tabletop / 64
    mesh = mesh.transformed(dx=shift, dy=shift, dz=tabletop)
    return mesh, (
        f"Source-fitted Colt Python atop a finite {len(board_ring)}-corner wood display plank. "
        f"Firearm has {len(gun_outer)} simplified outer-profile points, one source-backed opaque trigger-guard recess, and no verified through-opening; "
        f"and a closed {GUN_DEPTH:.3f}m camera-normal side-profile shell whose lowest grip edge is at Z={BOARD_TOP:.3f}; "
        f"{supported}/{len(support)} lower-edge points meet its {board_area:.1f}px² finite board surface."
    )
