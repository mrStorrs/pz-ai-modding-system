"""Finite source-fitted framed painting shells for Constown's small gas-mask print."""

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
PREFIX = "constown_gas_mask_small_"
WALL = -0.5
FRAME_FRONT = -0.46
PANEL = -0.475
THRESHOLD = 32
SPECS = {
    "pineville_artworks_10": {
        "facing": "E",
        "attachments": ("attachedW",),
        "values": (741, 384, 39, 79, 11, 59, 128, 256),
    },
    "pineville_artworks_11": {
        "facing": "S",
        "attachments": ("attachedN", "attachedS"),
        "values": (356, 906, 39, 79, 78, 59, 128, 256),
    },
}


def simplify(points, epsilon=0.28):
    points = list(points)
    changed = True
    while changed and len(points) > 3:
        changed = False
        for i, b in enumerate(points):
            a, c = points[i - 1], points[(i + 1) % len(points)]
            dx, dy = c[0] - a[0], c[1] - a[1]
            den = max(dx * dx + dy * dy, 1e-12)
            t = max(0.0, min(1.0, ((b[0] - a[0]) * dx + (b[1] - a[1]) * dy) / den))
            if math.hypot(b[0] - a[0] - t * dx, b[1] - a[1] - t * dy) <= epsilon:
                del points[i]
                changed = True
                break
    start = min(range(len(points)), key=lambda i: points[i])
    return points[start:] + points[:start]


def convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("painting frame region collapsed")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    hull = simplify(hull, 0.65)
    start = min(range(len(hull)), key=lambda i: (hull[i][1], hull[i][0]))
    return hull[start:] + hull[:start]


def frame_and_print(image):
    """Recover outer frame and central printed panel from their source pixels."""
    alpha = image.getchannel("A").load()
    rgb = image.load()
    w, h = image.size
    opaque = []
    inside = []
    for y in range(h):
        for x in range(w):
            if alpha[x, y] < THRESHOLD:
                continue
            opaque.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
            r, g, b, _ = rgb[x, y]
            is_wood = r - g >= 3 and g - b >= 0
            if not is_wood:
                inside.append((x, y))
    outer = convex_hull(opaque)
    mask = [[False] * w for _ in range(h)]
    for x, y in inside:
        mask[y][x] = True
    seen = set()
    components = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or (x, y) in seen:
                continue
            todo = [(x, y)]
            seen.add((x, y))
            comp = []
            while todo:
                a, b = todo.pop()
                comp.append((a, b))
                for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if (
                        0 <= q[0] < w
                        and 0 <= q[1] < h
                        and mask[q[1]][q[0]]
                        and q not in seen
                    ):
                        seen.add(q)
                        todo.append(q)
            components.append(comp)
    inner_component = max(components, key=len)
    if len(inner_component) < image.width * image.height * 0.2:
        raise ValueError("Could not isolate the printed panel inside its frame")
    inner = convex_hull(
        [
            (x + dx, y + dy)
            for x, y in inner_component
            for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
        ]
    )
    if len(outer) < 4 or len(inner) < 4:
        raise ValueError("Frame or print panel needs at least four corners")
    return outer, inner


def radial_samples(poly, count, reverse=False, center=None):
    """Sample convex frame and panel outlines at shared rays to avoid crossed rails."""
    if center is None:
        center = (
            sum(p[0] for p in poly) / len(poly),
            sum(p[1] for p in poly) / len(poly),
        )
    out = []
    for k in range(count):
        angle = math.tau * k / count
        direction = (math.cos(angle), math.sin(angle))
        hits = []
        for i, a in enumerate(poly):
            b = poly[(i + 1) % len(poly)]
            edge = (b[0] - a[0], b[1] - a[1])
            origin = (a[0] - center[0], a[1] - center[1])
            den = direction[0] * edge[1] - direction[1] * edge[0]
            if abs(den) < 1e-12:
                continue
            radius = (origin[0] * edge[1] - origin[1] * edge[0]) / den
            along = (origin[0] * direction[1] - origin[1] * direction[0]) / den
            if radius >= -1e-9 and -1e-9 <= along <= 1 + 1e-9:
                hits.append(
                    (
                        radius,
                        (
                            center[0] + radius * direction[0],
                            center[1] + radius * direction[1],
                        ),
                    )
                )
        if not hits:
            raise ValueError("Could not ray-sample convex frame outline")
        out.append(max(hits, key=lambda q: q[0])[1])
    return list(reversed(out)) if reverse else out


def triangle_normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def oriented_face(mesh, points, material, uv, axis, sign):
    normal = triangle_normal(points)
    if normal[axis] * sign < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    mesh.face(points, material, uv)


def world(point, facing, values, axis):
    u, v = point
    U, V = values[4] + u, values[5] + v
    if facing == "E":
        x = axis
        y = x - (U - 64) / 64
    else:
        y = axis
        x = y + (U - 64) / 64
    z = (224 + 32 * (x + y) - V) / 78.383666
    return x, y, z


