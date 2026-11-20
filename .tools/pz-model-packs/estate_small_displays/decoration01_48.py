"""Source-reconstructed porcelain tea service on a wood tray for Estate 39."""

import hashlib
import math
from collections import deque

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_decoration01_48": "E",
    "robin_decoration01_49": "S",
    "robin_decoration01_50": "W",
    "robin_decoration01_51": "N",
}
TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}
TEA_TURNS = {"S": 0, "E": 180, "N": 180, "W": 0}
HASHES = {
    "robin_decoration01_48": "f17b94814eaeeea21de08513e03834f1af40b66d96663b866ee16499e300b347",
    "robin_decoration01_49": "f42829dac6229890938c49b299d6498a170c325b449a412f078dcb9eeb7ad47a",
    "robin_decoration01_50": "7ac68b069eca3abacb0494a4460e55067ee34d0ddc49310fbdd1cbc77ff40414",
    "robin_decoration01_51": "edbbe1fc18b972679866fbce270f34a22b099537c9c337ecbbd0ed948f05a10e",
}
BASE_Z = 34 / 96 * math.sqrt(6)
TRAY_W = 0.78
TRAY_D = 0.42
TRAY_T = 0.038
RIM_H = 0.024
RIM_T = 0.027
CHAMFER = 0.026
POT_X, POT_Y = 0.0, -0.15
CUP_CENTERS = ((-0.31, 0.10), (0.0, 0.10), (0.31, 0.10))
POT_BODY_H = 0.26
POT_BODY_PROFILE = (
    (0.000, 0.085),
    (0.012, 0.108),
    (0.045, 0.137),
    (0.082, 0.151),
    (0.112, 0.140),
    (0.135, 0.111),
    (0.148, 0.096),
)
PORCELAIN_FALLBACK = (218, 211, 193)
WOOD_FALLBACK = (139, 94, 52)
BLUE_FALLBACK = (45, 88, 164)
PREFIX = "estate_md_wtp_"
_SOURCE_CACHE = {}


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _rotate(point, degrees):
    x, y, z = point
    angle = math.radians(degrees)
    c, s = round(math.cos(angle)), round(math.sin(angle))
    return x * c - y * s, x * s + y * c, z


def _canvas(values, crop):
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return full


def _sources(source_art):
    key = tuple(
        (
            name,
            tuple(source_art[name][0]),
            hashlib.sha256(source_art[name][1].tobytes()).hexdigest(),
        )
        for name in sorted(NAMES)
    )
    if key in _SOURCE_CACHE:
        return _SOURCE_CACHE[key]
    result = {}
    for name, facing in NAMES.items():
        values, crop = source_art[name]
        full = _canvas(values, crop)
        if hashlib.sha256(full.tobytes()).hexdigest() != HASHES[name]:
            raise ValueError(f"Approved full-canvas pixels changed for {name}")
        result[name] = {
            "facing": facing,
            "values": values,
            "canvas": full,
            "anchor": (0.0, 0.0),
        }
    _SOURCE_CACHE[key] = result
    return result


def _source_anchor(mesh, source):
    points = [point for face, _, _ in mesh.faces for point in face]
    turn = TURNS[source["facing"]]
    projected = [_project(_rotate(point, turn)) for point in points]
    bounds = (
        source["canvas"]
        .getchannel("A")
        .point(lambda a: 255 if a >= 128 else 0)
        .getbbox()
    )
    du = (
        bounds[0]
        + bounds[2]
        - min(p[0] for p in projected)
        - max(p[0] for p in projected)
    ) / 2
    dv = (
        bounds[1]
        + bounds[3]
        - min(p[1] for p in projected)
        - max(p[1] for p in projected)
    ) / 2
    a, b = du / 64, dv / 32
    source["anchor"] = ((a + b) / 2, (b - a) / 2)


def _source_sample(source, point, turn=None):
    facing = source["facing"]
    turn = TURNS[facing] if turn is None else turn
    dx, dy = source["anchor"]
    p = _rotate(point, turn)
    u, v = _project((p[0] + dx, p[1] + dy, p[2]))
    x, y = int(math.floor(u)), int(math.floor(v))
    canvas = source["canvas"]
    if 0 <= x < canvas.width and 0 <= y < canvas.height:
        sample = canvas.getpixel((x, y))
        if sample[3] >= 64:
            return sample
    return None


