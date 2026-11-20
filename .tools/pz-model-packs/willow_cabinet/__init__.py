"""Source-fitted closed casework with real shelves, drawers and panel hardware."""

from hashlib import sha256
from math import sin, cos
from statistics import median

from PIL import Image

from compare_furniture import source_grid_variants
from mesh_clip import partition
from model_geometry import Mesh
from projected_solid_finish import finish_source_surfaces

from .source import FAMILIES, SOURCE, verify_crop, verify_properties

OWNER = "Willowbrook Bastion!"
MEMBERS = {name: group for group in FAMILIES for name in group}
NAMES = tuple(MEMBERS)
PROPS = {name: row[3] for name, row in SOURCE.items()}
WOOD_OPEN = {"zmeiya_60", "zmeiya_24", "zmeiya_16"}
ROTATION = {"S": 0, "E": 270, "N": 180, "W": 90}


def store(images, label, image):
    name = (
        f"willow_{label}_{image.width}x{image.height}_"
        + sha256(image.tobytes()).hexdigest()[:16]
    )
    images[name] = image
    return name


def material(images, label, rgb, grain=False):
    image = Image.new("RGBA", (24, 12), tuple(rgb) + (255,))
    if grain:
        image.putdata(
            [
                tuple(
                    max(
                        0,
                        min(
                            255,
                            round(
                                c
                                * (
                                    1
                                    + 0.072 * sin(y * 1.39 + x * 0.091)
                                    + 0.022 * cos(y * 3.1 - x * 0.158)
                                )
                            ),
                        ),
                    )
                    for c in rgb
                )
                + (255,)
                for y in range(image.height)
                for x in range(image.width)
            ]
        )
    return store(images, label, image)


def palette(images, source, style, group):
    pixels = [p[:3] for p in source.getdata() if p[3] >= 205]
    wood = [
        p
        for p in pixels
        if 50 < p[0] < 220 and p[0] > p[1] * 1.12 and p[1] > p[2] * 1.07
    ]
    candidates = wood if len(wood) > len(pixels) * 0.21 else pixels
    base = tuple(round(median(channel)) for channel in zip(*candidates))
    matte = (156, 159, 153) if style == "fridge" else (190, 183, 173)
    colors = {
        "body": base,
        "trim": tuple(min(255, round(c * 1.21 + 6)) for c in base),
        "inside": tuple(round(c * 0.64) for c in base),
        "toe": tuple(round(c * 0.50) for c in base),
        "wood": tuple(min(255, round(c * 1.16 + 10)) for c in base),
        "metal": (92, 87, 70),
        "bronze": (142, 109, 58),
        "glass": (167, 178, 176),
        "matte": matte,
        "white": (210, 216, 209),
        "black": (45, 43, 39),
        "steel": (125, 129, 122),
        "small": (134, 101, 64),
    }
    if group in ("BW", "BWC"):
        colors["body"] = (68, 65, 60)
        colors["trim"] = (145, 143, 139)
        colors["wood"] = (116, 98, 67)
    return {
        label: material(
            images,
            label,
            rgb,
            grain=label in ("body", "inside", "wood", "toe") and style != "fridge",
        )
        for label, rgb in colors.items()
    }


def _panel(mesh, a, b, y, z0, z1, m, finish):
    mesh.box(a, b, y - 0.021, y + 0.009, z0, z1, finish)
    for x in (a + 0.012, b - 0.028):
        mesh.box(x, x + 0.017, y + 0.005, y + 0.019, z0 + 0.013, z1 - 0.012, m["trim"])
    for z in (z0 + 0.011, z1 - 0.03):
        mesh.box(a + 0.016, b - 0.014, y + 0.006, y + 0.018, z, z + 0.020, m["trim"])


def _pull(mesh, x, y, z, m, wide=False):
    span = 0.073 if wide else 0.037
    for side in (-1, 1):
        center = x + side * span
        mesh.box(
            center - 0.012,
            center + 0.012,
            y - 0.012,
            y + 0.032,
            z - 0.013,
            z + 0.014,
            m["bronze"],
        )
    mesh.segment(
        (x - span - 0.008, y + 0.023, z),
        (x + span + 0.009, y + 0.023, z),
        0.011,
        m["metal"],
        8,
    )


