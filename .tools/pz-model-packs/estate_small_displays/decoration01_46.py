"""Source-fitted tabletop vignette: bouquet, papers, book, pencil and device."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_decoration01_46_"
K = 78.383666
SURFACE_Z = 34 / 96 * 2.4494896
CAMERA = (0.6123724357, 0.6123724357, 0.5)
NAMES = {"robin_decoration01_46", "robin_decoration01_47"}
EXPECTED = {
    "robin_decoration01_46": {
        "values": [302, 761, 83, 66, 14, 106, 128, 256],
        "facing": "E",
        "hash": "2d7bdcd0daca38e14316144f4556ed9d7e8ea4c3713c4e24ea7b818de9ad8706",
    },
    "robin_decoration01_47": {
        "values": [201, 874, 83, 66, 29, 106, 128, 256],
        "facing": "S",
        "hash": "6acf76fc865aab226f8cabc50768f11f257cc92d2dace5498131cd72a9ffef75",
    },
}
BOX_TOP = ((31.0, 154.0), (45.0, 147.0), (66.0, 157.0), (52.0, 164.0))
PAGE_TOP = ((41.0, 139.0), (55.0, 132.0), (80.0, 144.0), (66.0, 151.0))
BOOK_TOP = ((50.0, 136.0), (69.0, 125.0), (96.0, 139.0), (77.0, 150.0))
FLOWER_HEADS = (
    (21.0, 111.0, 1.49),
    (31.0, 109.0, 1.50),
    (40.0, 113.0, 1.49),
    (17.0, 119.0, 1.47),
    (29.0, 123.0, 1.47),
    (43.0, 120.0, 1.46),
)
SOURCE_FIT = (81 / 85, 62 / 67, 55.5, 139.0)


def _canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _source_hash(values, image):
    return hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()


def _screen(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _world(u, v, z):
    q = (u - 64) / 64
    d = (v - 224 + K * z) / 32
    return (d + q) / 2, (d - q) / 2, z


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


def _assert_closed_positive(mesh, label):
    edges = {}
    faces = set()
    volume = 0.0
    key = lambda point: tuple(round(value, 7) for value in point)
    for points, _, _ in mesh.faces:
        canonical = tuple(sorted(key(point) for point in points))
        if canonical in faces:
            raise ValueError(f"duplicate faces in {label}")
        faces.add(canonical)
        for index, point in enumerate(points):
            edge = key(point), key(points[(index + 1) % len(points)])
            edges[edge] = edges.get(edge, 0) + 1
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if any(
        count != edges.get((end, start), 0) for (start, end), count in edges.items()
    ):
        raise ValueError(f"directed edge mismatch in {label}")
    if volume <= 1e-10:
        raise ValueError(f"non-positive solid volume in {label}: {volume}")


def _rgb(image, box, predicate, fallback):
    pixels = []
    x0, y0, x1, y1 = box
    for y in range(max(0, y0), min(image.height, y1)):
        for x in range(max(0, x0), min(image.width, x1)):
            p = image.getpixel((x, y))
            if p[3] >= 128 and predicate(p):
                pixels.append(p[:3])
    if len(pixels) < 5:
        return fallback
    return tuple(sorted(channel)[len(pixels) // 2] for channel in zip(*pixels))


def _palette(image, facing):
    width = image.width

    def crop(box):
        if facing == "E":
            return box
        x0, y0, x1, y1 = box
        return width - x1, y0, width - x0, y1

    return {
        "flower": _rgb(
            image,
            crop((0, 0, 37, 27)),
            lambda p: p[0] > p[1] * 1.03 and p[1] > p[2] * 1.20,
            (190, 157, 61),
        ),
        "flower_dark": _rgb(
            image, crop((0, 0, 37, 27)), lambda p: max(p[:3]) < 105, (91, 72, 34)
        ),
        "leaf": _rgb(
            image,
            crop((0, 2, 37, 29)),
            lambda p: p[1] > p[0] * 1.15 and p[1] > p[2] * 1.04,
            (55, 84, 38),
        ),
        "vase": _rgb(
            image,
            crop((3, 27, 34, 51)),
            lambda p: p[0] > p[1] * 1.06 and p[1] > p[2] * 1.04 and min(p[:3]) > 60,
            (159, 131, 106),
        ),
        "band": _rgb(
            image,
            crop((3, 33, 34, 46)),
            lambda p: max(p[:3]) < 100 and max(p[:3]) - min(p[:3]) < 35,
            (58, 56, 54),
        ),
        "device": _rgb(
            image,
            crop((15, 48, 57, 66)),
            lambda p: abs(p[0] - p[1]) < 35 and abs(p[1] - p[2]) < 35,
            (112, 118, 122),
        ),
        "paper": _rgb(
            image,
            crop((26, 29, 62, 58)),
            lambda p: p[0] > p[1] * 1.01 and p[1] > p[2] * 1.12 and min(p[:3]) > 95,
            (186, 154, 87),
        ),
        "teal": _rgb(
            image,
            crop((35, 11, 83, 47)),
            lambda p: p[1] > p[0] * 1.35 and p[2] > p[0] * 1.18 and p[1] > 70,
            (29, 126, 122),
        ),
        "gold": _rgb(
            image,
            crop((35, 11, 83, 47)),
            lambda p: p[0] > p[1] * 1.03 and p[1] > p[2] * 1.12 and p[0] > 105,
            (202, 166, 71),
        ),
        "dark": _rgb(
            image,
            (0, 0, image.width, image.height),
            lambda p: max(p[:3]) < 35,
            (26, 29, 30),
        ),
    }


def _source_swatch(image, color):
    # Select a contiguous patch of the matching finish to retain its wear on hidden faces.
    best = None
    for y in range(image.height - 3):
        for x in range(image.width - 3):
            patch = image.crop((x, y, x + 4, y + 4))
            pixels = list(patch.getdata())
            if any(pixel[3] < 200 for pixel in pixels):
                continue
            distance = sum(
                sum(abs(pixel[i] - color[i]) for i in range(3)) for pixel in pixels
            )
            if best is None or distance < best[0]:
                best = distance, patch
    return best[1].convert("RGB").convert("RGBA")


def _tagged_part(mesh, output, source_key, rear_key):
    for index, (points, coating, uv) in enumerate(mesh.faces):
        normal = _cross(points[0], points[1], points[2])
        material = (
            source_key
            if coating == source_key and _dot(normal, CAMERA) > 1e-9
            else rear_key
            if coating == source_key
            else coating
        )
        normals = mesh.face_normals.get(index)
        output.face(points, material, uv, normals)


def _box_part(top_quad, top_z, bottom_z, source_key, bottom_key, side_key):
    top = [_world(u, v, top_z) for u, v in top_quad]
    bottom = [(p[0], p[1], bottom_z) for p in top]
    mesh = Mesh()
    mesh.face(top, source_key)
    mesh.face(bottom[::-1], bottom_key)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([top[i], bottom[i], bottom[j], top[j]], side_key)
    return mesh


def _cuboid(bounds, colors):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    m = Mesh()
    m.face([a, d, c, b], colors["bottom"])
    m.face([e, f, g, h], colors["top"])
    m.face([a, b, f, e], colors["minus_y"])
    m.face([d, h, g, c], colors["plus_y"])
    m.face([a, e, h, d], colors["minus_x"])
    m.face([b, c, g, f], colors["plus_x"])
    return m


def _lathe_cup(center, base_z, outer, inner, sides, outer_keys, inner_key, bottom_key):
    cx, cy = center

    def ring(height, radius):
        return [
            (
                cx + radius * math.cos(i * math.tau / sides),
                cy + radius * math.sin(i * math.tau / sides),
                base_z + height,
            )
            for i in range(sides)
        ]

    rows = [ring(h, r) for h, r, _ in outer]
    m = Mesh()
    m.face(rows[0][::-1], bottom_key)
    for layer, (lo, hi) in enumerate(zip(rows, rows[1:])):
        key = outer_keys[layer]
        for i in range(sides):
            j = (i + 1) % sides
            m.face([lo[i], lo[j], hi[j], hi[i]], key)
    inner_top = ring(inner[0][0], inner[0][1])
    outer_top = rows[-1]
    for i in range(sides):
        j = (i + 1) % sides
        m.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], outer_keys[-1])
    inner_rows = [inner_top] + [ring(h, r) for h, r in inner[1:]]
    for lo, hi in zip(inner_rows, inner_rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([lo[i], lo[j], hi[j], hi[i]], inner_key)
    m.face(inner_rows[-1], inner_key)
    return m


def _pencil(a, b, radius, key, sides=6):
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    reference = (0, 0, 1) if abs(axis[2]) < 0.85 else (0, 1, 0)
    u = (
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    )
    size = math.sqrt(sum(v * v for v in u))
    u = [v / size for v in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for point, scale in ((a, 0.68), (b, 0.42)):
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * scale
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    m = Mesh()
    m.face(rings[0][::-1], key)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], key)
    m.face([rings[1][i] for i in range(sides)], key)
    return m


def _mirror_mesh(mesh):
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        reflected = [(y - 1 / 64, x + 1 / 64, z) for x, y, z in points]
        normals = mesh.face_normals.get(index)
        if normals:
            normals = [(n[1], n[0], n[2]) for n in normals]
        out.face(
            reflected[::-1], material, uv[::-1], normals[::-1] if normals else None
        )
    return out


def _fit_source(mesh):
    """Fit the reconstructed physical group to its fixed source projection."""
    fu, fv, center_u, center_v = SOURCE_FIT
    a = (fu + fv) / 2
    b = (fv - fu) / 2
    c = K * (1 - fv) / 32
    det = a * a - b * b
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        fitted = []
        for point in points:
            u, v = _screen(point)
            target_u = center_u + (u - 53.5) * fu
            target_v = center_v + (v - 139.5) * fv
            fitted.append(_world(target_u, target_v, point[2]))
        normals = mesh.face_normals.get(index)
        if normals:
            transformed = []
            for nx, ny, nz in normals:
                value = (
                    a / det * nx - b / det * ny,
                    -b / det * nx + a / det * ny,
                    c * (b - a) / det * nx + c * (b - a) / det * ny + nz,
                )
                length = math.sqrt(sum(component * component for component in value))
                transformed.append(tuple(component / length for component in value))
            normals = transformed
        out.face(fitted, material, uv, normals)
    return out


def _scene(name, image, images, source_art):
    spec = EXPECTED[name]
    facing = spec["facing"]
    palette = _palette(image, facing)
    prefix = PREFIX + name + "_"
    source_key = prefix + "observed_surface"
    images.setdefault(source_key, Image.new("RGBA", (8, 8), (120, 120, 120, 255)))
    mats = {}
    for part, color in (
        ("pedestal", "device"),
        ("pages", "paper"),
        ("book", "teal"),
        ("vase", "vase"),
        ("band", "band"),
        ("pot_inner", "dark"),
        ("flowers", "flower"),
        ("flower_dark", "flower_dark"),
        ("leaves", "leaf"),
        ("gold", "gold"),
        ("dark", "dark"),
    ):
        key = prefix + "rear_" + part
        mats[part] = key
        images[key] = _source_swatch(image, palette[color])
    parts = []

    def add(label, part):
        tagged = Mesh()
        _tagged_part(part, tagged, source_key, mats[label])
        parts.append((label, tagged))

    # The low gray machine-like support and its inset grille meet the tabletop.
    box_top_z = SURFACE_Z + 0.12
    box = _box_part(
        BOX_TOP, box_top_z, SURFACE_Z, source_key, mats["pedestal"], mats["pedestal"]
    )
    add("pedestal", box)
    top_points = [_world(u, v, box_top_z) for u, v in BOX_TOP]
    box_bounds = (
        min(p[0] for p in top_points),
        max(p[0] for p in top_points),
        min(p[1] for p in top_points),
        max(p[1] for p in top_points),
    )
    x0, x1, y0, y1 = box_bounds
    panel = _cuboid(
        (
            x1 - 0.003,
            x1 + 0.001,
            y0 + 0.035,
            y1 - 0.035,
            SURFACE_Z + 0.018,
            SURFACE_Z + 0.082,
        ),
        {
            k: mats["pedestal"]
            for k in ("bottom", "top", "minus_y", "plus_y", "minus_x", "plus_x")
        },
    )
    add("pedestal", panel)
    for index in range(4):
        yy = y0 + 0.064 + index * 0.027
        slot = _cuboid(
            (
                x1 + 0.0005,
                x1 + 0.004,
                yy,
                yy + 0.008,
                SURFACE_Z + 0.031,
                SURFACE_Z + 0.073,
            ),
            {
                k: mats["dark"]
                for k in ("bottom", "top", "minus_y", "plus_y", "minus_x", "plus_x")
            },
        )
        add("dark", slot)

    # A fitted leaf/page block with the original paper grain on its visible surface.
    page_top_z = SURFACE_Z + 0.026
    for index in range(3):
        inset = [(u + index * 0.55, v + index * 0.45) for u, v in PAGE_TOP]
        page = _box_part(
            inset,
            SURFACE_Z + (index + 1) * 0.009,
            SURFACE_Z + index * 0.0085,
            source_key,
            mats["pages"],
            mats["pages"],
        )
        add("pages", page)

    # Closed teal hardback and its original gold cover art sit on the page block.
    book_top_z = SURFACE_Z + 0.092
    book_bottom_z = page_top_z - 0.002
    cover = _box_part(
        BOOK_TOP, book_top_z, book_top_z - 0.012, source_key, mats["book"], mats["book"]
    )
    add("book", cover)
    bound = [_world(u, v, book_top_z) for u, v in BOOK_TOP]
    center_u, center_v = (
        sum(_screen(p)[axis] for p in bound) / len(bound) for axis in range(2)
    )
    block = [
        (center_u + (u - center_u) * 0.94, center_v + (v - center_v) * 0.90)
        for u, v in BOOK_TOP
    ]
    for outline, high, low, material in (
        (BOOK_TOP, book_bottom_z + 0.011, book_bottom_z, mats["book"]),
        (block, book_top_z - 0.011, book_bottom_z + 0.010, mats["pages"]),
    ):
        lower = _box_part(outline, book_top_z, low, material, material, material)
        lower.faces = [
            ([(x, y, high if z == book_top_z else z) for x, y, z in points], m, uv)
            for points, m, uv in lower.faces
        ]
        add("book", lower)

    # The gold pencil lies across the exposed lower paper edge.
    pa = _world(69, 155, SURFACE_Z + 0.005)
    pb = _world(79, 169, SURFACE_Z + 0.005)
    pencil = _pencil(pa, pb, 0.006, mats["gold"])
    pencil.box(
        pa[0] - 0.005,
        pa[0] + 0.005,
        pa[1] - 0.005,
        pa[1] + 0.005,
        SURFACE_Z,
        SURFACE_Z + 0.006,
        mats["gold"],
    )
    add("gold", pencil)

    # A lidded, banded vase is planted on the box top; its closed inner cup contains the stems.
    vase_base = box_top_z - 0.002
    vase_center = _world(37, 154, vase_base)
    center_xy = vase_center[:2]
    outer = [
        (0.000, 0.066, 0),
        (0.018, 0.083, 0),
        (0.052, 0.101, 0),
        (0.105, 0.116, 0),
        (0.135, 0.112, 0),
        (0.142, 0.107, 0),
        (0.202, 0.107, 0),
        (0.211, 0.112, 0),
        (0.246, 0.123, 0),
        (0.275, 0.096, 0),
        (0.292, 0.067, 0),
    ]
    outer_keys = [mats["vase"]] * len(outer)
    for i, (lo, hi) in enumerate(zip(outer, outer[1:])):
        if hi[0] > 0.135 and lo[0] < 0.211:
            outer_keys[i] = mats["band"]
    cup = _lathe_cup(
        center_xy,
        vase_base,
        outer,
        [(0.292, 0.050), (0.255, 0.047), (0.180, 0.045)],
        12,
        outer_keys,
        mats["pot_inner"],
        mats["vase"],
    )
    add("vase", cup)

    # Six finite sunflower heads fan from the vessel; stems enter its real opening.
    mouth_z = vase_base + 0.255
    mouth_center = (center_xy[0], center_xy[1], mouth_z)
    for flower_index, (u, v, head_z) in enumerate(FLOWER_HEADS):
        head = _world(u + 2.0, v + 1.0, head_z - 0.018)
        angle = flower_index * math.tau / len(FLOWER_HEADS)
        root = (
            mouth_center[0] + 0.020 * math.cos(angle),
            mouth_center[1] + 0.020 * math.sin(angle),
            vase_base + 0.174,
        )
        stem = Mesh()
        stem.segment(
            root, (head[0], head[1], head[2] + 0.004), 0.005, mats["leaves"], sides=6
        )
        add("leaves", stem)

        for leaf_index in range(2):
            t = 0.28 + 0.18 * leaf_index
            base = tuple(root[k] + (head[k] - root[k]) * t for k in range(3))
            direction = -1 if (flower_index + leaf_index) % 2 else 1
            leaf = Mesh()
            leaf.ellipsoid(
                base[0] + direction * 0.017,
                base[1] + direction * 0.005,
                base[2] + 0.001,
                0.051,
                0.035,
                0.014,
                mats["leaves"],
                sides=5,
                rings=2,
            )
            add("leaves", leaf)

        face_angle = math.radians(50 + flower_index * 3)
        azimuth = math.radians(-49 + (flower_index % 3) * 12)
        radius = 0.058 - (flower_index % 3) * 0.005

        def tilt(bloom_part):
            result = Mesh()
            for points, material, uv in bloom_part.faces:
                transformed = []
                for x, y, z in points:
                    slope = y * math.cos(face_angle) - z * math.sin(face_angle)
                    rise = y * math.sin(face_angle) + z * math.cos(face_angle)
                    transformed.append(
                        (
                            head[0] + x * math.cos(azimuth) - slope * math.sin(azimuth),
                            head[1] + x * math.sin(azimuth) + slope * math.cos(azimuth),
                            head[2] - rise,
                        )
                    )
                result.face(transformed[::-1], material, uv[::-1])
            return result

        for petal in range(8):
            theta = petal * math.tau / 8
            lobe = Mesh()
            lobe.ellipsoid(
                radius * 0.72,
                0,
                0,
                radius * 0.39,
                radius * 0.25,
                0.010,
                mats["flowers"],
                sides=6,
                rings=2,
            )
            add("flowers", tilt(lobe.transformed(math.degrees(theta))))
        center = Mesh()
        center.ellipsoid(
            0,
            0,
            -0.007,
            radius * 0.48,
            radius * 0.48,
            0.014,
            mats["flower_dark"],
            sides=8,
            rings=2,
        )
        add("flower_dark", tilt(center))

    parts = [(label, _fit_source(part)) for label, part in parts]
    if facing == "S":
        parts = [(label, _mirror_mesh(part)) for label, part in parts]
    scene = Mesh()
    for _, part in parts:
        for index, (points, material, uv) in enumerate(part.faces):
            scene.face(points, material, uv, part.face_normals.get(index))
    return scene, parts, palette, source_key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = EXPECTED[name]
    if (
        list(values) != spec["values"]
        or props.get("Facing") != spec["facing"]
        or props.get("GroupName") != "Ro-Miku MD-MCB"
        or props.get("CustomName") != "Dec"
        or props.get("Surface") != "34"
        or "IsSurfaceOffset" not in props
        or "IsTableTop" not in props
        or props.get("BlocksPlacement") != ""
        or props.get("IsMoveAble") != ""
    ):
        raise ValueError(f"unexpected source placement metadata for {name}")
    if _source_hash(values, image) != spec["hash"]:
        raise ValueError(f"source canvas changed for {name}")
    mesh, parts, _, source_key = _scene(name, image, images, source_art)
    for index, (label, part) in enumerate(parts):
        _assert_closed_positive(part, f"{name}/{label}/{index}")
    canvas = _canvas(values, image)
    from projected_solid_finish import finish_source_surfaces

    def keep_material_color(key, pixel):
        r, g, b = pixel[:3]
        if key.endswith("_rear_flowers"):
            return r > g * 1.02 and g > b * 1.15 and r > 125
        if key.endswith("_rear_flower_dark"):
            return max(r, g, b) < 130
        if key.endswith("_rear_leaves"):
            return g > r and g > b
        return True

    finish_source_surfaces(
        mesh,
        canvas,
        images,
        PREFIX + name + "_finish_",
        accept_source_pixel=keep_material_color,
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    # Fit the pencil and the vase assembly within the actual narrow MF-MCT countertop.
    offset = 0
    for label, part in parts:
        shift = (
            0 if label in ("pages", "book") else -0.25 if label == "gold" else -0.115
        )
        for index in range(offset, offset + len(part.faces)):
            points, material, uv = mesh.faces[index]
            dx, dy = (shift, 0) if spec["facing"] == "E" else (0, shift)
            mesh.faces[index] = (
                [(x + dx, y + dy, z) for x, y, z in points],
                material,
                uv,
            )
        offset += len(part.faces)
    mesh = mesh.transformed(dz=32 * math.sqrt(6) / 96 - SURFACE_Z)
    return mesh, (
        "Counter-supported tabletop vignette: closed gray slotted device, supported banded cup with a real inner floor, "
        "six individually finite yellow flower heads and rooted stems/leaves, fitted paper stack, closed teal hardback and supported pencil; "
        f"source-facing own-surface finish key {source_key}"
    )
