"""Source-shaped four-cell Summer Tree motel sign."""

from collections import deque
import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
PREFIX = "constown_summer_tree_sign_"
K = 78.383666
FRONT_X = -0.45
BACK_X = -0.475
PANEL_BOTTOM = 0.60
SUPPORT_DETECT_TOP = 0.58
SUPPORT_TOP = 0.72
PAD = 2
SEAM_PROFILES = {
    0: {"max": (0.471875, 0.59579, 1.88432)},
    1: {"min": (-0.528125, 0.59579, 1.88432), "max": (0.440625, 0.67233, 1.88432)},
    2: {"min": (-0.559375, 0.67233, 1.88432), "max": (0.425, 0.60217, 1.87794)},
    3: {"min": (-0.575, 0.60217, 1.87794)},
}

EXPECTED = {
    "pineville_signs_03_20": ((559, 507, 62, 150, 10, 44, 128, 256), (0, 3)),
    "pineville_signs_03_21": ((0, 759, 63, 181, 8, 45, 128, 256), (0, 2)),
    "pineville_signs_03_22": ((196, 823, 62, 152, 7, 46, 128, 256), (0, 1)),
    "pineville_signs_03_23": ((428, 130, 66, 176, 5, 54, 128, 256), (0, 0)),
}
SOURCE_SHA256 = {
    "pineville_signs_03_20": "f3b355d744f37d7c4afe01e10cc99893f263c5fedc69c76378e6c6f9a2dc2c67",
    "pineville_signs_03_21": "9a3751c28b5a88f4f447b015db87232817fa4d6f3b1cfdf9f6b18b596d5d6181",
    "pineville_signs_03_22": "781c0a439f1091beb0e2cf3843d81fd4da6a2a6ffbd9939d7d30cdea194cd985",
    "pineville_signs_03_23": "eee3e379ed385efaa9665699abf45966b8e4b95239f041947373c569cbdbabd8",
}
PROPERTY_SHA256 = {
    "pineville_signs_03_20": "26449ac6f8e333ff4be0232023582d9784664a5548f95a9619c307922bb66e61",
    "pineville_signs_03_21": "3cd89bc45f56113113c4a8f53e50fee2c743e1f5ef7f42a3ee87cd068f25b3cc",
    "pineville_signs_03_22": "d35b21ab83c85521bc379e7006ab103a2727645ae64a62406c8271e026873537",
    "pineville_signs_03_23": "a5e1dca7c56ba86c78adf2c619f1b27dc43c29dcb0bedd3f6406b2ef17652ef4",
}


def _world(u, v, x=FRONT_X):
    y = x - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return x, y, z


def _hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Sign panel source mask is too small")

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
    return lower[:-1] + upper[:-1]


def _distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d2 = dx * dx + dy * dy
    t = (
        max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / d2))
        if d2
        else 0.0
    )
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    i = max(
        range(1, len(points) - 1),
        key=lambda q: _distance(points[q], points[0], points[-1]),
    )
    if _distance(points[i], points[0], points[-1]) <= tolerance:
        return [points[0], points[-1]]
    return _rdp(points[: i + 1], tolerance)[:-1] + _rdp(points[i:], tolerance)


def _simplify_closed(points, tolerance):
    i, j = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda pair: math.dist(points[pair[0]], points[pair[1]]),
    )
    return (
        _rdp(points[i : j + 1], tolerance)[:-1]
        + _rdp(points[j:] + points[: i + 1], tolerance)[:-1]
    )


def _source_canvas(values, art):
    _, _, width, height, ox, oy, cw, ch = values
    if art.size != (width, height) or (cw, ch) != (128, 256):
        raise ValueError("Audited sign source packing changed")
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    canvas.alpha_composite(art, (ox, oy))
    return canvas


def _panel_points(canvas):
    alpha = canvas.getchannel("A")
    edge = []
    for v in range(canvas.height):
        for u in range(canvas.width):
            if alpha.getpixel((u, v)) < 32:
                continue
            _, _, z = _world(u + 0.5, v + 0.5)
            if z < PANEL_BOTTOM:
                continue
            edge.extend(((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)))
    return _simplify_closed(_hull(edge), 0.45)


def _snap_panel_seams(name, polygon):
    gy = EXPECTED[name][1][1]
    min_y, max_y = (
        min(_world(*p)[1] for p in polygon),
        max(_world(*p)[1] for p in polygon),
    )
    output = []
    for u, v in polygon:
        _, y, z = _world(u, v)
        boundary = None
        if "min" in SEAM_PROFILES[gy] and abs(y - min_y) < 1e-6:
            boundary = SEAM_PROFILES[gy]["min"]
        elif "max" in SEAM_PROFILES[gy] and abs(y - max_y) < 1e-6:
            boundary = SEAM_PROFILES[gy]["max"]
        if boundary is not None:
            y, zlo, zhi = boundary
            z = zlo if z < (zlo + zhi) * 0.5 else zhi
            u = 64.0 + 64.0 * (FRONT_X - y)
            v = 224.0 + 32.0 * (FRONT_X + y) - K * z
        output.append((u, v))
    return output


