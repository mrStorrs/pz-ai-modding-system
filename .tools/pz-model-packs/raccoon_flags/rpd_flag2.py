"""Finite, folded wall-hung RPD flag and diagonal staff for shisan_rpd_59."""

import math
from PIL import Image, ImageOps
from model_geometry import Mesh


CLOTH_FRONT = "rpd_flag2_cloth_front"
CLOTH_BACK = "rpd_flag2_cloth_back"
CLOTH_EDGE = "rpd_flag2_cloth_edge"
STAFF = "rpd_flag2_staff"
CAP = "rpd_flag2_cap"

SCREEN_Z = 78.383666
RAY_SLOPE = 64.0 / SCREEN_Z


def _source_point(px, py, values, depth=0.0, x=0.0):
    """Convert a source-canvas coordinate to the fixed local FRS ray."""
    ox, oy = values[4], values[5]
    sx, sy = ox + px, oy + py
    y = (64.0 - sx) / 64.0 + x + depth
    z = (224.0 + 32.0 * ((64.0 - sx) / 64.0) - sy) / SCREEN_Z
    z += RAY_SLOPE * (x + depth)
    return (x + depth, y, z)


def _cloth_depth(u, v):
    pole_u = (38.0 - 0.53 * (1.5 + 67.0 * v)) / 46.0
    across = max(0.0, min(1.0, (u - pole_u) / max(1e-6, 1.0 - pole_u)))
    edge = math.sin(math.pi * across) * math.sin(math.pi * v)
    waves = 0.56 + 0.20 * math.sin(2.0 * math.pi * (2.2 * across + 0.25 * v))
    waves += 0.13 * math.sin(2.0 * math.pi * (4.0 * across - 0.55 * v))
    return 0.018 * edge * max(0.0, min(1.0, waves))


def _add_cloth(mesh, values, source, step=2, thickness=0.001):
    width, height = source.size
    cols, rows = math.ceil(width / step), math.ceil(height / step)
    alpha = source.getchannel("A")
    occupied = set()
    for j in range(rows):
        for i in range(cols):
            box = (
                i * step,
                j * step,
                min(width, (i + 1) * step),
                min(height, (j + 1) * step),
            )
            if alpha.crop(box).getbbox():
                occupied.add((i, j))

    front, back = {}, {}
    for j in range(rows + 1):
        for i in range(cols + 1):
            u, v = min(width, i * step) / width, min(height, j * step) / height
            depth = _cloth_depth(u, v)
            front[i, j] = _source_point(u * width, v * height, values, depth, 0.025)
            p = front[i, j]
            back[i, j] = (p[0] - thickness, p[1], p[2])

    def uv(i, j):
        return (min(width, i * step) / width, min(height, j * step) / height)

    for i, j in sorted(occupied):
        tl, tr, br, bl = (i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)
        mesh.face(
            [front[tl], front[tr], front[br]], CLOTH_FRONT, [uv(*tl), uv(*tr), uv(*br)]
        )
        mesh.face(
            [front[tl], front[br], front[bl]], CLOTH_FRONT, [uv(*tl), uv(*br), uv(*bl)]
        )
        mesh.face(
            [back[tl], back[br], back[tr]], CLOTH_BACK, [uv(*tl), uv(*br), uv(*tr)]
        )
        mesh.face(
            [back[tl], back[bl], back[br]], CLOTH_BACK, [uv(*tl), uv(*bl), uv(*br)]
        )

        boundaries = []
        if (i, j - 1) not in occupied:
            boundaries.append((tl, tr))
        if (i + 1, j) not in occupied:
            boundaries.append((tr, br))
        if (i, j + 1) not in occupied:
            boundaries.append((br, bl))
        if (i - 1, j) not in occupied:
            boundaries.append((bl, tl))
        for a, b in boundaries:
            mesh.face(
                [front[a], back[a], back[b]], CLOTH_EDGE, [uv(*a), uv(*a), uv(*b)]
            )
            mesh.face(
                [front[a], back[b], front[b]], CLOTH_EDGE, [uv(*a), uv(*b), uv(*b)]
            )


def _staff_center(t, values, x=0.018):
    py = 1.5 + 67.0 * t
    px = 38.0 - 0.53 * py
    return _source_point(px, py, values, x=x)


