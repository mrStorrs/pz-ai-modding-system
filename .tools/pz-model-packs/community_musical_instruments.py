"""Physical banjo models fitted to both audited wall/floor source views."""

from collections import Counter, defaultdict, deque
import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels
from projected_surface_finishes import finish_projected_surfaces

OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "community_musical_instruments_"
K = 78.383666
CAMERA_RAY = (1.0, 1.0, 64.0 / K)
CAMERA = (1.224744871, 1.224744871, 1.0)
CANVAS = (128, 256)
BODY_DEPTH = 0.055
NECK_DEPTH = 0.03
SKIN_DEPTH = 0.008
STRINGS = 4
SPECS = {
    "DylansClutter01_4": {
        "values": (976, 862, 22, 65, 28, 155, 128, 256),
        "attachment": "attachedW",
        "wall_axis": 0,
        "wall_normal": -0.5,
        "hash": "59ec0db060c778400e4788e2addf3c452df363041c92b5cebca642ce3fbc56a8",
    },
    "DylansClutter01_5": {
        "values": (304, 706, 22, 66, 62, 156, 128, 256),
        "attachment": "attachedN",
        "wall_axis": 1,
        "wall_normal": -0.5,
        "hash": "91205016805dcf3e6e18fe867871c03f5fc75c0e45fc8102db7233f728437c3f",
    },
}
PROPERTIES = {
    "DylansClutter01_4": {
        "BlocksPlacement": "",
        "CustomName": "Musical Instrument",
        "IsLow": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "40",
        "attachedW": "",
    },
    "DylansClutter01_5": {
        "BlocksPlacement": "",
        "CustomName": "Musical Instrument",
        "IsLow": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "40",
        "attachedN": "",
    },
}