def _vanity(mesh, m):
    for x in (-0.39, 0.39):
        for y in (-0.24, 0.24):
            mesh.box(x - 0.027, x + 0.027, y - 0.027, y + 0.027, 0, 0.76, m["steel"])
    for y in (-0.219, -0.127, -0.035, 0.057, 0.149, 0.232):
        mesh.box(-0.405, 0.405, y - 0.024, y + 0.024, 0.12, 0.154, m["steel"])
    for x in (-0.392, 0.392):
        mesh.box(x - 0.024, x + 0.024, -0.25, 0.25, 0.11, 0.175, m["steel"])
    mesh.box(-0.410, 0.410, -0.256, 0.252, 0.40, 0.704, m["white"])
    for x in (-0.414, 0.012):
        for z in (0.425, 0.56):
            mesh.box(x, x + 0.401, 0.247, 0.274, z, z + 0.112, m["white"])
            _pull(mesh, x + 0.20, 0.255, z + 0.056, m)
    mesh.box(-0.432, 0.432, -0.283, 0.273, 0.703, 0.764, m["wood"])
    mesh.box(-0.285, 0.283, -0.166, 0.168, 0.745, 0.778, m["white"])
    for x in (-0.266, 0.239):
        mesh.box(x, x + 0.036, -0.17, 0.171, 0.758, 0.824, m["white"])
    for y in (-0.175, 0.139):
        mesh.box(-0.249, 0.253, y, y + 0.034, 0.759, 0.829, m["white"])
    mesh.segment((0, -0.19, 0.748), (0, -0.19, 0.893), 0.017, m["steel"], 8)
    mesh.segment((0, -0.19, 0.884), (0, -0.096, 0.87), 0.016, m["steel"], 8)
    mesh.box(-0.02, 0.02, -0.279, -0.227, 0.751, 1.257, m["toe"])
    mesh.box(-0.367, 0.367, -0.303, -0.246, 1.176, 1.68, m["steel"])
    mesh.box(-0.345, 0.345, -0.251, -0.236, 1.195, 1.663, m["glass"])


