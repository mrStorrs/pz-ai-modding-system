"""Model the three-tier, wheeled Library Small bookshelf and its books."""

import math

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAMES = {"shisan_rpd6_44", "shisan_rpd6_45"}
PREFIX = "library_small_bookshelf_"


def _mat(images, name, color):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return key


def _box(mesh, bounds, material):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda q: abs(n[q]))
        uv_axes = [q for q in range(3) if q != axis]
        lows = [min(p[q] for p in points) for q in uv_axes]
        spans = [
            max(1e-8, max(p[q] for p in points) - lo) for q, lo in zip(uv_axes, lows)
        ]
        uv = [
            ((p[uv_axes[0]] - lows[0]) / spans[0], (p[uv_axes[1]] - lows[1]) / spans[1])
            for p in points
        ]
        mesh.faces[i] = (points, key, uv)


def _rod(mesh, a, b, radius, material, sides=10):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(q * q for q in u))
    u = [q / ul for q in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rows = []
    for point in (a, b):
        rows.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    lo, hi = rows
    mesh.face(lo[::-1], material)
    mesh.face(hi, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([lo[i], lo[j], hi[j], hi[i]], material)


def _wheel(mesh, x, y, z, radius, width, material, hub):
    angles = [i * math.tau / 12 for i in range(9)] + [
        4 * math.tau / 6,
        5 * math.tau / 6,
    ]
    rows = []
    for xx in (x - width / 2, x + width / 2):
        row = []
        for angle in angles:
            wheel_z = z + radius * math.sin(angle)
            row.append(
                (
                    xx,
                    y + radius * math.cos(angle),
                    0.0 if wheel_z < radius * 0.16 else wheel_z,
                )
            )
        rows.append(row)
    a, b = rows
    mesh.face(a[::-1], material)
    mesh.face(b, material)
    for i in range(len(angles)):
        j = (i + 1) % len(angles)
        mesh.face([a[i], a[j], b[j], b[i]], material)
    _rod(
        mesh,
        (x - width / 2 - 0.002, y, z),
        (x + width / 2 + 0.002, y, z),
        radius * 0.26,
        hub,
        8,
    )


def _book(mesh, x0, x1, y0, y1, z0, z1, cover, paper, detail=None):
    start = len(mesh.faces)
    _box(mesh, (x0, x1, y0, y1, z0, z1), cover)
    # The front spine and page edge are separate finishes on each closed volume.
    points, key, uv = mesh.faces[start + 3]
    mesh.faces[start + 3] = (points, cover, uv)
    points, key, uv = mesh.faces[start + 1]
    mesh.faces[start + 1] = (points, paper, uv)
    for idx in (start, start + 2, start + 4, start + 5):
        points, key, uv = mesh.faces[idx]
        mesh.faces[idx] = (points, paper, uv)
    if detail:
        # A thin sampled spine band follows the actual front face of the book.
        inset = 0.001
        _box(
            mesh,
            (
                x0 + (x1 - x0) * 0.18,
                x0 + (x1 - x0) * 0.27,
                y1 - inset * 0.3,
                y1 + inset * 2,
                z0 + (z1 - z0) * 0.15,
                z1 - (z1 - z0) * 0.15,
            ),
            detail,
        )


def _textures(images, source_art):
    # These small, opaque crops come only from the photographed wood and covers.
    art = source_art["shisan_rpd6_44"][1]
    samples = {
        "wood": ((56, 35, 63, 45), (80, 49, 38)),
        "olive": ((22, 25, 27, 36), (107, 84, 44)),
        "gold": ((35, 26, 40, 37), (107, 85, 35)),
        "red": ((23, 49, 30, 59), (113, 72, 47)),
        "orange": ((39, 49, 47, 59), (117, 66, 19)),
        "cream": ((13, 73, 15, 74), (182, 175, 170)),
        "green": ((42, 74, 50, 82), (107, 78, 29)),
    }
    keys = {}
    for label, (box, fallback) in samples.items():
        key = PREFIX + "sample_" + label
        if key not in images:
            sample = art.crop(box).convert("RGBA")
            if sample.getchannel("A").getextrema()[0] < 230:
                raise ValueError("Finish sample crosses source silhouette: " + label)
            sample.putalpha(255)
            images[key] = sample.resize((24, 32), Image.Resampling.BILINEAR)
        keys[label] = key
    white = PREFIX + "sample_tube"
    if white not in images:
        pixels = [
            art.getpixel((x, y))
            for y in range(38, 64)
            for x in range(6)
            if art.getpixel((x, y))[3] > 220
            and min(art.getpixel((x, y))[:3]) > 175
            and max(art.getpixel((x, y))[:3]) - min(art.getpixel((x, y))[:3]) < 24
        ]
        rgb = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
        images[white] = Image.new("RGBA", (8, 8), (*rgb, 255))
    keys["tube"] = white
    keys["darkwood"] = _mat(images, "interior_darkwood", (47, 28, 21))
    keys["pages"] = _mat(images, "paper_edges", (182, 155, 111))
    keys["rubber"] = _mat(images, "wheel_rubber", (28, 27, 25))
    keys["hub"] = _mat(images, "wheel_hub", (108, 104, 96))
    keys["book_detail"] = _mat(images, "spine_detail", (179, 130, 60))
    return keys


def _build(images, source_art):
    t = _textures(images, source_art)
    m = Mesh()
    wood, dark, metal = t["wood"], t["darkwood"], t["tube"]
    # A solid wooden back and end panels enclose three open book bays.
    _box(m, (-0.355, 0.355, -0.175, -0.145, 0.11, 0.91), dark)
    for sx in (-1, 1):
        x0, x1 = (-0.37, -0.33) if sx < 0 else (0.33, 0.37)
        _box(m, (x0, x1, -0.16, 0.16, 0.10, 0.91), wood)
    levels = (0.10, 0.365, 0.63)
    for i, z in enumerate(levels):
        thickness = 0.035 if i < 3 else 0.04
        _box(m, (-0.35, 0.35, -0.17, 0.155, z, z + thickness), wood)
        # A narrow front retaining rail keeps the books seated on each deck.
        _rod(
            m,
            (-0.345, 0.158, z + thickness * 0.58),
            (0.345, 0.158, z + thickness * 0.58),
            0.009,
            metal,
            8,
        )

    # The photographed rows are modeled as separate closed books and folders.
    top_colors = ("olive", "gold", "olive", "gold", "olive", "gold", "olive")
    x = -0.292
    for i, color in enumerate(top_colors):
        width = 0.052 + (0.008 if i % 3 == 0 else 0)
        height = (0.19, 0.205, 0.175, 0.215, 0.185)[i % 5]
        _book(
            m,
            x,
            x + width,
            -0.075,
            0.123,
            0.665,
            0.665 + height,
            t[color],
            t["pages"],
            t["book_detail"] if i in (2, 6) else None,
        )
        x += width + 0.008
    _box(m, (0.17, 0.30, -0.07, 0.11, 0.665, 0.700), t["red"])
    _box(m, (0.16, 0.29, -0.06, 0.12, 0.697, 0.736), t["olive"])
    _box(m, (0.18, 0.30, -0.05, 0.11, 0.734, 0.772), t["darkwood"])

    mid = [
        ("orange", -0.25, -0.08, 0.55),
        ("red", -0.065, 0.085, 0.57),
        ("gold", 0.10, 0.27, 0.55),
    ]
    for color, x0, x1, top in mid:
        _book(m, x0, x1, -0.08, 0.12, 0.40, top, t[color], t["pages"])
    _box(m, (-0.25, -0.08, -0.04, 0.11, 0.405, 0.425), t["orange"])

    x = -0.29
    for i in range(5):
        width = 0.052
        height = (0.19, 0.17, 0.205, 0.18, 0.20, 0.18)[i]
        _book(
            m, x, x + width, -0.075, 0.12, 0.132, 0.145 + height, t["cream"], t["pages"]
        )
        x += width + 0.008
    _book(m, 0.115, 0.285, -0.06, 0.12, 0.132, 0.345, t["green"], t["pages"])

    # Four silver corner hoops join at the crown and base; the shelves remain open.
    for x in (-0.355, 0.355):
        for y in (-0.16, 0.16):
            _rod(m, (x, y, 0.045), (x, y, 0.93), 0.012, metal, 10)
        arch = (
            (-0.16, 0.93),
            (-0.13, 0.962),
            (-0.08, 0.985),
            (0.0, 0.99),
            (0.08, 0.985),
            (0.13, 0.962),
            (0.16, 0.93),
        )
        for a, b in zip(arch, arch[1:]):
            _rod(m, (x, a[0], a[1]), (x, b[0], b[1]), 0.012, metal, 10)
    for y in (-0.16, 0.16):
        _rod(m, (-0.355, y, 0.045), (0.355, y, 0.045), 0.014, metal, 10)
        _rod(m, (-0.355, y, 0.925), (0.355, y, 0.925), 0.012, metal, 10)

    # Casters beneath each corner contact the floor and overlap the frame feet.
    for x in (-0.29, 0.29):
        for y in (-0.125, 0.125):
            _box(m, (x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.04, 0.124), t["hub"])
            _box(m, (x - 0.016, x + 0.016, y - 0.018, y + 0.018, 0, 0.019), t["rubber"])
            _wheel(m, x, y, 0.043, 0.043, 0.024, t["rubber"], t["hub"])
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Small bookshelf"
        or props.get("GroupName") != "Library"
    ):
        raise ValueError("Unexpected small bookshelf metadata")
    if props.get("Facing") not in ("S", "E"):
        raise ValueError("Unexpected bookshelf facing")
    if source_art is None:
        raise ValueError(
            "The two source orientations are required for bookshelf finishes"
        )
    mesh = _build(images, source_art)
    mesh = orient(mesh, props)
    mesh.faces = [
        ([(x, y, z * 0.90) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    if props["Facing"] == "S":
        mesh = mesh.transformed(dx=-0.0475, dy=-0.3275)
    else:
        mesh = mesh.transformed(dx=-0.3275, dy=-0.0475)
    return (
        mesh,
        "Three-tier wheeled wooden library shelf with distinct book volumes and silver retaining frame",
    )
