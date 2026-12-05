"""Finite, source-mapped SGT-RS music wardrobe."""

import hashlib

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_furniture03_8", "robin_furniture03_10"}
FACINGS = {"robin_furniture03_8": "E", "robin_furniture03_10": "S"}
VALUES = {
    "robin_furniture03_8": (128, 123, 116, 189, 7, 56, 128, 256),
    "robin_furniture03_10": (0, 242, 116, 189, 3, 56, 128, 256),
}
HASHES = {
    "robin_furniture03_8": "930bbef8d4d42086a61c30c9b9ff15cb1e5488722e2fa7d441134228c28598d6",
    "robin_furniture03_10": "83da87f76cb847022c64c839dfe82dfa1beee624a118726036b7d0a01999110b",
}
PREFIX = "estate_furniture03_08_"
K = 78.383666
VIEW = (0.6123724357, 0.6123724357, 0.5)


def _source_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _opaque_source(source):
    background = (34, 32, 33)
    out = Image.new("RGBA", source.size, background + (255,))
    pixels, target = source.load(), out.load()
    for y in range(source.height):
        for x in range(source.width):
            color = pixels[x, y]
            if color[3] == 255:
                target[x, y] = color
            elif color[3]:
                alpha = color[3] / 255
                target[x, y] = tuple(
                    round(color[i] * alpha + background[i] * (1 - alpha))
                    for i in range(3)
                ) + (255,)
    return out


def _box(mesh, bounds, source_key, case_key):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, source_key)
    for face_index in range(start, start + 6):
        points, _material, default_uv = mesh.faces[face_index]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * VIEW[i] for i in range(3)) > 0:
            uv = []
            for x, y, z in points:
                sx = 64 + 64 * (x - y)
                sy = 224 + 32 * (x + y) - K * z
                uv.append(
                    (
                        min(1.0, max(0.0, (sx - 0.5) / 127.0)),
                        min(1.0, max(0.0, (sy - 0.5) / 255.0)),
                    )
                )
            mesh.faces[face_index] = (points, source_key, uv)
        else:
            mesh.faces[face_index] = (points, case_key, default_uv)
    mesh.components.append((start, len(mesh.faces), bounds))


def _hardware(mesh, bounds, material_key):
    start = len(mesh.faces)
    mesh.box(*bounds, material_key)
    mesh.components.append((start, len(mesh.faces), bounds))


def _wardrobe(source_key, case_key, handle_key, metal_key, pane_key):
    mesh = Mesh()
    mesh.components = []
    x0, x1 = -0.429625, 0.16425
    y0, y1 = -0.461375, 0.461
    base_top, roof_bottom, z1 = 0.120, 1.690, 1.767

    # The display glazing wraps the near corner. Leave both openings clear for stocked costumes.
    for bounds in (
        (x0, x0 + 0.042, y0, y1, base_top, roof_bottom),
        (x0 + 0.042, x1, y0, y0 + 0.034, base_top, roof_bottom),
        (x0, x0 + 0.24, y1 - 0.026, y1, base_top, roof_bottom),
        (x0 - 0.002, x1 + 0.004, y0 - 0.002, y1 + 0.002, 0, base_top),
        (x0 - 0.004, x1 + 0.002, y0 - 0.004, y1 + 0.004, roof_bottom, z1),
        (x1 - 0.024, x1, y0 + 0.034, y0 + 0.096, base_top, roof_bottom),
        (x1 - 0.024, x1, y0 + 0.096, y1, base_top, base_top + 0.29),
        (x1 - 0.024, x1, y0 + 0.096, y1, roof_bottom - 0.14, roof_bottom),
        (x0 + 0.24, x1 - 0.024, y1 - 0.026, y1, base_top, base_top + 0.29),
    ):
        _box(mesh, bounds, source_key, case_key)
    _hardware(mesh, (x1 - 0.008, x1, y0 + 0.096, y1 - 0.012, base_top + 0.29, roof_bottom - 0.14), pane_key)
    _hardware(mesh, (x0 + 0.24, x1 - 0.008, y1 - 0.008, y1, base_top + 0.29, roof_bottom), pane_key)
    _hardware(mesh, (x1 - 0.012, x1, y1 - 0.012, y1, base_top + 0.29, roof_bottom), case_key)

    # The reference shows flush hinge marks, preserved in the door artwork.
    # A backed vertical pull is mounted near the opposite door stile.
    handle_y0, handle_y1 = y0 + 0.048, y0 + 0.084
    _hardware(
        mesh, (x1 - 0.005, x1 + 0.006, handle_y0, handle_y1, 0.79, 1.03), handle_key
    )
    _hardware(
        mesh,
        (x1 + 0.004, x1 + 0.017, handle_y0 + 0.008, handle_y1 - 0.008, 0.82, 1.00),
        metal_key,
    )
    return mesh


