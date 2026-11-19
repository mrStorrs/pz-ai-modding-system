"""Source-sampled two-form photocopier family."""

import math
import hashlib
from statistics import median

from PIL import Image

from model_geometry import Mesh


PREFIX = "community_photocopier"
OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansRandomFurniture02_{i}" for i in (8, 9, 10, 11)}
FACING_ROTATION = {"S": 0, "E": -90, "N": 180, "W": 90}


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (0, 1), (1, 1), (1, 0)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (1, 0), (1, 1), (0, 1)]),
    ]
    for points, uv in faces:
        mesh.face(points, material, uv)


def _face(mesh, points, material):
    mesh.face(points, material, [(0, 0), (1, 0), (1, 1), (0, 1)])


def _fan(mesh, points, material):
    for index in range(1, len(points) - 1):
        mesh.face(
            [points[0], points[index], points[index + 1]],
            material,
            [(0, 0), (1, 0), (1, 1)],
        )


def _top_aperture(mesh, bounds, aperture, recess, shell, inner, topmat=None):
    x0, x1, y0, y1, z0, z1 = bounds
    xa, xb, ya, yb = aperture
    zi = z1 - recess
    topmat = topmat or shell
    _face(mesh, [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], shell)
    _fan(
        mesh,
        [
            (x0, y0, z0),
            (x0, y0, z1),
            (x0, ya, z1),
            (x0, yb, z1),
            (x0, y1, z1),
            (x0, y1, z0),
        ],
        shell,
    )
    _fan(
        mesh,
        [
            (x1, y0, z0),
            (x1, y1, z0),
            (x1, y1, z1),
            (x1, yb, z1),
            (x1, ya, z1),
            (x1, y0, z1),
        ],
        shell,
    )
    _fan(
        mesh,
        [
            (x0, y0, z0),
            (x1, y0, z0),
            (x1, y0, z1),
            (xb, y0, z1),
            (xa, y0, z1),
            (x0, y0, z1),
        ],
        shell,
    )
    _fan(
        mesh,
        [
            (x0, y1, z0),
            (x0, y1, z1),
            (xa, y1, z1),
            (xb, y1, z1),
            (x1, y1, z1),
            (x1, y1, z0),
        ],
        shell,
    )
    for lower, upper in ((y0, ya), (ya, yb), (yb, y1)):
        _face(
            mesh,
            [(x0, lower, z1), (xa, lower, z1), (xa, upper, z1), (x0, upper, z1)],
            topmat,
        )
        _face(
            mesh,
            [(xb, lower, z1), (x1, lower, z1), (x1, upper, z1), (xb, upper, z1)],
            topmat,
        )
    _face(mesh, [(xa, y0, z1), (xb, y0, z1), (xb, ya, z1), (xa, ya, z1)], topmat)
    _face(mesh, [(xa, yb, z1), (xb, yb, z1), (xb, y1, z1), (xa, y1, z1)], topmat)
    _face(mesh, [(xa, ya, zi), (xa, yb, zi), (xa, yb, z1), (xa, ya, z1)], inner)
    _face(mesh, [(xb, ya, zi), (xb, ya, z1), (xb, yb, z1), (xb, yb, zi)], inner)
    _face(mesh, [(xa, ya, zi), (xa, ya, z1), (xb, ya, z1), (xb, ya, zi)], inner)
    _face(mesh, [(xa, yb, zi), (xb, yb, zi), (xb, yb, z1), (xa, yb, z1)], inner)
    _face(mesh, [(xa, ya, zi), (xb, ya, zi), (xb, yb, zi), (xa, yb, zi)], inner)


def _canvas(source_art, name):
    values, image = source_art[name]
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _sample_material(images, key, canvases, region, predicate):
    material = PREFIX + "_" + key
    if material in images:
        return material
    samples = []
    for canvas in canvases:
        x0, y0, x1, y1 = region(canvas)
        for y in range(y0, y1):
            for x in range(x0, x1):
                rgba = canvas.getpixel((x, y))
                if rgba[3] > 200 and predicate(rgba[:3]):
                    samples.append(rgba[:3])
    if not samples:
        raise ValueError(f"Missing source material pixels: {key}")
    color = tuple(
        int(median(sorted(p[channel] for p in samples))) for channel in range(3)
    )
    texture = Image.new("RGBA", (1, 1), color + (255,))
    images[material] = texture
    return material


