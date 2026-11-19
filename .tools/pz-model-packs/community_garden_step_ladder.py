"""Source-fitted finite step ladder for Dylan's Garden Stuff."""

import math
import hashlib

from PIL import Image

from model_geometry import Mesh


SOURCE = {
    "DylansGardenStuff01_43": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Step ladder",
            "Facing": "S",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "Material2": "MetalBars",
            "Material3": "MetalScrap",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "sha256": "7875e97c7a932c4b393988b4183476b62dfa0cee6c43369ba7a40b76a6f96791",
        "values": (231, 459, 108, 141, 9, 107, 128, 256),
    },
    "DylansGardenStuff01_44": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Step ladder",
            "Facing": "E",
            "IsMoveAble": "",
            "Material": "MetalScrap",
            "Material2": "MetalBars",
            "Material3": "MetalScrap",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "sha256": "36a6ee38bce3f62a81ac87913763f7b03c740ddf846be682fd7a165d9170f003",
        "values": (0, 723, 108, 141, 2, 108, 128, 256),
    },
}
OWNER = "UnofficialMappersCommunityTilePack"
K = 78.383666
PREFIX = "community_garden_step_ladder_"
MATERIALS = {key: PREFIX + key for key in ("tube", "step", "joint", "foot")}


def _source_swatch(image, name):
    samples = {
        "tube": (37, 20),
        "step": (60, 70),
        "joint": (10, 95),
        "foot": (50, 110),
    }
    rgba = image.getpixel(samples[name])
    if rgba[3] < 128:
        opaque = [pixel for pixel in image.getdata() if pixel[3] > 200]
        if not opaque:
            raise ValueError("Step-ladder art has no opaque finish samples")
        rgba = sorted(opaque, key=lambda pixel: sum(pixel[:3]))[len(opaque) // 2]
    return Image.new("RGBA", (1, 1), (*rgba[:3], 255))


def _source_point(px, py, z, values, mirror_x=False):
    """Invert the 2x tile camera at a chosen physical elevation."""
    if mirror_x:
        px = values[2] - px
    source_x, source_y = px + values[4], py + values[5]
    u = (source_x - 64.0) / 64.0
    v = (source_y - 224.0 + 78.383666 * z) / 32.0
    return ((u + v) * 0.5, (v - u) * 0.5, z)


def _oriented_face(mesh, points, material, expected):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _plate(mesh, corners, z, thickness, values, material, mirror_x=False):
    top = [_source_point(x, y, z, values, mirror_x) for x, y in corners]
    bottom = [(x, y, z - thickness) for x, y, _ in top]
    center = tuple(
        sum(point[i] for point in top + bottom) / (2 * len(top)) for i in range(3)
    )
    _oriented_face(mesh, top, material, (0, 0, 1))
    _oriented_face(mesh, bottom[::-1], material, (0, 0, -1))
    for index in range(len(top)):
        next_index = (index + 1) % len(top)
        face = [bottom[index], bottom[next_index], top[next_index], top[index]]
        face_center = tuple(sum(point[i] for point in face) / 4 for i in range(3))
        outward = tuple(face_center[i] - center[i] for i in range(3))
        _oriented_face(mesh, face, material, outward)


def _tube(mesh, path, values, radius, material, sides=8, mirror_x=False):
    start_face = len(mesh.faces)
    controls = [
        _source_point(point[0] + 0.5, point[1] + 0.5, point[2], values, mirror_x)
        for point in path
    ]
    points = [controls[0]]
    for index in range(len(controls) - 1):
        p0 = controls[max(0, index - 1)]
        p1 = controls[index]
        p2 = controls[index + 1]
        p3 = controls[min(len(controls) - 1, index + 2)]
        for sample in range(1, (2 if len(controls) == 2 else 4)):
            t = sample / (1 if len(controls) == 2 else 3)
            t2, t3 = t * t, t * t * t
            points.append(
                tuple(
                    0.5
                    * (
                        2 * p1[axis]
                        + (-p0[axis] + p2[axis]) * t
                        + (2 * p0[axis] - 5 * p1[axis] + 4 * p2[axis] - p3[axis]) * t2
                        + (-p0[axis] + 3 * p1[axis] - 3 * p2[axis] + p3[axis]) * t3
                    )
                    for axis in range(3)
                )
            )
    directions = []
    for first, second in zip(points, points[1:]):
        delta = tuple(second[i] - first[i] for i in range(3))
        length = math.sqrt(sum(value * value for value in delta))
        if length <= 1e-8:
            raise ValueError("Zero-length source ladder tube section")
        directions.append(tuple(value / length for value in delta))
    tangents = [directions[0]]
    for before, after in zip(directions, directions[1:]):
        tangent = tuple(before[i] + after[i] for i in range(3))
        length = math.sqrt(sum(value * value for value in tangent))
        tangents.append(
            after if length <= 1e-8 else tuple(value / length for value in tangent)
        )
    tangents.append(directions[-1])
    reference = (0.0, 0.0, 1.0) if abs(tangents[0][2]) < 0.9 else (1.0, 0.0, 0.0)
    initial_u = (
        tangents[0][1] * reference[2] - tangents[0][2] * reference[1],
        tangents[0][2] * reference[0] - tangents[0][0] * reference[2],
        tangents[0][0] * reference[1] - tangents[0][1] * reference[0],
    )
    initial_length = math.sqrt(sum(value * value for value in initial_u))
    u_frames = [tuple(value / initial_length for value in initial_u)]
    for tangent in tangents[1:]:
        previous_u = u_frames[-1]
        along = sum(previous_u[i] * tangent[i] for i in range(3))
        transported = tuple(previous_u[i] - tangent[i] * along for i in range(3))
        length = math.sqrt(sum(value * value for value in transported))
        if length <= 1e-8:
            reference = (1.0, 0.0, 0.0) if abs(tangent[0]) < 0.9 else (0.0, 1.0, 0.0)
            transported = (
                tangent[1] * reference[2] - tangent[2] * reference[1],
                tangent[2] * reference[0] - tangent[0] * reference[2],
                tangent[0] * reference[1] - tangent[1] * reference[0],
            )
            length = math.sqrt(sum(value * value for value in transported))
        u_frames.append(tuple(value / length for value in transported))
    rings = []
    for center, tangent, u in zip(points, tangents, u_frames):
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    _oriented_face(mesh, rings[0], material, tuple(-value for value in tangents[0]))
    _oriented_face(mesh, rings[-1], material, tangents[-1])
    for index in range(len(rings) - 1):
        a, b = rings[index], rings[index + 1]
        axis_center = tuple(
            (points[index][k] + points[index + 1][k]) * 0.5 for k in range(3)
        )
        for side in range(sides):
            nxt = (side + 1) % sides
            outward = tuple(
                (a[side][k] + a[nxt][k] + b[nxt][k] + b[side][k]) / 4 - axis_center[k]
                for k in range(3)
            )
            _oriented_face(mesh, [a[side], a[nxt], b[nxt]], material, outward)
            _oriented_face(mesh, [a[side], b[nxt], b[side]], material, outward)
    local = Mesh()
    local.faces = [
        (points, "end" if i < 2 else "side", uv)
        for i, (points, key, uv) in enumerate(mesh.faces[start_face:])
    ]
    local.smooth({"side"})
    mesh.face_normals.update(
        {start_face + i: normals for i, normals in local.face_normals.items()}
    )


def _riser(mesh, points, thickness, material, notch=None, values=None, mirror=False):
    import numpy as np

    p = np.array(points)
    n = np.cross(p[1] - p[0], p[2] - p[0])
    n /= np.linalg.norm(n)
    if notch is None:
        outline = p
        triangles = [(0, 1, 2), (0, 2, 3)]
    else:
        screen = np.array(
            [
                (64 + 64 * (x - y) - values[4], 224 + 32 * (x + y) - K * z - values[5])
                for x, y, z in p
            ]
        )
        if mirror:
            screen[:, 0] = values[2] - screen[:, 0]
        u, v, top, bottom = notch

        def edge(y):
            t = (y - screen[1, 1]) / (screen[2, 1] - screen[1, 1])
            if not 0 < t < 1:
                raise ValueError("Riser clearance outside side edge")
            return screen[1] * (1 - t) + screen[2] * t

        plan = np.array(
            [
                screen[0],
                screen[1],
                edge(top),
                (u, v),
                edge(bottom),
                screen[2],
                screen[3],
            ]
        )
        matrix = np.column_stack((screen[1] - screen[0], screen[3] - screen[0]))
        ab = np.linalg.solve(matrix, (plan - screen[0]).T).T
        outline = np.array(
            [p[0] + a * (p[1] - p[0]) + b * (p[3] - p[0]) for a, b in ab]
        )
        triangles = [(0, 1, 2), (0, 2, 3), (0, 3, 6), (3, 4, 6), (4, 5, 6)]
    front = [tuple(q + n * thickness / 2) for q in outline]
    back = [tuple(q - n * thickness / 2) for q in outline]
    for ids in triangles:
        _oriented_face(mesh, [front[j] for j in ids], material, n)
        _oriented_face(mesh, [back[j] for j in reversed(ids)], material, -n)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        face = [front[i], back[i], back[j], front[j]]
        _oriented_face(mesh, face, material, np.cross(outline[j] - outline[i], n))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "UnofficialMappersCommunityTilePack" or name not in {
        "DylansGardenStuff01_43",
        "DylansGardenStuff01_44",
    }:
        return None
    expected = SOURCE[name]
    if (
        tuple(values) != expected["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["sha256"]
    ):
        raise ValueError("Audited step-ladder packing or source pixels changed")
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != expected["properties"]:
        raise ValueError("Audited step-ladder source properties changed")
    if source_art is None or any(n not in source_art for n in SOURCE):
        raise ValueError("Both original step-ladder source images are required")
    mirror = props["Facing"] == "E"
    prefix = PREFIX + name + "_"

    palette = {key: prefix + key for key in MATERIALS}
    for key, material in palette.items():
        images[material] = _source_swatch(image, key)
    mesh = Mesh()
    tube, step, joint, foot = (palette[k] for k in ("tube", "step", "joint", "foot"))
    paths = [
        [(1.58, 117.5, 0.025), (33.64, 20, 1.12)],
        [(62.5, 28, 1.18), (105.5, 107.5, 0.025)],
        [(42.76, 138.5, 0.025), (64.62, 35, 1.08)],
        [(65, 86.5, 0.025), (46, 38, 0.78)],
        [(6, 105.5, 0.16), (45, 124.5, 0.16)],
    ]
    for j, path in enumerate(paths):
        _tube(
            mesh,
            path,
            values,
            0.009 if j == 4 else 0.015 if j == 5 else 0.018,
            tube,
            8,
            mirror,
        )
    _tube(
        mesh,
        [
            (44, 38, 0.78),
            (36.25, 20, 1.12),
            (32, 9, 1.27),
            (30.75, 4, 1.34),
            (31.5, 2, 1.37),
            (35.5, 3, 1.37),
            (43.5, 7, 1.36),
            (51.5, 11.5, 1.33),
            (55.5, 16, 1.28),
            (59.5, 22.5, 1.22),
            (62.5, 28, 1.18),
        ],
        values,
        0.017,
        tube,
        8,
        mirror,
    )
    landing = [(25.5, 49), (46.5, 38.5), (76.5, 53.5), (55.5, 64)]
    _plate(mesh, landing, 0.78, 0.035, values, step, mirror)
    stairs = []
    for index, z in enumerate((0.61, 0.44, 0.27, 0.10)):
        u = 47 + 8 * index
        v = 53 + 11 * index
        corners = [
            (u - 2 * index, v - index),
            (u + 5 - 2 * index, v - 2.5 - index),
            (u + 33.4, v + 11.7),
            (u + 28.4, v + 14.2),
        ]
        pressed = [
            corners[0],
            corners[1],
            corners[2],
            (u + 30.0, v + 13.4),
            (u + 26.8, v + 13.4),
        ]
        _plate(mesh, pressed, z, 0.012, values, step, mirror)
        stairs.append((z, corners))
    previous = [_source_point(*landing[j], 0.78, values, mirror) for j in (1, 2)]
    clearances = [
        (71.7, 56.5, 54.5, 60.5),
        (79.7, 68.0, 66.5, 70.5),
        (84.7, 79.0, 77.5, 81.5),
        (90.7, 89.0, 88.0, 93.0),
    ]
    for index, (z, corners) in enumerate(stairs):
        lower = [_source_point(*corners[j], z, values, mirror) for j in (0, 3)]
        points = [previous[0], previous[1], lower[1], lower[0]]
        _riser(mesh, points, 0.012, step, clearances[index], values, mirror)
        previous = [_source_point(*corners[j], z, values, mirror) for j in (1, 2)]
    _riser(
        mesh,
        [
            previous[0],
            previous[1],
            (previous[1][0], previous[1][1], 0),
            (previous[0][0], previous[0][1], 0),
        ],
        0.012,
        step,
    )
    for side in (0, 3):
        path = [(*landing[1 if side == 0 else 2], 0.765)]
        path.extend(
            (
                corners[side][0] - (2 if side == 3 else 0),
                corners[side][1] - (1 if side == 3 else 0),
                z - 0.012,
            )
            for z, corners in stairs
        )
        end = (65, 86.5, 0.025) if side == 0 else (105.5, 107.5, 0.025)
        if side == 3:
            first_z, first = stairs[0]
            path = [path[0], (*first[3], first_z - 0.012), path[1], path[-1], end]
        else:
            path = [path[0], path[1], path[-1], end]
        for a, b in zip(path, path[1:]):
            _tube(mesh, [a, b], values, 0.012, tube, 8, mirror)
    import numpy as np

    controls = [
        np.array([_source_point(*point, values, mirror) for point in path])
        for path in paths[:5]
    ]
    for corner in landing:
        p = np.array(_source_point(*corner, 0.76, values, mirror))
        best = None
        for path in controls:
            for a, b in zip(path, path[1:]):
                d = b - a
                t = max(0.0, min(1.0, float((p - a) @ d / (d @ d))))
                q = a + t * d
                candidate = (float(np.linalg.norm(q - p)), q)
                if best is None or candidate[0] < best[0]:
                    best = candidate
        if best[0] > 0.005:
            mesh.segment(tuple(p), tuple(best[1]), 0.014, joint, sides=8)
    for index, (px, py) in enumerate(
        ((1.58, 117.5), (42.76, 138.5), (105.5, 107.5), (65, 86.5))
    ):
        pad = prefix + "foot_" + str(index)
        images[pad] = images[foot].copy()
        x, y, z = _source_point(px + 0.5, py + 0.5, 0.025, values, mirror)
        mesh.box(x - 0.014, x + 0.014, y - 0.014, y + 0.014, 0, 0.025, pad)
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    _finish(
        mesh,
        canvas,
        images,
        set(palette.values()) | {k for ps, k, uv in mesh.faces},
        prefix + "finish_",
    )
    return (
        mesh,
        "Open metal platform ladder with arched handrail, four descending treads, supported landing and folding rails; inferred rear foot and concealed support brackets",
    )


def _finish(mesh, canvas, images, temporary_keys, prefix):
    import numpy as np
    from community_large_plastic_bins import _pixels
    from nearest_pixels import nearest_pixels
    from cathaya_radioactive_barrel import padded, field_uv

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    depth = {}
    owner = {}
    colors = {}
    target = {}
    projected = []
    for fi, (points, material, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        n = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        n /= np.linalg.norm(n)
        visible = n @ camera > 0
        key = prefix + ("observed_" if visible else "inferred_") + material
        if not visible:
            field = images[material]
            out = Image.new("RGBA", field.size)
            out.putdata(
                [
                    tuple(min(255, round(c / 0.8)) for c in pixel[:3]) + (255,)
                    for pixel in field.getdata()
                ]
            )
            images[key] = out
            projected.append((points, key, uv))
            continue
        screen = np.array(
            [(64 + 64 * (x - y), 224 + 32 * (x + y) - K * z) for x, y, z in ps]
        )
        normals = np.array(mesh.face_normals.get(fi, [n] * len(ps)))
        lighting = 0.65 + 0.35 * np.maximum(0, normals @ light)
        zz = ps @ camera
        projected.append((points, key, screen))
        target.setdefault(key, {})
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            for x, y, w in _pixels(screen[ids], 128, 256):
                shade = float(w @ lighting[ids])
                d = float(w @ zz[ids])
                old = target[key].get((x, y))
                if old is None or d > old[0]:
                    target[key][x, y] = (d, shade)
                if d > depth.get((x, y), -float("inf")):
                    depth[x, y] = d
                    owner[x, y] = key
    for xy, key in owner.items():
        pixel = canvas.getpixel(xy)
        if pixel[3] >= 128:
            colors.setdefault(key, {})[xy] = pixel[:3]
    rects = {}
    for key, pixels in target.items():
        points = [q for ps, k, uv in projected if k == key for q in uv]
        left = int(math.floor(min(p[0] for p in points)))
        top = int(math.floor(min(p[1] for p in points)))
        right = int(math.ceil(max(p[0] for p in points)))
        bottom = int(math.ceil(max(p[1] for p in points)))
        w, h = right - left, bottom - top
        rects[key] = (left, top, w, h)
        seeds = colors.get(key, {})
        original = key.split("observed_", 1)[1]
        fallback = tuple(
            min(255, round(c / 0.8)) for c in images[original].getpixel((0, 0))[:3]
        )
        field = Image.new("RGBA", (w, h), fallback + (255,))
        if seeds:
            near = nearest_pixels([(x - left, y - top) for x, y in seeds], w, h)
            for fy in range(h):
                for fx in range(w):
                    x, y = fx + left, fy + top
                    sx, sy = near[fy * w + fx]
                    rgb = seeds[sx + left, sy + top]
                    shade = pixels.get(
                        (x, y), pixels.get((sx + left, sy + top), (0, 0.8))
                    )[1]
                    field.putpixel(
                        (fx, fy),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        images[key] = padded(field)
    faces = []
    for ps, key, coords in projected:
        if key in rects:
            left, top, w, h = rects[key]
            uv = [field_uv((u - left) / w, (v - top) / h, w, h) for u, v in coords]
        else:
            uv = coords
        faces.append((ps, key, uv))
    mesh.faces = faces
    for key in temporary_keys:
        images.pop(key, None)
