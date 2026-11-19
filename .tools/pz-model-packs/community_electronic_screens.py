"""Source-fitted freestanding electronic terminal for two observed facings."""

import math
from collections import deque
from PIL import Image
from nearest_pixels import nearest_pixels
from cathaya_radioactive_barrel import padded, field_uv, expose
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansRandomFurniture02_20", "DylansRandomFurniture02_21"}
PREFIX = "community_electronic_screens_"
K = 78.383666


def _canvas(values, image):
    result = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uvs(points):
    return [
        (max(0, min(1, u / 128)), max(0, min(1, v / 256)))
        for u, v in (_project(p) for p in points)
    ]


def _color_tile(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _source_material(images, name, canvas):
    key = PREFIX + "art_" + name
    if key not in images:
        images[key] = canvas
    return key


def _box(mesh, name, bounds, art, case, back, face_art):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, case)
    # Mesh.box order: bottom, top, -Y, +Y, -X, +X.
    visible = {1, 3, 5}
    for index in range(6):
        i = start + index
        points, _, _ = mesh.faces[i]
        if index in visible and face_art:
            mesh.faces[i] = (points, art, _uvs(points))
        elif index == 0:
            mesh.faces[i] = (points, back, mesh.faces[i][2])


def _map_front(facing, u, v, plane, depth=0.0):
    if facing == "E":
        x = plane + depth
        y = x + 1 - u / 64
    else:
        y = plane + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _screen_plate(mesh, facing, art, plane, canvas, bezel):
    remaining = {
        (x, y)
        for y in range(40, 126)
        for x in range(128)
        if (lambda p: p[3] >= 128 and p[1] > p[0] + 8 and p[1] > p[2] + 5)(
            canvas.getpixel((x, y))
        )
    }
    components = []
    while remaining:
        stack = [next(iter(remaining))]
        points = []
        while stack:
            p = stack.pop()
            if p not in remaining:
                continue
            remaining.remove(p)
            points.append(p)
            x, y = p
            stack.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        components.append(points)
    component = max(components, key=len)
    if len(component) < 1000:
        raise ValueError("Terminal display's observed green field changed")
    points = [_map_front(facing, x + 0.5, y + 0.5, plane) for x, y in component]
    axis = 1 if facing == "E" else 0
    t0 = min(p[axis] for p in points) - 0.5 / 64
    t1 = max(p[axis] for p in points) + 0.5 / 64
    z0 = min(p[2] for p in points) - 0.5 / K
    z1 = max(p[2] for p in points) + 0.5 / K

    def plate(depth0, depth1, margin, material, source_front=False):
        tc = depth1
        zc = 64 * depth1 / K
        tang = (t0 + tc - margin, t1 + tc + margin)
        zz = (z0 + zc - margin, z1 + zc + margin)
        bounds = (
            (plane + depth0, plane + depth1, *tang, *zz)
            if facing == "E"
            else (*tang, plane + depth0, plane + depth1, *zz)
        )
        start = len(mesh.faces)
        mesh.box(*bounds, material)
        if source_front:
            index = start + (5 if facing == "E" else 3)
            ps, _, _ = mesh.faces[index]
            mesh.faces[index] = (ps, art, _uvs(ps))

    plate(-0.012, 0.004, 0.018, bezel)
    plate(-0.006, 0.012, 0, bezel, True)


def _loft(mesh, faces, material, uv_material=None):
    center = tuple(
        sum(p[j] for face in faces for p in face) / sum(len(face) for face in faces)
        for j in range(3)
    )
    for points in faces:
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        fc = [sum(p[j] for p in points) / len(points) for j in range(3)]
        if sum(normal[j] * (fc[j] - center[j]) for j in range(3)) < 0:
            points = list(reversed(points))
        uv = _uvs(points) if material == uv_material else None
        for j in range(1, len(points) - 1):
            ids = (0, j, j + 1)
            mesh.face(
                [points[k] for k in ids], material, [uv[k] for k in ids] if uv else None
            )