def _staff_frame(values):
    axis_points = [_staff_center(0.0, values), _staff_center(1.0, values)]
    direction = [axis_points[1][i] - axis_points[0][i] for i in range(3)]
    length = math.sqrt(sum(x * x for x in direction))
    axis = [x / length for x in direction]
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(x * x for x in u))
    u = [x / ul for x in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    return axis_points, u, v


def _add_staff(mesh, values, texture_width=24, stations=28, sides=10, radius=0.0125):
    _, u, v = _staff_frame(values)
    axis_points = [_staff_center(i / stations, values) for i in range(stations + 1)]
    rings = []
    for center in axis_points:
        ring = []
        for j in range(sides):
            angle = j * math.tau / sides
            ring.append(
                tuple(
                    center[k]
                    + radius * (u[k] * math.cos(angle) + v[k] * math.sin(angle))
                    for k in range(3)
                )
            )
        rings.append(ring)
    for i in range(stations):
        v0, v1 = i / stations, (i + 1) / stations
        for j in range(sides):
            k = (j + 1) % sides
            u0, u1 = j / sides, (j + 1) / sides
            mesh.face(
                [rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]],
                STAFF,
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
            )
    mesh.face(
        list(reversed(rings[0])),
        STAFF,
        [(j / sides, 0.0) for j in reversed(range(sides))],
    )
    mesh.face(rings[-1], STAFF, [(j / sides, 1.0) for j in range(sides)])


def _orient_closed(mesh):
    tris = []
    for points, material, uv in mesh.faces:
        for i in range(1, len(points) - 1):
            tris.append(
                (
                    [points[0], points[i], points[i + 1]],
                    material,
                    [uv[0], uv[i], uv[i + 1]],
                )
            )

    def pk(p):
        return tuple(round(c, 7) for c in p)

    edges = {}
    for i, (points, _, _) in enumerate(tris):
        for a, b in zip(points, points[1:] + points[:1]):
            ka, kb = pk(a), pk(b)
            edges.setdefault(tuple(sorted((ka, kb))), []).append((i, ka < kb))
    bad = [(edge, len(uses)) for edge, uses in edges.items() if len(uses) != 2]
    if bad:
        raise ValueError(
            f"Expected closed two-manifolds, found {len(bad)} edges with non-two incidence"
        )

    links = [[] for _ in tris]
    for uses in edges.values():
        (a, da), (b, db) = uses
        links[a].append((b, da == db))
        links[b].append((a, da == db))
    orientation, components = {}, []
    for seed in range(len(tris)):
        if seed in orientation:
            continue
        orientation[seed] = False
        todo, component = [seed], []
        while todo:
            i = todo.pop()
            component.append(i)
            for j, toggle in links[i]:
                state = orientation[i] ^ toggle
                if j in orientation and orientation[j] != state:
                    raise ValueError("Inconsistent shroud/flag surface winding")
                if j not in orientation:
                    orientation[j] = state
                    todo.append(j)
        components.append(component)

    out = []
    for component in components:
        volume = 0.0
        for i in component:
            p, mat, uv = tris[i]
            if orientation[i]:
                p, uv = p[::-1], uv[::-1]
            tris[i] = (p, mat, uv)
            a, b, c = p
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
        if abs(volume) < 1e-10:
            raise ValueError("Degenerate closed component")
        for i in component:
            p, mat, uv = tris[i]
            if volume < 0:
                p, uv = p[::-1], uv[::-1]
            a, b, c = p
            ab = [b[j] - a[j] for j in range(3)]
            ac = [c[j] - a[j] for j in range(3)]
            n = (
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            )
            ln = math.sqrt(sum(q * q for q in n))
            if ln < 1e-10:
                raise ValueError("Degenerate surface triangle")
            out.append((p, mat, uv, tuple(q / ln for q in n)))
    mesh.faces = [(p, mat, uv) for p, mat, uv, _ in out]
    mesh.face_normals = {i: [n] * 3 for i, (_, _, _, n) in enumerate(out)}