def _is_wood(sample):
    r, g, b = sample[:3]
    return r > g * 1.08 and g > b * 1.03 and r - b > 30


def _is_porcelain(sample):
    r, g, b = sample[:3]
    blue = b > r * 1.12 and b > g * 1.04
    pale = min(r, g, b) > 118 and r - b < 110 and g - b < 90
    return blue or pale


def _is_tea(sample):
    r, g, b = sample[:3]
    return g > b * 1.02 and r > b * 1.05 and min(r, g, b) > 110 and r - b < 90


def _face_normal_ok(normal, facing, turn=None):
    q = _rotate(normal, TURNS[facing] if turn is None else turn)
    return q[2] > 0.08 or q[0] * 0.6123724357 + q[1] * 0.6123724357 > 0.005


def _nearest_fill(image, valid, fallback):
    width, height = image.size
    pixels = image.load()
    todo = deque()
    seen = bytearray(width * height)
    for y in range(height):
        for x in range(width):
            if valid(x, y):
                todo.append((x, y))
                seen[y * width + x] = 1
    if not todo:
        return Image.new("RGBA", image.size, fallback + (255,))
    while todo:
        x, y = todo.popleft()
        color = pixels[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height:
                index = ny * width + nx
                if not seen[index]:
                    pixels[nx, ny] = color
                    seen[index] = 1
                    todo.append((nx, ny))
    return image


def _projected_texture(
    images,
    key,
    size,
    point_at_uv,
    normal_at_uv,
    sources,
    preferred_name,
    category,
    fallback,
    source_turns=None,
    fill_missing=True,
):
    if key in images:
        return key
    texture = Image.new("RGBA", size, fallback + (255,))
    pixels = texture.load()
    valid = bytearray(size[0] * size[1])
    for py in range(size[1]):
        for px in range(size[0]):
            u, v = (px + 0.5) / size[0], (py + 0.5) / size[1]
            point = point_at_uv(u, v)
            normal = normal_at_uv(u, v)
            candidates = []
            for candidate_name, source in sources.items():
                turn = (source_turns or {}).get(candidate_name)
                if normal is not None and not _face_normal_ok(
                    normal, source["facing"], turn
                ):
                    continue
                sample = _source_sample(source, point, turn)
                if sample is not None and category(sample):
                    candidates.append(
                        (
                            candidate_name == preferred_name,
                            sample[3],
                            candidate_name,
                            sample,
                        )
                    )
            if candidates:
                _, _, _, sample = max(
                    candidates,
                    key=lambda item: (item[0], item[1], item[2]),
                )
                pixels[px, py] = sample[:3] + (255,)
                valid[py * size[0] + px] = 1
    if fill_missing:
        _nearest_fill(texture, lambda x, y: bool(valid[y * size[0] + x]), fallback)
    images[key] = texture
    return key


def _uniform(images, key, rgb, size=(8, 8)):
    if key not in images:
        images[key] = Image.new("RGBA", size, rgb + (255,))
    return key


def _polygon_loop(w, d, chamfer, inset=0.0):
    x, y = w / 2 - inset, d / 2 - inset
    c = min(chamfer, x * 0.35, y * 0.35)
    return [
        (-x + c, -y),
        (x - c, -y),
        (x, -y + c),
        (x, y - c),
        (x - c, y),
        (-x + c, y),
        (-x, y - c),
        (-x, -y + c),
    ]


def _loop_uv(point, w, d):
    return (point[0] / w + 0.5, point[1] / d + 0.5)


def _tray(mesh, keys):
    z0 = BASE_Z
    zfloor = BASE_Z + TRAY_T
    zrim = zfloor + RIM_H
    outer = _polygon_loop(TRAY_W, TRAY_D, CHAMFER)
    inner = _polygon_loop(TRAY_W, TRAY_D, CHAMFER, RIM_T)
    rows = [
        [(x, y, z0) for x, y in outer],
        [(x, y, zrim) for x, y in outer],
        [(x, y, zrim) for x, y in inner],
        [(x, y, zfloor) for x, y in inner],
    ]
    mesh.face(
        rows[0][::-1],
        keys["tray_bottom"],
        [_loop_uv(p, TRAY_W, TRAY_D) for p in rows[0][::-1]],
    )
    for i in range(8):
        j = (i + 1) % 8
        mesh.face(
            [rows[0][i], rows[0][j], rows[1][j], rows[1][i]],
            keys["tray_side"],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [rows[1][i], rows[1][j], rows[2][j], rows[2][i]],
            keys["tray_rim"],
            [
                _loop_uv(p, TRAY_W, TRAY_D)
                for p in (rows[1][i], rows[1][j], rows[2][j], rows[2][i])
            ],
        )
        mesh.face(
            [rows[2][i], rows[2][j], rows[3][j], rows[3][i]],
            keys["tray_inner"],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    mesh.face(
        rows[3],
        keys["tray_top"],
        [_loop_uv(p, TRAY_W - 2 * RIM_T, TRAY_D - 2 * RIM_T) for p in rows[3]],
    )


def _lathe(
    mesh,
    cx,
    cy,
    profile,
    sides,
    material,
    texture_uv=None,
    cap_material=None,
    interval_material=None,
):
    rows = []
    for zi, radius in profile:
        rows.append(
            [
                (
                    cx + radius * math.cos(i * math.tau / sides),
                    cy + radius * math.sin(i * math.tau / sides),
                    zi,
                )
                for i in range(sides)
            ]
        )
    mesh.face(
        list(reversed(rows[0])),
        cap_material or material,
        [
            (
                0.5 + 0.48 * (p[0] - cx) / max(1e-6, profile[0][1]),
                0.5 + 0.48 * (p[1] - cy) / max(1e-6, profile[0][1]),
            )
            for p in rows[0][::-1]
        ],
    )
    for row_i, (lower, upper) in enumerate(zip(rows, rows[1:])):
        key = interval_material(row_i) if interval_material else material
        low_z, low_r = profile[row_i]
        high_z, high_r = profile[row_i + 1]
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            if texture_uv:
                v0, v1 = texture_uv(low_z), texture_uv(high_z)
            else:
                v0, v1 = 0.0, 1.0
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]],
                key,
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
            )
    mesh.face(
        rows[-1],
        cap_material or material,
        [
            (
                0.5 + 0.48 * (p[0] - cx) / max(1e-6, profile[-1][1]),
                0.5 + 0.48 * (p[1] - cy) / max(1e-6, profile[-1][1]),
            )
            for p in rows[-1]
        ],
    )
    return rows