def _palette(images, source_art, family):
    suffix = "tall" if family == "tall" else "wide"
    names = (
        ("DylansRandomFurniture02_8", "DylansRandomFurniture02_9")
        if family == "tall"
        else ("DylansRandomFurniture02_10", "DylansRandomFurniture02_11")
    )
    canvases = [_canvas(source_art, name) for name in names]
    bounds = (20, 90, 124, 244)
    gray = lambda p: (p[0] + p[1] + p[2]) / 3
    region = lambda canvas: bounds
    if family == "tall":
        body_pred = lambda p: 160 <= gray(p) <= 176 and max(p) - min(p) < 7
        light_pred = lambda p: 185 <= gray(p) <= 210 and max(p) - min(p) < 7
        mid_pred = lambda p: 130 <= gray(p) < 155 and max(p) - min(p) < 7
        dark_pred = lambda p: 88 <= gray(p) < 125 and max(p) - min(p) < 8
    else:
        body_pred = lambda p: 125 <= gray(p) <= 140 and max(p) - min(p) < 7
        light_pred = lambda p: 160 <= gray(p) <= 175 and max(p) - min(p) < 7
        mid_pred = lambda p: 108 <= gray(p) < 124 and max(p) - min(p) < 7
        dark_pred = lambda p: 90 <= gray(p) < 108 and max(p) - min(p) < 8
    body = _sample_material(images, f"{suffix}_body", canvases, region, body_pred)
    light = _sample_material(images, f"{suffix}_light", canvases, region, light_pred)
    mid = _sample_material(images, f"{suffix}_mid", canvases, region, mid_pred)
    dark = _sample_material(images, f"{suffix}_dark", canvases, region, dark_pred)
    black = _sample_material(
        images, f"{suffix}_black", canvases, region, lambda p: max(p) < 55
    )
    if family == "tall":
        teal = _sample_material(
            images,
            "tall_teal",
            canvases,
            region,
            lambda p: p[2] > p[0] + 18 and p[1] > p[0] + 12,
        )
        green = None
    else:
        teal = None
        green = _sample_material(
            images,
            "wide_green",
            canvases,
            region,
            lambda p: p[1] > p[0] + 25 and p[1] > p[2] + 5,
        )
    return {
        "body": body,
        "light": light,
        "mid": mid,
        "dark": dark,
        "black": black,
        "teal": teal,
        "green": green,
    }


def _fit_camera(mesh, scale_xy, scale_z, dx, dy):
    fitted = Mesh()
    for points, material, uv in mesh.faces:
        fitted.face(
            [(dx + x * scale_xy, dy + y * scale_xy, z * scale_z) for x, y, z in points],
            material,
            uv,
        )
    return fitted


def _oriented(mesh, points, material, expected):
    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def cross(a, b):
        return (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )

    for j in range(1, len(points) - 1):
        tri = [points[0], points[j], points[j + 1]]
        normal = cross(
            tuple(tri[1][k] - tri[0][k] for k in range(3)),
            tuple(tri[2][k] - tri[0][k] for k in range(3)),
        )
        if dot(normal, expected) < 0:
            tri.reverse()
        mesh.face(tri, material)


def _hood(mesh, mats):
    lower = [
        (-0.23, -0.20, 1.025),
        (0.23, -0.20, 1.025),
        (0.23, 0.19, 1.025),
        (-0.23, 0.19, 1.025),
    ]
    upper = [
        (-0.22, -0.24, 1.09),
        (0.12, -0.24, 1.09),
        (0.12, 0.18, 1.055),
        (-0.22, 0.18, 1.055),
    ]
    _oriented(mesh, lower, mats["body"], (0, 0, -1))
    _oriented(mesh, upper, mats["body"], (0, 0, 1))
    for i, n in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        j = (i + 1) % 4
        _oriented(
            mesh,
            [lower[i], lower[j], upper[j], upper[i]],
            mats["mid"] if i == 1 else mats["light"],
            n,
        )
    _box(mesh, (0.08, 0.40, -0.18, 0.12, 1.029, 1.041), mats["mid"])


def _corner_body(mesh, mats):
    xs = [-0.28, -0.115, 0.28]
    ys = [-0.27, -0.16, 0.255, 0.27]
    zs = [0.20, 0.545, 0.635, 0.775, 0.94]
    cells = {
        (i, j, k)
        for i in range(2)
        for j in range(3)
        for k in range(4)
        if not (i == 0 and j >= 1 and k in (1, 2) and not (j == 2 and k == 1))
    }
    directions = ((0, 0, -1), (0, 0, 1), (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0))
    for i, j, k in sorted(cells):
        cube = Mesh()
        _box(cube, (xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]), mats["body"])
        for fi, (dx, dy, dz) in enumerate(directions):
            neighbour = (i + dx, j + dy, k + dz)
            if neighbour in cells:
                continue
            points, material, uv = cube.faces[fi]
            if (
                0 <= neighbour[0] < 2
                and 0 <= neighbour[1] < 3
                and 0 <= neighbour[2] < 4
            ):
                material = mats["black"]
            mesh.face(points, material, uv)