def _support_components(canvas):
    alpha = canvas.getchannel("A")
    seen = set()
    components = []
    for v in range(canvas.height):
        for u in range(canvas.width):
            if (u, v) in seen or alpha.getpixel((u, v)) < 48:
                continue
            _, _, z = _world(u + 0.5, v + 0.5)
            if z > SUPPORT_DETECT_TOP:
                continue
            q = deque([(u, v)])
            seen.add((u, v))
            points = []
            while q:
                px, py = q.popleft()
                points.append((px, py))
                for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    if (
                        not (0 <= nx < canvas.width and 0 <= ny < canvas.height)
                        or (nx, ny) in seen
                    ):
                        continue
                    if alpha.getpixel((nx, ny)) < 48:
                        continue
                    _, _, nz = _world(nx + 0.5, ny + 0.5)
                    if nz <= SUPPORT_DETECT_TOP:
                        seen.add((nx, ny))
                        q.append((nx, ny))
            if len(points) >= 20:
                components.append(points)
    return components


def _median_rgb(pixels):
    if not pixels:
        raise ValueError("Could not sample the sign's own finish")
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def _sample_tile(key, rgb, images):
    images.setdefault(key, Image.new("RGBA", (8, 8), tuple(rgb) + (255,)))


def _padded_source(image):
    out = Image.new("RGBA", (image.width + 2 * PAD, image.height + 2 * PAD))
    out.paste(image, (PAD, PAD))
    # Extend boundary samples so atlas filtering cannot pull colors from a neighboring material.
    for x in range(image.width):
        out.putpixel((x + PAD, 0), image.getpixel((x, 0)))
        out.putpixel((x + PAD, out.height - 1), image.getpixel((x, image.height - 1)))
    for y in range(image.height):
        out.putpixel((0, y + PAD), image.getpixel((0, y)))
        out.putpixel((out.width - 1, y + PAD), image.getpixel((image.width - 1, y)))
    for x, y, sx, sy in (
        (0, 0, 0, 0),
        (out.width - 1, 0, image.width - 1, 0),
        (0, out.height - 1, 0, image.height - 1),
        (out.width - 1, out.height - 1, image.width - 1, image.height - 1),
    ):
        out.putpixel((x, y), image.getpixel((sx, sy)))
    return out


def _front_uv(point, values, texture_size):
    u, v = point
    ox, oy, _w, _h = values[4], values[5], values[2], values[3]
    tw, th = texture_size
    return ((u - ox + PAD - 0.5) / (tw - 1), (v - oy + PAD - 0.5) / (th - 1))


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _panel_mesh(name, values, canvas, images, source_art):
    image_key = PREFIX + name + "_front"
    edge_key = PREFIX + name + "_edge"
    back_key = PREFIX + "continuous_back"
    padded = _padded_source(
        canvas.crop(
            (values[4], values[5], values[4] + values[2], values[5] + values[3])
        )
    )
    images.setdefault(image_key, padded)
    alpha = canvas.getchannel("A")
    panel_pixels, edge_pixels = [], []
    for v in range(canvas.height):
        for u in range(canvas.width):
            p = canvas.getpixel((u, v))
            if p[3] < 200:
                continue
            _, _, z = _world(u + 0.5, v + 0.5)
            if z < PANEL_BOTTOM:
                continue
            panel_pixels.append(p[:3])
            if any(
                not (0 <= nx < canvas.width and 0 <= ny < canvas.height)
                or alpha.getpixel((nx, ny)) < 200
                for nx, ny in ((u - 1, v), (u + 1, v), (u, v - 1), (u, v + 1))
            ):
                edge_pixels.append(p[:3])
    if back_key not in images:
        gray = []
        for art_values, art in source_art.values():
            source = _source_canvas(art_values, art)
            for y in range(source.height):
                for x in range(source.width):
                    p = source.getpixel((x, y))
                    if (
                        p[3] >= 200
                        and _world(x + 0.5, y + 0.5)[2] >= PANEL_BOTTOM
                        and max(p[:3]) - min(p[:3]) < 34
                        and min(p[:3]) > 55
                    ):
                        gray.append(p[:3])
        _sample_tile(back_key, _median_rgb(gray), images)
    _sample_tile(edge_key, _median_rgb(edge_pixels), images)

    polygon = _snap_panel_seams(name, _panel_points(canvas))
    mesh = Mesh()
    front = [_world(u, v) for u, v in polygon]
    back = [(BACK_X, p[1], p[2]) for p in front]
    center = tuple(sum(p[i] for p in front) / len(front) for i in range(3))
    uv = [_front_uv(p, values, padded.size) for p in polygon]

    front_order = list(range(len(front)))
    for i in range(1, len(front_order) - 1):
        ids = (front_order[0], front_order[i], front_order[i + 1])
        mesh.face([front[j] for j in ids], image_key, [uv[j] for j in ids])
    rear_order = list(reversed(range(len(back))))
    for i in range(1, len(rear_order) - 1):
        ids = (rear_order[0], rear_order[i], rear_order[i + 1])
        mesh.face([back[j] for j in ids], back_key)
    gx, gy = EXPECTED[name][1]
    min_y, max_y = min(p[1] for p in front), max(p[1] for p in front)
    interior_min, interior_max = gy > 0, gy < 3
    for i in range(len(front)):
        j = (i + 1) % len(front)
        points = [front[i], front[j], back[j], back[i]]
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outward = (0.0, midpoint[1] - center[1], midpoint[2] - center[2])
        normal = _normal(points[0], points[1], points[2])
        if sum(normal[k] * outward[k] for k in range(3)) < 0:
            points.reverse()
        is_internal_cut = (
            interior_min
            and abs(front[i][1] - min_y) < 1e-7
            and abs(front[j][1] - min_y) < 1e-7
        ) or (
            interior_max
            and abs(front[i][1] - max_y) < 1e-7
            and abs(front[j][1] - max_y) < 1e-7
        )
        if not is_internal_cut:
            mesh.face(points, edge_key)
    return mesh, polygon


