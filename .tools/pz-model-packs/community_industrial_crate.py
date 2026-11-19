"""Source-projected, fully boarded wood crate with corner protectors."""

import math

from PIL import Image
from nearest_pixels import nearest_pixels

from model_geometry import Mesh
from cathaya_radioactive_barrel import padded, field_uv, expose


OWNER = "UnofficialMappersCommunityTilePack"
NAME = "industry_ddd_01_9"
PREFIX = "community_industrial_crate_"
CAMERA = (0.519615, 0.69282, 0.5)
HALF = 0.43
TOP = 0.84
SURFACE = (32 * 2 / 96) / 0.8164966666666666


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for face in (
        (d, c, b, a),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        ranges = [
            (min(point[axis] for point in face), max(point[axis] for point in face))
            for axis in range(3)
        ]
        flat_axis = next(
            axis for axis, (low, high) in enumerate(ranges) if high - low < 1e-9
        )
        uv_axes = {
            0: (1, 2),
            1: (0, 2),
            2: (0, 1),
        }[flat_axis]
        visible_axes = [axis for axis in range(3) if axis != flat_axis]
        longest = max(visible_axes, key=lambda axis: ranges[axis][1] - ranges[axis][0])
        other = next(axis for axis in visible_axes if axis != longest)
        if material.endswith(("_light", "_dark", "_core")):
            uv_axes = (other, longest)
        elif material.endswith("_top"):
            uv_axes = (longest, other)
        uvs = [
            tuple(
                (point[axis] - ranges[axis][0])
                / max(ranges[axis][1] - ranges[axis][0], 1e-9)
                for axis in uv_axes
            )
            for point in face
        ]
        mesh.face(face, material, uvs)


def _prism(mesh, vertices, z0, z1, material):
    center_x = sum(point[0] for point in vertices) / len(vertices)
    center_y = sum(point[1] for point in vertices) / len(vertices)
    ordered = sorted(
        vertices, key=lambda point: math.atan2(point[1] - center_y, point[0] - center_x)
    )
    lower = [(x, y, z0) for x, y in ordered]
    upper = [(x, y, z1) for x, y in ordered]
    mesh.face(lower[::-1], material)
    mesh.face(upper, material)
    for index in range(len(ordered)):
        next_index = (index + 1) % len(ordered)
        mesh.face(
            [lower[index], lower[next_index], upper[next_index], upper[index]],
            material,
        )


def _materials(name, values, source, images):
    source_key = PREFIX + name + "_source"
    if source_key in images:
        return {
            "source": source_key,
            "light": PREFIX + name + "_light",
            "dark": PREFIX + name + "_dark",
            "top": PREFIX + name + "_top",
            "metal": PREFIX + name + "_metal",
            "core": PREFIX + name + "_core",
        }

    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(source.convert("RGBA"), (values[4], values[5]))
    images[source_key] = full
    keys = {
        "source": source_key,
        "light": PREFIX + name + "_light",
        "dark": PREFIX + name + "_dark",
        "top": PREFIX + name + "_top",
        "metal": PREFIX + name + "_metal",
        "core": PREFIX + name + "_core",
    }

    def grain(key, points, size):
        quad = []
        for x, y, z in points:
            quad.extend(
                (64 + 64 * (x - y) - 0.5, 224 + 32 * (x + y) - 78.383666 * z - 0.5)
            )
        sample = full.transform(
            size, Image.Transform.QUAD, quad, Image.Resampling.BICUBIC
        )
        if sample.getchannel("A").getextrema() != (255, 255):
            raise ValueError("Crate grain sample crosses source transparency")
        images[key] = sample

    grain(
        keys["light"],
        [
            (-0.035, 0.43, 0.56),
            (-0.035, 0.43, 0.30),
            (0.035, 0.43, 0.30),
            (0.035, 0.43, 0.56),
        ],
        (16, 48),
    )
    grain(
        keys["dark"],
        [
            (0.43, -0.035, 0.56),
            (0.43, -0.035, 0.30),
            (0.43, 0.035, 0.30),
            (0.43, 0.035, 0.56),
        ],
        (16, 48),
    )
    grain(
        keys["top"],
        [
            (-0.15, -0.03, SURFACE),
            (-0.15, 0.03, SURFACE),
            (0.15, 0.03, SURFACE),
            (0.15, -0.03, SURFACE),
        ],
        (48, 12),
    )
    images[keys["core"]] = images[keys["light"]].copy()

    pixels = [
        pixel[:3]
        for pixel in full.getdata()
        if pixel[3] >= 224
        and min(pixel[:3]) > 125
        and max(pixel[:3]) - min(pixel[:3]) < 45
    ]
    if not pixels:
        raise ValueError("Crate corner-protector finish is missing")
    metal = tuple(
        sorted(color[channel] for color in pixels)[len(pixels) // 2]
        for channel in range(3)
    )
    images[keys["metal"]] = Image.new("RGBA", (8, 8), metal + (255,))
    return keys


def _crate(material):
    mesh = Mesh()
    core = material["core"]
    light, dark, top, steel = (
        material["light"],
        material["dark"],
        material["top"],
        material["metal"],
    )

    # The closed core bears the crate and remains visible only in plank seams.
    _box(mesh, -0.39, 0.39, -0.39, 0.39, 0.0, 0.81, core)

    # The core backs narrow plank seams without filling them flush.
    count, gap, span = 5, 0.006, 0.70
    width = (span - gap * (count - 1)) / count
    for index in range(count):
        start = -span / 2 + index * (width + gap)
        end = start + width
        _box(mesh, start, end, 0.385, 0.42, 0.12, 0.74, light)
        _box(mesh, start, end, -0.42, -0.385, 0.12, 0.74, dark)
        _box(mesh, 0.385, 0.42, start, end, 0.12, 0.74, dark)
        _box(mesh, -0.42, -0.385, start, end, 0.12, 0.74, light)

    # Four square corner stiles and top/bottom rails hold the side boards.
    for sx in (-1, 1):
        for sy in (-1, 1):
            _box(
                mesh,
                sx * 0.43 - 0.08 if sx > 0 else -0.43,
                sx * 0.43 if sx > 0 else -0.35,
                sy * 0.43 - 0.08 if sy > 0 else -0.43,
                sy * 0.43 if sy > 0 else -0.35,
                0.04,
                TOP,
                light if sy > 0 else dark,
            )

    for sy in (-1, 1):
        y0, y1 = (0.36, 0.43) if sy > 0 else (-0.43, -0.36)
        for z0, z1 in ((0.04, 0.12), (0.74, TOP)):
            _box(mesh, -0.37, 0.37, y0, y1, z0, z1, light if sy > 0 else dark)
    for sx in (-1, 1):
        x0, x1 = (0.36, 0.43) if sx > 0 else (-0.43, -0.36)
        for z0, z1 in ((0.04, 0.12), (0.74, TOP)):
            _box(mesh, x0, x1, -0.37, 0.37, z0, z1, dark if sx > 0 else light)

    # Five top boards run along the source-observed X grain direction.
    top_gap, top_span, top_count = 0.005, 0.72, 5
    top_width = (top_span - top_gap * (top_count - 1)) / top_count
    for index in range(top_count):
        start = -top_span / 2 + index * (top_width + top_gap)
        _box(mesh, -0.35, 0.35, start, start + top_width, 0.79, SURFACE, top)

    # Folded corner shoes protect the top and wrap down both adjacent sides.
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner = (sx * 0.43, sy * 0.43)
            vertices = (
                corner,
                (corner[0] - sx * 0.09, corner[1]),
                (corner[0], corner[1] - sy * 0.09),
            )
            _prism(mesh, vertices, TOP - 0.005, TOP + 0.01, steel)
            x0, x1 = (0.42, 0.442) if sx > 0 else (-0.442, -0.42)
            y0, y1 = sy * 0.43 - 0.055 if sy > 0 else -0.43, (
                sy * 0.43 if sy > 0 else -0.43 + 0.055
            )
            _box(mesh, x0, x1, y0, y1, 0.73, TOP, steel)
            x0, x1 = sx * 0.43 - 0.055 if sx > 0 else -0.43, (
                sx * 0.43 if sx > 0 else -0.43 + 0.055
            )
            y0, y1 = (0.42, 0.442) if sy > 0 else (-0.442, -0.42)
            _box(mesh, x0, x1, y0, y1, 0.73, TOP, steel)

            # Matching lower side straps meet the grounded wooden base.
            x0, x1 = (0.42, 0.442) if sx > 0 else (-0.442, -0.42)
            y0, y1 = sy * 0.43 - 0.055 if sy > 0 else -0.43, (
                sy * 0.43 if sy > 0 else -0.43 + 0.055
            )
            _box(mesh, x0, x1, y0, y1, 0.0, 0.09, steel)
            x0, x1 = sx * 0.43 - 0.055 if sx > 0 else -0.43, (
                sx * 0.43 if sx > 0 else -0.43 + 0.055
            )
            y0, y1 = (0.42, 0.442) if sy > 0 else (-0.442, -0.42)
            _box(mesh, x0, x1, y0, y1, 0.0, 0.09, steel)
    return mesh


def _normal(points):
    a = tuple(points[1][index] - points[0][index] for index in range(3))
    b = tuple(points[2][index] - points[0][index] for index in range(3))
    value = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(component * component for component in value))
    if length == 0:
        raise ValueError("Crate face is degenerate")
    return tuple(component / length for component in value)


def _fit_xy_and_rim(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    left, top, right, bottom = [bounds[i] + values[4 + i % 2] for i in range(4)]
    points = [p for ps, _, _ in mesh.faces for p in ps]
    xx = [64 + 64 * (x - y) for x, y, z in points]
    scale = (right - left) / (max(xx) - min(xx))
    mesh.faces = [
        ([(x * scale, y * scale, z) for x, y, z in ps], k, uv)
        for ps, k, uv in mesh.faces
    ]
    points = [p for ps, _, _ in mesh.faces for p in ps]
    xx = [64 + 64 * (x - y) for x, y, z in points]
    floor = [224 + 32 * (x + y) for x, y, z in points if z == 0]
    delta = (left + right - min(xx) - max(xx)) / 2 / 64
    total = (bottom - max(floor)) / 32
    dx, dy = (total + delta) / 2, (total - delta) / 2
    mesh = mesh.transformed(dx=dx, dy=dy)
    points = [p for ps, _, _ in mesh.faces for p in ps]
    low, high = 0.0, 2.0
    for _ in range(48):
        gain = (low + high) / 2
        y_min = min(
            224
            + 32 * (x + y)
            - 78.383666 * (z if z <= SURFACE else SURFACE + (z - SURFACE) * gain)
            for x, y, z in points
        )
        if y_min > top:
            low = gain
        else:
            high = gain
    mesh.faces = [
        (
            [
                (x, y, z if z <= SURFACE else SURFACE + (z - SURFACE) * gain)
                for x, y, z in ps
            ],
            k,
            uv,
        )
        for ps, k, uv in mesh.faces
    ]
    # Measured opaque-mask refinement preserves floor and authored tabletop planes.
    points = [p for ps, _, _ in mesh.faces for p in ps]
    cx = (min(p[0] for p in points) + max(p[0] for p in points)) / 2
    cy = (min(p[1] for p in points) + max(p[1] for p in points)) / 2
    mesh.faces = [
        (
            [
                (
                    (x - cx) * 1.01 + cx,
                    (y - cy) * 1.01 + cy + 0.005,
                    z if z <= SURFACE else SURFACE + (z - SURFACE) * 1.3,
                )
                for x, y, z in ps
            ],
            k,
            uv,
        )
        for ps, k, uv in mesh.faces
    ]
    return mesh


def _finish_crate(
    mesh,
    source_key,
    projected_materials,
    values,
    images,
    *,
    texture_prefix="",
):
    """Bake each visible source finish without painting foreground hardware onto wood."""
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    source = images[source_key].crop((ox, oy, ox + width, oy + height))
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
                "source_wood"
                if visible and material in projected_materials
                else material
            )
        )
        group = group_material + "_lit_" + "_".join(f"{x:.7f}" for x in normal)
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
    if owner != OWNER or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError(f"{name} requires exact original source art")
    source_values, source = source_art[name]
    if tuple(source_values) != tuple(values):
        raise ValueError(f"{name} source packing changed")
    if props.get("Surface") != "32" or "IsTable" not in props:
        raise ValueError("Crate authored support surface changed")
    material = _materials(name, values, source, images)
    mesh = _crate(material)
    mesh = _fit_xy_and_rim(mesh, values, image)
    source_key = material["source"]
    canvas = images[source_key]
    pixels = [
        (x, y)
        for y in range(values[5], values[5] + values[3])
        for x in range(values[4], values[4] + values[2])
        if canvas.getpixel((x, y))[3] >= 128
    ]
    opaque = canvas.copy()
    missing = [
        (x, y)
        for y in range(values[5], values[5] + values[3])
        for x in range(values[4], values[4] + values[2])
        if opaque.getpixel((x, y))[3] < 255
    ]
    if missing:
        nearest = nearest_pixels(
            [(x - values[4], y - values[5]) for x, y in pixels], values[2], values[3]
        )
        for x, y in missing:
            nx, ny = nearest[(y - values[5]) * values[2] + x - values[4]]
            opaque.putpixel(
                (x, y), canvas.getpixel((nx + values[4], ny + values[5]))[:3] + (255,)
            )
    images[source_key] = opaque
    _finish_crate(
        mesh,
        source_key,
        set(material.values()) - {source_key},
        values,
        images,
        texture_prefix=source_key + "_",
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds triangle budget")
    return (
        mesh,
        "Closed boarded wooden crate with fitted corner protectors and source-matched plank finish",
    )