def _console(mesh, facing, art, support):
    depth = 0.01
    thick = 0.075
    rise = 0.57 / 0.59
    if facing == "E":
        top = [
            (0.20, 0.835, 1.77 + depth * rise),
            (0.20, -0.118, 1.77 + depth * rise),
            (0.80, -0.118, 1.20),
            (0.80, 0.835, 1.20),
        ]
    else:
        top = [
            (-0.19, 0.22, 1.77 + depth * rise),
            (0.79, 0.22, 1.77 + depth * rise),
            (0.79, 0.82, 1.20),
            (-0.19, 0.82, 1.20),
        ]
    bottom = [(x, y, z - thick) for x, y, z in top]
    body = Mesh()
    _loft(
        body,
        [top, bottom[::-1]]
        + [
            [top[i], top[(i + 1) % 4], bottom[(i + 1) % 4], bottom[i]] for i in range(4)
        ],
        support,
    )
    for ps, key, uv in body.faces:
        n = _normal(ps)
        use_art = n[2] > 0
        mesh.face(ps, art if use_art else key, _uvs(ps) if use_art else uv)


def _button_centers(facing, canvas):
    lo, hi = (70, 124) if facing == "E" else (0, 60)
    remaining = {
        (x, y)
        for y in range(138, 174)
        for x in range(lo, hi)
        if (
            lambda p: p[3] >= 128
            and (max(p[:3]) - min(p[:3]) >= 20 or min(p[:3]) >= 165)
        )(canvas.getpixel((x, y)))
    }
    controls = []
    while remaining:
        todo = [next(iter(remaining))]
        pts = []
        while todo:
            p = todo.pop()
            if p not in remaining:
                continue
            remaining.remove(p)
            pts.append(p)
            x, y = p
            todo.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if 1 <= len(pts) <= 24:
            u, v = [sum(p[i] + 0.5 for p in pts) / len(pts) for i in range(2)]
            rgb = tuple(
                round(sum(canvas.getpixel(p)[i] for p in pts) / len(pts))
                for i in range(3)
            )
            controls.append((u, v, rgb))
    controls.sort()
    if len(controls) != 6:
        raise ValueError("Terminal's six observed controls changed")
    return controls


def _deck_point(facing, u, v):
    d = (u - 64) / 64
    k = 0.57 / 0.59
    if facing == "E":
        x = (v - 224 + 32 * d + K * 1.77 + K * k * 0.21) / (64 + K * k)
        y = x - d
        z = 1.77 - k * (x - 0.21)
    else:
        y = (v - 224 - 32 * d + K * 1.77 + K * k * 0.23) / (64 + K * k)
        x = y + d
        z = 1.77 - k * (y - 0.23)
    return (x, y, z)


def _controls(mesh, facing, images, canvas):
    slope = 0.57 / 0.59
    length = math.sqrt(1 + slope * slope)
    normal = (
        (slope / length, 0, 1 / length)
        if facing == "E"
        else (0, slope / length, 1 / length)
    )
    for i, (u, v, color) in enumerate(_button_centers(facing, canvas)):
        h = 0.008
        du = 64 * h * (normal[0] - normal[1])
        dv = h * (32 * (normal[0] + normal[1]) - K * normal[2])
        base = _deck_point(facing, u - du, v - dv)
        a = tuple(base[j] - 0.003 * normal[j] for j in range(3))
        b = tuple(base[j] + h * normal[j] for j in range(3))
        key = _color_tile(images, PREFIX + f"{facing}_button_{i}", color)
        mesh.segment(a, b, 0.012, key, sides=8)


def _components(mask):
    remaining = set(mask)
    groups = []
    while remaining:
        todo = [next(iter(remaining))]
        points = []
        while todo:
            p = todo.pop()
            if p not in remaining:
                continue
            remaining.remove(p)
            points.append(p)
            x, y = p
            todo.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        groups.append(points)
    return groups


