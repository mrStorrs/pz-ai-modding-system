"""Source-projected, finite tabletop handcuffs and key for Constown42."""

from collections import deque
import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components

OWNER = "Constown42"
NAME = "pineville_tiles_01_1"
PREFIX = "constown_metal_handcuffs_"
K = 78.383666
SURFACE_Z = 34.0 / 96.0
PAD = 2
SOURCE_VALUES = (973, 121, 43, 30, 45, 149, 128, 256)
SOURCE_SHA256 = "74441796a62ed046f0cc9ee262ed9732c1c1dfc55d3a48b63ebe948eca5d146f"
PROPERTY_SHA256 = "b84f555f902c22809fc0c3811fc00849adf2da836e943e1a68c5e49674082e76"
SOURCE_PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "handcuffs",
    "Facing": "S",
    "GroupName": "Metal",
    "IsMoveAble": "",
    "IsSurfaceOffset": "",
    "IsTableTop": "",
    "PickUpWeight": "10",
    "Surface": "34",
}

# These source-space hole centers are measured in the restored 128x256 canvas.
RING_CENTERS = ((56.0, 162.5), (70.5, 161.0))
RING_RADII = ((0.084, 0.043), (0.092, 0.050))
RING_HEIGHT = 0.009
RING_SEGMENTS = 32


def _world(u, v, z):
    d = (u - 64.0) / 64.0
    s = (v - 224.0 + K * z) / 32.0
    return (s + d) * 0.5, (s - d) * 0.5, z


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _uv(point, size):
    u, v = _project(point)
    w, h = size
    return ((u + PAD - 0.5) / (w - 1), (v + PAD - 0.5) / (h - 1))


def _unit(v):
    length = math.sqrt(sum(q * q for q in v))
    if length < 1e-12:
        raise ValueError("zero-length direction")
    return tuple(q / length for q in v)


def _add_face(mesh, points, material, size, normals=None):
    mesh.face(points, material, [_uv(point, size) for point in points], normals)


