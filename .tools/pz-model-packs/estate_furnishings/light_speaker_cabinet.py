"""Finite Ro-Miku speaker cabinet matching the two Estate 39 source facings."""

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh

PREFIX = "estate_light_speaker_"
NAMES = {"robin_furniture_light01_38", "robin_furniture_light01_39"}
BOUNDS = (-0.4079819, 0.4313819, -0.3670449, 0.1078448, 0.0, 1.8698)


SIDE_RECESSES = ((-0.323, 0.042, 1.55, 1.79), (-0.323, 0.042, 0.70, 0.94))


def _mat(images, key, color):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return name


def _canvas(name, values, crop, images):
    key = PREFIX + "source_" + name
    if key not in images:
        w, h = values[6:8]
        ox, oy = values[4:6]
        back = Image.new("RGBA", (w, h), (37, 39, 38, 255))
        back.alpha_composite(crop.convert("RGBA"), (ox, oy))
        back.putalpha(255)
        images[key] = back
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _uv(point, rotation, center, size):
    x, y, z = point
    if rotation:
        cx, cy = center
        if rotation == 90:
            x, y = cx - (y - cy), cy + (x - cx)
        else:
            x, y = cx + (y - cy), cy - (x - cx)
    u, v = _project((x, y, z))
    if rotation:
        u -= 19.0
    w, h = size
    return ((u - 0.5) / (w - 1), (v - 0.5) / (h - 1))


def _face(mesh, points, material, rotation=0, center=(0, 0), size=None, uv=None):
    if uv is None:
        if size is None:
            mesh.face(points, material)
            return
        uv = [_uv(p, rotation, center, size) for p in points]
    mesh.face(points, material, uv)


def _box(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    material,
    source_faces=None,
    rotation=0,
    center=(0, 0),
    size=None,
):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    named = {
        "bottom": (a, d, c, b),
        "top": (e, f, g, h),
        "front": (a, b, f, e),
        "back": (d, h, g, c),
        "left": (a, e, h, d),
        "right": (b, c, g, f),
    }
    source_faces = source_faces or {}
    for face_name, points in named.items():
        _face(
            mesh,
            points,
            source_faces.get(face_name, material),
            rotation,
            center,
            size,
        )


def _side_with_recesses(
    mesh, x, sign, y0, y1, z0, z1, material, dark, rotation, center, size
):
    # Two inset rectangular recesses match the upper and lower side panels.
    recesses = SIDE_RECESSES
    ys = sorted({y0, y1, *[v for r in recesses for v in r[:2]]})
    zs = sorted({z0, z1, *[v for r in recesses for v in r[2:]]})
    eps = 1e-7
    for j in range(len(ys) - 1):
        for k in range(len(zs) - 1):
            ya, yb, za, zb = ys[j], ys[j + 1], zs[k], zs[k + 1]
            if any(
                ya >= r[0] - eps
                and yb <= r[1] + eps
                and za >= r[2] - eps
                and zb <= r[3] + eps
                for r in recesses
            ):
                continue
            pts = [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)]
            if sign < 0:
                pts.reverse()
            _face(mesh, pts, material, rotation, center, size)

    def wall(points, normal):
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(n[i] * normal[i] for i in range(3)) < 0:
            points.reverse()
        mesh.face(points, dark)

    inset = x - sign * 0.025
    for ya, yb, za, zb in recesses:
        # Side walls face into the recess; the inset back closes the cavity.
        wall([(x, ya, za), (inset, ya, za), (inset, ya, zb), (x, ya, zb)], (0, 1, 0))
        wall([(x, yb, za), (x, yb, zb), (inset, yb, zb), (inset, yb, za)], (0, -1, 0))
        wall([(x, ya, za), (x, yb, za), (inset, yb, za), (inset, ya, za)], (0, 0, 1))
        wall([(x, ya, zb), (inset, ya, zb), (inset, yb, zb), (x, yb, zb)], (0, 0, -1))
        points = [(inset, ya, za), (inset, yb, za), (inset, yb, zb), (inset, ya, zb)]
        if sign < 0:
            points.reverse()
        mesh.face(points, material, [_uv((x, y, z), rotation, center, size) for _, y, z in points])


def _normal_face(mesh, points, material, target, rotation, center, size):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points = list(reversed(points))
    _face(mesh, points, material, rotation, center, size)


def _cabinet_shell(
    mesh, bounds, source, dark, recess, side_sources, rotation, center, size
):
    x0, x1, y0, y1, z0, z1 = bounds
    openings = SIDE_RECESSES
    ys = sorted({y0, y1, *[value for opening in openings for value in opening[:2]]})
    zs = sorted({z0, z1, *[value for opening in openings for value in opening[2:]]})
    for ya, yb in zip(ys, ys[1:]):
        _normal_face(
            mesh,
            [(x0, ya, z0), (x1, ya, z0), (x1, yb, z0), (x0, yb, z0)],
            dark,
            (0, 0, -1),
            rotation,
            center,
            size,
        )
        _normal_face(
            mesh,
            [(x0, ya, z1), (x1, ya, z1), (x1, yb, z1), (x0, yb, z1)],
            source,
            (0, 0, 1),
            rotation,
            center,
            size,
        )
    for za, zb in zip(zs, zs[1:]):
        _normal_face(
            mesh,
            [(x0, y0, za), (x0, y0, zb), (x1, y0, zb), (x1, y0, za)],
            dark,
            (0, -1, 0),
            rotation,
            center,
            size,
        )
        _normal_face(
            mesh,
            [(x0, y1, za), (x1, y1, za), (x1, y1, zb), (x0, y1, zb)],
            source,
            (0, 1, 0),
            rotation,
            center,
            size,
        )
    for x, sign, donor_rotation in ((x0, -1, -90), (x1, 1, 0)):
        _side_with_recesses(mesh, x, sign, y0, y1, z0, z1, side_sources[sign],
                            recess, donor_rotation, center, size)


