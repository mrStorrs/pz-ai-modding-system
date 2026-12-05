"""Source-fitted SGT-CC corner counter with closed U-shaped carcass."""

import math

from PIL import Image

from model_geometry import Mesh

PREFIX = "estate_sgtcc_counter_"
NAMES = {
    "robin_furniture03_0": ("N", 0),
    "robin_furniture03_2": ("E", 90),
    "robin_furniture03_4": ("S", 180),
    "robin_furniture03_6": ("W", 270),
}
TOP = 35 / 96 * 2.4494896
FOOTPRINT = [
    (-0.50, 0.50),
    (-0.50, -0.10),
    (-0.10, -0.10),
    (-0.10, -0.50),
    (0.50, -0.50),
    (0.50, 0.50),
]
SAMPLES = {
    "body": ("robin_furniture03_4", (14, 194, 30, 210), (34, 34, 33), 1.10),
    "toe": ("robin_furniture03_4", (22, 231, 38, 239), (58, 58, 57), 1.08),
    "stone": ("robin_furniture03_4", (38, 135, 62, 151), (190, 190, 185), 1.10),
    "edge": ("robin_furniture03_4", (17, 160, 37, 165), (136, 136, 132), 1.06),
    "teal": ("robin_furniture03_4", (45, 182, 47, 218), (56, 152, 147), 1.04),
    "door": ("robin_furniture03_4", (47, 185, 60, 220), (38, 38, 37), 1.08),
}


def _full(values, crop):
    image = Image.new("RGBA", (values[6], values[7]))
    image.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return image


def _texture(images, source_art, key):
    material = PREFIX + key
    if material in images:
        return material
    source_name, rect, fallback, exposure = SAMPLES[key]
    values, crop = source_art[source_name]
    source = _full(values, crop)
    size = (16, 32) if key == "door" else (32, 32)
    patch = source.crop(rect).resize(size, Image.Resampling.NEAREST)
    result = Image.new("RGBA", patch.size)
    src, dst = patch.load(), result.load()
    for y in range(patch.height):
        for x in range(patch.width):
            rgba = src[x, y]
            color = rgba[:3] if rgba[3] >= 128 else fallback
            if key == "teal" and not (
                color[1] > color[0] * 1.35 and color[2] > color[0] * 1.25
            ):
                color = fallback
            dst[x, y] = tuple(min(254, round(c * exposure)) for c in color) + (255,)
    images[material] = result
    return material


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(p, a, b, c):
    return (
        _cross(a, b, p) >= -1e-9
        and _cross(b, c, p) >= -1e-9
        and _cross(c, a, p) >= -1e-9
    )


def _triangulate(poly):
    indices = list(range(len(poly)))
    result = []
    while len(indices) > 3:
        for pos, current in enumerate(indices):
            previous = indices[pos - 1]
            following = indices[(pos + 1) % len(indices)]
            a, b, c = poly[previous], poly[current], poly[following]
            if _cross(a, b, c) <= 1e-9:
                continue
            if any(
                _inside(poly[index], a, b, c)
                for index in indices
                if index not in (previous, current, following)
            ):
                continue
            result.append((previous, current, following))
            indices.pop(pos)
            break
        else:
            raise ValueError("Counter footprint cannot be triangulated")
    result.append(tuple(indices))
    return result


def _prism(mesh, poly, z0, z1, top_material, side_material, bottom_material):
    triangles = _triangulate(poly)
    min_x, max_x = min(p[0] for p in poly), max(p[0] for p in poly)
    min_y, max_y = min(p[1] for p in poly), max(p[1] for p in poly)

    def cap_uv(point):
        return (
            (point[0] - min_x) / (max_x - min_x),
            (point[1] - min_y) / (max_y - min_y),
        )

    for tri in triangles:
        top = [(*poly[i], z1) for i in tri]
        bottom = [(*poly[i], z0) for i in reversed(tri)]
        mesh.face(top, top_material, [cap_uv(poly[i]) for i in tri])
        mesh.face(bottom, bottom_material, [cap_uv(poly[i]) for i in reversed(tri)])
    for index, a in enumerate(poly):
        b = poly[(index + 1) % len(poly)]
        length = math.dist(a, b)
        u_extent = min(1.0, length)
        mesh.face(
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            side_material,
            [(0, 0), (u_extent, 0), (u_extent, 1), (0, 1)],
        )