def _mirror_for_south(mesh):
    out = Mesh()
    out.components = []
    for points, material, uv in mesh.faces:
        transformed = [(y - 0.015625, x + 0.015625, z) for x, y, z in points]
        transformed.reverse()
        if material.endswith("_source"):
            source_uv = []
            for x, y, z in transformed:
                sx = 64 + 64 * (x - y)
                sy = 224 + 32 * (x + y) - K * z
                source_uv.append(
                    (
                        min(1.0, max(0.0, (sx - 0.5) / 127.0)),
                        min(1.0, max(0.0, (sy - 0.5) / 255.0)),
                    )
                )
        else:
            source_uv = list(reversed(uv))
        out.face(transformed, material, source_uv)
    for start, end, bounds in mesh.components:
        xa, xb, ya, yb, za, zb = bounds
        out.components.append(
            (
                start,
                end,
                (ya - 0.015625, yb - 0.015625, xa + 0.015625, xb + 0.015625, za, zb),
            )
        )
    return out


def _validate_parts(mesh):
    if len(mesh.components) != 14:
        raise ValueError(f"Expected 14 solids, got {len(mesh.components)}")
    for component, (start, end, _bounds) in enumerate(mesh.components):
        edges = {}
        volume = 0.0
        for points, _material, _uv in mesh.faces[start:end]:
            rounded = [tuple(round(v, 8) for v in point) for point in points]
            for a, b in zip(rounded, rounded[1:] + rounded[:1]):
                edges.setdefault(tuple(sorted((a, b))), []).append((a, b))
            for index in range(1, len(points) - 1):
                a, b, c = points[0], points[index], points[index + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if (
            any(len(use) != 2 or use[0] != use[1][::-1] for use in edges.values())
            or volume <= 1e-10
        ):
            raise ValueError(f"Component {component} is open or inward")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or props.get("Facing") != FACINGS[name]:
        raise ValueError(f"Unexpected source values or Facing for {name}")
    if (
        props.get("CustomName") != "Wardrobe"
        or props.get("GroupName") != "Ro-Miku SGT-RS"
    ):
        raise ValueError(f"Unexpected wardrobe source identity for {name}")
    if props.get("ItemHeight") != "69" or props.get("container") != "wardrobe":
        raise ValueError(f"Unexpected wardrobe placement properties for {name}")
    source = _source_canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source artwork changed for {name}")

    source_key = PREFIX + name + "_source"
    case_key = PREFIX + name + "_case"
    handle_key = PREFIX + name + "_handle"
    metal_key = PREFIX + name + "_metal"
    pane_key = PREFIX + "glass"
    fields = (
        (pane_key, Image.new("RGBA", (2, 2), (82, 119, 121, 24))),
        (source_key, _opaque_source(source)),
        (case_key, _opaque_source(source.crop((9, 112, 28, 194) if FACINGS[name] == "E" else (99, 112, 118, 194)))),
        (handle_key, Image.new("RGBA", (8, 8), (26, 25, 25, 255))),
        (metal_key, Image.new("RGBA", (8, 8), (114, 112, 108, 255))),
    )
    for key, texture in fields:
        if key not in images:
            images[key] = texture

    mesh = _wardrobe(source_key, case_key, handle_key, metal_key, pane_key)
    if name == "robin_furniture03_10":
        mesh = _mirror_for_south(mesh)
    _validate_parts(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"Wardrobe exceeds triangle budget for {name}")
    return (
        mesh,
        "Closed teal MS GGT wardrobe with printed door, checker finish, top cap, flush source-painted hinge marks, and vertical pull",
    )
