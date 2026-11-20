"""Source-fitted, supported wrecked barricade sections for Obstacle7."""

import math
from collections import defaultdict
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_wasteland_{i}" for i in range(16, 22)}
PREFIX = "wasteland_discard_obstacle7_"
K = 78.383666
SHELL_DEPTH = 0.045
SECTION = {f"shisan_wasteland_{i}": (i - 16) % 3 for i in range(16, 22)}
SIGN_CENTER = {
    "shisan_wasteland_16": (96, 218),
    "shisan_wasteland_19": (94, 195),
}
SIGN_PATCH = {
    "shisan_wasteland_16": (86, 203, 108, 232),
    "shisan_wasteland_19": (82, 180, 106, 209),
}


def _canvas(source_art, name):
    values, art = source_art[name]
    result = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    result.alpha_composite(art, (values[4], values[5]))
    return result


def _sampled_patch(canvas, bounds, key, images):
    if key in images:
        return key
    x0, y0, x1, y1 = bounds
    crop = canvas.crop((x0, y0, x1, y1)).convert("RGBA")
    pixels = [p[:3] for p in crop.getdata() if p[3] > 0]
    if not pixels:
        pixels = [p[:3] for p in canvas.getdata() if p[3] > 0]
    mean = tuple(round(sum(p[c] for p in pixels) / len(pixels)) for c in range(3))
    # Keep sampled texture variation while making the board/stone finish opaque.
    rgb = Image.new("RGB", crop.size, mean)
    rgb.paste(crop.convert("RGB"), mask=crop.getchannel("A"))
    images[key] = rgb.convert("RGBA")
    images[key].putalpha(255)
    return key


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _simplify_closed(points, tolerance=0.5):
    if len(points) <= 3:
        return points
    farthest = max(
        (math.dist(points[i], points[j]), i, j)
        for i in range(len(points))
        for j in range(i + 1, len(points))
    )
    _, start, end = farthest
    first, second = points[start : end + 1], points[end:] + points[: start + 1]

    def reduce(path):
        if len(path) <= 2:
            return path
        a, b = path[0], path[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        den = max(math.hypot(dx, dy), 1e-9)
        distances = [
            abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / den
            for p in path[1:-1]
        ]
        if not distances or max(distances) <= tolerance:
            return [a, b]
        mid = distances.index(max(distances)) + 1
        return reduce(path[: mid + 1])[:-1] + reduce(path[mid:])

    return reduce(first)[:-1] + reduce(second)[:-1]


def _loops(canvas):
    alpha = canvas.getchannel("A")
    occupied = {
        (x, y) for y in range(256) for x in range(128) if alpha.getpixel((x, y)) > 0
    }
    edges = set()
    for x, y in occupied:
        if (x, y - 1) not in occupied:
            edges.add(((x, y), (x + 1, y)))
        if (x + 1, y) not in occupied:
            edges.add(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in occupied:
            edges.add(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in occupied:
            edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    loops = []
    while edges:
        start, current = min(edges)
        previous = start
        loop = [start]
        edges.remove((start, current))
        while current != start:
            loop.append(current)
            choices = [p for p in outgoing[current] if (current, p) in edges]
            if not choices:
                raise ValueError("Source alpha contour is open")
            incoming = (current[0] - previous[0], current[1] - previous[1])

            def turn(p):
                out = (p[0] - current[0], p[1] - current[1])
                return (
                    math.atan2(
                        incoming[0] * out[1] - incoming[1] * out[0],
                        incoming[0] * out[0] + incoming[1] * out[1],
                    )
                    % math.tau
                )

            following = max(choices, key=turn)
            edges.remove((current, following))
            previous, current = current, following
        pending = [loop]
        while pending:
            part = pending.pop()
            locations = {}
            split = None
            for i, point in enumerate(part):
                if point in locations:
                    split = (locations[point], i)
                    break
                locations[point] = i
            if split is not None:
                i, j = split
                left, right = part[i:j], part[j:] + part[:i]
                if len(left) >= 3:
                    pending.append(left)
                if len(right) >= 3:
                    pending.append(right)
                continue
            part = _simplify_closed(part)
            if len(part) >= 3 and abs(_area(part)) > 10:
                loops.append(part)
    return loops


def _inside(p, a, b, c, orientation):
    cross = lambda x, y, z: (
        (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])
    )
    return all(
        orientation * cross(x, y, p) >= -1e-8 for x, y in ((a, b), (b, c), (c, a))
    )


def _triangulate(poly):
    orientation = 1 if _area(poly) > 0 else -1
    indices = list(range(len(poly)))
    result = []
    while len(indices) > 3:
        ear = None
        for pos, current in enumerate(indices):
            before, after = indices[pos - 1], indices[(pos + 1) % len(indices)]
            a, b, c = poly[before], poly[current], poly[after]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if orientation * cross <= 1e-8:
                continue
            if any(
                _inside(poly[k], a, b, c, orientation)
                for k in indices
                if k not in (before, current, after)
            ):
                continue
            ear = pos, (before, current, after)
            break
        if ear is None:
            raise ValueError("Source silhouette triangulation failed")
        pos, tri = ear
        result.append(tri)
        indices.pop(pos)
    result.append(tuple(indices))
    return result


def _plane(name, canvas):
    pixels = canvas.load()
    bottom = []
    for y in range(256):
        for x in range(128):
            if pixels[x, y][3] == 0:
                continue
            if name.endswith(("_16", "_17", "_18")):
                bottom.append(y + 1 - x / 2 - 192)
            else:
                bottom.append(y + 1 + (x + 1) / 2 - 256)
    if not bottom:
        raise ValueError("Obstacle source has empty alpha")
    return max(bottom) / 64


def _screen_point(name, plane, u, v, depth=0.0):
    if name.endswith(("_16", "_17", "_18")):
        y = plane + depth
        x = y + (u - 64) / 64
    else:
        x = plane + depth
        y = x + 1 - u / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(u, v):
    return (u / 127, v / 255)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _outward(mesh):
    edges = defaultdict(list)
    for i, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            ka = tuple(round(x, 8) for x in a)
            kb = tuple(round(x, 8) for x in b)
            edges[tuple(sorted((ka, kb)))].append(i)
    if any(len(uses) != 2 for uses in edges.values()):
        raise ValueError(
            f"Nonclosed obstacle geometry: {sum(len(v) != 2 for v in edges.values())} edges"
        )
    adjacent = [set() for _ in mesh.faces]
    for uses in edges.values():
        a, b = uses
        adjacent[a].add(b)
        adjacent[b].add(a)
    unseen = set(range(len(mesh.faces)))
    volumes = []
    while unseen:
        start = unseen.pop()
        todo, part = [start], [start]
        while todo:
            i = todo.pop()
            for j in adjacent[i] & unseen:
                unseen.remove(j)
                todo.append(j)
                part.append(j)
        volume = 0.0
        for i in part:
            ps = mesh.faces[i][0]
            for j in range(1, len(ps) - 1):
                volume += _dot(ps[0], _cross(ps[j], ps[j + 1])) / 6
        if abs(volume) < 1e-9:
            raise ValueError("Obstacle component has negligible volume")
        if volume < 0:
            for i in part:
                ps, key, uv = mesh.faces[i]
                mesh.faces[i] = (ps[::-1], key, uv[::-1])
            volume = -volume
        volumes.append(volume)
    return volumes


def _source_shell(mesh, name, plane, canvas, front, back):
    loops = sorted(_loops(canvas), key=lambda p: abs(_area(p)), reverse=True)
    if not loops:
        raise ValueError("Obstacle alpha did not produce a closed shell")
    for loop in loops:
        front_points = [_screen_point(name, plane, *p) for p in loop]
        axis = 1 if name.endswith(("_16", "_17", "_18")) else 0
        back_points = [
            tuple(point[j] - (SHELL_DEPTH if j == axis else 0) for j in range(3))
            for point in front_points
        ]
        for tri in _triangulate(loop):
            mesh.face(
                [front_points[i] for i in tri], front, [_uv(*loop[i]) for i in tri]
            )
            mesh.face([back_points[i] for i in tri[::-1]], back)
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            mesh.face(
                [front_points[j], front_points[i], back_points[i], back_points[j]], back
            )


def _beam(
    mesh, name, plane, uv_a, uv_b, width, material, depth=-0.035, thickness=0.055
):
    a = list(_screen_point(name, plane, *uv_a))
    b = list(_screen_point(name, plane, *uv_b))
    axis = 1 if name.endswith(("_16", "_17", "_18")) else 0
    a[axis] += depth
    b[axis] += depth
    a, b = tuple(a), tuple(b)
    tangent = tuple(b[i] - a[i] for i in range(3))
    if name.endswith(("_16", "_17", "_18")):
        perp = (-tangent[2], 0, tangent[0])
        axis = 1
    else:
        perp = (0, -tangent[2], tangent[1])
        axis = 0
    length = math.sqrt(_dot(perp, perp))
    if length < 1e-8:
        raise ValueError("Zero-width source beam")
    perp = tuple(c * width / (2 * length) for c in perp)
    front = [
        tuple(p[i] + sign * perp[i] for i in range(3))
        for p, sign in ((a, 1), (b, 1), (b, -1), (a, -1))
    ]
    back = [tuple(p[i] - thickness * (i == axis) for i in range(3)) for p in front]
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mesh.face(front, material, uvs)
    mesh.face(back[::-1], material, uvs[::-1])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            material,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )


def _v_at_z(name, plane, u, z):
    p = _screen_point(name, plane, u, 224, depth=0)
    return 224 + 32 * (p[0] + p[1]) - K * z


def _frame(mesh, name, plane, bbox, top_z, wood, metal, section):
    left, _, right, _ = bbox
    ul, ur = left + 10, right - 10
    um = (ul + ur) / 2
    verticals = (ul + 4, um, ur - 4)
    for u in verticals:
        low = _v_at_z(name, plane, u, 0.06)
        high = _v_at_z(name, plane, u, top_z)
        _beam(
            mesh,
            name,
            plane,
            (u, high),
            (u, low),
            0.075,
            wood,
            depth=-0.04,
            thickness=0.065,
        )
    for z in (0.28, min(0.72, top_z * 0.6), top_z - 0.10):
        if z <= 0.12:
            continue
        v0, v1 = _v_at_z(name, plane, ul + 4, z), _v_at_z(name, plane, ur - 4, z)
        _beam(
            mesh,
            name,
            plane,
            (ul + 4, v0),
            (ur - 4, v1),
            0.065,
            wood,
            depth=-0.04,
            thickness=0.055,
        )
    if section == 0:
        u0, u1 = ul + 5, ur - 3
        _beam(
            mesh,
            name,
            plane,
            (u0, _v_at_z(name, plane, u0, 0.07)),
            (u1, _v_at_z(name, plane, u1, min(0.95, top_z - 0.1))),
            0.055,
            wood,
            depth=-0.035,
            thickness=0.045,
        )
    elif section == 1:
        # The source shows a leaning pallet face; these boards remain separate
        # finite slats with two real cross rails and a rear brace.
        for j in range(5):
            u0 = ul + 8 + j * max(0.1, (ur - ul - 16) / 4)
            u1 = u0 + 10
            z0, z1 = 0.10, min(0.92, top_z - 0.05)
            _beam(
                mesh,
                name,
                plane,
                (u0, _v_at_z(name, plane, u0, z0)),
                (u1, _v_at_z(name, plane, u1, z1)),
                0.085,
                wood,
                depth=-0.028,
                thickness=0.035,
            )
        for z in (0.22, min(0.55, top_z * 0.55), min(0.88, top_z - 0.08)):
            _beam(
                mesh,
                name,
                plane,
                (ul + 8, _v_at_z(name, plane, ul + 8, z)),
                (ur - 8, _v_at_z(name, plane, ur - 8, z)),
                0.06,
                wood,
                depth=-0.022,
                thickness=0.04,
            )
    else:
        # Separate narrow ribs model the corrugated/boarded upright sheet stack.
        for j in range(5):
            u = ul + 8 + j * max(0.1, (ur - ul - 16) / 4)
            z0, z1 = 0.06, min(1.45, top_z)
            mat = metal if j % 2 else wood
            v0, v1 = _v_at_z(name, plane, u, z0), _v_at_z(name, plane, u, z1)
            _beam(
                mesh,
                name,
                plane,
                (u, v1),
                (u, v0),
                0.09,
                mat,
                depth=-0.025,
                thickness=0.025,
            )
    # A rear diagonal leg joins the upright frame to the grounded rubble base.
    u0, u1 = ul + 7, ur - 6
    z0, z1 = 0.04, min(0.92, top_z - 0.08)
    _beam(
        mesh,
        name,
        plane,
        (u0, _v_at_z(name, plane, u0, z0)),
        (u1, _v_at_z(name, plane, u1, z1)),
        0.055,
        wood,
        depth=-0.05,
        thickness=0.055,
    )


def _ground_rubble(mesh, name, plane, bbox, dirt):
    section = name.endswith(("_16", "_17", "_18"))
    u = (bbox[0] + bbox[2]) / 2
    z = 0.085
    v = _v_at_z(name, plane, u, z)
    p = list(_screen_point(name, plane, u, v))
    axis = 1 if section else 0
    p[axis] -= 0.10
    p = tuple(p)
    rx, ry = (0.40, 0.18) if section else (0.18, 0.40)
    mesh.box(
        p[0] - 0.45 * rx,
        p[0] + 0.45 * rx,
        p[1] - 0.45 * ry,
        p[1] + 0.45 * ry,
        0,
        0.044,
        dirt,
    )
    mesh.ellipsoid(p[0], p[1], z, rx, ry, 0.085, dirt, sides=10, rings=4)
    for du, dz, scale in ((-0.28, 0.02, 0.55), (0.24, 0.015, 0.42)):
        q = list(
            _screen_point(
                name, plane, u + du * 64, _v_at_z(name, plane, u + du * 64, dz + 0.035)
            )
        )
        q[axis] -= 0.07
        q = tuple(q)
        mesh.ellipsoid(
            q[0],
            q[1],
            dz + 0.035,
            rx * scale,
            ry * scale,
            0.035,
            dirt,
            sides=8,
            rings=3,
        )


def _sign(mesh, name, plane, center, patch, rim):
    u, v = center
    mid = _screen_point(name, plane, u, v, depth=0.012)
    side_s = name.endswith(("_16", "_17", "_18"))
    rx = rz = 0.105
    ring_front, ring_back = [], []
    sides = 16
    for i in range(sides):
        a = math.tau * i / sides
        if side_s:
            p = (mid[0] + rx * math.cos(a), mid[1], mid[2] + rz * math.sin(a))
        else:
            p = (mid[0], mid[1] + rx * math.cos(a), mid[2] + rz * math.sin(a))
        ring_front.append(p)
        ring_back.append(
            tuple(p[j] - (0.028 if j == (1 if side_s else 0) else 0) for j in range(3))
        )
    center_front, center_back = (
        mid,
        tuple(mid[j] - (0.028 if j == (1 if side_s else 0) else 0) for j in range(3)),
    )
    for i in range(sides):
        j = (i + 1) % sides
        uv0 = (
            0.5 + 0.5 * math.cos(math.tau * i / sides),
            0.5 + 0.5 * math.sin(math.tau * i / sides),
        )
        uv1 = (
            0.5 + 0.5 * math.cos(math.tau * j / sides),
            0.5 + 0.5 * math.sin(math.tau * j / sides),
        )
        mesh.face(
            [center_front, ring_front[i], ring_front[j]], patch, [(0.5, 0.5), uv0, uv1]
        )
        mesh.face(
            [center_back, ring_back[j], ring_back[i]], rim, [(0.5, 0.5), uv1, uv0]
        )
        mesh.face(
            [ring_front[j], ring_front[i], ring_back[i], ring_back[j]],
            rim,
            [uv1, uv0, uv0, uv1],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All six Obstacle7 source views are required")
    facing = props.get("Facing")
    expected = "S" if name.endswith(("_16", "_17", "_18")) else "E"
    if facing != expected:
        raise ValueError(f"Unexpected source-facing metadata for {name}: {facing}")
    canvas = _canvas(source_art, name)
    bbox = canvas.getchannel("A").getbbox()
    plane = _plane(name, canvas)
    front = PREFIX + name + "_front"
    back = _sampled_patch(
        canvas,
        (bbox[0], max(bbox[1], bbox[3] - 70), bbox[2], bbox[3]),
        PREFIX + name + "_back",
        images,
    )
    wood = _sampled_patch(
        canvas,
        (bbox[0], bbox[1], bbox[2], min(bbox[3], bbox[1] + 90)),
        PREFIX + name + "_wood",
        images,
    )
    dirt = _sampled_patch(
        canvas,
        (bbox[0], max(bbox[1], bbox[3] - 45), bbox[2], bbox[3]),
        PREFIX + name + "_dirt",
        images,
    )
    metal = _sampled_patch(
        canvas,
        (bbox[0], bbox[1], bbox[2], min(bbox[3], bbox[1] + 90)),
        PREFIX + name + "_metal",
        images,
    )
    images.setdefault(front, canvas)
    if name in SIGN_PATCH:
        x0, y0, x1, y1 = SIGN_PATCH[name]
        patch = canvas.crop((x0, y0, x1, y1)).convert("RGBA")
        if patch.getchannel("A").getextrema()[1] > 0:
            images[PREFIX + name + "_sign"] = patch
    mesh = Mesh()
    _source_shell(mesh, name, plane, canvas, front, back)
    section = SECTION[name]
    zmax = max(p[2] for ps, key, uv in mesh.faces if key == front for p in ps)
    top = min(1.3 if section != 2 else 1.55, zmax - 0.05)
    _ground_rubble(mesh, name, plane, bbox, dirt)
    _frame(mesh, name, plane, bbox, max(0.4, top), wood, metal, section)
    if name in SIGN_CENTER and PREFIX + name + "_sign" in images:
        _sign(mesh, name, plane, SIGN_CENTER[name], PREFIX + name + "_sign", metal)
    _outward(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5000 triangles: {mesh.triangles()}")
    if min(p[2] for points, _, _ in mesh.faces for p in points) < -0.002:
        raise ValueError(f"{name} has geometry below floor")
    return mesh, (
        f"Source-matched {facing}-facing barricade segment with finite traced "
        f"wood/sheet silhouette, connected frame supports, grounded rubble base, "
        f"and section-specific {'fence' if section == 0 else 'leaning pallet' if section == 1 else 'corrugated sheet'} details"
    )