def _console_details(mesh, facing, canvas, art, dark, case, images):
    slope = 0.57 / 0.59
    nn = math.sqrt(1 + slope * slope)
    normal = (slope / nn, 0, 1 / nn) if facing == "E" else (0, slope / nn, 1 / nn)
    green = {
        (x, y)
        for y in range(40, 174)
        for x in range(128)
        if (lambda p: p[3] >= 128 and p[1] > p[0] + 8 and p[1] > p[2] + 5)(
            canvas.getpixel((x, y))
        )
    }
    fields = [
        ps
        for ps in _components(green)
        if len(ps) >= 60 and sum(y for x, y in ps) / len(ps) > 112
    ]
    if len(fields) != 3:
        raise ValueError("Terminal's three green console fields changed")
    lo, hi = (25, 82) if facing == "E" else (42, 100)
    white = {
        (x, y)
        for y in range(112, 144)
        for x in range(lo, hi)
        if (
            lambda p: p[3] >= 128 and min(p[:3]) >= 145 and max(p[:3]) - min(p[:3]) < 8
        )(canvas.getpixel((x, y)))
    }
    cap = max(_components(white), key=len)

    def plate(points, margin, zback, zfront, material, source_front):
        xyz = [_deck_point(facing, x + 0.5, y + 0.5) for x, y in points]
        depth_axis = 0 if facing == "E" else 1
        across = 1 - depth_axis
        s0 = min(p[depth_axis] for p in xyz) - margin
        s1 = max(p[depth_axis] for p in xyz) + margin
        t0 = min(p[across] for p in xyz) - margin
        t1 = max(p[across] for p in xyz) + margin
        xyz = []
        for ss, tt in ((s0, t0), (s1, t0), (s1, t1), (s0, t1)):
            z = 1.77 - slope * (ss - (0.21 if facing == "E" else 0.23))
            xyz.append((ss, tt, z) if facing == "E" else (tt, ss, z))
        top = [tuple(p[j] + normal[j] * zfront for j in range(3)) for p in xyz]
        bottom = [tuple(p[j] + normal[j] * zback for j in range(3)) for p in xyz]
        shell = Mesh()
        _loft(
            shell,
            [top, bottom[::-1]]
            + [
                [top[i], top[(i + 1) % 4], bottom[(i + 1) % 4], bottom[i]]
                for i in range(4)
            ],
            material,
        )
        for ps, key, uv in shell.faces:
            n = _normal(ps)
            front = sum(n[j] * normal[j] for j in range(3)) > 0.9 * math.sqrt(
                sum(v * v for v in n)
            )
            mesh.face(
                ps,
                art if source_front and front else key,
                _uvs(ps) if source_front and front else uv,
            )

    for field in fields:
        plate(field, 0.012, -0.004, 0.002, case, True)
        plate(field, 0.004, -0.002, 0.005, dark, True)
    plate(cap, 0.004, -0.004, 0.03, case, True)
    lo, hi = (28, 80) if facing == "E" else (45, 98)
    black = {
        (x, y)
        for y in range(112, 143)
        for x in range(lo, hi)
        if (lambda p: p[3] >= 128 and max(p[:3]) <= 50)(canvas.getpixel((x, y)))
    }
    fittings = sorted(
        [ps for ps in _components(black) if 8 <= len(ps) <= 24],
        key=lambda ps: sum(x for x, y in ps) / len(ps),
    )
    if len(fittings) != 3:
        raise ValueError("Terminal's three dark round fittings changed")
    for i, ps in enumerate(fittings):
        u, v = [sum(p[j] + 0.5 for p in ps) / len(ps) for j in range(2)]
        rgb = tuple(
            round(sum(canvas.getpixel(p)[j] for p in ps) / len(ps)) for j in range(3)
        )
        h = 0.012
        du = 64 * h * (normal[0] - normal[1])
        dv = h * (32 * (normal[0] + normal[1]) - K * normal[2])
        base = _deck_point(facing, u - du, v - dv)
        a = tuple(base[j] - 0.004 * normal[j] for j in range(3))
        b = tuple(base[j] + h * normal[j] for j in range(3))
        key = _color_tile(images, PREFIX + f"{facing}_round_fitting_{i}", rgb)
        mesh.segment(a, b, 0.026, key, sides=12)