def _tall(mesh, mats):
    _box(mesh, (-0.295, 0.295, -0.285, 0.285, 0, 0.10), mats["dark"])
    _box(mesh, (-0.28, 0.28, -0.27, 0.27, 0.095, 0.205), mats["mid"])
    _corner_body(mesh, mats)
    for z, x0, y0 in ((0.585, -0.35, -0.15), (0.675, -0.385, -0.14)):
        _box(mesh, (x0, -0.110, y0, 0.13, z, z + 0.018), mats["light"])
    _box(mesh, (-0.275, -0.110, 0.260, 0.295, 0.631, 0.645), mats["light"])
    _box(mesh, (-0.288, 0.288, -0.278, 0.278, 0.93, 1.025), mats["light"])
    _hood(mesh, mats)
    controls = Mesh()
    _box(controls, (-0.19, 0.19, 0.272, 0.282, 0.815, 0.87), mats["mid"])
    _box(controls, (-0.155, 0.135, 0.281, 0.288, 0.835, 0.855), mats["teal"])
    _box(controls, (0.145, 0.185, 0.281, 0.291, 0.832, 0.858), mats["dark"])
    _box(controls, (-0.180, -0.165, 0.281, 0.292, 0.835, 0.854), mats["yellow"])
    mesh.add(controls.transformed(dx=-0.0103, dy=-0.009, dz=0.0897))
    for z in (0.13, 0.29, 0.45):
        _box(mesh, (-0.225, 0.225, 0.269, 0.277, z, z + 0.10), mats["light"])
        _box(mesh, (-0.17, 0.14, 0.276, 0.283, z + 0.079, z + 0.087), mats["mid"])
    return "upright copier with shared corner output cavity, three cassette fronts, supported paper trays, shaped ADF hood and original yellow/cyan controls"