def _wood_texture(source, values, radius=0.01472, width=33, height=71):
    # Rectify the visible shaft strip into a circumference-by-length sample.
    _, axis_u, axis_v = _staff_frame(values)
    texture = Image.new("RGBA", (width, height), (0, 0, 0, 255))
    pixels = texture.load()
    wood_mask = Image.new("L", source.size, 0)
    mask_pixels = wood_mask.load()
    for py in range(72):
        center = 38.0 - 0.53 * (1.5 + py)
        for px in range(max(0, int(center) - 3), min(source.width, int(center) + 4)):
            r, g, b, a = source.getpixel((px, py))
            if (
                abs(px - center) <= 2.7
                and a > 16
                and r > 1.10 * g
                and g > 1.03 * b
                and r > 32
            ):
                mask_pixels[px, py] = 255
    # Sample at the actual source-projected radial point; fill antialiased gaps
    # from the nearest opaque shaft pixel to keep the physical rod solid.
    for row in range(height):
        t = row / (height - 1)
        py = 1.5 + 67.0 * t
        cx = 38.0 - 0.53 * py
        center = _staff_center(t, values)
        for col in range(width):
            angle = col / (width - 1) * math.tau
            offset = [
                radius * (axis_u[k] * math.cos(angle) + axis_v[k] * math.sin(angle))
                for k in range(3)
            ]
            sx = 64.0 + 64.0 * ((center[0] + offset[0]) - (center[1] + offset[1]))
            sy = (
                224.0
                + 32.0 * ((center[0] + offset[0]) + (center[1] + offset[1]))
                - SCREEN_Z * (center[2] + offset[2])
            )
            px = sx - 64.0 - values[4]
            py_sample = sy - 224.0 - values[5]
            target_x, target_y = int(round(px)), int(round(py_sample))
            candidates = []
            for yy in range(max(0, target_y - 2), min(source.height, target_y + 3)):
                for xx in range(max(0, target_x - 2), min(source.width, target_x + 3)):
                    if mask_pixels[xx, yy]:
                        candidates.append(
                            (
                                (xx - px) ** 2 + (yy - py_sample) ** 2,
                                source.getpixel((xx, yy)),
                            )
                        )
            if not candidates:
                fallback_y = max(0, min(71, int(round(py))))
                fallback_x = max(0, min(source.width - 1, int(round(cx))))
                color = source.getpixel((fallback_x, fallback_y))
            else:
                color = min(candidates, key=lambda item: item[0])[1]
            pixels[col, row] = color[:3] + (255,)

    visible = [
        source.getpixel((x, y))[:3]
        for y in range(72)
        for x in range(source.width)
        if mask_pixels[x, y]
    ]
    cap = (
        tuple(sorted(c[i] for c in visible)[len(visible) // 2] for i in range(3))
        if visible
        else (130, 86, 39)
    )
    return texture, cap


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_rpd_59":
        return None
    if props.get("Facing") != "E" or values[2:4] != [46, 96]:
        raise ValueError("Unexpected source-facing metadata for RPD Flag2")
    art = image.convert("RGBA")
    images[STAFF], cap = _wood_texture(art, values)
    # The original art already paints the staff on the front; retain it there
    # while the solid sampled rod supports the fabric just behind the sheet.
    images[CLOTH_FRONT] = art.copy()
    images[CLOTH_BACK] = ImageOps.mirror(art)
    images[CLOTH_EDGE] = art.copy()
    images[CAP] = Image.new("RGBA", (16, 16), cap + (255,))

    mesh = Mesh()
    _add_cloth(mesh, values, art)
    _add_staff(mesh, values)
    for t in (0.18, 0.82):
        anchor = _staff_center(t, values, x=0.018)
        mesh.segment(
            (0.0, anchor[1], anchor[2]),
            (0.010, anchor[1], anchor[2]),
            0.0025,
            CAP,
            sides=8,
        )
    top = _staff_center(0.0, values, x=0.018)
    # Rounded source-visible finial, embedded in the tube end.
    mesh.ellipsoid(*top, 0.012, 0.018, 0.020, CAP, sides=12, rings=6)
    _orient_closed(mesh)
    mesh.smooth([CLOTH_FRONT, CLOTH_BACK, STAFF])
    mesh = mesh.transformed(dx=-0.5, dy=-0.5, dz=-32 / 78.383666)
    return (
        mesh,
        "wall-hung RPD cloth flag with a folded finite fabric shell, sampled diagonal wooden staff and rounded cap",
    )
