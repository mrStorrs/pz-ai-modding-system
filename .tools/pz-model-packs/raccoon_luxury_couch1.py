"""Six-channel cognac ottoman: a continuous closed softly gathered upholstery loft."""

import math
import statistics
from collections import deque
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer

NAMES = {f"shisan_livingroom_{i}" for i in range(16, 20)}
X0, X1 = -0.35, 1.30
Y0, Y1 = -0.30, 0.30


def projection(point, view):
    x, y, z = point
    if view == "E":
        x, y, z = y - 0.0703125, 1 - x - 0.1015625, z
    else:
        x, y = x + 0.0078125, y - 0.0078125
    return 224 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def shade_field(mesh, view):
    width, height = 448, 360
    depth = [-1e9] * (width * height)
    shades = [0.0] * (width * height)
    cap_weights = [0.0] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    light = (0.3, 0.4, 0.8660254)
    for i, (points, key, uv) in enumerate(mesh.faces):
        if i not in mesh.face_normals:
            continue
        normals = mesh.face_normals[i]
        weights = [abs(n[0]) for n in normals]
        if view == "E":
            world = [(y - 0.0703125, 1 - x - 0.1015625, z) for x, y, z in points]
            normals = [(y, -x, z) for x, y, z in normals]
        else:
            world = [(x + 0.0078125, y - 0.0078125, z) for x, y, z in points]
        a = [world[1][k] - world[0][k] for k in range(3)]
        b = [world[2][k] - world[0][k] for k in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(a * b for a, b in zip(normal, camera)) <= 0:
            continue
        pp = [
            projection(p, view)
            + (
                sum(a * b for a, b in zip(w, camera)),
                0.65 + 0.35 * max(0, sum(a * b for a, b in zip(n, light))),
                weight,
            )
            for p, w, n, weight in zip(points, world, normals, weights)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az, al, aw = a
            bx, by, bz, bl, bw = b
            cx, cy, cz, cl, cw = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    index = y * width + x
                    if z <= depth[index]:
                        continue
                    depth[index] = z
                    shades[index] = aa * al + bb * bl + cc * cl
                    cap_weights[index] = aa * aw + bb * bw + cc * cw
    return shades, cap_weights


def finish(images, name, values, image, source_art):
    keys = ("luxury_couch1_source_field_S", "luxury_couch1_source_field_E")
    if keys[0] in images:
        return keys
    props = {16: ("S", 0, 0), 17: ("S", 1, 0), 18: ("E", 0, 1), 19: ("E", 0, 0)}
    canvases = {view: Image.new("RGBA", (448, 360)) for view in ("S", "E")}
    entries = source_art if source_art is not None else {name: (values, image)}
    available = set()
    for n, (v, im) in entries.items():
        if n not in NAMES:
            continue
        view, gx, gy = props[int(n.rsplit("_", 1)[1])]
        canvases[view].alpha_composite(
            im, (160 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5])
        )
        available.add(view)
    placeholder = "luxury_couch1_normal_template"
    mesh = whole(images, placeholder).smooth({placeholder})
    for view, key in zip(("S", "E"), keys):
        observed = view if view in available else next(iter(available))
        src = canvases[observed]
        valid = [
            (x, y)
            for y in range(360)
            for x in range(448)
            if (
                lambda c: c[3] > 200
                and c[0] > 50
                and c[0] > 1.15 * c[1]
                and c[1] > 1.05 * c[2]
            )(src.getpixel((x, y)))
        ]
        assert valid, "no opaque source upholstery pixels"
        x0 = max(0, min(x for x, y in valid) - 3)
        y0 = max(0, min(y for x, y in valid) - 3)
        x1 = min(448, max(x for x, y in valid) + 4)
        y1 = min(360, max(y for x, y in valid) + 4)
        w, h = x1 - x0, y1 - y0
        shades, cap_weights = shade_field(mesh, observed)
        colors = {}
        queue = deque()
        end_samples = [
            tuple(src.getpixel((x, y))[k] / shades[y * 448 + x] for k in range(3))
            for x, y in valid
            if cap_weights[y * 448 + x] > 0.85 and shades[y * 448 + x] > 0
        ]
        end_color = (
            tuple(statistics.median(c[k] for c in end_samples) for k in range(3))
            if end_samples
            else None
        )
        # Opaque leather padding extrapolates edge paint, rather than turning transparent source margins black.
        for x, y in valid:
            color = src.getpixel((x, y))[:3]
            shade = shades[y * 448 + x] or 0.85
            weight = (
                min(1, max(0, (cap_weights[y * 448 + x] - 0.55) / 0.45))
                if end_color is not None
                else 0
            )
            colors[(x - x0, y - y0)] = tuple(
                min(
                    255,
                    round(
                        c / shade * (1 - weight)
                        + (end_color[k] if end_color else 0) * weight
                    ),
                )
                for k, c in enumerate(color)
            ) + (255,)
            queue.append((x - x0, y - y0))
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                point = x + dx, y + dy
                if 0 <= point[0] < w and 0 <= point[1] < h and point not in colors:
                    colors[point] = colors[(x, y)]
                    queue.append(point)
        tex = Image.new("RGBA", (w, h))
        tex.putdata([colors[(x, y)] for y in range(h) for x in range(w)])
        tex.info["projection_rect"] = (x0, y0, w, h)
        tex.info["source_view"] = observed
        images[key] = tex
    return keys


def unwrap(mesh, keys, images, view):
    for i, (points, key, uv) in enumerate(mesh.faces):
        if key != "luxury_couch1_normal_template":
            continue
        a = [points[1][k] - points[0][k] for k in range(3)]
        b = [points[2][k] - points[0][k] for k in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        cap = abs(n[0]) > 0.90
        mean_x = sum(p[0] for p in points) / len(points)
        if mean_x < 0.475 + (X0 - 0.475) * 0.985 + 0.050:
            chosen = "E"
        elif mean_x > 0.475 + (X1 - 0.475) * 0.985 - 0.050:
            chosen = "S"
        else:
            chosen = view
        field = keys[1 if chosen == "E" else 0]
        tex = images[field]
        x0, y0, w, h = tex.info["projection_rect"]
        source_view = tex.info["source_view"]
        coords = []
        for x, y, z in points:
            if n[1] < -0.15 and not cap:
                y = -y
            if n[2] < -0.2:
                z = max(z, 0.045)
                y = 0.285
            px, py = projection((x, y, z), source_view)
            coords.append(
                (
                    max(0, min(1, (px - x0 - 0.5) / (w - 1))),
                    max(0, min(1, (py - y0 - 0.5) / (h - 1))),
                )
            )
        mesh.faces[i] = (points, field, coords)
    return mesh


def whole(images, leather):
    m = Mesh()
    base = material(images, "luxury_couch1_pale_lower_edge", (132, 127, 115))
    chamfer(m, X0 - 0.002, X1 + 0.002, Y0 - 0.001, Y1 + 0.001, 0, 0.012, 0.035, base)
    profile = [
        (Y0 + 0.045, 0.012),
        (Y1 - 0.045, 0.012),
        (Y1 - 0.008, 0.027),
        (Y1, 0.075),
        (Y1, 0.385),
        (Y1 - 0.012, 0.435),
        (Y1 - 0.045, 0.475),
        (Y1 - 0.110, 0.490),
        (Y0 + 0.110, 0.490),
        (Y0 + 0.045, 0.475),
        (Y0 + 0.012, 0.435),
        (Y0, 0.385),
        (Y0, 0.075),
        (Y0 + 0.008, 0.027),
    ]
    pitch = (X1 - X0) / 6
    xs = sorted(
        set(
            round(X0 + pitch * (c + t), 9)
            for c in range(6)
            for t in (0, 0.05, 0.15, 0.34, 0.5, 0.66, 0.85, 0.95, 1)
        )
        | {0.475 + (0.5 - 0.475) / 0.985}
    )
    rings = []
    for x in xs:
        phase = ((x - X0) / pitch) % 1
        d = min(phase, 1 - phase)
        seam = math.exp(-((d / 0.080) ** 2)) if X0 + 0.04 < x < X1 - 0.04 else 0
        end = max(0, 1 - min(x - X0, X1 - x) / 0.045)
        row = []
        for y, z in profile:
            height = (z - 0.012) / (0.49 - 0.012)
            side_sign = 1 if y > 0 else -1
            yy = y * (1 - 0.12 * end) - side_sign * seam * 0.008 * math.sin(
                math.pi * height
            )
            yy += (
                side_sign
                * 0.003
                * math.sin(phase * math.tau * 3)
                * math.exp(-d / 0.15)
                * math.sin(math.pi * height)
            )
            zz = z + 0.014 * end * (1 - height) - 0.035 * end * height
            zz -= seam * 0.012 * max(0, (height - 0.48) / 0.52)
            zz += (
                0.0035 * math.sin(math.pi * phase) ** 2 * max(0, (height - 0.70) / 0.30)
            )
            row.append((x, yy, zz))
        rings.append(row)

    def uv(p, channel, top=False):
        x, y, z = p
        u = (
            max(0, min(1, (x - X0) / (X1 - X0)))
            if top
            else max(0, min(1, (x - X0) / pitch - channel))
        )
        v = (
            0.35 * (y - Y0) / (Y1 - Y0)
            if top
            else 0.40 + 0.59 * max(0, min(1, (0.49 - z) / 0.49))
        )
        return u, v

    for a, b in zip(rings, rings[1:]):
        channel = min(5, int((((a[0][0] + b[0][0]) / 2) - X0) / pitch))
        for i in range(len(profile)):
            j = (i + 1) % len(profile)
            upper = 5 <= i <= 9
            for ps in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                m.face(ps, leather, [uv(p, channel, upper) for p in ps])
    for row, sign in ((rings[0], -1), (rings[-1], 1)):
        center = (row[0][0] + sign * 0.006, 0, 0.245)
        for i in range(len(row)):
            j = (i + 1) % len(row)
            ps = [center, row[j], row[i]] if sign < 0 else [center, row[i], row[j]]
            m.face(
                ps,
                leather,
                [
                    ((p[1] - Y0) / (Y1 - Y0), 0.40 + 0.59 * (0.49 - p[2]) / 0.49)
                    for p in ps
                ],
            )
    m.faces = [
        (
            [(0.475 + (x - 0.475) * 0.985, y * 1.015, z * 1.020) for x, y, z in points],
            key,
            uv,
        )
        for points, key, uv in m.faces
    ]
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    keys = finish(images, name, values, image, source_art)
    leather = "luxury_couch1_normal_template"
    local = dict(props)
    local["_GridCells"] = (
        ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    )
    original = whole(images, leather).smooth({leather})
    # Clipping rounds coordinates to seven decimals; spatial matching preserves global normals across that rounding.
    cells = {}
    unique = {
        point: normal
        for i, (points, key, uv) in enumerate(original.faces)
        if key == leather
        for point, normal in zip(points, original.face_normals[i])
    }
    for point, normal in unique.items():
        cells.setdefault(tuple(math.floor(v * 1e5) for v in point), []).append(
            (point, normal)
        )

    def normal_at(point):
        cell = tuple(math.floor(v * 1e5) for v in point)
        candidates = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    candidates.extend(
                        cells.get((cell[0] + dx, cell[1] + dy, cell[2] + dz), ())
                    )
        distance, normal = min(
            (sum((a - b) ** 2 for a, b in zip(point, p)), n) for p, n in candidates
        )
        assert distance < 9e-14, "clipped leather point lacks original normal"
        return normal

    original = unwrap(original, keys, images, props["Facing"])
    result = orient(original, local)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    nx = gx if props["Facing"] == "S" else 1 - gy
    for i, (points, key, uv) in enumerate(result.faces):
        if key not in keys:
            continue
        values = []
        for x, y, z in points:
            point = (x + nx, y, z) if props["Facing"] == "S" else (-y + nx, x, z)
            normal = normal_at(point)
            values.append(
                normal if props["Facing"] == "S" else (normal[1], -normal[0], normal[2])
            )
        result.face_normals[i] = values
    if props["Facing"] == "E":
        result = result.transformed(dx=-0.0703125, dy=-0.1015625)
    else:
        result = result.transformed(dx=0.0078125, dy=-0.0078125)
    return (
        result,
        "Backless six-channel cognac upholstered ottoman, continuous rounded closed body, gathered seams and source leather finish",
    )
