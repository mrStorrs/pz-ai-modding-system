"""Source-mapped, finite Ro-Miku MF-D02 cabinet and drawer assembly."""

import hashlib
from collections import deque

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh


OWNER = "Estate 39"
FACING = {"robin_furniture01_12": "E", "robin_furniture01_14": "S"}
VALUES = {
    "robin_furniture01_12": (0, 855, 96, 115, 6, 130, 128, 256),
    "robin_furniture01_14": (338, 491, 96, 115, 24, 130, 128, 256),
}
HASHES = {
    "robin_furniture01_12": "322823224e03f4fbb9ffc8cfe7227c8c2d169588ce6a4c09996e0aa802664233",
    "robin_furniture01_14": "c2d4747063deffd3cce0643bda1066be109bd62a12e82b84c6864017785f4c2d",
}
PREFIX = "estate_drawers_mfd02_"
K = 78.383666


def _canvas(values, image):
    result = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _opaque_source(source):
    pixels = source.load()
    width, height = source.size
    result = Image.new("RGBA", source.size, (48, 47, 46, 255))
    target = result.load()
    queue = deque()
    for y in range(height):
        for x in range(width):
            rgba = pixels[x, y]
            if rgba[3]:
                alpha = rgba[3] / 255
                base = (48, 47, 46)
                target[x, y] = tuple(
                    round(rgba[c] * alpha + base[c] * (1 - alpha)) for c in range(3)
                ) + (255,)
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        color = target[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and target[nx, ny][3] == 0:
                target[nx, ny] = color
                queue.append((nx, ny))
    return result


def _material(source, name, images):
    key = PREFIX + name + "_source_surface"
    if key not in images:
        images[key] = _opaque_source(source)
    dark_key = PREFIX + name + "_pull_finish"
    if dark_key not in images:
        dark = Image.new("RGBA", (8, 8), (24, 23, 22, 255))
        images[dark_key] = dark
    case_key = PREFIX + "case_finish"
    if case_key not in images:
        images[case_key] = Image.new("RGBA", (8, 8), (48, 47, 46, 255))
    return key, dark_key, case_key


def _box(mesh, bounds, material, side_material=None):
    x0, x1, y0, y1, z0, z1 = bounds
    start = len(mesh.faces)
    mesh.box(x0, x1, y0, y1, z0, z1, material)
    if side_material is not None:
        for index in range(start, start + 6):
            points, _key, uv = mesh.faces[index]
            if index != start + 1:
                mesh.faces[index] = (points, side_material, uv)
    mesh.components.append((start, len(mesh.faces), bounds))


def _cabinet(material, dark, case):
    mesh = Mesh()
    mesh.components = []
    x0, x1 = -0.382, 0.398
    y0, y1 = -0.463, 0.227
    z0, z1 = 0.0, 0.856
    front = 0.156
    case_x = 0.060
    case_y = 0.060

    # Side, back, cap and floor panels form the load-bearing closed carcass.
    _box(mesh, (x0, x0 + case_x, y0, y1, 0.047, 0.844), material)
    _box(mesh, (x1 - case_x, x1, y0, y1, 0.047, 0.844), material)
    _box(
        mesh,
        (
            x0 + case_x - 0.006,
            x1 - case_x + 0.006,
            y0 + 0.003,
            y0 + case_y,
            0.048,
            0.838,
        ),
        material,
    )
    _box(mesh, (x0 + 0.002, x1 - 0.002, y0 + 0.002, y1 - 0.002, z0, 0.055), material)
    _box(
        mesh,
        (
            x0 + case_x - 0.005,
            x1 - case_x + 0.005,
            y0 + case_y - 0.008,
            y1 - 0.003,
            0.762,
            0.845,
        ),
        material,
    )

    # Front stiles and cross rails leave distinct, supported drawer bays.
    for za, zb in ((0.095, 0.145), (0.355, 0.395)):
        _box(
            mesh,
            (x0 + case_x - 0.004, x1 - case_x + 0.004, front, y1 - 0.001, za, zb),
            material,
        )
    _box(mesh, (x0 + case_x - 0.005, -0.108, front, y1 - 0.002, 0.455, 0.475), material)
    _box(mesh, (-0.122, -0.075, front, y1, 0.475, 0.635), material)
    _box(
        mesh,
        (
            x0 + case_x - 0.003,
            x1 - case_x + 0.003,
            front + 0.001,
            y1 - 0.002,
            0.633,
            0.765,
        ),
        material,
    )

    # Each drawer is a finite closed box fitted behind its source-visible face.
    drawers = (
        (-0.300, 0.302, -0.025, front + 0.014, 0.143, 0.354),
        (-0.075, 0.295, -0.025, front + 0.014, 0.393, 0.634),
        (-0.355, -0.120, -0.025, front + 0.014, 0.471, 0.605),
    )
    for bounds in drawers:
        _box(mesh, bounds, material)

    # The teal inset board sits inside the dark cap rim and remains fully finite.
    _box(
        mesh,
        (x0 + 0.060, x1 - 0.060, y0 + 0.055, y1 - 0.055, 0.844, z1),
        material,
        side_material=case,
    )

    # Source-painted horizontal pulls are modeled as supported, closed bars.
    # Small rectangular brackets meet both the drawer face and each bar end.
    for x, z, width in ((0.117, 0.575, 0.215), (-0.024, 0.307, 0.420)):
        left, right = x - width / 2, x + width / 2
        for end in (left, right):
            _box(
                mesh,
                (
                    end - 0.012,
                    end + 0.012,
                    front + 0.008,
                    front + 0.040,
                    z - 0.012,
                    z + 0.012,
                ),
                dark,
            )
        start = len(mesh.faces)
        mesh.segment((left, 0.190, z), (right, 0.190, z), 0.012, dark, 8)
        mesh.components.append((start, len(mesh.faces), "pull-bar"))
    return mesh


def _validate_components(mesh):
    volumes = []
    for part, (start, end, _bounds) in enumerate(mesh.components):
        faces = mesh.faces[start:end]
        edges = {}
        volume = 0.0
        for points, _material_key, _uv in faces:
            for a, b in zip(points, points[1:] + points[:1]):
                qa = tuple(round(value, 7) for value in a)
                qb = tuple(round(value, 7) for value in b)
                edges.setdefault(tuple(sorted((qa, qb))), []).append((qa, qb))
            for index in range(1, len(points) - 1):
                a, b, c = points[0], points[index], points[index + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if any(len(uses) != 2 or uses[0] != uses[1][::-1] for uses in edges.values()):
            raise ValueError(f"Part {part} is open or inconsistently wound")
        if volume <= 1e-10:
            raise ValueError(f"Part {part} is inward or has no positive volume")
        volumes.append(volume)
    if len(volumes) != 20:
        raise ValueError(f"Unexpected finite part count: {len(volumes)}")


def _source_uv(mesh, material, case):
    mapped = Mesh()
    for points, key, _uv in mesh.faces:
        if key == material:
            a, b, c = (points[i] for i in range(3))
            ab = tuple(b[i] - a[i] for i in range(3))
            ac = tuple(c[i] - a[i] for i in range(3))
            normal = (
                ab[1] * ac[2] - ab[2] * ac[1],
                ab[2] * ac[0] - ab[0] * ac[2],
                ab[0] * ac[1] - ab[1] * ac[0],
            )
            if (
                sum(normal[i] * (0.6123724357, 0.6123724357, 0.5)[i] for i in range(3))
                <= 0
            ):
                mapped.face(points, case, _uv)
                continue
            uv = []
            for x, y, z in points:
                screen_x = 64 + 64 * (x - y)
                screen_y = 224 + 32 * (x + y) - K * z
                uv.append(
                    (
                        min(1.0, max(0.0, (screen_x - 0.5) / 127.0)),
                        min(1.0, max(0.0, (screen_y - 0.5) / 255.0)),
                    )
                )
            mapped.face(points, key, uv)
        else:
            mapped.face(points, key, _uv)
    mapped.face_normals = dict(mesh.face_normals)
    return mapped


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    if tuple(values) != VALUES[name] or props.get("Facing") != FACING[name]:
        raise ValueError(f"Unexpected drawer metadata for {name}")
    if (
        props.get("CustomName") != "Drawers"
        or props.get("GroupName") != "Ro-Miku MF-D02"
    ):
        raise ValueError(f"Unexpected drawer family for {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Source artwork changed for {name}")
    surface, dark, case = _material(source, name, images)
    authored = _cabinet(surface, dark, case)
    _validate_components(authored)
    mesh = orient(authored, props)
    if props["Facing"] == "E":
        mesh = mesh.transformed(dx=-0.008, dy=0.039)
    mesh = _source_uv(mesh, surface, case)
    if mesh.triangles() > 5000:
        raise ValueError(f"Drawer model exceeds triangle budget: {name}")
    return (
        mesh,
        "Two-tier teal Ro-Miku cabinet with fitted closed drawers, inset top and mounted horizontal pulls",
    )