def material_samples(image, outline):
    opaque = [
        image.getpixel((x, y))
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
    ]
    if not opaque:
        raise ValueError("painting source has no opaque surface samples")
    frame = [p[:3] for p in opaque if p[0] > p[1] * 1.06 and p[1] >= p[2] * 0.94]
    if not frame:
        frame = [p[:3] for p in opaque]
    rear_rgb = tuple(sorted(p[i] for p in frame)[len(frame) // 2] for i in range(3))
    edge_rgb = []
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        near = opaque[0]
        best = float("inf")
        for y in range(image.height):
            for x in range(image.width):
                p = image.getpixel((x, y))
                if p[3] < 128:
                    continue
                d = (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2
                if d < best:
                    near, best = p, d
        edge_rgb.append(tuple(max(0, round(c * 0.86)) for c in near[:3]) + (255,))
    edge_rgb.append(edge_rgb[0])
    edge = Image.new("RGBA", (len(edge_rgb), 2))
    edge.putdata(edge_rgb + edge_rgb)
    back = tuple(max(0, round(c * 0.7)) for c in rear_rgb)
    rear = Image.new("RGBA", (8, 8), back + (255,))
    return edge, rear


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    expected = {
        "CustomName": "small painting",
        "Facing": spec["facing"],
        "GroupName": "Gas mask 666",
        "IsHigh": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "30",
        "WallOverlay": "",
    }
    expected.update({key: "" for key in spec["attachments"]})
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != expected:
        raise ValueError(f"Unexpected small-painting properties for {name}: {props}")
    if tuple(values) != spec["values"] or image.size != (values[2], values[3]):
        raise ValueError(
            f"Source pack/canvas changed for {name}: {values} {image.size}"
        )

    outer, inner = frame_and_print(image)
    axis = 0 if spec["facing"] == "E" else 1
    desired_area = 1 if axis == 0 else -1
    segments = 64
    shared_center = (
        sum(p[0] for p in outer) / len(outer),
        sum(p[1] for p in outer) / len(outer),
    )
    outer_src = radial_samples(
        outer, segments, reverse=desired_area < 0, center=shared_center
    )
    inner_src = radial_samples(
        inner, segments, reverse=desired_area < 0, center=shared_center
    )
    outer_front = [world(p, spec["facing"], values, FRAME_FRONT) for p in outer_src]
    outer_back = [world(p, spec["facing"], values, WALL) for p in outer_src]
    panel_front = [world(p, spec["facing"], values, PANEL) for p in inner_src]
    panel_center_src = (
        sum(p[0] for p in inner_src) / segments,
        sum(p[1] for p in inner_src) / segments,
    )
    panel_center = world(panel_center_src, spec["facing"], values, PANEL)
    outer_center_src = (
        sum(p[0] for p in outer_src) / segments,
        sum(p[1] for p in outer_src) / segments,
    )
    back_center = world(outer_center_src, spec["facing"], values, WALL)

    prefix = PREFIX + name + "_"
    front_key, edge_key, rear_key = (
        prefix + "source_front",
        prefix + "source_edge",
        prefix + "sampled_back",
    )
    if front_key not in images or edge_key not in images or rear_key not in images:
        edge, rear = material_samples(image, outer)
        images.setdefault(front_key, image.convert("RGBA").copy())
        images.setdefault(edge_key, edge)
        images.setdefault(rear_key, rear)

    mesh = Mesh()

    def uv(p):
        return (
            max(0.0, min(1.0, (p[0] - 0.5) / (image.width - 1))),
            max(0.0, min(1.0, (p[1] - 0.5) / (image.height - 1))),
        )

    for i in range(segments):
        j = (i + 1) % segments
        out_uv, out_next = uv(outer_src[i]), uv(outer_src[j])
        in_uv, in_next = uv(inner_src[i]), uv(inner_src[j])
        oriented_face(
            mesh,
            (outer_front[i], outer_front[j], panel_front[j]),
            front_key,
            (out_uv, out_next, in_next),
            axis,
            1,
        )
        oriented_face(
            mesh,
            (outer_front[i], panel_front[j], panel_front[i]),
            front_key,
            (out_uv, in_next, in_uv),
            axis,
            1,
        )

        oriented_face(
            mesh,
            (panel_center, panel_front[i], panel_front[j]),
            front_key,
            (uv(panel_center_src), in_uv, in_next),
            axis,
            1,
        )
        oriented_face(
            mesh,
            (back_center, outer_back[j], outer_back[i]),
            rear_key,
            (uv(outer_center_src), out_next, out_uv),
            axis,
            -1,
        )

        a, b, c, d = outer_back[i], outer_back[j], outer_front[j], outer_front[i]
        u0, u1 = i / segments, (i + 1) / segments
        side_uv = ((u0, 0.5), (u1, 0.5), (u1, 0.5), (u0, 0.5))
        center = tuple(sum(p[k] for p in outer_front) / segments for k in range(3))
        n = triangle_normal((a, b, c))
        mid = tuple((a[k] + b[k] + c[k] + d[k]) / 4 for k in range(3))
        outward = tuple(0 if k == axis else mid[k] - center[k] for k in range(3))
        side_points = [(a, b, c), (a, c, d)]
        side_uvs = [
            (side_uv[0], side_uv[1], side_uv[2]),
            (side_uv[0], side_uv[2], side_uv[3]),
        ]
        if sum(n[k] * outward[k] for k in range(3)) < 0:
            side_points = [tuple(reversed(q)) for q in side_points]
            side_uvs = [tuple(reversed(q)) for q in side_uvs]
        for pts, texcoords in zip(side_points, side_uvs):
            mesh.face(pts, edge_key, texcoords)
    if mesh.triangles() > 5000:
        raise ValueError(f"Painting exceeds its triangle budget: {mesh.triangles()}")
    wall = "X" if axis == 0 else "Y"
    return mesh, (
        f"Small Gas mask 666 framed print; source-mapped bevelled frame ring and filled print panel, each from {segments} common perimeter samples; "
        f"finite 0.020-0.040-unit body contacts facing-specific {wall}=-0.5 wall plane; sampled frame edge/rear finishes; "
        f"39x79 original print preserved across physical ring and panel surfaces, no source properties altered."
    )
