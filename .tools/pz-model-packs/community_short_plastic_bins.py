"""Tapered, open-top Short Plastic Bin variants from Community Tile Pack art."""

import math

from PIL import Image

from model_geometry import Mesh
from raccoon_the_ring import fit_reference
from cathaya_radioactive_barrel import padded, field_uv, expose


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"trash_containers_tk_01_{i}" for i in range(4, 8)}
PREFIX = "community_short_plastic_bins_"
CAMERA = (0.52, 0.69, 0.50)
ROTATION = {"S": 0, "E": 270}


def _median_color(pixels, fallback=(80, 80, 80)):
    pixels = list(pixels)
    if not pixels:
        return fallback
    return tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))


def _source_assets(name, values, source, images):
    variant = name.rsplit("_", 1)[1]
    art_key = PREFIX + variant + "_source"
    body_key = PREFIX + variant + "_body"
    rim_key = PREFIX + variant + "_rim"
    inside_key = PREFIX + variant + "_inside"
    floor_key = PREFIX + variant + "_floor"
    if art_key not in images:
        body_pixels = [
            p[:3]
            for y in range(source.height)
            for x in range(source.width)
            if y >= 22 and source.getpixel((x, y))[3] >= 224
            for p in (source.getpixel((x, y)),)
        ]
        rim_pixels = [
            p[:3]
            for y in range(min(18, source.height))
            for x in range(source.width)
            if (p := source.getpixel((x, y)))[3] >= 224
            and max(p[:3]) - min(p[:3]) <= (20 if variant in ("6", "7") else 70)
        ]
        cavity_pixels = [
            p[:3]
            for y in range(2, min(24, source.height))
            for x in range(5, source.width - 5)
            if (p := source.getpixel((x, y)))[3] >= 224
        ]
        body = _median_color(body_pixels)
        rim = _median_color(rim_pixels, body)
        cavity = _median_color(cavity_pixels, tuple(max(0, c // 2) for c in body))
        floor = tuple(
            round(c * (0.72 if variant in ("4", "5") else 0.76)) for c in cavity
        )

        canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        canvas.alpha_composite(source.convert("RGBA"), (values[4], values[5]))
        pixels = canvas.load()
        for y in range(canvas.height):
            for x in range(canvas.width):
                r, g, b, a = pixels[x, y]
                if a < 255:
                    pixels[x, y] = (
                        round(r * a / 255 + body[0] * (255 - a) / 255),
                        round(g * a / 255 + body[1] * (255 - a) / 255),
                        round(b * a / 255 + body[2] * (255 - a) / 255),
                        255,
                    )
                else:
                    pixels[x, y] = (r, g, b, 255)
        images[art_key] = canvas
        for key, color in (
            (body_key, body),
            (rim_key, rim),
            (inside_key, cavity),
            (floor_key, floor),
        ):
            images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return art_key, body_key, rim_key, inside_key, floor_key


def _ring(hx, hy, z, cut):
    return [
        (-hx + cut, -hy, z),
        (hx - cut, -hy, z),
        (hx, -hy + cut, z),
        (hx, hy - cut, z),
        (hx - cut, hy, z),
        (-hx + cut, hy, z),
        (-hx, hy - cut, z),
        (-hx, -hy + cut, z),
    ]


def _shell(keys):
    _, body, rim, inside, floor = keys
    mesh = Mesh()
    outer_bottom = _ring(0.185, 0.100, 0.0, 0.009)
    outer_neck = _ring(0.220, 0.127, 0.382, 0.013)
    outer_lip_lower = _ring(0.225, 0.133, 0.410, 0.014)
    outer_lip_top = _ring(0.225, 0.133, 0.425, 0.014)
    inner_lip_top = _ring(0.207, 0.115, 0.425, 0.011)
    inner_lip_lower = _ring(0.203, 0.111, 0.412, 0.010)
    inner_bottom = _ring(0.165, 0.080, 0.045, 0.007)
    rings = (
        (outer_bottom, body),
        (outer_neck, body),
        (outer_lip_lower, rim),
        (outer_lip_top, rim),
        (inner_lip_top, rim),
        (inner_lip_lower, inside),
        (inner_bottom, inside),
    )
    mesh.face(outer_bottom[::-1], body)
    for (lower, _), (upper, material) in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.face(inner_bottom, floor)
    return mesh


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _projected_finish(mesh, keys, values, images):
    source_key, *_ = keys
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    source = images[source_key].crop((ox, oy, ox + width, oy + height))
    camera = (0.6123724357, 0.6123724357, 0.5)
    depth = {}
    owners = {}
    face_data = []
    for points, material, uv in mesh.faces:
        n = _normal(points)
        length = math.sqrt(sum(x * x for x in n))
        normal = tuple(x / length for x in n)
        visible = sum(normal[i] * camera[i] for i in range(3)) > 0
        group = material + "_lit_" + "_".join(f"{x:.7f}" for x in normal)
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
    field_rects = {}
    for points, material, uv, normal, visible, group in face_data:
        projected_finish = (
            visible and material == keys[1] and any(g == group for g in owners.values())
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
        field_rects[group] = rect
        key = group
        if key not in images:
            samples = [p for p, g in owners.items() if g == group] if visible else []
            field = (
                Image.new("RGBA", (width, height))
                if samples
                else images[material].copy()
            )
            if samples and not projected_finish:
                interior = [
                    p
                    for p in samples
                    if all(
                        owners.get((p[0] + dx, p[1] + dy)) == group
                        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                ]
                rgb = _median_color(source.getpixel(p) for p in (interior or samples))
                field = Image.new("RGBA", (8, 8), (*rgb, 255))
            elif samples:
                # Occluded areas continue this surface's finish, never foreground rim paint.
                for y in range(height):
                    for x in range(width):
                        nearest = (
                            (x, y)
                            if owners.get((x, y)) == group
                            else min(
                                samples, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2
                            )
                        )
                        field.putpixel((x, y), source.getpixel(nearest))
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
                    w,
                    h,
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
    if source_art is None or name not in source_art:
        raise ValueError(f"{name} requires its exact source art")
    source_values, source = source_art[name]
    if tuple(source_values) != tuple(values):
        raise ValueError(f"{name} source metadata differs from the audited sprite")
    keys = _source_assets(name, values, source, images)
    facing = props.get("Facing")
    if facing not in ROTATION:
        raise ValueError(f"Unsupported bin facing: {facing}")
    mesh = _shell(keys).transformed(ROTATION[facing])
    mesh = fit_reference(mesh, values, image)
    _projected_finish(mesh, keys, values, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds the triangle budget")
    color = "yellow" if name.endswith(("4", "5")) else "charcoal"
    return (
        mesh,
        f"Short tapered open-top {color} plastic bin with hollow interior, thick rolled rim and molded bottom",
    )