def _source_hash(values, image):
    return hashlib.sha256(
        json.dumps(list(values)[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _canvas(values, image):
    result = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _source_uv(u, v):
    return ((u - 0.5) / (CANVAS[0] - 1), (v - 0.5) / (CANVAS[1] - 1))


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def _contour(mask, offset_x, offset_y):
    width, height = mask.size
    cells = {
        (x, y) for y in range(height) for x in range(width) if mask.getpixel((x, y))
    }
    if not cells:
        raise ValueError("Instrument section has no source pixels")
    edges = []
    for x, y in cells:
        if (x, y - 1) not in cells:
            edges.append(((x, y), (x + 1, y)))
        if (x + 1, y) not in cells:
            edges.append(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in cells:
            edges.append(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in cells:
            edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    if any(len(options) != 1 for options in outgoing.values()):
        raise ValueError("Instrument silhouette has a diagonal pinch")
    start = min(outgoing, key=lambda p: (p[1], p[0]))
    loop, point = [], start
    while True:
        options = outgoing.get(point)
        if not options:
            raise ValueError("Open instrument silhouette contour")
        following = options.pop()
        if not options:
            del outgoing[point]
        loop.append((point[0] + offset_x, point[1] + offset_y))
        point = following
        if point == start:
            break
        if len(loop) > len(edges):
            raise ValueError("Instrument contour exceeds its boundary count")
    if outgoing:
        raise ValueError("Instrument section has multiple contour loops")
    changed = True
    while changed and len(loop) > 3:
        changed = False
        kept = []
        for index, point in enumerate(loop):
            if (
                abs(_cross(loop[index - 1], point, loop[(index + 1) % len(loop)]))
                <= 1e-9
            ):
                changed = True
            else:
                kept.append(point)
        loop = kept
    if _area(loop) < 0:
        loop.reverse()
    original = loop[:]

    def distance(p, a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(
            0.0,
            min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)),
        )
        return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)

    while len(loop) > 6:
        candidates = []
        for j in range(len(loop)):
            trial = loop[:j] + loop[j + 1 :]
            error = max(
                min(distance(p, a, b) for a, b in zip(trial, trial[1:] + trial[:1]))
                for p in original
            )
            if error <= 0.8:
                candidates.append((error, j, trial))
        if not candidates:
            break
        _, _, loop = min(candidates, key=lambda x: (x[0], x[1]))
    return loop


def _inside(point, a, b, c):
    values = (_cross(a, b, point), _cross(b, c, point), _cross(c, a, point))
    return all(value >= -1e-9 for value in values) or all(
        value <= 1e-9 for value in values
    )


def _triangulate(points):
    outline = list(points)
    if _area(outline) < 0:
        outline.reverse()
    indices = list(range(len(outline)))
    triangles = []
    while len(indices) > 3:
        for i, current in enumerate(indices):
            previous = indices[i - 1]
            following = indices[(i + 1) % len(indices)]
            a, b, c = outline[previous], outline[current], outline[following]
            if _cross(a, b, c) <= 1e-9:
                continue
            if any(
                _inside(outline[index], a, b, c)
                for index in indices
                if index not in (previous, current, following)
            ):
                continue
            triangles.append((previous, current, following))
            del indices[i]
            break
        else:
            raise ValueError("Could not triangulate instrument section")
    triangles.append(tuple(indices))
    return outline, triangles


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _volume(mesh):
    result = 0.0
    for points, _, _ in mesh.faces:
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            result += _dot(a, _normal((0, 0, 0), b, c)) / 6
    return result


def _validate_solid(mesh, label):
    directed = Counter()
    triangles = []
    for points, _, uvs in mesh.faces:
        if len(points) != len(uvs):
            raise ValueError(f"{label} has mismatched UVs")
        for point in points:
            if any(not math.isfinite(value) for value in point):
                raise ValueError(f"{label} has a non-finite vertex")
        for uv in uvs:
            if any(
                not math.isfinite(value) or value < -1e-9 or value > 1 + 1e-9
                for value in uv
            ):
                raise ValueError(f"{label} has UVs outside local texture bounds")
        for a, b in zip(points, points[1:] + points[:1]):
            directed[tuple(round(v, 7) for v in a), tuple(round(v, 7) for v in b)] += 1
        for index in range(1, len(points) - 1):
            tri = (points[0], points[index], points[index + 1])
            if _dot(_normal(*tri), _normal(*tri)) < 1e-18:
                raise ValueError(f"{label} contains a degenerate triangle")
            triangles.append(tuple(sorted(tuple(round(v, 7) for v in p) for p in tri)))
    undirected = Counter(tuple(sorted(edge)) for edge in directed)
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError(f"{label} has open or inconsistently directed edges")
    if len(triangles) != len(set(triangles)):
        raise ValueError(f"{label} has duplicate triangles")
    volume = _volume(mesh)
    if not math.isfinite(volume) or abs(volume) < 1e-10:
        raise ValueError(f"{label} has no finite positive volume")
    if volume < 0:
        mesh.faces = [
            (list(reversed(p)), m, list(reversed(uv))) for p, m, uv in mesh.faces
        ]
        mesh.face_normals = {}
        volume = -volume
    return volume


def _point(spec, params, u, v, depth=0.0):
    z = params["z_top"] + (params["z_bottom"] - params["z_top"]) * (
        (v - params["v_top"]) / (params["v_bottom"] - params["v_top"])
    )
    if spec["wall_axis"] == 0:
        x = (v - 256 + u / 2 + K * z) / 64
        y = x + 1 - u / 64
    else:
        y = (v - 192 - u / 2 + K * z) / 64
        x = y + (u - 64) / 64
    slope = (params["z_bottom"] - params["z_top"]) / (
        params["v_bottom"] - params["v_top"]
    )
    ds = (1 + K * slope) / 64
    normal = _normal((0, 0, 0), (1 / 128, -1 / 128, 0), (ds, ds, slope))
    length = math.sqrt(_dot(normal, normal))
    normal = tuple(c / length for c in normal)
    if _dot(normal, CAMERA) < 0:
        normal = tuple(-c for c in normal)
    return (x - normal[0] * depth, y - normal[1] * depth, z - normal[2] * depth)


def _source_pixel_bounds(canvas, y0):
    alpha = canvas.getchannel("A")
    points = [
        (x, y)
        for y in range(y0, canvas.height)
        for x in range(canvas.width)
        if alpha.getpixel((x, y)) >= 128
    ]
    if not points:
        raise ValueError("No opaque pot pixels in source")
    return (
        min(x for x, _ in points),
        min(y for _, y in points),
        max(x for x, _ in points) + 1,
        max(y for _, y in points) + 1,
    )


def _fit_pose(spec, canvas, values):
    alpha = canvas.getchannel("A")
    opaque = [
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if alpha.getpixel((x, y)) >= 128
    ]
    if not opaque:
        raise ValueError("Instrument source has no opaque pixels")
    v_top = min(y for _, y in opaque)
    body_bounds = _source_pixel_bounds(canvas, values[5] + 38)
    v_bottom = float(body_bounds[3])
    top_x = [x + 0.5 for x, y in opaque if y == v_top]
    u_top = sum(top_x) / len(top_x)
    wall_front = spec["wall_normal"] + NECK_DEPTH + 0.014
    if spec["wall_axis"] == 0:
        z_top = (64 * wall_front - (v_top - 256 + u_top / 2)) / K
    else:
        z_top = (64 * wall_front - (v_top - 192 - u_top / 2)) / K
    z_bottom = BODY_DEPTH * CAMERA_RAY[2]
    pose = {
        "z_top": z_top,
        "z_bottom": z_bottom,
        "v_top": float(v_top),
        "v_bottom": float(v_bottom),
    }
    for _ in range(24):
        front = _point(spec, pose, 64, pose["v_bottom"])
        back = _point(spec, pose, 64, pose["v_bottom"], BODY_DEPTH)
        pose["z_bottom"] = front[2] - back[2]
    # Keep every visible mask point above ground while the last row bears on it.
    for u, v in opaque:
        p = _point(spec, pose, u + 0.5, v + 0.5)
        if p[2] < -1e-7:
            raise ValueError(
                "Source-pose inversion puts a visible banjo point below the floor"
            )
    return pose


def _region_contour(canvas, v0, v1, values):
    mask = Image.new("1", (values[2], v1 - v0))
    alpha = canvas.getchannel("A")
    px = mask.load()
    for y in range(v0, v1):
        for x in range(values[4], values[4] + values[2]):
            px[x - values[4], y - v0] = alpha.getpixel((x, y)) >= 128
    return _contour(mask, values[4], v0)


def _extruded_outline(
    points, params, spec, front_depth, front_key, side_key, back_key, label
):
    outline, triangles = _triangulate(points)
    front = [_point(spec, params, u, v, front_depth) for u, v in outline]
    back_depth = front_depth + (NECK_DEPTH if label == "neck" else BODY_DEPTH)
    back = [_point(spec, params, u, v, back_depth) for u, v in outline]
    mesh = Mesh()
    uv_front = [_source_uv(u, v) for u, v in outline]
    camera = CAMERA
    for a, b, c in triangles:
        face = [front[a], front[b], front[c]]
        uv = [uv_front[a], uv_front[b], uv_front[c]]
        if _dot(_normal(*face), camera) < 0:
            face.reverse()
            uv.reverse()
        mesh.face(face, front_key, uv)
    for a, b, c in triangles:
        mesh.face([back[c], back[b], back[a]], back_key, [(0.5, 0.5)] * 3)
    # Orient the side loop consistently with the outward front cap.
    front_sign = _dot(
        _normal(front[triangles[0][0]], front[triangles[0][1]], front[triangles[0][2]]),
        camera,
    )
    loop = outline if front_sign >= 0 else list(reversed(outline))
    front_loop = front if front_sign >= 0 else list(reversed(front))
    back_loop = back if front_sign >= 0 else list(reversed(back))
    for i in range(len(loop)):
        j = (i + 1) % len(loop)
        mesh.face(
            [front_loop[i], back_loop[i], back_loop[j], front_loop[j]],
            side_key,
            [(0.5, 0.5)] * 4,
        )
    _validate_solid(mesh, label)
    return mesh


def _ellipse(cx, cy, rx, ry, count=48):
    return [
        (
            cx + rx * math.cos(i * math.tau / count),
            cy + ry * math.sin(i * math.tau / count),
        )
        for i in range(count)
    ]


def _pot_shell(spec, pose, values, canvas, front_key, material_prefix):
    x0, y0, x1, y1 = _source_pixel_bounds(canvas, values[5] + 38)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    outer = _region_contour(canvas, values[5] + 38, CANVAS[1], values)
    outer, cap_triangles = _triangulate(outer)
    n = len(outer)
    # The source-painted cap carries its own shadow/skin/rim boundaries; the side is a true rounded pot profile.
    profile = ((0.0, 1.0), (0.012, 0.99), (0.030, 0.98), (BODY_DEPTH, 1.0))
    rings = [
        [
            _point(spec, pose, cx + (u - cx) * scale, cy + (v - cy) * scale, depth)
            for u, v in outer
        ]
        for depth, scale in profile
    ]
    mesh = Mesh()
    for a, b, c in cap_triangles:
        face = [rings[0][a], rings[0][b], rings[0][c]]
        uv = [_source_uv(*outer[i]) for i in (a, b, c)]
        if _dot(_normal(*face), CAMERA) < 0:
            face.reverse()
            uv.reverse()
        mesh.face(face, front_key, uv)
    for layer in range(len(rings) - 1):
        a_ring, b_ring = rings[layer], rings[layer + 1]
        for i in range(n):
            j = (i + 1) % n
            quad = [a_ring[i], b_ring[i], b_ring[j], a_ring[j]]
            mesh.face(
                quad,
                material_prefix + "pot_side",
                [
                    (i / n, layer / 3),
                    ((i + 1) / n, layer / 3),
                    ((i + 1) / n, (layer + 1) / 3),
                    (i / n, (layer + 1) / 3),
                ],
            )
    back_points = rings[-1]
    for a, b, c in cap_triangles:
        mesh.face(
            [back_points[c], back_points[b], back_points[a]],
            material_prefix + "pot_back",
            [(0.5, 0.5)] * 3,
        )
    volume = _validate_solid(mesh, "pot shell")
    pot_z_min = min(point[2] for face, _, _ in mesh.faces for point in face)
    if abs(pot_z_min) > 1e-7:
        raise ValueError(f"Pot shell misses the floor: z-min={pot_z_min:.8f}")

    # A separate closed drumhead sits in the pot's painted inner rim; its fitted source texture is the actual head finish.
    alpha = canvas.getchannel("A")
    bright = [
        (x, y)
        for y in range(values[5] + 40, values[5] + values[3])
        for x in range(values[4], values[4] + values[2])
        if alpha.getpixel((x, y)) >= 128
        and (
            lambda c: c[0] >= 115
            and c[1] >= 105
            and c[2] >= 90
            and max(c[:3]) - min(c[:3]) < 60
        )(canvas.getpixel((x, y)))
    ]
    if not bright:
        raise ValueError("Could not recover the banjo drumhead from its source colors")
    hx0, hy0 = min(x for x, _ in bright), min(y for _, y in bright)
    hx1, hy1 = max(x for x, _ in bright) + 1, max(y for _, y in bright) + 1
    hcx, hcy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
    hrx, hry = (hx1 - hx0) / 2 + 0.15, (hy1 - hy0) / 2 + 0.15
    inner = _ellipse(hcx, hcy, hrx, hry, count=20)
    inner, inner_tris = _triangulate(inner)
    head = Mesh()
    head_front = [_point(spec, pose, u, v, -0.003) for u, v in inner]
    head_back = [_point(spec, pose, u, v, SKIN_DEPTH) for u, v in inner]
    for a, b, c in inner_tris:
        tri = [head_front[a], head_front[b], head_front[c]]
        uv = [_source_uv(*inner[i]) for i in (a, b, c)]
        if _dot(_normal(*tri), CAMERA) < 0:
            tri.reverse()
            uv.reverse()
        head.face(tri, front_key, uv)
        backtri = [head_back[c], head_back[b], head_back[a]]
        head.face(backtri, material_prefix + "head_back", [(0.5, 0.5)] * 3)
    for i in range(len(inner)):
        j = (i + 1) % len(inner)
        quad = [head_front[i], head_back[i], head_back[j], head_front[j]]
        head.face(quad, material_prefix + "head_edge", [(0.5, 0.5)] * 4)
    _validate_solid(head, "drumhead")
    return (
        mesh,
        head,
        {
            "body_center": [cx, cy],
            "body_half_extents": [rx, ry],
            "head_center": [hcx, hcy],
            "head_radii": [hrx, hry],
            "pot_volume": volume,
        },
    )


def _median_rgb(colors, fallback):
    if not colors:
        return fallback
    return tuple(
        sorted(color[i] for color in colors)[len(colors) // 2] for i in range(3)
    )


def _local_materials(name, canvas, values, images):
    wood = []
    metal = []
    for y in range(values[5], values[5] + values[3]):
        for x in range(values[4], values[4] + values[2]):
            r, g, b, a = canvas.getpixel((x, y))
            if a < 128:
                continue
            if r > 105 and g > 85 and b > 65 and r - b > 15:
                wood.append((x, y, (r, g, b)))
            if r - b < 45 and g - b < 45 and r > 70:
                metal.append((r, g, b))
    if not wood:
        raise ValueError("No source wood pixels for instrument side finishes")
    side = Image.new("RGBA", (16, 16))
    edge = side.load()
    for row in range(16):
        # Sample the outer source wood at this vertical band, then repeat a subtle source palette around the rim.
        source_y = values[5] + round(row * max(1, values[3] - 1) / 15)
        row_wood = [rgb for _, y, rgb in wood if abs(y - source_y) <= 4]
        if not row_wood:
            row_wood = [rgb for _, _, rgb in wood]
        for col in range(16):
            rgb = row_wood[(col * len(row_wood)) // 16]
            shade = 1.0
            edge[col, row] = tuple(round(c * shade) for c in rgb) + (255,)
    material_prefix = PREFIX + name + "_"
    images[material_prefix + "pot_side"] = side
    images[material_prefix + "pot_back"] = Image.new(
        "RGBA",
        (8, 8),
        tuple(
            round(c * 0.72)
            for c in sorted(wood, key=lambda p: p[2][0])[len(wood) // 3][2]
        )
        + (255,),
    )
    gray = tuple(
        sorted(metal or wood, key=lambda rgb: sum(rgb) / 3)[len(metal or wood) // 2]
    )
    warm_hardware = _median_rgb(
        [rgb for x, y, rgb in wood if y < values[5] + 14], (132, 92, 46)
    )
    dark_wood = tuple(
        round(channel * 0.62)
        for channel in _median_rgb([rgb for _, _, rgb in wood], (110, 75, 38))
    )
    images[material_prefix + "head_edge"] = Image.new("RGBA", (8, 8), gray + (255,))
    images[material_prefix + "head_back"] = Image.new(
        "RGBA", (8, 8), tuple(round(c * 0.82) for c in gray) + (255,)
    )
    images[material_prefix + "neck_side"] = Image.new(
        "RGBA",
        (8, 8),
        tuple(round(sum(rgb[i] for _, _, rgb in wood) / len(wood)) for i in range(3))
        + (255,),
    )
    images[material_prefix + "neck_back"] = Image.new(
        "RGBA",
        (8, 8),
        tuple(
            round(sum(rgb[i] for _, _, rgb in wood) / len(wood) * 0.78)
            for i in range(3)
        )
        + (255,),
    )
    images[material_prefix + "hardware"] = Image.new(
        "RGBA", (8, 8), warm_hardware + (255,)
    )
    images[material_prefix + "strings"] = Image.new("RGBA", (8, 8), dark_wood + (255,))
    images[material_prefix + "frets"] = Image.new(
        "RGBA", (8, 8), tuple(round(c * 0.82) for c in warm_hardware) + (255,)
    )
    images[material_prefix + "bridge"] = Image.new(
        "RGBA",
        (8, 8),
        tuple(
            round(sum(rgb[i] for _, _, rgb in wood) / len(wood) * 0.6) for i in range(3)
        )
        + (255,),
    )


def _support_pad(spec, pose, values, canvas, hardware_key):
    alpha = canvas.getchannel("A")
    top = pose["v_top"]
    row = int(top)
    xs = [
        x + 0.5
        for x in range(values[4], values[4] + values[2])
        if alpha.getpixel((x, row)) >= 128
    ]
    u = sum(xs) / len(xs)
    # The hidden steel strap joins the headstock to the flagged wall and bears on the neck back.
    uv = [
        (u - 1.5, top + 1.0),
        (u + 1.5, top + 1.0),
        (u + 1.5, top + 5.5),
        (u - 1.5, top + 5.5),
    ]
    front = [_point(spec, pose, a, b, NECK_DEPTH - 0.01) for a, b in uv]
    axis = spec["wall_axis"]
    depth = [p[axis] - spec["wall_normal"] for p in front]
    back = [
        (p[0] - CAMERA_RAY[0] * d, p[1] - CAMERA_RAY[1] * d, p[2] - CAMERA_RAY[2] * d)
        for p, d in zip(front, depth)
    ]
    mesh = Mesh()
    # The closed strap's rear face is exactly on the wall, including the full contact patch.
    mesh.face(front, hardware_key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    mesh.face(list(reversed(back)), hardware_key, [(0, 0), (0, 1), (1, 1), (1, 0)])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[i], back[i], back[j], front[j]], hardware_key, [(0, 0)] * 4)
    _validate_solid(mesh, "wall hanger")
    if any(abs(p[axis] - spec["wall_normal"]) > 1e-7 for p in back):
        raise ValueError("Instrument mounting strap misses its intended wall")
    return mesh, u


def _centerline(canvas, values, v):
    alpha = canvas.getchannel("A")
    local_y = min(values[3] - 1, max(0, int(round(v - values[5] - 0.5))))
    xs = [
        x + values[4] + 0.5
        for x in range(values[2])
        if alpha.getpixel((x + values[4], local_y + values[5])) >= 128
    ]
    if not xs:
        # Interpolate the nearest defined neck cross section around small source holes.
        for delta in range(1, 5):
            for y in (local_y - delta, local_y + delta):
                if not 0 <= y < values[3]:
                    continue
                xs = [
                    x + values[4] + 0.5
                    for x in range(values[2])
                    if alpha.getpixel((x + values[4], y + values[5])) >= 128
                ]
                if xs:
                    return (min(xs) + max(xs)) / 2, max(2.0, max(xs) - min(xs) + 1)
        raise ValueError("Could not recover the source neck centerline")
    return (min(xs) + max(xs)) / 2, max(2.0, max(xs) - min(xs) + 1)


def _hardware(spec, pose, values, canvas, material_prefix):
    result = Mesh()
    # Four taut banjo strings run from the headstock to a small bridge on the drum.
    neck_end = values[5] + 40
    top = values[5] + 5
    bridge_v = values[5] + 52
    for string_index in range(STRINGS):
        start_v = top + string_index * 1.1
        end_v = bridge_v + string_index * 0.25
        center_start, width_start = _centerline(canvas, values, start_v)
        center_end, _ = _centerline(canvas, values, neck_end - 2)
        start_u = center_start + (string_index - 1.5) * min(0.65, width_start / 5)
        end_u = center_end + (string_index - 1.5) * 0.36
        string = Mesh()
        a = _point(spec, pose, start_u, start_v, -0.00235)
        b = _point(spec, pose, end_u, end_v, -0.00235)
        string.segment(a, b, 0.00055, material_prefix + "strings", sides=6)
        _validate_solid(string, f"string {string_index + 1}")
        result.faces.extend(string.faces)

    # Raised fret bars cross the shaped fingerboard at the subtle painted positions.
    for index, v in enumerate(
        (
            values[5] + 17,
            values[5] + 21,
            values[5] + 25,
            values[5] + 29,
            values[5] + 33,
            values[5] + 37,
        )
    ):
        center, width = _centerline(canvas, values, v)
        half = min(width * 0.38, 1.7)
        fret = Mesh()
        fret.segment(
            _point(spec, pose, center - half, v, -0.00235),
            _point(spec, pose, center + half, v, -0.00235),
            0.00085,
            material_prefix + "frets",
            sides=6,
        )
        _validate_solid(fret, f"fret {index + 1}")
        result.faces.extend(fret.faces)

    # Paired geared tuners project from the broadened source headstock; their bases meet its wood shell.
    for v, side in ((values[5] + 3.5, -1), (values[5] + 9.5, 1)):
        center, width = _centerline(canvas, values, v)
        edge_u = center + side * min(width * 0.45, 2.1)
        peg = Mesh()
        a = _point(spec, pose, edge_u, v, -0.0025)
        b = _point(spec, pose, edge_u + side * 0.65, v - 0.2, -0.008)
        peg.segment(a, b, 0.0018, material_prefix + "hardware", sides=8)
        # A small flattened tuning key makes the headstock fittings visible from its source facing.
        key = Mesh()
        key.segment(
            b,
            _point(spec, pose, edge_u + side * 1.45, v - 0.2, -0.008),
            0.0013,
            material_prefix + "hardware",
            sides=8,
        )
        _validate_solid(peg, "tuner shaft")
        _validate_solid(key, "tuner key")
        result.faces.extend(peg.faces)
        result.faces.extend(key.faces)

    # The dark bridge is centered over the source's small body mark and physically holds string ends.
    body_center, _ = _centerline(canvas, values, bridge_v)
    bridge = Mesh()
    center = _point(spec, pose, body_center, bridge_v, -0.010)
    a = _point(spec, pose, body_center - 1.5, bridge_v, -0.0025)
    b = _point(spec, pose, body_center + 1.5, bridge_v, -0.0025)
    bridge.segment(a, b, 0.0022, material_prefix + "bridge", sides=6)
    _validate_solid(bridge, "bridge")
    result.faces.extend(bridge.faces)
    return result, {
        "fret_count": 6,
        "string_count": STRINGS,
        "tuner_pairs": 2,
        "bridge_uv": [body_center, bridge_v],
    }


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPERTIES[name] or tuple(values) != spec["values"]:
        raise ValueError(f"Unexpected source metadata or packing for {name}")
    if _source_hash(values, image) != spec["hash"]:
        raise ValueError(f"Approved source pixels changed for {name}")
    if source_art is None or name not in source_art:
        raise ValueError("Complete approved musical-instrument source art is required")
    if (
        source_art[name][0] != values
        or source_art[name][1].tobytes() != image.tobytes()
    ):
        raise ValueError("Passed instrument source differs from the audit")

    canvas = _canvas(values, image)
    art_key = PREFIX + name + "_source"
    material_prefix = PREFIX + name + "_"
    images.setdefault(art_key, canvas.copy())
    _local_materials(name, canvas, values, images)
    pose = _fit_pose(spec, canvas, values)
    pot, head, body_data = _pot_shell(
        spec, pose, values, canvas, art_key, material_prefix
    )
    neck_outline = _region_contour(canvas, values[5], values[5] + 43, values)
    neck = _extruded_outline(
        neck_outline,
        pose,
        spec,
        -0.002,
        art_key,
        material_prefix + "neck_side",
        material_prefix + "neck_back",
        "neck",
    )
    support, support_u = _support_pad(
        spec, pose, values, canvas, material_prefix + "hardware"
    )
    hardware, _ = _hardware(spec, pose, values, canvas, material_prefix)
    mesh = Mesh()
    # The drum, membrane, and tapered neck are separate closed, physically joined instrument parts.
    for part in (pot, head, neck, support, hardware):
        mesh.faces.extend(part.faces)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds the 5000-triangle budget")
    if not math.isfinite(_volume(mesh)) or _volume(mesh) <= 0:
        raise ValueError("Complete banjo assembly has non-positive volume")
    axis = spec["wall_axis"]
    all_points = [point for face, _, _ in mesh.faces for point in face]
    wall_values = [point[axis] for point in all_points]
    if not any(abs(value - spec["wall_normal"]) < 1e-7 for value in wall_values):
        raise ValueError("No serialized geometry contacts the intended wall plane")
    if min(point[2] for point in all_points) < -1e-6:
        raise ValueError("Banjo geometry falls below the floor")
    if not any(abs(point[2]) < 1e-7 for point in all_points):
        raise ValueError("Banjo pot has no serialized floor contact")
    field = image.copy()
    seeds = [
        (x, y)
        for y in range(field.height)
        for x in range(field.width)
        if field.getpixel((x, y))[3] >= 128
    ]
    near = nearest_pixels(seeds, field.width, field.height)
    for y in range(field.height):
        for x in range(field.width):
            sx, sy = near[y * field.width + x]
            field.putpixel((x, y), image.getpixel((sx, sy))[:3] + (255,))
    images[art_key] = field
    finish_projected_surfaces(
        mesh,
        art_key,
        {art_key},
        values,
        images,
        texture_prefix=material_prefix + "finish_",
        hidden_is_albedo=True,
    )
    canonical = {}
    aliases = {}
    for material in sorted({key for points, key, uv in mesh.faces}):
        im = images[material]
        signature = (im.mode, im.size, im.tobytes())
        aliases[material] = canonical.setdefault(signature, material)
    mesh.faces = [
        (points, aliases[material], uv) for points, material, uv in mesh.faces
    ]
    used = {material for points, material, uv in mesh.faces}
    for key in list(images):
        if key.startswith(material_prefix) and key not in used:
            images.pop(key)
    return mesh, (
        f"Source-finished leaning banjo: rounded source-contoured {body_data['body_half_extents'][0] * 2:.1f}×{body_data['body_half_extents'][1] * 2:.1f}px pot shell, "
        f"separate drumhead, tapered source-contoured neck/headstock, paired tuner hardware, six raised frets, four strings, bridge, "
        f"hidden wall hanger at U={support_u:.2f}, and actual pot-floor contact; "
        f"{mesh.triangles()} triangles"
    )