def _normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _finish_surfaces(
    mesh,
    source_key,
    projected_materials,
    values,
    images,
    *,
    texture_prefix="",
):
    """Bake each source-facing surface without painting foreground fixtures underneath."""
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    source = images[source_key]
    camera = (0.6123724357, 0.6123724357, 0.5)
    depth = {}
    owners = {}
    face_data = []
    for face_index, (points, material, uv) in enumerate(mesh.faces):
        n = _normal(points)
        length = math.sqrt(sum(x * x for x in n))
        normal = tuple(x / length for x in n)
        visible = sum(normal[i] * camera[i] for i in range(3)) > 0
        group_material = (
            f"source_metal_{face_index}"
            if visible and material.endswith("_metal")
            else (
                "source_print"
                if visible and material in projected_materials
                else material
            )
        )
        group = (
            group_material
            + "_lit_"
            + "_".join(f"{0.0 if abs(x)<.00000005 else x:.7f}" for x in normal)
        )
        face_data.append((points, material, uv, normal, visible, group))
        if not visible:
            continue
        projected = [
            (
                64 + 64 * (x - y) - ox,
                224 + 32 * (x + y) - 78.383666 * z - oy,
                sum(p[i] * camera[i] for i in range(3)),
            )
            for p in points
            for x, y, z in (p,)
        ]
        for j in range(1, len(points) - 1):
            a, b, c = [projected[k] for k in (0, j, j + 1)]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(a[1], b[1], c[1]))),
                min(height, math.ceil(max(a[1], b[1], c[1]))),
            ):
                for x in range(
                    max(0, math.floor(min(a[0], b[0], c[0]))),
                    min(width, math.ceil(max(a[0], b[0], c[0]))),
                ):
                    wa = (
                        (b[1] - c[1]) * (x + 0.5 - c[0])
                        + (c[0] - b[0]) * (y + 0.5 - c[1])
                    ) / den
                    wb = (
                        (c[1] - a[1]) * (x + 0.5 - c[0])
                        + (a[0] - c[0]) * (y + 0.5 - c[1])
                    ) / den
                    wc = 1 - wa - wb
                    z = wa * a[2] + wb * b[2] + wc * c[2]
                    if min(wa, wb, wc) >= -1e-8 and z > depth.get((x, y), -math.inf):
                        depth[x, y] = z
                        owners[x, y] = group
    mapped = []
    for points, material, uv, normal, visible, group in face_data:
        projected_finish = (
            visible
            and material in projected_materials
            and any(g == group for g in owners.values())
        )
        group_points = [
            p for ps, mat, u, n, v, g in face_data if g == group for p in ps
        ]
        xx = [64 + 64 * (x - y) - ox for x, y, z in group_points]
        yy = [224 + 32 * (x + y) - 78.383666 * z - oy for x, y, z in group_points]
        rect = (
            max(0, math.floor(min(xx))),
            max(0, math.floor(min(yy))),
            min(width, math.ceil(max(xx))),
            min(height, math.ceil(max(yy))),
        )
        key = texture_prefix + group
        if key not in images:
            samples = (
                [p for p, g in owners.items() if g == group] if projected_finish else []
            )
            field = (
                Image.new("RGBA", (width, height))
                if samples
                else images[material].copy()
            )
            if samples:
                # Occluded areas continue this surface's finish, never foreground frame or protector paint.
                nearest = nearest_pixels(samples, width, height)
                for y in range(height):
                    for x in range(width):
                        field.putpixel((x, y), source.getpixel(nearest[y * width + x]))
            if projected_finish:
                field = field.crop(rect)
            adjusted = Image.new("RGBA", field.size)
            adjusted.putdata([expose(p[:3], normal) for p in field.getdata()])
            if not projected_finish and all(
                lo == hi for lo, hi in adjusted.getextrema()
            ):
                adjusted = adjusted.resize((1, 1), Image.Resampling.NEAREST)
            images[key] = padded(adjusted)
        if projected_finish:
            left, top, right, bottom = rect
            w, h = right - left, bottom - top
            uv = [
                field_uv(
                    (64 + 64 * (x - y) - ox - left) / w,
                    (224 + 32 * (x + y) - 78.383666 * z - oy - top) / h,
                    images[key].width - 2,
                    images[key].height - 2,
                )
                for x, y, z in points
            ]
        else:
            field = images[material]
            uv = [field_uv(u, v, field.width, field.height) for u, v in uv]
        mapped.append((points, key, uv))
    mesh.faces = mapped


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_20") else "S"
    canvas = _canvas(values, image)
    art = _source_material(images, name, canvas)
    case = _color_tile(images, PREFIX + "case", (120, 120, 120))
    dark = _color_tile(images, PREFIX + "dark", (51, 52, 51))
    bezel = _color_tile(images, PREFIX + "bezel", (135, 135, 135))
    support = _color_tile(images, PREFIX + "support", (92, 93, 92))

    mesh = Mesh()
    if facing == "E":
        base = (-0.46, 0.21, -0.49, 0.49, 0.0, 1.0)
        head = (-0.08, 0.21, -0.220625, 0.875, 1.55, 2.28)
        screen_plane = 0.21
    else:
        base = (-0.49, 0.47, -0.43, 0.25, 0.0, 1.0)
        head = (-0.27, 0.855, -0.1, 0.23, 1.55, 2.31)
        screen_plane = 0.23

    # One contiguous pedestal, with source-projected textures on all three actual visible faces.
    _box(mesh, name, base, art, case, dark, True)
    upper_start = len(mesh.faces)
    # Full-depth monitor housing sits over the pedestal as a closed six-sided casing.
    if facing == "E":
        lower = [
            (-0.08, -0.220625, 1.55),
            (0.21, -0.165, 1.55),
            (0.21, 0.86625, 1.55),
            (-0.08, 0.875, 1.55),
        ]
        upper = [(x, y, 2.28 if x > 0.2 else 2.24) for x, y, z in lower]
    else:
        lower = [
            (-0.27, -0.1, 1.55),
            (0.775, -0.1, 1.55),
            (0.855, 0.23, 1.55),
            (-0.22, 0.23, 1.55),
        ]
        upper = [(x, y, 2.31 if y > 0.2 else 2.22) for x, y, z in lower]
    head_footprint = list(lower)
    housing = Mesh()
    _loft(
        housing,
        [lower[::-1], upper]
        + [
            [lower[i], lower[(i + 1) % 4], upper[(i + 1) % 4], upper[i]]
            for i in range(4)
        ],
        case,
    )
    for ps, key, uv in housing.faces:
        n = _normal(ps)
        use_art = n[0] + n[1] + n[2] * 0.81649658 > 0
        mesh.face(ps, art if use_art else key, _uvs(ps) if use_art else uv)
    # Raised fitted screen rim and glass sit on the real front face, preserving the original pixels.
    _screen_plate(mesh, facing, art, screen_plane, canvas, bezel)

    # Solid sloped console joins the monitor housing to the pedestal; its upper surface
    # carries only the source art that belongs on the actual inclined control deck.
    _console(mesh, facing, art, support)
    _controls(mesh, facing, images, canvas)
    _console_details(mesh, facing, canvas, art, dark, case, images)
    shift = (base[0] - head[0]) if facing == "E" else (base[2] - head[2])
    dz = 64 * shift / K
    for i in range(upper_start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        mesh.faces[i] = ([(x + shift, y + shift, z + dz) for x, y, z in ps], key, uv)

    def ring(bounds, z):
        x0, x1, y0, y1, *_ = bounds
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

    lower = ring(base, 0.95)
    upper = [(x + shift, y + shift, z + dz + 0.05) for x, y, z in head_footprint]
    bridge = Mesh()
    _loft(
        bridge,
        [lower[::-1], upper]
        + [
            [lower[i], lower[(i + 1) % 4], upper[(i + 1) % 4], upper[i]]
            for i in range(4)
        ],
        case,
    )
    for ps, key, uv in bridge.faces:
        n = _normal(ps)
        use_art = n[0] + n[1] + n[2] * 0.81649658 > 0
        mesh.face(ps, art if use_art else key, _uvs(ps) if use_art else uv)

    plane = base[1] if facing == "E" else base[3]
    xlo, xhi = (60, 105) if facing == "E" else (15, 75)
    remaining = {
        (x, y)
        for y in range(170, 233)
        for x in range(xlo, xhi)
        if (
            lambda p: p[3] >= 128 and min(p[:3]) >= 75 and max(p[:3]) - min(p[:3]) < 12
        )(canvas.getpixel((x, y)))
    }
    components = []
    while remaining:
        stack = [next(iter(remaining))]
        pts = []
        while stack:
            q = stack.pop()
            if q not in remaining:
                continue
            remaining.remove(q)
            pts.append(q)
            x, y = q
            stack.extend(((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        components.append(pts)
    pts = max(components, key=len)
    if len(pts) < 50:
        raise ValueError("Terminal service-panel source changed")
    ps = [_map_front(facing, x + 0.5, y + 0.5, plane, 0.008) for x, y in pts]
    axis = 1 if facing == "E" else 0
    t0 = min(p[axis] for p in ps) - 0.5 / 64
    t1 = max(p[axis] for p in ps) + 0.5 / 64
    z0 = min(p[2] for p in ps) - 0.5 / K
    z1 = max(p[2] for p in ps) + 0.5 / K
    bounds = (
        (plane - 0.004, plane + 0.008, t0, t1, z0, z1)
        if facing == "E"
        else (t0, t1, plane - 0.004, plane + 0.008, z0, z1)
    )
    start = len(mesh.faces)
    mesh.box(*bounds, bezel)
    fi = start + (5 if facing == "E" else 3)
    ps, _, _ = mesh.faces[fi]
    mesh.faces[fi] = (ps, art, _uvs(ps))
    logical = list(values)
    logical[2] += 16
    logical[3] += 16
    logical[4] -= 8
    logical[5] -= 8
    field = canvas.crop(
        (logical[4], logical[5], logical[4] + logical[2], logical[5] + logical[3])
    )
    seen = set()
    todo = deque()
    for yy in range(field.height):
        for xx in range(field.width):
            if field.getpixel((xx, yy))[3] >= 128:
                seen.add((xx, yy))
                todo.append((xx, yy))
                field.putpixel((xx, yy), field.getpixel((xx, yy))[:3] + (255,))
    while todo:
        xx, yy = todo.popleft()
        for qx, qy in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
            if (
                0 <= qx < field.width
                and 0 <= qy < field.height
                and (qx, qy) not in seen
            ):
                seen.add((qx, qy))
                field.putpixel((qx, qy), field.getpixel((xx, yy)))
                todo.append((qx, qy))
    images[art] = field
    _finish_surfaces(mesh, art, {art}, logical, images, texture_prefix=art + "_")
    return (
        mesh,
        "Freestanding volumetric electronic terminal with a grounded service pedestal, source-textured monitor casing and glass, solid sloped console, fitted raised controls, source grille pattern and a continuous supported cabinet.",
    )