def _source_texture(image, values):
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if image.size != (width, height) or (canvas_w, canvas_h) != (128, 256):
        raise ValueError("Audited handcuff source packing changed")
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    pixels = canvas.load()
    seeds = deque()
    nearest = {}
    for y in range(canvas_h):
        for x in range(canvas_w):
            pixel = pixels[x, y]
            if pixel[3] >= 32:
                nearest[x, y] = pixel[:3]
                seeds.append((x, y))
    if not seeds:
        raise ValueError("Handcuff art has no supported source colors")
    while seeds:
        x, y = seeds.popleft()
        color = nearest[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < canvas_w and 0 <= ny < canvas_h and (nx, ny) not in nearest:
                nearest[nx, ny] = color
                seeds.append((nx, ny))
    for y in range(canvas_h):
        for x in range(canvas_w):
            pixel = pixels[x, y]
            pixels[x, y] = (pixel[:3] if pixel[3] else nearest[x, y]) + (255,)
    padded = Image.new("RGBA", (canvas_w + PAD * 2, canvas_h + PAD * 2))
    padded.paste(canvas, (PAD, PAD))
    for x in range(canvas_w):
        padded.putpixel((x + PAD, 0), canvas.getpixel((x, 0)))
        padded.putpixel(
            (x + PAD, padded.height - 1), canvas.getpixel((x, canvas_h - 1))
        )
    for y in range(canvas_h):
        padded.putpixel((0, y + PAD), canvas.getpixel((0, y)))
        padded.putpixel((padded.width - 1, y + PAD), canvas.getpixel((canvas_w - 1, y)))
    for x, y, sx, sy in (
        (0, 0, 0, 0),
        (padded.width - 1, 0, canvas_w - 1, 0),
        (0, padded.height - 1, 0, canvas_h - 1),
        (padded.width - 1, padded.height - 1, canvas_w - 1, canvas_h - 1),
    ):
        padded.putpixel((x, y), canvas.getpixel((sx, sy)))
    return padded


def _annulus(mesh, center, outer, inner, z0, z1, material, texture_size, segments=32):
    if not (outer > inner > 0 and z1 > z0):
        raise ValueError("Invalid handcuff ring section")
    cx, cy = center
    outer0, outer1, inner0, inner1 = [], [], [], []
    for i in range(segments):
        angle = i * math.tau / segments
        c, s = math.cos(angle), math.sin(angle)
        outer0.append((cx + outer * c, cy + outer * s, z0))
        outer1.append((cx + outer * c, cy + outer * s, z1))
        inner0.append((cx + inner * c, cy + inner * s, z0))
        inner1.append((cx + inner * c, cy + inner * s, z1))
    start = len(mesh.faces)
    for i in range(segments):
        j = (i + 1) % segments
        radial_i = (
            math.cos(i * math.tau / segments),
            math.sin(i * math.tau / segments),
            0,
        )
        radial_j = (
            math.cos(j * math.tau / segments),
            math.sin(j * math.tau / segments),
            0,
        )
        down_i, down_j = tuple(-q for q in radial_i), tuple(-q for q in radial_j)
        _add_face(
            mesh,
            (outer0[i], outer0[j], outer1[j], outer1[i]),
            material,
            texture_size,
            (radial_i, radial_j, radial_j, radial_i),
        )
        _add_face(
            mesh,
            (inner1[i], inner1[j], inner0[j], inner0[i]),
            material,
            texture_size,
            (down_i, down_j, down_j, down_i),
        )
        _add_face(
            mesh,
            (outer1[i], outer1[j], inner1[j], inner1[i]),
            material,
            texture_size,
            ((0, 0, 1),) * 4,
        )
        _add_face(
            mesh,
            (outer0[i], inner0[i], inner0[j], outer0[j]),
            material,
            texture_size,
            ((0, 0, -1),) * 4,
        )
    mesh._shells = getattr(mesh, "_shells", []) + [(start, len(mesh.faces), "annulus")]


def _upright_annulus(
    mesh,
    center_uv,
    outer,
    inner,
    center_z,
    thickness,
    material,
    texture_size,
    segments=40,
):
    root2 = math.sqrt(0.5)
    right = (root2, -root2, 0.0)
    down = (0.328112, 0.328112, -0.886962)
    normal = (0.627963, 0.627963, 0.459506)
    center = _world(center_uv[0], center_uv[1], center_z)

    outer_u, outer_v = outer if isinstance(outer, (tuple, list)) else (outer, outer)
    inner_u, inner_v = inner if isinstance(inner, (tuple, list)) else (inner, inner)

    def point(radii, angle, side):
        radius_u, radius_v = radii
        c, s = math.cos(angle), math.sin(angle)
        return tuple(
            center[k]
            + radius_u * c * right[k]
            + radius_v * s * down[k]
            + side * thickness * 0.5 * normal[k]
            for k in range(3)
        )

    outer_back, outer_front, inner_back, inner_front = [], [], [], []
    for i in range(segments):
        angle = i * math.tau / segments
        outer_back.append(point((outer_u, outer_v), angle, -1))
        outer_front.append(point((outer_u, outer_v), angle, 1))
        inner_back.append(point((inner_u, inner_v), angle, -1))
        inner_front.append(point((inner_u, inner_v), angle, 1))
    start = len(mesh.faces)
    for i in range(segments):
        j = (i + 1) % segments
        radial_i = _unit(
            tuple(
                math.cos(i * math.tau / segments) / outer_u * right[k]
                + math.sin(i * math.tau / segments) / outer_v * down[k]
                for k in range(3)
            )
        )
        radial_j = _unit(
            tuple(
                math.cos(j * math.tau / segments) / outer_u * right[k]
                + math.sin(j * math.tau / segments) / outer_v * down[k]
                for k in range(3)
            )
        )
        inward_i, inward_j = tuple(-q for q in radial_i), tuple(-q for q in radial_j)
        _add_face(
            mesh,
            (outer_back[i], outer_back[j], outer_front[j], outer_front[i]),
            material,
            texture_size,
            (radial_i, radial_j, radial_j, radial_i),
        )
        _add_face(
            mesh,
            (inner_front[i], inner_front[j], inner_back[j], inner_back[i]),
            material,
            texture_size,
            (inward_i, inward_j, inward_j, inward_i),
        )
        _add_face(
            mesh,
            (outer_front[i], outer_front[j], inner_front[j], inner_front[i]),
            material,
            texture_size,
            (normal,) * 4,
        )
        _add_face(
            mesh,
            (outer_back[i], inner_back[i], inner_back[j], outer_back[j]),
            material,
            texture_size,
            (tuple(-q for q in normal),) * 4,
        )
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "upright-annulus")
    ]


