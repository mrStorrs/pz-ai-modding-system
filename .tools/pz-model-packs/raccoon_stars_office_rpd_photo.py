"""Build the framed RPD badge photos mounted on their verified walls."""

from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = ("shisan_rpd5_54", "shisan_rpd5_55")
ANGLES = {"S": 0, "E": 270}
SOURCE_BY_FACING = {"S": NAMES[0], "E": NAMES[1]}
SLUG = "stars_office_rpd_photo"


def _mat(images, key, color):
    name = SLUG + "_" + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), color + (255,))
    return name


def _source_canvas(images, facing, source_entry, wood):
    key = SLUG + "_art_" + facing.lower()
    if key not in images:
        values, art = source_entry
        canvas = Image.new("RGBA", (values[-2], values[-1]), wood + (255,))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[key] = canvas
    return key


def _project(point, values):
    _, _, _, _, _, _, w, h = values
    scale = 1 if (w, h) == (64, 128) else 2
    x, y, z = point
    px = 32 * scale * (x - y) + w / 2
    py = h - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z
    return (px - 0.5) / (w - 1), (py - 0.5) / (h - 1)


def _sample(image, bounds):
    x0, y0, x1, y1 = bounds
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 200
    ]
    if not pixels:
        raise ValueError("No opaque wood samples")
    pixels.sort(key=lambda c: c[0])
    return tuple(sorted(c[i] for c in pixels)[len(pixels) // 2] for i in range(3))


def _quad(mesh, points, material, uv=None):
    mesh.face(points, material, uv)


def _print_panel(mesh, x0, x1, z0, z1, yfront, yback, art, values, side_material):
    back = [(x0, yback, z0), (x1, yback, z0), (x1, yback, z1), (x0, yback, z1)]
    front_raw = [(x0, yfront, z0), (x1, yfront, z0), (x1, yfront, z1), (x0, yfront, z1)]
    _quad(mesh, back, side_material)
    front = [front_raw[0], front_raw[3], front_raw[2], front_raw[1]]
    uv = [_project(p, values) for p in front]
    _quad(mesh, front, art, uv)
    _quad(mesh, [back[0], back[1], front_raw[1], front_raw[0]][::-1], side_material)
    _quad(mesh, [back[1], back[2], front_raw[2], front_raw[1]][::-1], side_material)
    _quad(mesh, [back[2], back[3], front_raw[3], front_raw[2]][::-1], side_material)
    _quad(mesh, [back[3], back[0], front_raw[0], front_raw[3]][::-1], side_material)


def _face_normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _ring(mesh, outer, inner, yback, yfront, material):
    def corners(rect, y):
        x0, x1, z0, z1 = rect
        return [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]

    ob, of = corners(outer, yback), corners(outer, yfront)
    ib, inf = corners(inner, yback), corners(inner, yfront)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([ob[i], ob[j], ib[j], ib[i]], material)
        mesh.face([inf[i], inf[j], of[j], of[i]], material)
        mesh.face([ob[i], of[i], of[j], ob[j]], material)
        mesh.face([ib[j], inf[j], inf[i], ib[i]], material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if (
        facing not in ANGLES
        or props.get("CustomName") != "RPD photo"
        or props.get("MoveType") != "WallObject"
    ):
        raise ValueError(f"Unexpected RPD photo properties: {name}")
    if source_art is None or any(n not in source_art for n in NAMES):
        raise ValueError("Both facing images are required")
    wood_samples = [_sample(source_art[n][1], (2, 20, 12, 65)) for n in NAMES]
    wood_color = tuple(
        sorted(c[i] for c in wood_samples)[len(wood_samples) // 2] for i in range(3)
    )
    wood = _mat(images, "wood", wood_color)
    dark = _mat(images, "mat", (33, 34, 32))
    board = _mat(images, "back", (58, 43, 30))
    art = _source_canvas(
        images, facing, source_art[SOURCE_BY_FACING[facing]], wood_color
    )
    m = Mesh()
    # Full solid backing meets the renderer's wall at local Y=-0.5.
    m.box(-0.56, 0.46, -0.500, -0.445, 1.20, 2.14, board)
    # Wood frame rails form a finite ring around the inset mat and print.
    _ring(m, (-0.56, 0.46, 1.20, 2.14), (-0.45, 0.35, 1.32, 2.02), -0.455, -0.395, wood)
    _ring(
        m, (-0.45, 0.35, 1.32, 2.02), (-0.405, 0.305, 1.36, 1.95), -0.405, -0.385, dark
    )
    # Print dimensions come from the observed inner opening in both atlas facings.
    _print_panel(m, -0.405, 0.305, 1.36, 1.95, -0.392, -0.410, art, values, dark)
    # Put the frame's front-facing planes on the source-projected artwork.
    degree = ANGLES[facing]
    m.faces = [
        ([(-0.05 + (x + 0.05) * 0.90, y, z) for x, y, z in points], material, uv)
        for points, material, uv in m.faces
    ]
    if facing == "E":
        m = m.transformed(dy=-0.05)
    dx = 0.04 if facing == "S" else 0.05
    m = m.transformed(degrees=degree, dx=dx)
    faces = []
    view = (0.0, 0.58, 0.0) if facing == "S" else (0.58, 0.0, 0.0)
    for points, material, uv in m.faces:
        normal = _face_normal(points)
        inbounds = all(
            -1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8
            for u, v in [_project(p, values) for p in points]
        )
        visible = normal[0] * view[0] + normal[1] * view[1] > 1e-8 or normal[2] > 1e-8
        if material == art:
            faces.append((points, art, [_project(p, values) for p in points]))
        elif visible and inbounds and material in (wood, dark):
            faces.append((points, art, [_project(p, values) for p in points]))
        else:
            faces.append((points, material, uv if uv else [(0.5, 0.5)] * len(points)))
    m.faces = faces
    return (
        m,
        "Wall-mounted wooden frame with recessed dark mat, photographic RPD badge print, solid back and wall-contacting rear plane",
    )
