"""Physical yellow industrial machine derived from the four Community Tile Pack views."""

import math
from collections import Counter
from PIL import Image
from model_geometry import Mesh
from projected_surface_finishes import finish_projected_surfaces
from nearest_pixels import nearest_pixels


OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "community_industrial_machine_"
NAMES = {f"industry_tk_02_{i}" for i in range(4)}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def source_material(images, key, source_art, base, predicate):
    name = PREFIX + key
    if name in images:
        return name
    palette = []
    for source_name in sorted(set(source_art or {}) & NAMES):
        _values, source = source_art[source_name]
        rgba = source.convert("RGBA")
        for r, g, b, a in rgba.getdata():
            if a >= 200 and predicate(r, g, b):
                palette.append((r, g, b))
    if len(palette) < 8:
        palette = [tuple(base)] * 16
    dominant = Counter(palette).most_common(1)[0][0]
    material = Image.new("RGBA", (1, 1), dominant + (255,))
    images[name] = material
    return name


def tube(mesh, points, radius, material, sides=10):
    tangents = []
    for i, p in enumerate(points):
        a = points[max(0, i - 1)]
        b = points[min(len(points) - 1, i + 1)]
        d = tuple(b[j] - a[j] for j in range(3))
        length = math.sqrt(sum(v * v for v in d))
        if length < 1e-9:
            raise ValueError("Repeated cable path point")
        tangents.append(tuple(v / length for v in d))
    rows = []
    for p, t in zip(points, tangents):
        reference = (0.0, 1.0, 0.0)
        projection = dot(reference, t)
        u = tuple(reference[k] - projection * t[k] for k in range(3))
        ul = math.sqrt(sum(q * q for q in u))
        u = tuple(q / ul for q in u)
        v = (
            u[1] * t[2] - u[2] * t[1],
            u[2] * t[0] - u[0] * t[2],
            u[0] * t[1] - u[1] * t[0],
        )
        vl = math.sqrt(sum(q * q for q in v))
        v = tuple(q / vl for q in v)
        rows.append(
            [
                tuple(
                    p[k]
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
    mesh.face(rows[0], material)
    mesh.face(list(reversed(rows[-1])), material)
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([r0[i], r1[i], r1[j], r0[j]], material)


def build(images, source_art):
    m = Mesh()
    yellow = source_material(
        images,
        "yellow_enamel",
        source_art,
        (162, 144, 38),
        lambda r, g, b: r > 95 and g > 70 and b < 85 and r > b * 1.65 and g > b * 1.4,
    )
    dark = source_material(
        images,
        "lower_olive_black",
        source_art,
        (57, 49, 18),
        lambda r, g, b: r < 95 and g < 95 and b < 75,
    )
    steel = source_material(
        images,
        "vent_alloy",
        source_art,
        (164, 165, 158),
        lambda r, g, b: min(r, g, b) > 105 and max(r, g, b) - min(r, g, b) < 25,
    )
    graphite = source_material(
        images,
        "cable_graphite",
        source_art,
        (37, 37, 34),
        lambda r, g, b: max(r, g, b) < 75 and max(r, g, b) - min(r, g, b) < 15,
    )
    indicator_red = source_material(
        images,
        "red_indicator",
        source_art,
        (160, 46, 29),
        lambda r, g, b: r > 100 and r > g * 1.5 and r > b * 1.7,
    )
    indicator_green = source_material(
        images,
        "green_indicator",
        source_art,
        (52, 115, 52),
        lambda r, g, b: g > r * 1.25 and g > b * 1.2,
    )
    pale = source_material(
        images,
        "control_pale",
        source_art,
        (179, 178, 154),
        lambda r, g, b: min(r, g, b) > 140 and max(r, g, b) - min(r, g, b) < 35,
    )

    cx, cy = -0.125, -0.21875
    x0, x1 = -0.46875, 0.21875
    y0, y1 = -0.46875, 0.03125
    ztop = 58 / 78.383666

    m.box(x0, x1, y0, y1, 0, ztop, yellow)
    m.box(x0 - 0.012, x0 + 0.042, y0 - 0.016, y0 + 0.036, 0.0, 0.022, steel)
    m.box(x1 - 0.042, x1 + 0.012, y1 - 0.036, y1 + 0.016, 0.0, 0.022, steel)

    front = y1

    def anchor(u, v, depth):
        x = front + depth + (u - 64) / 64
        z = (224 + 32 * (x + front + depth) - v) / 78.383666
        return x, z

    for u, v, material in (
        (61.5, 173.5, indicator_red),
        (65.5, 175.5, indicator_green),
        (69.5, 177.5, indicator_red),
    ):
        x, z = anchor(u, v, 0.008)
        m.box(
            x - 0.021,
            x + 0.021,
            front - 0.002,
            front + 0.008,
            z - 0.0175,
            z + 0.0175,
            material,
        )
    x, z = anchor(66, 186, 0.012)
    m.box(
        x - 0.0625, x + 0.0625, front - 0.003, front + 0.008, z - 0.058, z + 0.058, dark
    )
    m.box(
        x - 0.045, x + 0.045, front + 0.007, front + 0.014, z - 0.043, z + 0.043, pale
    )
    x, z = anchor(39.5, 165.5, 0.018)
    rings = []
    for dy, r in ((-0.003, 0.042), (0.018, 0.049), (0.030, 0.036)):
        rings.append(
            [
                (
                    x + r * math.cos(i * math.tau / 16),
                    front + dy,
                    z + r * math.sin(i * math.tau / 16),
                )
                for i in range(16)
            ]
        )
    m.face(rings[0], graphite)
    for a, b in zip(rings, rings[1:]):
        for i in range(16):
            j = (i + 1) % 16
            m.face([a[i], b[i], b[j], a[j]], graphite)
    m.face(list(reversed(rings[-1])), graphite)

    side = x1
    vent_y0, vent_y1 = -0.34375, -0.03125
    vent_z0, vent_z1 = 8 / 78.383666, 30 / 78.383666
    m.box(side - 0.004, side + 0.003, vent_y0, vent_y1, vent_z0, vent_z1, graphite)
    for y in (vent_y0 - 0.006, vent_y1 - 0.004):
        m.box(
            side - 0.006,
            side + 0.012,
            y,
            y + 0.010,
            vent_z0 - 0.012,
            vent_z1 + 0.012,
            steel,
        )
    for z in (vent_z0 - 0.012, vent_z1 + 0.004):
        m.box(
            side - 0.006,
            side + 0.012,
            vent_y0 + 0.003,
            vent_y1 - 0.003,
            z,
            z + 0.009,
            steel,
        )
    for i in range(5):
        z = vent_z0 + 0.010 + i * 0.055
        slat = steel + "_louver"
        images[slat] = images[steel].copy()
        profile = [
            (-0.003, 0),
            (0.010, 0),
            (0.020, 0.008),
            (0.025, 0.020),
            (0.020, 0.032),
            (0.010, 0.040),
            (-0.003, 0.040),
        ]
        low = [(side + dx, vent_y0 - 0.002, z + dz) for dx, dz in profile]
        high = [(side + dx, vent_y1 + 0.002, z + dz) for dx, dz in profile]
        m.face(low, steel)
        m.face(list(reversed(high)), steel)
        for j in range(len(profile)):
            k = (j + 1) % len(profile)
            m.face([low[j], high[j], high[k], low[k]], slat)

    cable_x = x0
    cable_y = -0.0746875
    m.box(
        cable_x - 0.020,
        cable_x + 0.009,
        cable_y - 0.024,
        cable_y + 0.024,
        0.637,
        0.692,
        dark,
    )
    m.box(
        cable_x - 0.030,
        cable_x + 0.012,
        cable_y - 0.016,
        cable_y + 0.016,
        0.646,
        0.685,
        steel,
    )
    cable_path = [
        (cable_x - 0.004, cable_y, 0.664),
        (cable_x - 0.012, -0.120, 0.550),
        (cable_x - 0.012, -0.220, 0.280),
        (cable_x - 0.024, -0.300, 0.145),
        (cable_x - 0.044, -0.360, 0.065),
        (cable_x - 0.050, -0.390, 0.006),
    ]
    cable = Mesh()
    tube(cable, cable_path, 0.014, graphite, 12)
    cable.faces = [
        ([(x, y, max(0, z)) for x, y, z in ps], key, uv) for ps, key, uv in cable.faces
    ]
    m.add(cable)
    m.smooth({graphite, steel + "_louver"})
    return (
        m,
        "yellow industrial machine: four-sided cabinet, controls, louvered vent, twin base bands, floor-supported power lead",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    rotations = {"S": 0, "W": 90, "N": 180, "E": 270}
    facing = props.get("Facing")
    if facing not in rotations:
        return None
    names = [
        "industry_tk_02_0",
        "industry_tk_02_1",
        "industry_tk_02_2",
        "industry_tk_02_3",
    ]
    turns = [0, 90, 180, 270]
    if not source_art or any(n not in source_art for n in names):
        raise ValueError("All four original machine views are required")
    if tuple(source_art[name][0]) != tuple(values) or image.size != tuple(values[2:4]):
        raise ValueError("Machine metadata differs from its original source")
    if any(
        tuple(v[6:]) != (128, 256) or im.size != tuple(v[2:4])
        for v, im in (source_art[n] for n in names)
    ):
        raise ValueError("Unexpected original machine canvas or trim")
    mesh, description = build(images, source_art)
    shifts = [(0, 0), (-0.0625, 0), (-0.0625, -0.0625), (0, -0.0625)]
    views = []
    for source_name, turn, shift in zip(names, turns, shifts):
        v, im = source_art[source_name]
        view = mesh.transformed(degrees=turn, dx=shift[0], dy=shift[1])
        source_key = PREFIX + source_name + "_original"
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        seeds = [
            (x, y)
            for y in range(256)
            for x in range(128)
            if canvas.getpixel((x, y))[3] >= 128
        ]
        near = nearest_pixels(seeds, 128, 256)
        field = Image.new("RGBA", (128, 256))
        for y in range(256):
            for x in range(128):
                q = (x, y) if canvas.getpixel((x, y))[3] >= 128 else near[y * 128 + x]
                field.putpixel((x, y), canvas.getpixel(q)[:3] + (255,))
        images[source_key] = field
        v = list(v)
        v[2:6] = [128, 256, 0, 0]
        projected = {
            k
            for _, k, _ in view.faces
            if not k.endswith(("cable_graphite", "vent_alloy", "vent_alloy_louver"))
        }
        finish_projected_surfaces(
            view,
            source_key,
            projected,
            v,
            images,
            texture_prefix=PREFIX + source_name + "_",
            group_by_material=True,
            hidden_is_albedo=True,
        )
        paint_seeds = []
        for y in range(256):
            for x in range(128):
                r, g, b, a = canvas.getpixel((x, y))
                if (
                    a >= 128
                    and 0.92 * g <= r <= 1.85 * g
                    and g >= 1.5 * b
                    and r >= 1.8 * b
                ):
                    paint_seeds.append((x, y))
        nearest = nearest_pixels(paint_seeds, 128, 256)
        paint = Image.new("RGBA", (128, 256))
        for y in range(256):
            for x in range(128):
                paint.putpixel(
                    (x, y), canvas.getpixel(nearest[y * 128 + x])[:3] + (255,)
                )
        paint_key = source_key + "_case_paint"
        images[paint_key] = paint
        case_view = mesh.transformed(degrees=turn, dx=shift[0], dy=shift[1])
        finish_projected_surfaces(
            case_view,
            paint_key,
            {PREFIX + "yellow_enamel"},
            v,
            images,
            texture_prefix=PREFIX + source_name + "_case_",
            group_by_material=True,
            hidden_is_albedo=True,
        )
        view.faces = [
            case_view.faces[i] if key == PREFIX + "yellow_enamel" else view.faces[i]
            for i, (_, key, _) in enumerate(mesh.faces)
        ]
        views.append(view)
    current = names.index(name)
    priority = [current, (current + 2) % 4, (current + 1) % 4, (current + 3) % 4]
    faces = []
    for fi, (ps, k, uv) in enumerate(mesh.faces):
        observed = [j for j in priority if "source_print_" in views[j].faces[fi][1]]
        choice = observed[0] if observed else current
        _, key, texture_uv = views[choice].faces[fi]
        if "source_print_" not in key:
            key, texture_uv = k, uv
        faces.append((ps, key, texture_uv))
    mesh.faces = faces
    return (
        mesh.transformed(
            degrees=rotations[facing], dx=shifts[current][0], dy=shifts[current][1]
        ),
        description,
    )