def _teapot_body(mesh, keys):
    z = BASE_Z + TRAY_T
    profile_scale = POT_BODY_H / POT_BODY_PROFILE[-1][0]
    profile = [(z + h * profile_scale, r) for h, r in POT_BODY_PROFILE]
    body_h = POT_BODY_H
    _lathe(
        mesh,
        POT_X,
        POT_Y,
        profile,
        14,
        keys["pot_body"],
        lambda zz: (zz - z) / body_h,
        keys["pot_cap"],
    )


def _cup(mesh, keys, x, y, ordinal):
    z = BASE_Z + TRAY_T - 0.003
    h = 0.118
    cup_body = keys[f"cup_body{ordinal}"]
    cup_rim = keys[f"cup_rim{ordinal}"]
    cup_inner = keys[f"cup_inner{ordinal}"]
    cup_floor = keys[f"cup_inner_floor{ordinal}"]
    tea_material = keys[f"tea{ordinal}"]
    outer = [
        (z, 0.050),
        (z + 0.012, 0.061),
        (z + 0.065, 0.071),
        (z + 0.102, 0.078),
        (z + h, 0.078),
        (z + h + 0.006, 0.076),
    ]
    inner_top = z + h + 0.006
    # Outer vessel, rolled lip, and inner wall form one closed hollow shell.
    rows = []
    for zz, rr in outer:
        rows.append(
            [
                (
                    x + rr * math.cos(i * math.tau / 10),
                    y + rr * math.sin(i * math.tau / 10),
                    zz,
                )
                for i in range(10)
            ]
        )
    inner_profile = [(inner_top, 0.061), (z + 0.105, 0.059), (z + 0.039, 0.047)]
    for zz, rr in inner_profile:
        rows.append(
            [
                (
                    x + rr * math.cos(i * math.tau / 10),
                    y + rr * math.sin(i * math.tau / 10),
                    zz,
                )
                for i in range(10)
            ]
        )
    low_uv = lambda zz: max(0.0, min(1.0, (zz - z) / h))
    mesh.face(
        list(reversed(rows[0])),
        cup_floor,
        [
            (0.5 + 0.48 * (p[0] - x) / 0.05, 0.5 + 0.48 * (p[1] - y) / 0.05)
            for p in rows[0][::-1]
        ],
    )
    for row_i, (lower, upper) in enumerate(zip(rows, rows[1:])):
        for i in range(10):
            j = (i + 1) % 10
            if row_i < len(outer) - 1:
                key = cup_body
                v0, v1 = low_uv(outer[row_i][0]), low_uv(outer[row_i + 1][0])
                uv = [
                    (i / 10, v0),
                    ((i + 1) / 10, v0),
                    ((i + 1) / 10, v1),
                    (i / 10, v1),
                ]
            elif row_i == len(outer) - 1:
                key = cup_rim
                uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            else:
                key = cup_inner
                uv = [
                    (i / 10, low_uv(upper[i][2])),
                    ((i + 1) / 10, low_uv(upper[j][2])),
                    ((i + 1) / 10, low_uv(lower[j][2])),
                    (i / 10, low_uv(lower[i][2])),
                ]
            mesh.face([lower[i], lower[j], upper[j], upper[i]], key, uv)
    mesh.face(
        rows[-1],
        cup_floor,
        [
            (0.5 + 0.48 * (p[0] - x) / 0.047, 0.5 + 0.48 * (p[1] - y) / 0.047)
            for p in rows[-1]
        ],
    )
    # Pale tea is a finite, closed shallow volume seated on the cup's interior floor.
    tea_z0, tea_z1, tea_r = z + 0.036, z + 0.097, 0.045
    _lathe(
        mesh,
        x,
        y,
        [(tea_z0, tea_r), (tea_z1, tea_r)],
        10,
        tea_material,
        cap_material=tea_material,
    )