def _add_supports(mesh, name, canvas, images, components):
    key = PREFIX + name + "_post"
    alpha = canvas.getchannel("A")
    for comp_index, points in enumerate(components):
        xs = [p[0] for p in points]
        [p[1] for p in points]
        u0, u1 = min(xs), max(xs) + 1
        # Pixel bounds mapped at the actual source-facing plane retain the post's measured width.
        y_a = FRONT_X - ((u0 - 64.0) / 64.0)
        y_b = FRONT_X - ((u1 - 64.0) / 64.0)
        y0, y1 = min(y_a, y_b), max(y_a, y_b)
        colors = []
        for u, v in points:
            z = _world(u + 0.5, v + 0.5)[2]
            if 0.03 <= z <= 0.50 and alpha.getpixel((u, v)) >= 100:
                colors.append(canvas.getpixel((u, v))[:3])
        _sample_tile(key, _median_rgb(colors), images)
        # Trim cast-shadow pixels to the physical floor and bury the top inside the metal panel.
        x0, x1, z0, z1 = BACK_X, FRONT_X, 0.0, SUPPORT_TOP
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        gy = EXPECTED[name][1][1]
        faces = [(a, d, c, b), (e, f, g, h)]
        if gy not in (1, 3):
            faces.append((a, b, f, e))
        if gy not in (0, 2):
            faces.append((d, h, g, c))
        faces.extend(((a, e, h, d), (b, c, g, f)))
        for face in faces:
            mesh.face(face, key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in EXPECTED:
        return None
    expected_values, grid = EXPECTED[name]
    if (
        tuple(values) != expected_values
        or tuple(map(int, props["SpriteGridPos"].split(","))) != grid
    ):
        raise ValueError(f"Audited source or grid changed for {name}")
    property_bytes = json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(property_bytes).hexdigest() != PROPERTY_SHA256[name]:
        raise ValueError(f"Audited sprite properties changed for {name}")
    if props.get("Facing") != "E" or props.get("CustomName") != "Sign":
        raise ValueError(f"Unexpected facing or source identity for {name}")
    if source_art is None or set(EXPECTED) - set(source_art):
        raise ValueError("All four original sign sections are required")
    values_all, art = source_art[name]
    if (
        tuple(values_all) != expected_values
        or hashlib.sha256(art.tobytes()).hexdigest() != SOURCE_SHA256[name]
    ):
        raise ValueError(f"Source pixels or packing changed for {name}")
    canvas = _source_canvas(values, art)
    supports = _support_components(canvas)
    mesh, polygon = _panel_mesh(name, values, canvas, images, source_art)
    _add_supports(mesh, name, canvas, images, supports)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    description = (
        f"Finite source-hulled silver sign panel with exact original printed front, sampled metal back and edges, "
        f"plus {len(supports)} pixel-measured floor post segment(s); "
        f"{len(polygon)} panel corners, {mesh.triangles()} triangles."
    )
    return mesh, description
