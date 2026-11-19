"""Offline original-pixel finishes for opaque solid mesh surfaces."""

import math
from PIL import Image
from nearest_pixels import nearest_pixels
from cathaya_radioactive_barrel import padded, field_uv, expose


def _normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def finish_projected_surfaces(
    mesh,
    source_key,
    projected_materials,
    values,
    images,
    *,
    texture_prefix="",
    group_by_material=False,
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
                ("source_print_" + material if group_by_material else "source_print")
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