def _wide(mesh, mats):
    _box(mesh, (-0.4325, 0.4325, -0.3625, 0.3625, 0, 0.025), mats["dark"])
    _top_aperture(
        mesh,
        (-0.44, 0.44, -0.37, 0.37, 0.02, 0.77),
        (0.355, 0.405, -0.15, 0.24),
        0.055,
        mats["body"],
        mats["black"],
        mats["light"],
    )
    _box(mesh, (0.34, 0.415, 0.24, 0.265, 0.766, 0.779), mats["mid"])
    _box(mesh, (-0.243, 0.257, -0.267, -0.245, 0.77, 0.925), mats["light"])
    _box(mesh, (-0.241, -0.087, -0.246, -0.241, 0.800, 0.888), mats["dark"])
    _box(mesh, (-0.2366, -0.0916, -0.243, -0.237, 0.804, 0.884), mats["green"])
    _box(mesh, (-0.23, 0.245, -0.2455, -0.244, 0.79, 0.91), mats["console_print"])
    _box(mesh, (0.228, 0.44, 0.369, 0.373, 0.03, 0.73), mats["body"])
    _box(mesh, (0.226, 0.232, 0.370, 0.374, 0.04, 0.72), mats["dark"])
    _box(mesh, (0.273, 0.414, 0.372, 0.377, 0.676, 0.714), mats["mid"])
    _box(mesh, (0.283, 0.403, 0.376, 0.379, 0.680, 0.710), mats["badge"])
    return "wide copier with a narrow real output slot, thin source-facing LCD console, service panel and actual maker badge"


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    expected = SOURCE[name]
    if (
        original_props != expected["properties"]
        or list(values) != expected["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["rgba_sha256"]
    ):
        raise ValueError(f"Unexpected original photocopier source: {name}")
    if source_art is None or any(n not in source_art for n in NAMES):
        raise ValueError(
            "all exact photocopier facings are required for source-sampled materials"
        )
    if values[6:] != [128, 256] or image.size != (values[2], values[3]):
        raise ValueError(f"unexpected original source packing {values} / {image.size}")
    facing = props.get("Facing")
    if facing not in FACING_ROTATION:
        raise ValueError(f"unexpected photocopier facing {facing!r}")
    family = "tall" if name.endswith(("_8", "_9")) else "wide"
    mats = _palette(images, source_art, family)
    canvases = [
        _canvas(source_art, n)
        for n in sorted(NAMES)
        if (n.endswith(("_8", "_9"))) == (family == "tall")
    ]
    region = lambda c: (0, 0, 128, 256)
    mats["yellow"] = (
        _sample_material(
            images,
            "tall_actual_yellow",
            canvases,
            region,
            lambda c: c[0] > c[1] * 1.05 and c[1] > c[2] * 1.15 and c[0] > 100,
        )
        if family == "tall"
        else mats["green"]
    )
    mats["badge"] = (
        _sample_material(
            images,
            "wide_badge",
            canvases,
            region,
            lambda c: c[0] > c[2] * 1.2 and c[0] > c[1] * 1.02,
        )
        if family == "wide"
        else mats["mid"]
    )
    console_key = PREFIX + "_" + name + "_console_print"
    images[console_key] = images[mats["light"]].copy()
    mats["console_print"] = console_key
    mesh = Mesh()
    description = _tall(mesh, mats) if family == "tall" else _wide(mesh, mats)
    rotation = (
        FACING_ROTATION[facing] if family == "tall" else {"N": 0, "W": -90}[facing]
    )
    mesh = mesh.transformed(degrees=rotation)
    if family == "tall":
        dx, dy = {"S": (-0.016, 0), "E": (-0.070, 0), "N": (0.016, 0), "W": (0.070, 0)}[
            facing
        ]
        mesh = _fit_camera(mesh, 0.92, 1.0, dx, dy)
    else:
        dx, dy = {
            "N": (-0.028, -0.169),
            "W": (-0.176, -0.004),
            "S": (0.028, 0.169),
            "E": (0.176, 0.004),
        }[facing]
        mesh = _fit_camera(mesh, 0.91, 1.12, dx, dy)
    prefix = PREFIX + "_" + name + "_"
    gray_key = prefix + "gray_surface"
    images[gray_key] = images[mats["body"]].copy()
    camera = (0.6123724357, 0.6123724357, 0.5)
    gray = {mats[k] for k in ("body", "light", "mid")}
    faces = []
    uniform = {mats["dark"], mats["black"]}
    if family == "tall":
        uniform.add(mats["yellow"])
    for points, material, uv in mesh.faces:
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if material in gray and sum(n * c for n, c in zip(normal, camera)) > 0:
            length = math.sqrt(sum(n * n for n in normal))
            if normal[2] / length > 0.9:
                top_key = prefix + "top_uniform_" + material
                images[top_key] = images[material].copy()
                uniform.add(top_key)
                material = top_key
            else:
                material = gray_key
        faces.append((points, material, uv))
    mesh.faces = faces
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, tuple(values[4:6]))
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        prefix + "finish_",
        accept_source_pixel=_own_finish,
        uniform_materials=uniform,
    )
    mesh.faces = [
        (ps, k, [(0.5, 0.5)] * len(ps) if images[k].size == (1, 1) else uv)
        for ps, k, uv in mesh.faces
    ]
    return mesh, description


def _own_finish(key, pixel):
    r, g, b, a = pixel
    if a < 128:
        return False
    if "console_print" in key:
        return not (g > r + 15 and g > b + 8)
    if "gray_surface" in key or "top_uniform" in key:
        return max(r, g, b) - min(r, g, b) < 14 and r >= 70
    if "black" in key:
        return max(r, g, b) - min(r, g, b) < 14 and r < 90
    if "dark" in key:
        return max(r, g, b) - min(r, g, b) < 14 and r < 155
    if "yellow" in key:
        return r > g * 1.05 and g > b * 1.15 and r > 100
    return True


SOURCE = {
    "DylansRandomFurniture02_8": {
        "values": [772, 508, 69, 118, 29, 124, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Photocopier",
            "Facing": "S",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "rgba_sha256": "1a6df51f363b7290f57f80fe08b46edb78e6bbe9cca494764fe03126c5451618",
    },
    "DylansRandomFurniture02_9": {
        "values": [567, 785, 68, 120, 25, 122, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Photocopier",
            "Facing": "E",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "rgba_sha256": "7998695044629a34b8e437521b868d335a52a80f7d7f4e549496e0e2678e31ac",
    },
    "DylansRandomFurniture02_10": {
        "values": [215, 792, 103, 125, 21, 122, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Photocopier",
            "Facing": "N",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "rgba_sha256": "8003fe901c2f8b54bed2512b0dd2781bdb68835e30fc60228b31385aa14af6df",
    },
    "DylansRandomFurniture02_11": {
        "values": [106, 881, 103, 126, 2, 122, 128, 256],
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Photocopier",
            "Facing": "W",
            "IsLow": "",
            "IsMoveAble": "",
            "PickUpWeight": "100",
            "solidtrans": "",
        },
        "rgba_sha256": "8045ec175299e3e26bb1b9d88985c81d016a67843c2fbe19cf70ef38fc8d9fe0",
    },
}
