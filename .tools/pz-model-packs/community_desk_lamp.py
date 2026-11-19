"""Volumetric, source-finished desk lamp for the audited community tile."""

import hashlib
import math

from PIL import Image
from model_geometry import Mesh


OWNER = "UnofficialMappersCommunityTilePack"
NAME = "DylansClutter01_16"
PREFIX = "community_desk_lamp_"
K = 78.383666
PAD = 1
SURFACE_LIFT = 34 / 96 * math.sqrt(6)
SOURCE_SHA256 = "8d4eca21758e6e2ed3e67744e5d7258e383fad52af6f7ea7bbe6c08a36a1740b"
VALUES = (361, 925, 51, 64, 23, 106, 128, 256)
PROPERTIES = {
    "BlocksPlacement": "",
    "CustomName": "Desk Lamp",
    "IsMoveAble": "",
    "IsSurfaceOffset": "",
    "IsTableTop": "",
    "PickUpWeight": "5",
    "Surface": "34",
}
SOURCE_CAMERA = (1.0, 1.0, 64.0 / K)
BASE_SCREEN = (34.5, 148.5)
BASE_HALF_SIZE = (0.070, 0.070)
BASE_TOP_Z = 0.035
POST_TOP_Z = 0.5025
ARM_LENGTH = 0.45


def _canvas(values, image):
    if tuple(values) != VALUES or image.size != (VALUES[2], VALUES[3]):
        raise ValueError("Audited desk-lamp source packing changed")
    clean = image.copy()
    alpha = clean.getchannel("A")
    for y in range(clean.height):
        if y >= 49:
            for x in range(clean.width):
                alpha.putpixel((x, y), 0)
    clean.putalpha(alpha)
    canvas = Image.new("RGBA", (VALUES[6], VALUES[7]), (0, 0, 0, 0))
    canvas.paste(clean, (VALUES[4], VALUES[5]))
    return canvas


def _source_world(u, v, local_z):
    d = (u - 64.0) / 64.0
    s = (v - 224.0 + K * (local_z + SURFACE_LIFT)) / 32.0
    return ((s + d) * 0.5, (s - d) * 0.5, local_z)


