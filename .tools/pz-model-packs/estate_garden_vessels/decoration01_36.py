"""Finite, wall-supported Sakura curtain panels from their original source masks."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


NAMES = {f"robin_decoration01_{i}" for i in range(32, 40)}
PROJECTION_K = 78.383666
FRONT_DEPTH = -0.397
WALL_DEPTH = -0.5
SHEET_THICKNESS = 0.012
BRACKET_PENETRATION = 0.001
BRACKET_REACH = FRONT_DEPTH - SHEET_THICKNESS + BRACKET_PENETRATION - WALL_DEPTH
CONTOUR_TOLERANCE = 0.45
CONTOUR_ALPHA_THRESHOLD = 128


def _distance(point, start, end):
    vx, vy = end[0] - start[0], end[1] - start[1]
    if vx == 0 and vy == 0:
        return math.hypot(point[0] - start[0], point[1] - start[1])
    t = max(
        0.0,
        min(
            1.0,
            ((point[0] - start[0]) * vx + (point[1] - start[1]) * vy)
            / (vx * vx + vy * vy),
        ),
    )
    return math.hypot(point[0] - start[0] - t * vx, point[1] - start[1] - t * vy)


def _simplify(points, tolerance):
    if len(points) <= 2:
        return points
    keep = {0, len(points) - 1}
    stack = [(0, len(points) - 1)]
    while stack:
        first, last = stack.pop()
        index, distance = max(
            (
                (i, _distance(points[i], points[first], points[last]))
                for i in range(first + 1, last)
            ),
            key=lambda item: item[1],
            default=(None, -1),
        )
        if distance > tolerance:
            keep.add(index)
            stack.extend(((first, index), (index, last)))
    return [points[i] for i in sorted(keep)]


def _crossing(alpha, left, right, threshold):
    if left == right:
        return (left + right + 1) * 0.5
    a0, a1 = alpha[left], alpha[right]
    if a1 == a0:
        return left + 0.5
    t = max(0.0, min(1.0, (threshold - a0) / (a1 - a0)))
    return left + 0.5 + t * (right - left)


def _profile(image, threshold=CONTOUR_ALPHA_THRESHOLD):
    alpha = image.getchannel("A")
    width, height = image.size
    rows = []
    for y in range(height):
        row = [alpha.getpixel((x, y)) for x in range(width)]
        occupied = [x for x, value in enumerate(row) if value >= threshold]
        if not occupied:
            continue
        left, right = occupied[0], occupied[-1]
        left_edge = 0.0 if left == 0 else _crossing(row, left - 1, left, threshold)
        right_edge = (
            float(width)
            if right == width - 1
            else _crossing(row, right, right + 1, threshold)
        )
        rows.append((y + 0.5, left_edge, right_edge))
    if not rows:
        raise ValueError("Curtain source has no continuous alpha128 cloth contour")

    y0 = rows[0][0] - 0.5
    y1 = rows[-1][0] + 0.5
    left_points = (
        [(y0, rows[0][1])] + [(y, left) for y, left, _ in rows] + [(y1, rows[-1][1])]
    )
    right_points = (
        [(y0, rows[0][2])] + [(y, right) for y, _, right in rows] + [(y1, rows[-1][2])]
    )
    left_line = _simplify(left_points, CONTOUR_TOLERANCE)
    right_line = _simplify(right_points, CONTOUR_TOLERANCE)
    key_y = sorted({point[0] for point in left_line + right_line})

    def interpolate(line, y):
        for (y0, x0), (y1, x1) in zip(line, line[1:]):
            if y0 <= y <= y1:
                if y1 == y0:
                    return (x0 + x1) * 0.5
                t = (y - y0) / (y1 - y0)
                return x0 + (x1 - x0) * t
        return line[0][1] if y < line[0][0] else line[-1][1]

    profile = [
        (y, interpolate(left_line, y), interpolate(right_line, y)) for y in key_y
    ]
    return profile, (
        len(left_points) + len(right_points),
        len(left_line) + len(right_line),
    )


def _swatch(image, key):
    alpha = image.getchannel("A")
    pixels = image.load()
    candidates = []
    for y in range(min(image.height, 24)):
        for x in range(image.width):
            if alpha.getpixel((x, y)) >= 220:
                r, g, b, _ = pixels[x, y]
                candidates.append((r, g, b))
    if not candidates:
        candidates = [
            pixels[x, y][:3]
            for y in range(image.height)
            for x in range(image.width)
            if alpha.getpixel((x, y)) >= 128
        ]
    color = tuple(int(statistics.median(channel)) for channel in zip(*candidates))
    material = Image.new("RGBA", (4, 4), (*color, 255))
    return key, material


def _exposure(mesh, material):
    light = (0.3, 0.4, 0.8660254)
    weighted = total = 0.0
    for points, key, _ in mesh.faces:
        if key != material:
            continue
        for index in range(1, len(points) - 1):
            a = tuple(points[index][j] - points[0][j] for j in range(3))
            b = tuple(points[index + 1][j] - points[0][j] for j in range(3))
            normal = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            area = math.sqrt(sum(value * value for value in normal)) * 0.5
            length = math.sqrt(sum(value * value for value in normal))
            if length == 0:
                continue
            illumination = 0.65 + 0.35 * max(
                0.0, sum(normal[j] * light[j] for j in range(3)) / length
            )
            weighted += area / illumination
            total += area
    return min(1.5, max(1.0, weighted / total)) if total else 1.0


def _bake_exposure(image, factor):
    pixels = [
        (
            min(255, round(r * factor)),
            min(255, round(g * factor)),
            min(255, round(b * factor)),
            a,
        )
        for r, g, b, a in image.getdata()
    ]
    result = Image.new("RGBA", image.size)
    result.putdata(pixels)
    return result


def _face(mesh, points, uv, material, outward):
    if len(points) == 4 and material.startswith(("robin_decoration01_33_", "robin_decoration01_34_")):
        # The gathered fabric twists across the opening, giving each triangle its own normal.
        for indices in ((0, 1, 2), (0, 2, 3)):
            _face(mesh, [points[i] for i in indices], [uv[i] for i in indices], material, outward)
        return
    if len(points) < 3:
        return
    a = tuple(points[1][j] - points[0][j] for j in range(3))
    b = tuple(points[2][j] - points[0][j] for j in range(3))
    normal = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    if math.sqrt(sum(v * v for v in normal)) > 1e-10:
        mesh.face(points, material, uv)


def _add_panel(mesh, image, values, facing, front_key, back_key, edge_key):
    width, height = image.size
    profile, contour_stats = _profile(image, CONTOUR_ALPHA_THRESHOLD)
    normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    back_normal = tuple(-v for v in normal)
    front_cache = {}

    def source_position(u, v, back=False):
        key = (round(u, 5), round(v, 5))
        if key in front_cache:
            front = front_cache[key]
            if not back:
                return front
            if facing == "E":
                return (FRONT_DEPTH - SHEET_THICKNESS, front[1], front[2])
            return (front[0], FRONT_DEPTH - SHEET_THICKNESS, front[2])
        source_u, source_v = values[4] + u, values[5] + v
        if facing == "E":
            x = FRONT_DEPTH + 0.004 * math.cos(math.tau * 4 * u / width)
            y = x - (source_u - 64.0) / 64.0
        else:
            y = FRONT_DEPTH + 0.004 * math.cos(math.tau * 4 * u / width)
            x = y + (source_u - 64.0) / 64.0
        z = (224.0 + 32.0 * (x + y) - source_v) / PROJECTION_K
        if z < 0.0:
            z = 0.0
        point = (x, y, z)
        front_cache[key] = point
        if not back:
            return point
        if facing == "E":
            return (FRONT_DEPTH - SHEET_THICKNESS, point[1], point[2])
        return (point[0], FRONT_DEPTH - SHEET_THICKNESS, point[2])

    open_mask = image.getchannel("A") if front_key.startswith(("robin_decoration01_33_", "robin_decoration01_34_")) else None
    divisions = 8
    front_grid, back_grid = [], []
    for v, left, right in profile:
        front_row, back_row = [], []
        for column in range(divisions + 1):
            t = column / divisions
            u = left + (right - left) * t
            front_row.append((u, v, source_position(u, v)))
            back_row.append((u, v, source_position(u, v, True)))
        front_grid.append(front_row)
        back_grid.append(back_row)

    for row in range(len(profile) - 1):
        for column in range(divisions):
            f = [
                front_grid[row][column],
                front_grid[row][column + 1],
                front_grid[row + 1][column + 1],
                front_grid[row + 1][column],
            ]
            b = [
                back_grid[row][column],
                back_grid[row][column + 1],
                back_grid[row + 1][column + 1],
                back_grid[row + 1][column],
            ]
            if open_mask is not None:
                # Include neighboring texels so filtering at the print edge stays intact.
                bounds = (math.floor(min(v[0] for v in f)) - 1,
                          math.floor(min(v[1] for v in f)) - 1,
                          math.ceil(max(v[0] for v in f)) + 1,
                          math.ceil(max(v[1] for v in f)) + 1)
                if open_mask.crop(bounds).getbbox() is None:
                    continue
            fpoints = [item[2] for item in f]
            bpoints = [item[2] for item in b]
            fuv = [(item[0] / width, item[1] / height) for item in f]
            buv = [(1.0 - item[0] / width, item[1] / height) for item in b]
            _face(mesh, fpoints, fuv, front_key, normal)
            _face(mesh, bpoints, buv, back_key, back_normal)

    for side_column in (0, divisions):
        for row in range(len(profile) - 1):
            f0 = front_grid[row][side_column]
            f1 = front_grid[row + 1][side_column]
            b1 = back_grid[row + 1][side_column]
            b0 = back_grid[row][side_column]
            points = [f0[2], f1[2], b1[2], b0[2]]
            side_uv = [(0.0, 0.0), (0.0, 1.0), (1.0, 1.0), (1.0, 0.0)]
            c0 = source_position(
                (profile[row][1] + profile[row][2]) * 0.5, profile[row][0]
            )
            c1 = source_position(
                (profile[row + 1][1] + profile[row + 1][2]) * 0.5, profile[row + 1][0]
            )
            side_mid = tuple((f0[2][j] + f1[2][j]) * 0.5 for j in range(3))
            inside_mid = tuple((c0[j] + c1[j]) * 0.5 for j in range(3))
            outward = tuple(side_mid[j] - inside_mid[j] for j in range(3))
            _face(mesh, points, side_uv, edge_key, outward)

    for row, outward in ((0, (0, 0, 1)), (len(profile) - 1, (0, 0, -1))):
        for column in range(divisions):
            f0 = front_grid[row][column]
            f1 = front_grid[row][column + 1]
            b1 = back_grid[row][column + 1]
            b0 = back_grid[row][column]
            points = [f0[2], f1[2], b1[2], b0[2]]
            side_uv = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            _face(mesh, points, side_uv, edge_key, outward)

    support_row = min(
        profile,
        key=lambda row: abs(row[0] - (profile[0][0] + 40.0)),
    )
    _, support_left, support_right = support_row
    for fraction in (0.32, 0.68):
        u = support_left + (support_right - support_left) * fraction
        v = support_row[0]
        cloth = source_position(u, v)
        if facing == "E":
            x_back = FRONT_DEPTH - SHEET_THICKNESS + BRACKET_PENETRATION
            y_back, z_back = cloth[1], cloth[2]
            bracket = (
                WALL_DEPTH,
                x_back,
                y_back - 0.004,
                y_back + 0.004,
                z_back - 0.006,
                z_back + 0.006,
            )
            mesh.box(*bracket, edge_key)
        else:
            y_back = FRONT_DEPTH - SHEET_THICKNESS + BRACKET_PENETRATION
            x_back, z_back = cloth[0], cloth[2]
            bracket = (
                x_back - 0.004,
                x_back + 0.004,
                WALL_DEPTH,
                y_back,
                z_back - 0.006,
                z_back + 0.006,
            )
            mesh.box(*bracket, edge_key)
    return profile, contour_stats


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    open_facings = {"robin_decoration01_32": "E", "robin_decoration01_33": "E",
                    "robin_decoration01_34": "S", "robin_decoration01_35": "S"}
    facing = open_facings.get(name, props.get("Facing"))
    if facing not in {"E", "S"}:
        raise ValueError(f"Unexpected curtain facing for {name}: {facing}")
    front_key = name + "_front_print"
    rear_key = name + "_reverse_print"
    edge_key, edge_image = _swatch(image, name + "_cut_edge")
    images[edge_key] = edge_image
    mesh = Mesh()
    profile, contour_stats = _add_panel(
        mesh, image, values, facing, front_key, rear_key, edge_key
    )
    exposure = _exposure(mesh, front_key)
    exposed = _bake_exposure(image, exposure)
    images[front_key] = exposed
    images[rear_key] = exposed.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    description = (
        "Sakura printed doorway cloth; alpha128 physical contour simplified at "
        f"{CONTOUR_TOLERANCE:.2f}px, {len(profile)} source profile knots, "
        f"{contour_stats[0]} raw/{contour_stats[1]} simplified edge points; "
        f"{SHEET_THICKNESS:.3f}m finite double-sided panel plus concealed "
        f"{BRACKET_REACH:.3f}m upper standoffs from its rear surface to the renderer wall "
        f"plane at local {WALL_DEPTH:.3f}, opaque sampled cut edges, source-derived "
        f"light compensation {exposure:.3f}x."
    )
    return mesh, description