def _camera_box(
    mesh, center_uv, center_z, size_u, size_v, depth, material, texture_size
):
    root2 = math.sqrt(0.5)
    right, down, normal = (
        (root2, -root2, 0.0),
        (0.328112, 0.328112, -0.886962),
        (0.627963, 0.627963, 0.459506),
    )
    center = _world(center_uv[0], center_uv[1], center_z)
    corners = {}
    for su, sv, sn in (
        (-1, -1, -1),
        (1, -1, -1),
        (1, 1, -1),
        (-1, 1, -1),
        (-1, -1, 1),
        (1, -1, 1),
        (1, 1, 1),
        (-1, 1, 1),
    ):
        corners[su, sv, sn] = tuple(
            center[k]
            + su * size_u * 0.5 * right[k]
            + sv * size_v * 0.5 * down[k]
            + sn * depth * 0.5 * normal[k]
            for k in range(3)
        )
    faces = (
        (
            ((-1, -1, -1), (-1, 1, -1), (1, 1, -1), (1, -1, -1)),
            tuple(-q for q in normal),
        ),
        (((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), normal),
        (((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), tuple(-q for q in down)),
        (((-1, 1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1)), down),
        (
            ((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)),
            tuple(-q for q in right),
        ),
        (((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), right),
    )
    start = len(mesh.faces)
    for keys, n in faces:
        points = [corners[key] for key in keys]
        _add_face(mesh, points, material, texture_size, (n,) * 4)
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "oriented-lock-housing")
    ]


def _prism(mesh, outline, z0, z1, material, texture_size):
    if z1 <= z0 or len(outline) < 3:
        raise ValueError("Invalid key outline")
    signed = sum(
        outline[i][0] * outline[(i + 1) % len(outline)][1]
        - outline[(i + 1) % len(outline)][0] * outline[i][1]
        for i in range(len(outline))
    )
    if signed < 0:
        outline = list(reversed(outline))
    lower = [(x, y, z0) for x, y in outline]
    upper = [(x, y, z1) for x, y in outline]
    start = len(mesh.faces)
    remaining = list(range(len(outline)))
    triangles = []
    while len(remaining) > 3:
        clipped = False
        for at, current in enumerate(remaining):
            prev = remaining[at - 1]
            nxt = remaining[(at + 1) % len(remaining)]
            a, b, c = outline[prev], outline[current], outline[nxt]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if turn <= 1e-10:
                continue
            inside = False
            for other in remaining:
                if other in (prev, current, nxt):
                    continue
                p = outline[other]
                crosses = (
                    (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]),
                    (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0]),
                    (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0]),
                )
                if min(crosses) >= -1e-10:
                    inside = True
                    break
            if inside:
                continue
            triangles.append((prev, current, nxt))
            del remaining[at]
            clipped = True
            break
        if not clipped:
            raise ValueError("Handcuff key outline cannot be triangulated")
    triangles.append(tuple(remaining))
    for tri in triangles:
        _add_face(
            mesh,
            [lower[i] for i in reversed(tri)],
            material,
            texture_size,
            [(0, 0, -1)] * 3,
        )
        _add_face(
            mesh, [upper[i] for i in tri], material, texture_size, [(0, 0, 1)] * 3
        )
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        _add_face(
            mesh, (lower[i], lower[j], upper[j], upper[i]), material, texture_size
        )
    mesh._shells = getattr(mesh, "_shells", []) + [
        (start, len(mesh.faces), "key-prism")
    ]