def _screen(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * (z + SURFACE_LIFT)


def _uv_from_screen(point, texture_size):
    u, v = point
    width, height = texture_size
    return ((u + PAD - 0.5) / (width - 1), (v + PAD - 0.5) / (height - 1))


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(vector):
    length = math.sqrt(_dot(vector, vector))
    if length < 1e-10:
        raise ValueError("Lamp feature has zero length")
    return tuple(x / length for x in vector)


def _source_face(mesh, points, front_key, rear_key, texture_size):
    normal = _cross(points[0], points[1], points[2])
    if _dot(normal, SOURCE_CAMERA) > 1e-8:
        material = front_key
        uv = [_uv_from_screen(_screen(point), texture_size) for point in points]
    else:
        material = rear_key
        uv = None
    mesh.face(points, material, uv)


def _rectangle_octagon(cx, cy, hx, hy, cut, z):
    return [
        (cx - hx + cut, cy - hy, z),
        (cx + hx - cut, cy - hy, z),
        (cx + hx, cy - hy + cut, z),
        (cx + hx, cy + hy - cut, z),
        (cx + hx - cut, cy + hy, z),
        (cx - hx + cut, cy + hy, z),
        (cx - hx, cy + hy - cut, z),
        (cx - hx, cy - hy + cut, z),
    ]


def _base(mesh, center, source_key, edge_key, rear_key, texture_size):
    cx, cy, _ = center
    lower = _rectangle_octagon(cx, cy, BASE_HALF_SIZE[0], BASE_HALF_SIZE[1], 0.017, 0.0)
    upper = _rectangle_octagon(
        cx, cy, BASE_HALF_SIZE[0] - 0.014, BASE_HALF_SIZE[1] - 0.012, 0.015, BASE_TOP_Z
    )
    mesh.face(list(reversed(lower)), rear_key)
    _source_face(mesh, upper, source_key, rear_key, texture_size)
    for i in range(8):
        j = (i + 1) % 8
        points = [lower[i], lower[j], upper[j], upper[i]]
        _source_face(mesh, points, source_key, edge_key, texture_size)


def _cylinder(mesh, start, end, radius, sides, front_key, rear_key, texture_size):
    axis = _unit(tuple(end[i] - start[i] for i in range(3)))
    reference = (0.0, 1.0, 0.0) if abs(axis[0]) > 0.8 else (1.0, 0.0, 0.0)
    u = _unit(
        (
            axis[1] * reference[2] - axis[2] * reference[1],
            axis[2] * reference[0] - axis[0] * reference[2],
            axis[0] * reference[1] - axis[1] * reference[0],
        )
    )
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )

    def ring(center):
        return [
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

    lower, upper = ring(start), ring(end)
    mesh.face(list(reversed(lower)), rear_key)
    mesh.face(upper, rear_key)
    for i in range(sides):
        j = (i + 1) % sides
        points = [lower[i], lower[j], upper[j], upper[i]]
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        center = tuple((start[k] + end[k]) * 0.5 for k in range(3))
        radial = tuple(
            midpoint[k]
            - center[k]
            - axis[k] * _dot(tuple(midpoint[k] - center[k] for k in range(3)), axis)
            for k in range(3)
        )
        if _dot(_cross(points[0], points[1], points[2]), radial) < 0:
            points.reverse()
        _source_face(mesh, points, front_key, rear_key, texture_size)


def _shade(mesh, center, front_key, rear_key, inner_key, texture_size, sides=16):
    x, y, _ = center

    def ring(z, radius):
        z -= (
            0.0255
            if z >= 0.36
            else 0.021 if z >= 0.33 else 0.016 if z >= 0.30 else 0.01275
        )
        return [
            (
                x + radius * math.cos(i * math.tau / sides),
                y + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]

    outer = [
        ring(0.580, 0.040),
        ring(0.555, 0.048),
        ring(0.515, 0.064),
        ring(0.460, 0.082),
        ring(0.405, 0.103),
        ring(0.360, 0.115),
        ring(0.330, 0.095),
        ring(0.300, 0.052),
        ring(0.285, 0.044),
    ]
    inner = [
        ring(0.580, 0.023),
        ring(0.555, 0.032),
        ring(0.515, 0.048),
        ring(0.460, 0.069),
        ring(0.405, 0.089),
        ring(0.360, 0.100),
        ring(0.330, 0.083),
        ring(0.300, 0.040),
        ring(0.285, 0.032),
    ]
    for i in range(sides):
        j = (i + 1) % sides
        for layer in range(len(outer) - 1):
            _source_face(
                mesh,
                [
                    outer[layer][i],
                    outer[layer + 1][i],
                    outer[layer + 1][j],
                    outer[layer][j],
                ],
                front_key,
                rear_key,
                texture_size,
            )
            mesh.face(
                [
                    inner[layer][i],
                    inner[layer][j],
                    inner[layer + 1][j],
                    inner[layer + 1][i],
                ],
                inner_key,
            )
        mesh.face([outer[0][i], outer[0][j], inner[0][j], inner[0][i]], rear_key)
        mesh.face([outer[-1][j], outer[-1][i], inner[-1][i], inner[-1][j]], rear_key)


def _palette(art):
    pixels = art.load()
    metal, shade, inner = [], [], []
    for y in range(art.height):
        for x in range(art.width):
            r, g, b, a = pixels[x, y]
            if a < 64:
                continue
            if x < 29 and y < 49:
                metal.append((r, g, b))
            if x >= 28 and 12 <= y < 39:
                shade.append((r, g, b))
                if max(r, g, b) < 100:
                    inner.append((r, g, b))

    def median_rgb(values):
        if not values:
            raise ValueError("Desk-lamp source lacks material samples")
        return tuple(
            sorted(c[channel] for c in values)[len(values) // 2] for channel in range(3)
        )

    return median_rgb(metal), median_rgb(shade), median_rgb(inner)


def _tile(rgb):
    return Image.new("RGBA", (8, 8), tuple(rgb) + (255,))


def _opaque_source(padded, fallback_rgb):
    result = padded.copy()
    pixels = result.load()
    for y in range(result.height):
        for x in range(result.width):
            r, g, b, a = pixels[x, y]
            if a < 128:
                pixels[x, y] = tuple(fallback_rgb) + (255,)
            else:
                pixels[x, y] = (r, g, b, 255)
    return result


def _build(image, values, images):
    canvas = _canvas(values, image)
    padded = Image.new(
        "RGBA", (canvas.width + 2 * PAD, canvas.height + 2 * PAD), (0, 0, 0, 0)
    )
    padded.paste(canvas, (PAD, PAD))
    texture_size = padded.size
    base_center = _source_world(*BASE_SCREEN, 0.0)
    x, y, _ = base_center
    keys = {
        "base_front": PREFIX + "base_source_front",
        "post_front": PREFIX + "post_source_front",
        "arm_front": PREFIX + "arm_source_front",
        "shade_front": PREFIX + "shade_source_front",
        "metal": PREFIX + "metal_sampled_back",
        "shade_back": PREFIX + "shade_sampled_back",
        "shade_inner": PREFIX + "shade_sampled_inner",
    }
    metal_rgb, shade_rgb, inner_rgb = _palette(image)
    for key, rgb in (
        (keys["base_front"], metal_rgb),
        (keys["post_front"], metal_rgb),
        (keys["arm_front"], metal_rgb),
        (keys["shade_front"], shade_rgb),
    ):
        images.setdefault(key, _opaque_source(padded, rgb))
    images.setdefault(keys["metal"], _tile(metal_rgb))
    images.setdefault(keys["shade_back"], _tile(shade_rgb))
    images.setdefault(
        keys["shade_inner"], _tile(tuple(max(0, round(c * 0.68)) for c in inner_rgb))
    )

    mesh = Mesh()
    _base(
        mesh,
        base_center,
        keys["base_front"],
        keys["metal"],
        keys["metal"],
        texture_size,
    )
    post_start = (x, y, BASE_TOP_Z - 0.002)
    pivot = (x, y, POST_TOP_Z)
    _cylinder(
        mesh,
        post_start,
        pivot,
        0.0226,
        10,
        keys["post_front"],
        keys["metal"],
        texture_size,
    )
    _cylinder(
        mesh,
        (x, y - 0.031, POST_TOP_Z),
        (x, y + 0.031, POST_TOP_Z),
        0.030,
        10,
        keys["post_front"],
        keys["metal"],
        texture_size,
    )

    shade_x, shade_y = x + ARM_LENGTH + 0.003515625, y + 0.012109375
    arm_start = (x, y, POST_TOP_Z - 0.006)
    arm_end = _source_world(57.0, 122.5, 0.5145)
    _cylinder(
        mesh,
        arm_start,
        arm_end,
        0.0185,
        8,
        keys["arm_front"],
        keys["metal"],
        texture_size,
    )
    _cylinder(
        mesh,
        (shade_x, shade_y, 0.58725),
        (shade_x, shade_y, 0.5465),
        0.026,
        8,
        keys["shade_front"],
        keys["shade_back"],
        texture_size,
    )
    _shade(
        mesh,
        (shade_x, shade_y, 0),
        keys["shade_front"],
        keys["shade_back"],
        keys["shade_inner"],
        texture_size,
    )

    original = [key for _, key, _ in mesh.faces]
    mesh.faces = [
        (
            ps,
            (
                "lamp_inner"
                if key == keys["shade_inner"]
                else "lamp_shade" if "shade" in key else "lamp_metal"
            ),
            uv,
        )
        for ps, key, uv in mesh.faces
    ]
    mesh.smooth({"lamp_inner", "lamp_shade", "lamp_metal"})
    mesh.faces = [(ps, key, uv) for (ps, _, uv), key in zip(mesh.faces, original)]
    if mesh.triangles() > 5000:
        raise ValueError(f"Lamp exceeds per-sprite triangle budget: {mesh.triangles()}")
    support = [
        point[2]
        for points, _, _ in mesh.faces
        for point in points
        if abs(point[2]) < 1e-7
    ]
    if not support or min(support) < -1e-7 or max(support) > 1e-7:
        raise ValueError(
            "Desk-lamp base does not meet its local tabletop support plane"
        )
    mesh = mesh.transformed(dz=SURFACE_LIFT)
    _finish(mesh, canvas, images, set(keys.values()))
    return mesh, (
        "Desk lamp with chamfered square base, supported upright metal post, articulated cross-arm and joint, "
        "flared open-bottom shade with inner liner and real rim; visible surfaces use the original source projection; "
        "authored base cancels native tabletop Surface34 offset on floor placement; no painted cast shadow is modeled."
    )


def _finish(mesh, canvas, images, temporary_keys):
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
        key = PREFIX + ("observed_" if visible else "inferred_") + material
        if not visible:
            rgb = images[material].getpixel((0, 0))[:3]
            images[key] = Image.new(
                "RGBA", (1, 1), tuple(min(255, round(c / 0.8)) for c in rgb) + (255,)
            )
            projected.append((points, key, [(0.5, 0.5)] * len(points)))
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
            for (x, y), (_, shade) in pixels.items():
                sx, sy = near[(y - top) * w + x - left]
                rgb = seeds[sx + left, sy + top]
                field.putpixel(
                    (x - left, y - top),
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


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPERTIES or tuple(values) != VALUES:
        raise ValueError(
            "Audited community desk-lamp metadata or source packing changed"
        )
    if hashlib.sha256(image.tobytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError("Audited desk-lamp source pixels changed")
    if source_art is None or NAME not in source_art:
        raise ValueError("Exact source art is required")
    return _build(image, values, images)