def _ellipsoid_y(
    mesh,
    x,
    y,
    z,
    rx,
    ry,
    rz,
    material,
    source,
    rotation,
    center,
    size,
    sides=16,
    rings=4,
):
    part = Mesh()
    part.ellipsoid(x, z, y, rx, rz, ry, material, sides=sides, rings=rings)
    for index, (points, mat, uv) in enumerate(part.faces):
        # Swap Y/Z so the shallow ellipsoid bulges from the front (+Y).
        mapped = [(px, pz, py) for px, py, pz in points]
        mapped = mapped[::-1]
        a, b, c = mapped[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal_y = ab[2] * ac[0] - ab[0] * ac[2]
        use_source = normal_y > 0
        part.faces[index] = (
            mapped,
            source if use_source else material,
            [_uv(p, rotation, center, size) for p in mapped]
            if use_source
            else uv[::-1],
        )
    mesh.add(part)


def _speaker_front(mesh, source, rotation, center, size, dark):
    y = BOUNDS[3] - 0.006
    # Drivers sit on the same physical panel; source projection naturally staggers their pixels.
    for x, z in ((-0.19, 1.42), (0.17, 1.42)):
        _ellipsoid_y(
            mesh,
            x,
            y + 0.003,
            z,
            0.129,
            0.009,
            0.129,
            dark,
            source,
            rotation,
            center,
            size,
        )
        _ellipsoid_y(
            mesh,
            x,
            y + 0.012,
            z,
            0.042,
            0.005,
            0.042,
            dark,
            source,
            rotation,
            center,
            size,
            sides=12,
            rings=3,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    source = _canvas(name, values, image, images)
    dark = _mat(images, "dark_plastic", (32, 34, 33))
    recess = _mat(images, "recess", (23, 25, 24))
    black = _mat(images, "driver", (35, 36, 35))
    x0, x1, y0, y1, z0, z1 = BOUNDS
    rotation = -90 if props.get("Facing") == "E" else 0
    center = ((x0 + x1) * 0.5, (y0 + y1) * 0.5)
    size = tuple(values[6:8])
    m = Mesh()
    side_sources = {}
    for side, sprite in ((-1, "robin_furniture_light01_38"), (1, "robin_furniture_light01_39")):
        donor_values, donor_image = source_art[sprite]
        side_sources[side] = _canvas(sprite, donor_values, donor_image, images)
    _cabinet_shell(m, BOUNDS, source, dark, recess, side_sources, rotation, center, size)
    # The unprinted casing below the right grille is the finish donor for the rear.
    rear = PREFIX + "rear_casing"
    if rear not in images:
        donor = images[side_sources[1]]
        sample = Image.new("RGBA", (24, 38))
        for j in range(sample.height):
            for i in range(sample.width):
                y = -0.32 + 0.35 * (i + 0.5) / sample.width
                z = 0.61 - 0.49 * (j + 0.5) / sample.height
                u, v = _uv((x1, y, z), 0, center, size)
                sample.putpixel((i, j), donor.getpixel((round(u * (size[0]-1)), round(v * (size[1]-1)))))
        finish = Image.new("RGBA", (3 * sample.width, 4 * sample.height))
        for row in range(4):
            for column in range(3):
                patch = sample if column % 2 == 0 else sample.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                if row % 2:
                    patch = patch.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                finish.paste(patch, (column * sample.width, row * sample.height))
        images[rear] = finish
    for i, (points, material, uv) in enumerate(m.faces):
        if material == dark and all(y == y0 for _, y, _ in points):
            m.faces[i] = (points, rear, [((x-x0)/(x1-x0), 1-z/z1) for x, _, z in points])
    tan = _mat(images, "side_panel_trim", (103, 84, 61))
    for xa, xb in ((x0 - 0.006, x0 + 0.004), (x1 - 0.004, x1 + 0.006)):
        for ya, yb, z, _ in SIDE_RECESSES:
            _box(m, xa, xb, ya, yb, z - 0.008, z + 0.008, tan)
    _speaker_front(m, source, rotation, center, size, black)
    support = int(props["Surface"]) * 2.4494896 / 96
    fitted = Mesh()
    for points, material, uv in m.faces:
        placed = []
        for x, y, z in points:
            if rotation:
                x, y = (center[0] + y - center[1] - 0.1484375,
                        center[1] - x + center[0] + 0.1484375)
            placed.append((x, y, z * support / z1))
        fitted.face(placed, material, uv)
    m = fitted
    return (
        m,
        "Floor-standing Ro-Miku AMX cabinet with source-mapped front, top and both sides, four inset side panels, and paired shallow closed drivers.",
    )