def _case(mesh, length, height, depth, finish, m, style, group):
    x0, x1 = -0.5, length - 0.5
    a, b = x0 + 0.035, x1 - 0.035
    yz = depth * 0.5
    if style == "vanity":
        _vanity(mesh, m)
        return
    mesh.box(a, b, -yz + 0.018, yz - 0.021, 0.031, 0.120, m["toe"])
    for x in (a + 0.062, b - 0.063):
        for y in (-yz + 0.064, yz - 0.066):
            mesh.box(x - 0.033, x + 0.033, y - 0.030, y + 0.029, 0, 0.092, m["toe"])
    mesh.box(a, b, -yz, -yz + 0.045, 0.086, height - 0.044, m["body"])
    for lo, hi in ((a, a + 0.056), (b - 0.055, b)):
        mesh.box(lo, hi, -yz + 0.004, yz, 0.083, height - 0.031, m["body"])
    mesh.box(
        x0 + 0.017,
        x1 - 0.016,
        -yz - 0.015,
        yz + 0.019,
        height - 0.075,
        height,
        m["wood"],
    )
    mesh.box(a + 0.032, b - 0.029, -yz + 0.022, yz - 0.003, 0.100, 0.155, m["inside"])
    if style in ("shelves", "open_drawers", "glazed"):
        heights = (
            (0.30, 0.48, 0.66, 0.83) if style != "open_drawers" else (0.30, 0.49, 0.68)
        )
        for z in heights:
            z *= height
            mesh.box(
                a + 0.042, b - 0.042, -yz + 0.031, yz - 0.024, z, z + 0.035, m["wood"]
            )
            if style == "shelves":
                for index in range(4):
                    x = a + 0.07 + (b - a - 0.14) * index / 4
                    wb = (b - a - 0.20) * 0.20
                    mesh.box(
                        x,
                        x + wb,
                        -yz + 0.061,
                        -yz + 0.143,
                        z + 0.031,
                        z + 0.039 + (index % 3 + 1) * 0.029,
                        m["small" if index % 2 else "trim"],
                    )
    if style == "shelves":
        return
    if style == "fridge":
        for z, h in ((0.144, height * 0.62), (height * 0.633, height - 0.043)):
            mesh.box(a + 0.043, b - 0.044, yz - 0.028, yz + 0.017, z, h, m["white"])
            mesh.box(
                a + 0.081,
                a + 0.22,
                yz + 0.012,
                yz + 0.051,
                h - 0.092,
                h - 0.068,
                m["steel"],
            )
        for x, z, c in (
            (-0.126, 0.76, "matte"),
            (0.054, 0.82, "bronze"),
            (0.125, 0.743, "steel"),
        ):
            mesh.box(
                x - 0.037,
                x + 0.037,
                yz + 0.011,
                yz + 0.024,
                height * z - 0.027,
                height * z + 0.027,
                m[c],
            )
        return
    if style == "open_drawers":
        _panel(
            mesh,
            a + 0.048,
            b - 0.044,
            yz - 0.005,
            height * 0.75,
            height - 0.065,
            m,
            finish,
        )
        _pull(mesh, (a + b) / 2, yz + 0.010, height * 0.84, m, wide=True)
        return
    if style in ("drawers", "crate"):
        if style == "crate":
            mesh.box(
                a + 0.04,
                b - 0.047,
                yz - 0.029,
                yz + 0.027,
                0.141,
                height - 0.048,
                m["body"],
            )
            for x in (a + 0.10, b - 0.13):
                mesh.box(
                    x,
                    x + 0.048,
                    yz + 0.017,
                    yz + 0.037,
                    height * 0.53,
                    height * 0.86,
                    m["steel"],
                )
            return
        floors = (0.142, height * 0.48, height * 0.68)
        for i, z in enumerate(floors):
            limit = (floors[i + 1] - 0.012) if i + 1 < len(floors) else (height - 0.061)
            _panel(mesh, a + 0.049, b - 0.051, yz - 0.004, z, limit, m, finish)
            _pull(mesh, (a + b) / 2, yz + 0.010, (z + limit) / 2, m, wide=True)
        return
    units = max(1, round(length * 1.5))
    for index in range(units):
        lo = a + 0.048 + index * (b - a - 0.094) / units
        hi = a + 0.043 + (index + 1) * (b - a - 0.094) / units
        if style == "glazed":
            for bar in (lo + 0.008, hi - 0.035):
                mesh.box(
                    bar,
                    bar + 0.028,
                    yz - 0.022,
                    yz + 0.006,
                    0.145,
                    height - 0.054,
                    m["wood"],
                )
            levels = (0.148, 0.38, 0.61, 0.84)
            for z in levels:
                mesh.box(
                    lo + 0.012,
                    hi - 0.008,
                    yz - 0.019,
                    yz + 0.008,
                    z * height,
                    z * height + 0.028,
                    m["wood"],
                )
            mesh.box(
                lo + 0.020,
                hi - 0.013,
                yz - 0.026,
                yz - 0.006,
                0.17,
                height - 0.056,
                m["glass"],
            )
        else:
            _panel(mesh, lo, hi, yz - 0.006, 0.135, height - 0.053, m, finish)
        _pull(mesh, hi - 0.056, yz + 0.008, height * 0.53, m)


def _dimensions(style, group, n):
    if style == "fridge":
        return 1.62, 0.60
    if style in ("drawers", "open_drawers", "crate"):
        return (0.78 if style != "crate" else 0.42), 0.59
    if style == "counter":
        return 0.89, 0.65
    if style == "shelves":
        return 1.39, 0.58
    return 1.78, 0.61


def _style(source, props):
    group = props.get("GroupName", "")
    kind = props.get("CustomName", "")
    if source == "zhb6_20":
        return "open_drawers"
    if source == "zhb6_32":
        return "vanity"
    if source in WOOD_OPEN:
        return "shelves"
    if kind == "Fridge":
        return "fridge"
    if kind == "Mt":
        return "crate"
    if group.lower().startswith("glass"):
        return "glazed"
    if kind == "Drawers":
        return "drawers"
    if kind == "Counter":
        return "counter"
    return "wardrobe"


def measure(canvas, original_values):
    alpha = canvas.getchannel("A")
    bounds = alpha.point(lambda a: 255 if a >= 160 else 0).getbbox()
    return tuple(v + original_values[4 + i % 2] for i, v in enumerate(bounds))