def _key(mesh, material, texture_size):
    base = SURFACE_Z
    bow_u, bow_v = 82.0, 172.0
    stem_u, stem_v = 76.0, 177.0
    bow_z = base + 0.004
    bow = _world(bow_u, bow_v, bow_z)
    stem = _world(stem_u, stem_v, bow_z)
    _annulus(
        mesh, bow[:2], 0.012, 0.005, base, base + 0.006, material, texture_size, 20
    )
    axis = _unit((stem[0] - bow[0], stem[1] - bow[1], 0))
    side = (-axis[1], axis[0])
    half_w = 0.004
    outline = [
        (
            bow[0] + axis[0] * 0.007 + side[0] * half_w,
            bow[1] + axis[1] * 0.007 + side[1] * half_w,
        ),
        (
            stem[0] - axis[0] * 0.010 + side[0] * half_w,
            stem[1] - axis[1] * 0.010 + side[1] * half_w,
        ),
        (
            stem[0] + axis[0] * 0.007 + side[0] * half_w,
            stem[1] + axis[1] * 0.007 + side[1] * half_w,
        ),
        (stem[0] + axis[0] * 0.010, stem[1] + axis[1] * 0.010),
        (
            stem[0] + axis[0] * 0.007 - side[0] * half_w,
            stem[1] + axis[1] * 0.007 - side[1] * half_w,
        ),
        (
            bow[0] + axis[0] * 0.007 - side[0] * half_w,
            bow[1] + axis[1] * 0.007 - side[1] * half_w,
        ),
    ]
    _prism(mesh, outline, base, base + 0.005, material, texture_size)


def _fit_uv_bounds(mesh):
    for points, material, uv in mesh.faces:
        if len(uv) != len(points) or any(
            not math.isfinite(v) or v < -1e-7 or v > 1 + 1e-7
            for pair in uv
            for v in pair
        ):
            raise ValueError("Source texture UV escapes its local image bounds")