def _door_box(
    mesh, edge_a, edge_b, u0, u1, n0, n1, z0, z1, front_material, body_material
):
    dx, dy = edge_b[0] - edge_a[0], edge_b[1] - edge_a[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    nx, ny = dy / length, -dx / length

    def point(u, n, z):
        return (edge_a[0] + ux * u + nx * n, edge_a[1] + uy * u + ny * n, z)

    a, b, c, d = (
        point(u0, n0, z0),
        point(u1, n0, z0),
        point(u1, n1, z0),
        point(u0, n1, z0),
    )
    e, f, g, h = (
        point(u0, n0, z1),
        point(u1, n0, z1),
        point(u1, n1, z1),
        point(u0, n1, z1),
    )
    faces = [
        ([(a, d, c, b)], body_material),
        ([(e, f, g, h)], body_material),
        ([(a, b, f, e)], body_material),
        ([(d, h, g, c)], front_material),
        ([(a, e, h, d)], body_material),
        ([(b, c, g, f)], body_material),
    ]
    for (points,), material in faces:
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        mesh.face(list(reversed(points)), material, list(reversed(uv)))


def _make_canonical(mats):
    mesh = Mesh()
    # The shallow inset kick, carcass and cap are separate closed shells with real overlap.
    inset = 0.018
    kick = [(x * (1 - inset), y * (1 - inset)) for x, y in FOOTPRINT]
    _prism(mesh, kick, 0.0, 0.075, mats["toe"], mats["toe"], mats["toe"])
    _prism(mesh, FOOTPRINT, 0.055, 0.823, mats["body"], mats["body"], mats["body"])
    cap = [(x * 1.035, y * 1.035) for x, y in FOOTPRINT]
    _prism(mesh, cap, 0.815, TOP, mats["stone"], mats["edge"], mats["edge"])

    # The two recessed inner faces carry the source's paired diagonal doors.
    edges = [((-0.50, -0.10), (-0.10, -0.10)), ((-0.10, -0.10), (-0.10, -0.50))]
    for side, (edge_a, edge_b) in enumerate(edges):
        length = math.dist(edge_a, edge_b)
        rail = 0.018
        _door_box(
            mesh,
            edge_a,
            edge_b,
            0.035,
            length - 0.035,
            -0.008,
            0.024,
            0.092 + side * 0.001,
            0.765,
            mats["door"],
            mats["body"],
        )
        ux = (edge_b[0] - edge_a[0]) / length
        uy = (edge_b[1] - edge_a[1]) / length
        def slat_point(u,z):
            return (edge_a[0] + ux*u + uy*0.027, edge_a[1] + uy*u - ux*0.027, z)
        for index in range(13):
            start = -0.29 + index*0.059
            lower, upper = max(0.042,start), min(length-0.042,start+0.34)
            if upper - lower > 0.014:
                mesh.segment(slat_point(lower,0.735-(lower-start)*1.8),
                             slat_point(upper,0.735-(upper-start)*1.8),
                             0.007, mats["slat"], 4)
        # Raised turquoise frame rails are bonded over the finite door slab.
        for u0, u1, n0, n1, z0, z1 in (
            (0.018, length - 0.018, 0.013, 0.039, 0.088, 0.083 + rail + 0.008),
            (0.018, length - 0.018, 0.016, 0.039, 0.765 - rail, 0.765),
            (0.018, 0.018 + rail, 0.018, 0.044, 0.091, 0.765),
            (length - 0.018 - rail, length - 0.018, 0.018, 0.044, 0.091, 0.765),
        ):
            _door_box(
                mesh,
                edge_a,
                edge_b,
                u0,
                u1,
                n0,
                n1,
                z0 + side * 0.001,
                z1 - side * 0.001,
                mats["teal"],
                mats["body"],
            )
        # Small pale latch/hinge tabs are visible at the outer door edges.
        for z in (0.264, 0.596):
            u = 0.055 if abs(edge_a[1] - edge_b[1]) < 1e-9 else length - 0.068
            _door_box(
                mesh,
                edge_a,
                edge_b,
                u,
                u + 0.012,
                0.021,
                0.046,
                z,
                z + 0.045,
                mats["edge"],
                mats["edge"],
            )
    return mesh


def _plan_scale(mesh, scale):
    result = Mesh()
    for points, material, uv in mesh.faces:
        result.face([(x * scale, y * scale, z) for x, y, z in points], material, uv)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing, turn = NAMES[name]
    if props.get("Facing") != facing or props.get("Surface") != "35":
        raise ValueError("Counter facing or authored support height changed: " + name)
    if tuple(values[-2:]) != (128, 256) or source_art is None:
        raise ValueError("Exact original counter source canvases are required")
    mats = {key: _texture(images, source_art, key) for key in SAMPLES}
    mats["slat"] = PREFIX+"slat"
    images[mats["slat"]] = Image.new("RGBA",(4,4),(59,56,53,255))
    mats["door"] = PREFIX+"recess"
    images[mats["door"]] = Image.new("RGBA",(4,4),(33,31,30,255))
    mesh = _plan_scale(_make_canonical(mats), 0.95).transformed(degrees=turn)
    return (
        mesh,
        "U-shaped corner counter with closed carcass, twin inset diagonal doors, stone cap and floor kick",
    )