def _fit(mesh, bounds):
    x0, y0, x1, y1 = bounds
    points = [p for ps, _, _ in mesh.faces for p in ps]
    xs = [64 * (x - y) for x, y, z in points]
    scale = (x1 - x0) / (max(xs) - min(xs))
    ds = [32 * (x + y) * scale for x, y, z in points]
    low, high = 0.27, 2.2
    for _ in range(26):
        sz = (low + high) / 2
        ys = [d - 78.383666 * p[2] * sz for d, p in zip(ds, points)]
        if max(ys) - min(ys) < y1 - y0:
            low = sz
        else:
            high = sz
    x_shift = ((x0 + x1) / 2 - 64 - (max(xs) + min(xs)) * scale / 2) / 64
    d_shift = ((y0 + y1) / 2 - 224 - (max(ys) + min(ys)) / 2) / 32
    dx, dy = (x_shift + d_shift) / 2, (d_shift - x_shift) / 2
    result = Mesh()
    for ps, key, uv in mesh.faces:
        result.face(
            [(x * scale + dx, y * scale + dy, z * sz) for x, y, z in ps], key, uv
        )
    return result


def placement(name, props):
    if name == "zhb9_68":
        return dict(props, Facing="E")
    return props


def _scene(name, props, art):
    facing = props.get("Facing", "S")
    alternatives = MEMBERS[name]
    p = {n: {"properties": placement(n, PROPS[n])} for n in alternatives}
    if "SpriteGridPos" in props:
        cohort = [
            n
            for n in alternatives
            if p[n]["properties"].get("Facing") == facing
            and "SpriteGridPos" in p[n]["properties"]
        ]
        chosen = next(
            group for group in source_grid_variants(cohort, p) if name in group
        )
    else:
        chosen = [name]
    cells = {
        n: tuple(map(int, PROPS[n].get("SpriteGridPos", "0,0").split(",")))
        for n in chosen
    }
    box = []
    for n in chosen:
        x, y = cells[n]
        values, image = art[n]
        x0, y0, x1, y1 = measure(image, values)
        box.append(
            (x0 + 64 * (x - y), y0 + 32 * (x + y), x1 + 64 * (x - y), y1 + 32 * (x + y))
        )
    region = (
        min(b[0] for b in box),
        min(b[1] for b in box),
        max(b[2] for b in box),
        max(b[3] for b in box),
    )
    return cells, region


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in MEMBERS:
        return None
    props = props.get("_SourceProperties", props)
    verify_properties(name, props)
    verify_crop(name, values, image)
    props = placement(name, props)
    variants = MEMBERS[name]
    if source_art is None or any(member not in source_art for member in variants):
        raise ValueError(f"Willowbrook casework assembly art is incomplete: {name}")
    for member in variants:
        verify_crop(member, *source_art[member])
    anchor = variants[0]
    option = PROPS[anchor]
    style = _style(anchor, option)
    group = option.get("GroupName", "")
    mats = palette(images, source_art[anchor][1], style, group)
    slots, bounds = _scene(name, props, source_art)
    mesh = Mesh()
    room_height, depth = _dimensions(style, group, name)
    finished = (
        mats["matte"] if style == "fridge" or group in ("BW", "BWC") else mats["body"]
    )
    _case(mesh, len(slots), room_height, depth, finished, mats, style, group)
    t = ROTATION[props.get("Facing", "S")]
    if t == 180:
        mesh = mesh.transformed(t, dx=len(slots) - 1)
    else:
        mesh = mesh.transformed(t, dy=len(slots) - 1 if t == 270 else 0)
    mesh = _fit(mesh, bounds)
    gx, gy = slots[name]
    mesh = partition(
        mesh.transformed(dx=-gx, dy=-gy), dict(props, _GridCells=tuple(slots.values()))
    )
    if name not in (
        "zhb9_65",
        "zhb9_66",
        "zhb9_67",
        "zhb9_68",
        "zhb9_69",
        "zhb9_70",
        "zhb9_71",
        "zhb9_72",
    ):
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(image, tuple(values[4:6]))
        finish_source_surfaces(mesh, canvas, images, f"willow_{name}_")
    return (
        mesh,
        "Closed source-fitted Willowbrook casework with physical trim, shelves or drawer fittings",
    )
