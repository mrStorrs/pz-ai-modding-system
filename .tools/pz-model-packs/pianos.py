"""A sectioned grand piano preserving the source's six-cell S/E layouts."""

import math
from model_geometry import Mesh
from grid_layout import canonical_grid
from authored_models import project_front
from furniture_templates import sampled_material


def clipped_polygon(points, x0, x1, y0, y1):
    for axis, boundary, keep_greater in (
        (0, x0, True),
        (0, x1, False),
        (1, y0, True),
        (1, y1, False),
    ):
        result = []
        if not points:
            return []
        previous = points[-1]
        previous_inside = (
            (previous[axis] >= boundary)
            if keep_greater
            else (previous[axis] <= boundary)
        )
        for point in points:
            inside = (
                (point[axis] >= boundary) if keep_greater else (point[axis] <= boundary)
            )
            if inside != previous_inside:
                t = (boundary - previous[axis]) / (point[axis] - previous[axis])
                result.append(
                    tuple(previous[j] + t * (point[j] - previous[j]) for j in range(2))
                )
            if inside:
                result.append(point)
            previous, previous_inside = point, inside
        points = result
    clean = []
    for point in points:
        if not clean or math.dist(point, clean[-1]) > 1e-7:
            clean.append(point)
    if len(clean) > 1 and math.dist(clean[0], clean[-1]) < 1e-7:
        clean.pop()
    while len(clean) >= 3:
        remove = None
        for i, point in enumerate(clean):
            before, after = clean[i - 1], clean[(i + 1) % len(clean)]
            cross = (point[0] - before[0]) * (after[1] - point[1]) - (
                point[1] - before[1]
            ) * (after[0] - point[0])
            if abs(cross) < 1e-9:
                remove = i
                break
        if remove is None:
            break
        clean.pop(remove)
    return clean


def make(owner, name, props, values, image, solid):
    if (
        owner == "RaccoonCityB42"
        and props.get("GroupName") == "Piano"
        and props.get("CustomName") == "Chair1"
    ):
        m = Mesh()
        body = sampled_material(image, solid)
        m.box(-0.35, 0.35, -0.22, 0.22, 0.39, 0.47, body)
        for x in (-0.29, 0.29):
            for y in (-0.17, 0.17):
                m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.40, "white")
        return (
            project_front(
                m.transformed(
                    {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
                ),
                name,
                values,
                image,
                solid,
            ),
            "upholstered piano bench",
        )
    if (
        owner != "RaccoonCityB42"
        or props.get("GroupName") != "Piano"
        or props.get("CustomName") not in ("Black", "White")
    ):
        return None
    (cx, cy), cells = canonical_grid(props)
    lo_x, lo_y = min(x for x, y in cells), min(y for x, y in cells)
    nx, ny = cx - lo_x, cy - lo_y
    width = max(x for x, y in cells) - lo_x + 1
    depth = max(y for x, y in cells) - lo_y + 1
    sx, sy = width / 2, depth / 3
    outline = [
        (0.25, -0.5),
        (0.75, -0.5),
        (1.1, -0.1),
        (1.5, 0.6),
        (1.5, 2.20),
        (-0.5, 2.20),
        (-0.5, 1.0),
        (-0.1, 0),
    ]
    outline = [((x + 0.5) * sx - 0.5, (y + 0.5) * sy - 0.5) for x, y in outline]
    polygon = clipped_polygon(outline, nx - 0.5, nx + 0.5, ny - 0.5, ny + 0.5)
    if len(polygon) < 3:
        raise ValueError("Piano section does not intersect source grid: " + name)
    body = "white" if props["CustomName"] == "White" else "black"
    m = Mesh()
    bottom = [(x - nx, y - ny, 0.60) for x, y in polygon]
    top = [(x - nx, y - ny, 0.82) for x, y in polygon]
    m.face(bottom[::-1], body)
    m.face(top, "lightwood")
    normalized = {(x - lo_x, y - lo_y) for x, y in cells}
    for i, a in enumerate(polygon):
        j = (i + 1) % len(polygon)
        b = polygon[j]
        shared = any(
            abs(a[axis] - edge) < 1e-7
            and abs(b[axis] - edge) < 1e-7
            and neighbor in normalized
            for axis, edge, neighbor in (
                (0, nx - 0.5, (nx - 1, ny)),
                (0, nx + 0.5, (nx + 1, ny)),
                (1, ny - 0.5, (nx, ny - 1)),
                (1, ny + 0.5, (nx, ny + 1)),
            )
        )
        if not shared:
            m.face([bottom[i], bottom[j], top[j], top[i]], body)
            m.segment(
                (a[0] - nx, a[1] - ny, 0.84),
                (b[0] - nx, b[1] - ny, 0.84),
                0.025,
                body,
                6,
            )
    # Clipping the lid as well prevents a full piano from being bound to every grid tile.
    lid = [(x - nx, y - ny, 0.88 + (x + 0.5) * 0.33) for x, y in polygon]
    m.face(lid, body)
    m.face(lid[::-1], body)
    legs = [(0.48 * sx, -0.2 * sy), (-0.3, depth - 0.9), (width - 0.7, depth - 0.9)]
    for x, y in legs:
        if math.floor(x + 0.5) == nx and math.floor(y + 0.5) == ny:
            m.box(
                x - nx - 0.035,
                x - nx + 0.035,
                y - ny - 0.035,
                y - ny + 0.035,
                0.04,
                0.60,
                body,
            )
            m.ellipsoid(x - nx, y - ny, 0.04, 0.05, 0.05, 0.035, "gold", 6, 2)
    if ny == depth - 1:
        front = (2.2 + 0.5) * sy - 0.5 - ny
        m.box(-0.5, 0.5, front, 0.5, 0.75, 0.80, "white")
        for i in range(26):
            x = -0.5 + i / 26
            m.face(
                [
                    (x, front, 0.801),
                    (x + 0.003, front, 0.801),
                    (x + 0.003, 0.5, 0.801),
                    (x, 0.5, 0.801),
                ],
                "darkmetal",
            )
            if (nx * 26 + i) % 7 in (0, 1, 3, 4, 5):
                m.box(
                    x + 0.014,
                    x + 0.033,
                    front,
                    front + (0.5 - front) * 0.62,
                    0.80,
                    0.825,
                    "black",
                )
    degrees = {"S": 0, "E": 270, "N": 180, "W": 90}.get(props.get("Facing"), 0)
    return (
        project_front(m.transformed(degrees), name, values, image, solid),
        "sectioned grand piano with raised lid and keyboard",
    )
