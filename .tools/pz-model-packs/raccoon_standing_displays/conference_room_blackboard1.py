"""Build the two-section, double-wide Conference Room easel blackboard."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

OWNER = "RaccoonCityB42"
NAMES = tuple(f"shisan_rpd6_{index}" for index in (52, 53, 54, 55))
SLUG = "conference_room_blackboard1"


def _material(images, key, color):
    name = SLUG + "_" + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def _surface(images, name, entry, wood=False):
    key = SLUG + ("_wood_" if wood else "_art_") + name.rsplit("_", 1)[1]
    if key not in images:
        values, art = entry
        canvas = Image.new("RGBA", (values[-2], values[-1]), (0, 0, 0, 0))
        canvas.alpha_composite(art, (values[4], values[5]))
        if wood:
            wood_pixels = [
                p[:3]
                for p in canvas.getdata()
                if p[3] > 180 and p[0] > p[1] * 1.12 and p[1] > p[2] * 1.15
            ]
            wood_pixels.sort(key=lambda p: p[0])
            fill = wood_pixels[len(wood_pixels) // 2] if wood_pixels else (112, 64, 38)
            pixels = canvas.load()
            for y in range(canvas.height):
                for x in range(canvas.width):
                    r, g, b, a = pixels[x, y]
                    if a == 0:
                        pixels[x, y] = (*fill, 255)
        images[key] = canvas
    return key


def _project(point, values):
    x, y, z = point
    width, height = values[-2:]
    scale = width / 64
    px = 32 * scale * (x - y) + width / 2
    py = height - 16 * scale + 16 * scale * (x + y) - 39.191833 * scale * z
    px = min(width - 0.5, max(0.5, px))
    py = min(height - 0.5, max(0.5, py))
    return (px - 0.5) / (width - 1), (py - 0.5) / (height - 1)


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _prism_yz(mesh, x0, x1, y0, z0, y1, z1, thickness, material):
    dy, dz = y1 - y0, z1 - z0
    length = math.hypot(dy, dz)
    ny, nz = -dz / length * thickness / 2, dy / length * thickness / 2
    a = (y0 + ny, z0 + nz)
    b = (y0 - ny, z0 - nz)
    c = (y1 - ny, z1 - nz)
    d = (y1 + ny, z1 + nz)
    points = [
        [(x0, a[0], a[1]), (x0, b[0], b[1]), (x0, c[0], c[1]), (x0, d[0], d[1])],
        [(x1, d[0], d[1]), (x1, c[0], c[1]), (x1, b[0], b[1]), (x1, a[0], a[1])],
        [(x0, a[0], a[1]), (x1, a[0], a[1]), (x1, b[0], b[1]), (x0, b[0], b[1])],
        [(x0, b[0], b[1]), (x1, b[0], b[1]), (x1, c[0], c[1]), (x0, c[0], c[1])],
        [(x0, c[0], c[1]), (x1, c[0], c[1]), (x1, d[0], d[1]), (x0, d[0], d[1])],
        [(x0, d[0], d[1]), (x1, d[0], d[1]), (x1, a[0], a[1]), (x0, a[0], a[1])],
    ]
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    for face in points:
        n = _normal(face)
        fcenter = tuple(sum(p[i] for p in face) / len(face) for i in range(3))
        if sum(n[i] * (fcenter[i] - center[i]) for i in range(3)) < 0:
            face.reverse()
        mesh.face(face, material)


def _section(facing, section, values, images, art_key, wood_key):
    m = Mesh()
    wood = _material(images, "wood", (112, 64, 38))
    slate = _material(images, "slate_back", (28, 39, 43))
    chalk_tray = _material(images, "tray_edge", (136, 87, 54))

    # All spanning rails are one piece per facing, divided at export.
    _box(m, (-0.462, 1.462, -0.045, 0.045, 0.65, 1.47), slate)
    _box(m, (-0.475, 1.475, -0.065, 0.065, 1.425, 1.56), wood)
    _box(m, (-0.475, 1.475, -0.064, 0.087, 0.56, 0.68), wood)
    _box(m, (-0.472, 1.472, 0.073, 0.16, 0.53, 0.59), chalk_tray)
    for outer_x in (-0.44, 1.44):
        _box(m, (outer_x - 0.051, outer_x + 0.051, -0.07, 0.07, 0.049, 1.58), wood)
        _box(m, (outer_x - 0.055, outer_x + 0.055, -0.22, 0.22, 0.0, 0.075), wood)
        for side in (-1, 1):
            _prism_yz(
                m,
                outer_x - 0.035,
                outer_x + 0.035,
                side * 0.035,
                0.56,
                side * 0.195,
                0.050,
                0.045,
                wood,
            )

    # Turn the E-facing assembly so its section axis follows the audited Y grid.
    if facing == "E":
        m = m.transformed(degrees=-90, dy=1.0)
    gx, gy = (section, 0) if facing == "S" else (0, 1 - section)
    cells = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    m = partition(
        m.transformed(dx=-gx, dy=-gy),
        {"SpriteGridPos": f"{gx},{gy}", "_GridCells": cells},
    )

    front = (1.0, 0.0, 0.0) if facing == "E" else (0.0, 1.0, 0.0)
    faces = []
    for points, material, _uv in m.faces:
        n = _normal(points)
        source_face = sum(n[i] * front[i] for i in range(3)) > 1e-8
        if source_face:
            uv = [_project(p, values) for p in points]
            tex = wood_key if material in {wood, chalk_tray} else art_key
            faces.append((points, tex, uv))
        else:
            faces.append((points, material, [(0.5, 0.5)] * len(points)))
    m.faces = faces
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("All four blackboard sections are required")
    if (
        props.get("CustomName") != "Blackboard1"
        or props.get("GroupName") != "Conference Room"
    ):
        raise ValueError("Unexpected Conference Room blackboard metadata")
    facing = props.get("Facing")
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if facing == "S" and grid[1] == 0 and grid[0] in (0, 1):
        section = grid[0]
    elif facing == "E" and grid[0] == 0 and grid[1] in (0, 1):
        section = 0 if grid[1] == 1 else 1
    else:
        raise ValueError("Unexpected blackboard facing/grid position")
    entry = source_art[name]
    art_key = _surface(images, name, entry)
    wood_key = _surface(images, name, entry, wood=True)
    mesh = _section(facing, section, values, images, art_key, wood_key)
    return (
        mesh,
        "Half of the two-cell freestanding chalkboard, with wood frame, chalk tray, and outer A-frame support",
    )