def _tube_frame(path, closed=True):
    tangents = []
    for i, p in enumerate(path):
        before = path[(i - 1) % len(path)] if closed or i else path[i]
        after = path[(i + 1) % len(path)] if closed or i < len(path) - 1 else path[i]
        tangent = tuple(after[j] - before[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in tangent))
        tangents.append(tuple(v / length for v in tangent))
    frames = []
    for tangent in tangents:
        ref = (0, 1, 0) if abs(tangent[1]) < 0.9 else (1, 0, 0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        length = math.sqrt(sum(v * v for v in u))
        u = tuple(v / length for v in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        frames.append((u, v))
    return frames


def _loop_handle(mesh, keys):
    z0 = BASE_Z + TRAY_T
    body_cz = z0 + POT_BODY_H * 0.5
    cx = POT_X - 0.189
    path = [
        (
            cx + 0.098 * math.cos(i * math.tau / 14),
            POT_Y,
            body_cz + 0.085 * math.sin(i * math.tau / 14),
        )
        for i in range(14)
    ]
    frames = _tube_frame(path)
    rows = []
    for center, (u, v) in zip(path, frames):
        rows.append(
            [
                tuple(
                    center[k]
                    + 0.018
                    * (
                        u[k] * math.cos(j * math.tau / 6)
                        + v[k] * math.sin(j * math.tau / 6)
                    )
                    for k in range(3)
                )
                for j in range(6)
            ]
        )
    for i in range(len(rows)):
        i2 = (i + 1) % len(rows)
        for j in range(6):
            j2 = (j + 1) % 6
            mesh.face(
                [rows[i][j], rows[i][j2], rows[i2][j2], rows[i2][j]],
                keys["handle"],
                [
                    (j / 6, i / len(rows)),
                    ((j + 1) / 6, i / len(rows)),
                    ((j + 1) / 6, (i + 1) / len(rows)),
                    (j / 6, (i + 1) / len(rows)),
                ],
            )


def _spout(mesh, keys):
    z = BASE_Z + TRAY_T
    profile_scale = POT_BODY_H / POT_BODY_PROFILE[-1][0]
    path = [
        (POT_X + 0.104, POT_Y, z + 0.084 * profile_scale),
        (POT_X + 0.155, POT_Y, z + 0.105 * profile_scale),
        (POT_X + 0.207, POT_Y, z + 0.141 * profile_scale),
        (POT_X + 0.254, POT_Y, z + 0.171 * profile_scale),
    ]
    outer_r = (0.061, 0.052, 0.039, 0.026)
    inner_r = tuple(r - 0.014 for r in outer_r)
    frames = _tube_frame(path, closed=False)
    outer, inner = [], []
    for center, (u, v), ro, ri in zip(path, frames, outer_r, inner_r):
        outer.append(
            [
                tuple(
                    center[k]
                    + ro
                    * (
                        u[k] * math.cos(j * math.tau / 8)
                        + v[k] * math.sin(j * math.tau / 8)
                    )
                    for k in range(3)
                )
                for j in range(8)
            ]
        )
        inner.append(
            [
                tuple(
                    center[k]
                    + ri
                    * (
                        u[k] * math.cos(j * math.tau / 8)
                        + v[k] * math.sin(j * math.tau / 8)
                    )
                    for k in range(3)
                )
                for j in range(8)
            ]
        )
    for i in range(len(path) - 1):
        for j in range(8):
            k = (j + 1) % 8
            mesh.face(
                [outer[i][j], outer[i][k], outer[i + 1][k], outer[i + 1][j]],
                keys["spout"],
                [
                    (j / 8, i / 3),
                    ((j + 1) / 8, i / 3),
                    ((j + 1) / 8, (i + 1) / 3),
                    (j / 8, (i + 1) / 3),
                ],
            )
            mesh.face(
                [inner[i + 1][j], inner[i + 1][k], inner[i][k], inner[i][j]],
                keys["spout_inner"],
                [
                    (j / 8, (i + 1) / 3),
                    ((j + 1) / 8, (i + 1) / 3),
                    ((j + 1) / 8, i / 3),
                    (j / 8, i / 3),
                ],
            )
    for j in range(8):
        k = (j + 1) % 8
        mesh.face(
            [outer[-1][j], outer[-1][k], inner[-1][k], inner[-1][j]],
            keys["spout_rim"],
            [(j / 8, 0), ((j + 1) / 8, 0), ((j + 1) / 8, 1), (j / 8, 1)],
        )
        mesh.face(
            [outer[0][k], outer[0][j], inner[0][j], inner[0][k]],
            keys["spout_root"],
            [(j / 8, 0), ((j + 1) / 8, 0), ((j + 1) / 8, 1), (j / 8, 1)],
        )


def _lid(mesh, keys):
    z = BASE_Z + TRAY_T + POT_BODY_H
    profile = [
        (z - 0.006, 0.100),
        (z + 0.010, 0.112),
        (z + 0.020, 0.103),
        (z + 0.031, 0.084),
        (z + 0.044, 0.061),
        (z + 0.050, 0.044),
    ]
    materials = (
        keys["lid_white"],
        keys["lid_blue"],
        keys["lid_white"],
        keys["lid_blue"],
        keys["lid_white"],
    )
    _lathe(
        mesh,
        POT_X,
        POT_Y,
        profile,
        14,
        keys["lid_white"],
        cap_material=keys["lid_white"],
        interval_material=lambda i: materials[i],
    )
    knob_z = z + 0.047
    _lathe(
        mesh,
        POT_X,
        POT_Y,
        [
            (knob_z, 0.026),
            (knob_z + 0.009, 0.024),
            (knob_z + 0.020, 0.014),
            (knob_z + 0.026, 0.010),
        ],
        12,
        keys["knob"],
        cap_material=keys["knob"],
    )


def _orient_components(mesh):
    edges = {}
    for i, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            key = tuple(sorted((tuple(a), tuple(b))))
            edges.setdefault(key, []).append((i, tuple(a), tuple(b)))
    adjacency = [set() for _ in mesh.faces]
    for occurrences in edges.values():
        if len(occurrences) != 2:
            continue
        a, b = occurrences
        adjacency[a[0]].add((b[0], a[1:] == b[1:]))
        adjacency[b[0]].add((a[0], a[1:] == b[1:]))
    unseen = set(range(len(mesh.faces)))
    while unseen:
        root = min(unseen)
        flips = {root: False}
        todo = [root]
        while todo:
            index = todo.pop()
            unseen.discard(index)
            for other, same_direction in adjacency[index]:
                expected = flips[index] ^ same_direction
                if other not in flips:
                    flips[other] = expected
                    todo.append(other)
        for index, flip in flips.items():
            if flip:
                points, material, uv = mesh.faces[index]
                mesh.faces[index] = (points[::-1], material, uv[::-1])
        volume = 0.0
        for index in flips:
            points, _, _ = mesh.faces[index]
            for j in range(1, len(points) - 1):
                a, b, c = points[0], points[j], points[j + 1]
                cross = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[k] * cross[k] for k in range(3)) / 6
        if volume < 0:
            for index in flips:
                points, material, uv = mesh.faces[index]
                mesh.faces[index] = (points[::-1], material, uv[::-1])


def _make_keys(name):
    return {
        key: PREFIX + name + "_" + key
        for key in (
            "tray_bottom",
            "tray_side",
            "tray_rim",
            "tray_inner",
            "tray_top",
            "pot_body",
            "pot_cap",
            "handle",
            "spout",
            "spout_inner",
            "spout_rim",
            "spout_root",
            "lid_white",
            "lid_blue",
            "knob",
            "cup_body0",
            "cup_rim0",
            "cup_inner0",
            "cup_inner_floor0",
            "tea0",
            "cup_body1",
            "cup_rim1",
            "cup_inner1",
            "cup_inner_floor1",
            "tea1",
            "cup_body2",
            "cup_rim2",
            "cup_inner2",
            "cup_inner_floor2",
            "tea2",
        )
    }


def _paint_textures(images, name, keys, sources):
    zfloor = BASE_Z + TRAY_T
    zrim = zfloor + RIM_H

    def tray_point(u, v):
        return (
            (u - 0.5) * (TRAY_W - 2 * RIM_T),
            (v - 0.5) * (TRAY_D - 2 * RIM_T),
            zfloor,
        )

    _projected_texture(
        images,
        keys["tray_top"],
        (128, 64),
        tray_point,
        lambda u, v: (0, 0, 1),
        sources,
        name,
        _is_wood,
        WOOD_FALLBACK,
    )

    def tray_rim_point(u, v):
        return ((u - 0.5) * TRAY_W, (v - 0.5) * TRAY_D, zrim)

    _projected_texture(
        images,
        keys["tray_rim"],
        (96, 48),
        tray_rim_point,
        lambda u, v: (0, 0, 1),
        sources,
        name,
        _is_wood,
        WOOD_FALLBACK,
    )

    def tray_side_point(u, v):
        return ((u - 0.5) * TRAY_W, -TRAY_D / 2, zfloor + v * RIM_H)

    _projected_texture(
        images,
        keys["tray_side"],
        (96, 16),
        tray_side_point,
        lambda u, v: (0, -1, 0),
        sources,
        name,
        _is_wood,
        (92, 57, 31),
    )
    _uniform(images, keys["tray_inner"], (105, 68, 37))
    _uniform(images, keys["tray_bottom"], (68, 46, 27))
    _uniform(images, keys["pot_cap"], PORCELAIN_FALLBACK)
    _uniform(images, keys["handle"], PORCELAIN_FALLBACK)
    _uniform(images, keys["spout"], PORCELAIN_FALLBACK)
    _uniform(images, keys["spout_inner"], (38, 37, 35))
    _uniform(images, keys["spout_rim"], PORCELAIN_FALLBACK)
    _uniform(images, keys["spout_root"], PORCELAIN_FALLBACK)
    _uniform(images, keys["lid_white"], PORCELAIN_FALLBACK)
    _uniform(images, keys["lid_blue"], BLUE_FALLBACK)
    _uniform(images, keys["knob"], (136, 102, 70))
    body_z = zfloor

    def body_radius(v):
        q = v * (len(POT_BODY_PROFILE) - 1)
        i = min(len(POT_BODY_PROFILE) - 2, int(q))
        frac = q - i
        return POT_BODY_PROFILE[i][1] * (1 - frac) + POT_BODY_PROFILE[i + 1][1] * frac

    def pot_body_point(u, v):
        theta = u * math.tau
        radius = body_radius(v)
        return (
            POT_X + radius * math.cos(theta),
            POT_Y + radius * math.sin(theta),
            body_z + POT_BODY_H * v,
        )

    def radial_normal(u, v):
        theta = u * math.tau
        return (math.cos(theta), math.sin(theta), 0)

    tea_source_turns = {
        source_name: TURNS[source["facing"]] + TEA_TURNS[source["facing"]]
        for source_name, source in sources.items()
    }
    _projected_texture(
        images,
        keys["pot_body"],
        (128, 64),
        pot_body_point,
        radial_normal,
        sources,
        name,
        _is_porcelain,
        PORCELAIN_FALLBACK,
        tea_source_turns,
        fill_missing=False,
    )
    for ordinal, (cx, cy) in enumerate(CUP_CENTERS):
        body_key, inner_key, liquid_key = (
            keys[f"cup_body{ordinal}"],
            keys[f"cup_inner{ordinal}"],
            keys[f"tea{ordinal}"],
        )
        _uniform(images, keys[f"cup_rim{ordinal}"], PORCELAIN_FALLBACK)
        _uniform(images, keys[f"cup_inner_floor{ordinal}"], (190, 188, 159))

        def cup_point(u, v, cx=cx, cy=cy):
            radius = 0.050 + (0.078 - 0.050) * (0.5 - 0.5 * math.cos(math.pi * v))
            theta = u * math.tau
            return (
                cx + radius * math.cos(theta),
                cy + radius * math.sin(theta),
                zfloor + 0.118 * v,
            )

        _projected_texture(
            images,
            body_key,
            (64, 48),
            cup_point,
            radial_normal,
            sources,
            name,
            _is_porcelain,
            PORCELAIN_FALLBACK,
            fill_missing=False,
        )
        _projected_texture(
            images,
            inner_key,
            (32, 16),
            lambda u, v, cx=cx, cy=cy: (
                cx + 0.060 * math.cos(u * math.tau),
                cy + 0.060 * math.sin(u * math.tau),
                zfloor + 0.118 * v,
            ),
            radial_normal,
            sources,
            name,
            _is_porcelain,
            (190, 188, 159),
        )
        _projected_texture(
            images,
            liquid_key,
            (24, 24),
            lambda u, v, cx=cx, cy=cy: (
                cx + 0.045 * (u * 2 - 1),
                cy + 0.045 * (v * 2 - 1),
                zfloor + 0.097,
            ),
            lambda u, v: (0, 0, 1),
            sources,
            name,
            _is_tea,
            (190, 187, 156),
        )


def _pivot_turn(mesh, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    dx = POT_X - (POT_X * c - POT_Y * s)
    dy = POT_Y - (POT_X * s + POT_Y * c)
    return mesh.transformed(degrees, dx=dx, dy=dy)


def build_geometry(keys, tea_turn=0):
    mesh = Mesh()
    _tray(mesh, keys)
    teapot = Mesh()
    _teapot_body(teapot, keys)
    _lid(teapot, keys)
    _spout(teapot, keys)
    _loop_handle(teapot, keys)
    mesh.add(_pivot_turn(teapot, tea_turn))
    for ordinal, (x, y) in enumerate(CUP_CENTERS):
        _cup(mesh, keys, x, y, ordinal)
    _orient_components(mesh)
    mesh.smooth([keys["pot_body"], keys["cup_body0"], keys["cup_body1"]])
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("The tea set requires all four source views")
    sources = _sources(source_art)
    keys = _make_keys(name)
    mesh = build_geometry(keys, TEA_TURNS[NAMES[name]])
    for source in sources.values():
        source_mesh = build_geometry(keys, TEA_TURNS[source["facing"]])
        _source_anchor(source_mesh, source)
    _paint_textures(images, name, keys, sources)
    facing = NAMES[name]
    source = sources[name]
    dx, dy = source["anchor"]
    mesh = mesh.transformed(TURNS[facing], dx=dx, dy=dy)
    return (
        mesh,
        "Source-reconstructed wooden serving tray with one lidded blue-and-white porcelain teapot, a hollow spout and loop handle, and two tea-filled porcelain cups",
    )