def _validate_shells(mesh):
    supported_shells = 0
    for start, stop, label in mesh._shells:
        edges = {}
        volume = 0.0
        for points, material, uv in mesh.faces[start:stop]:
            for a, b in zip(points, points[1:] + points[:1]):
                qa = tuple(round(value, 7) for value in a)
                qb = tuple(round(value, 7) for value in b)
                key = tuple(sorted((qa, qb)))
                edges.setdefault(key, []).append((qa, qb))
            for i in range(1, len(points) - 1):
                a, b, c = points[0], points[i], points[i + 1]
                cross = (
                    b[1] * c[2] - b[2] * c[1],
                    b[2] * c[0] - b[0] * c[2],
                    b[0] * c[1] - b[1] * c[0],
                )
                volume += sum(a[k] * cross[k] for k in range(3)) / 6.0
        if any(
            len(pairs) != 2 or pairs[0] != pairs[1][::-1] for pairs in edges.values()
        ):
            raise ValueError(f"{label} has open or inconsistently directed edges")
        if not math.isfinite(volume) or volume <= 0:
            raise ValueError(f"{label} has non-positive signed volume: {volume}")
        min_z = min(point[2] for face, _, _ in mesh.faces[start:stop] for point in face)
        if min_z < SURFACE_Z - 1e-7:
            raise ValueError(f"{label} penetrates the tabletop support plane")
        if min_z <= SURFACE_Z + 1e-7:
            supported_shells += 1
    if supported_shells < 4:
        raise ValueError(
            f"Expected both cuffs and the key to contact the tabletop, found {supported_shells} supported shells"
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != SOURCE_VALUES:
        raise ValueError("Audited handcuff atlas packing changed")
    if props != SOURCE_PROPERTIES:
        raise ValueError("Handcuff source properties changed")
    property_hash = hashlib.sha256(
        json.dumps(props, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    if PROPERTY_SHA256 and property_hash != PROPERTY_SHA256:
        raise ValueError("Handcuff source properties hash mismatch")
    if (
        source_art is None
        or name not in source_art
        or tuple(source_art[name][0]) != SOURCE_VALUES
    ):
        raise ValueError("The original Constown handcuff image is required")
    original = source_art[name][1]
    if hashlib.sha256(original.tobytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Original handcuff source image changed")
    key = PREFIX + "source_surface"
    if key not in images:
        images[key] = _source_texture(original, values)
    texture_size = images[key].size
    mesh = Mesh()
    center_heights = [
        SURFACE_Z + outer * 0.886962 + RING_HEIGHT * 0.5 * 0.459506
        for outer, inner in RING_RADII
    ]
    for center_uv, (outer, inner), center_z in zip(
        RING_CENTERS, RING_RADII, center_heights
    ):
        _upright_annulus(
            mesh, center_uv, outer, inner, center_z, RING_HEIGHT, key, texture_size, 40
        )
    center_z = sum(center_heights) / len(center_heights)

    def settle_connector(add, depth):
        first = len(mesh.faces)
        add()
        for index in range(first, len(mesh.faces)):
            points, material, uv = mesh.faces[index]
            mesh.faces[index] = (
                [(x + depth, y + depth, z + 64 * depth / K) for x, y, z in points],
                material,
                uv,
            )

    settle_connector(
        lambda: _camera_box(
            mesh, (60, 157), center_z, 0.028, 0.020, 0.014, key, texture_size
        ),
        0.049,
    )
    settle_connector(
        lambda: _camera_box(
            mesh, (67, 155.5), center_z, 0.028, 0.020, 0.014, key, texture_size
        ),
        0.055,
    )
    settle_connector(
        lambda: _upright_annulus(
            mesh,
            (65, 154.5),
            (0.130, 0.043),
            (0.112, 0.020),
            center_z,
            0.008,
            key,
            texture_size,
            32,
        ),
        0.075,
    )

    _key(mesh, key, texture_size)
    _validate_shells(mesh)
    _fit_uv_bounds(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"Handcuffs exceed the triangle budget: {mesh.triangles()}")
    description = (
        f"Two finite upright tabletop annular handcuffs, 40-segment curved bands with real wrist openings, "
        f"two connected lock housings and a closed chain link, plus the separate source-visible key; "
        f"support plane z=0.87. {mesh.triangles()} triangles."
    )
    mesh.face_normals.clear()
    orient_components(mesh)
    tabletop = 0.87
    shift = 78.383666 * (tabletop - SURFACE_Z) / 64
    for x, y in ((0.1606, 0.2856), (0.2618, 0.1602)):
        x, y = x - shift, y - shift
        mesh.box(
            x - 0.012,
            x + 0.012,
            y - 0.010,
            y + 0.010,
            SURFACE_Z,
            SURFACE_Z + 0.012,
            key,
        )
    mesh = mesh.transformed(dx=shift, dy=shift, dz=tabletop - SURFACE_Z)
    for x, y, z in (
        (0.14560, 0.19455, 1.00350),
        (0.16596, 0.13988, 1.01237),
        (0.13526, 0.17910, 0.99445),
        (0.19188, 0.12042, 0.99125),
    ):
        mesh.ellipsoid(x, y, z, 0.012, 0.012, 0.012, key, 8, 2)
    return mesh, description
