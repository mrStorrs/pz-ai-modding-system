"""Wall-mounted extinguisher cabinets with actual recesses and sampled mirror finishes."""

import math
from PIL import Image
from cathaya_radioactive_barrel import padded, field_uv, expose
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"industry_tk_02_25", "industry_tk_02_26"}
PREFIX = "community_fire_extinguisher_boxes_"
K = 78.383666


def _canvas(values, image):
    result = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(points):
    return [
        (max(0, min(1, u / 128)), max(0, min(1, v / 256)))
        for u, v in (_project(p) for p in points)
    ]


def _tile(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _art(images, name, canvas):
    key = PREFIX + "source_" + name
    if key not in images:
        images[key] = canvas
    return key


def _world(facing, depth, width, z):
    if facing == "E":
        return (-0.5 + depth, width, z)
    return (-0.11 - width + 1 / 64, -0.5 + depth, z)


def _box(mesh, facing, dims, material, art=None, art_faces=()):
    d0, d1, w0, w1, z0, z1 = dims
    p = [_world(facing, d, w, z) for d in (d0, d1) for w in (w0, w1) for z in (z0, z1)]
    xs, ys, zs = [q[0] for q in p], [q[1] for q in p], [q[2] for q in p]
    start = len(mesh.faces)
    mesh.box(min(xs), max(xs), min(ys), max(ys), min(zs), max(zs), material)
    for index in art_faces:
        points = mesh.faces[start + index][0]
        mesh.faces[start + index] = (points, art, _uv(points))


def _front_face(facing):
    return 5 if facing == "E" else 3


def _outer_side(facing):
    return 3 if facing == "E" else 5


def _cabinet(mesh, facing, art, frame, interior, rear, metal, latch_dims):
    front = _front_face(facing)
    outside = _outer_side(facing)

    _box(mesh, facing, (0.0, 0.025, 0.0, 0.39, 0.693, 1.407), rear)

    for w0, w1 in ((0.0, 0.035), (0.355, 0.39)):
        _box(mesh, facing, (0.02, 0.18, w0, w1, 0.693, 1.407), frame, art, (outside,))
    _box(mesh, facing, (0.02, 0.18, 0.033, 0.357, 0.693, 0.725), frame, art, (1,))
    _box(mesh, facing, (0.02, 0.18, 0.033, 0.357, 1.375, 1.407), frame, art, (1,))

    rails = (
        (0.145, 0.18, 0.0, 0.39, 0.693, 0.73),
        (0.145, 0.18, 0.0, 0.39, 1.37, 1.407),
        (0.142, 0.183, 0.0, 0.04, 0.73, 1.37),
        (0.142, 0.183, 0.35, 0.39, 0.73, 1.37),
    )
    for dims in rails:
        _box(mesh, facing, dims, frame, art, (front,))

    _box(mesh, facing, (0.02, 0.145, 0.04, 0.35, 0.725, 0.75), interior, art, (1,))
    _box(mesh, facing, (0.02, 0.03, 0.04, 0.35, 0.748, 1.37), interior)

    # The source-opaque mirror finish backs the actual recessed opening.
    _box(mesh, facing, (0.022, 0.034, 0.04, 0.35, 0.75, 1.37), interior, art, (front,))

    _box(mesh, facing, latch_dims, metal)


def _finish(mesh, canvas, values, art, images):
    ox, oy, width, height = values[4], values[5], values[2], values[3]
    observed = canvas.crop((ox, oy, ox + width, oy + height))
    opaque = Image.new("RGBA", observed.size)
    dark = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if observed.getpixel((x, y))[3] >= 128
        and max(observed.getpixel((x, y))[:3]) < 90
    ]
    x0, x1 = min(x for x, y in dark) - 2, max(x for x, y in dark) + 2
    y0, y1 = min(y for x, y in dark) - 2, max(y for x, y in dark) + 2
    fixture = lambda x, y: x0 <= x <= x1 and y0 <= y <= y1
    pixels = [
        (x, y)
        for y in range(height)
        for x in range(width)
        if observed.getpixel((x, y))[3] >= 128 and not fixture(x, y)
    ]
    for y in range(height):
        for x in range(width):
            p = observed.getpixel((x, y))
            if p[3] < 255 or fixture(x, y):
                near = min(pixels, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                rgb = observed.getpixel(near)[:3]
                p = (*rgb, 255)
            opaque.putpixel((x, y), p)
    out = []
    for points, material, uv in mesh.faces:
        a = [points[1][i] - points[0][i] for i in range(3)]
        b = [points[2][i] - points[0][i] for i in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(x * x for x in n))
        normal = tuple(x / length for x in n)
        key = material + "_lit_" + "_".join(f"{x:.7f}" for x in normal)
        if key not in images:
            field = opaque if material == art else images[material]
            adjusted = Image.new("RGBA", field.size)
            adjusted.putdata([expose(p[:3], normal) for p in field.getdata()])
            images[key] = padded(adjusted)
        if material == art:
            uv = [
                field_uv((u - ox) / width, (v - oy) / height, width, height)
                for u, v in map(_project, points)
            ]
        else:
            field = images[material]
            uv = [field_uv(u, v, field.width, field.height) for u, v in uv]
        out.append((points, key, uv))
    mesh.faces = out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_25") else "S"
    attachment = "attachedW" if facing == "E" else "attachedN"
    other_attachment = "attachedN" if facing == "E" else "attachedW"
    if (
        props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
        or other_attachment in props
        or props.get("GroupName") != "Fire Extinguisher"
        or props.get("container") != "extinguisher_box"
        or props.get("Material2") != "Mirror"
    ):
        raise ValueError(
            f"Unexpected extinguisher-cabinet attachment metadata: {props}"
        )
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(f"Unexpected source canvas dimensions: {values}")
    canvas = _canvas(values, image)
    art = _art(images, name, canvas)
    frame = _tile(images, PREFIX + "frame", (151, 151, 151))
    interior = _tile(images, PREFIX + "interior", (123, 123, 123))
    rear = _tile(images, PREFIX + "rear", (141, 141, 141))
    metal = _tile(images, PREFIX + "latch", (48, 48, 48))
    mesh = Mesh()
    dark = [
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if canvas.getpixel((x, y))[3] >= 128 and max(canvas.getpixel((x, y))[:3]) < 90
    ]
    x0, x1 = min(x for x, y in dark), max(x for x, y in dark) + 1
    y0, y1 = min(y for x, y in dark), max(y for x, y in dark) + 1
    target_u, target_v = (x0 + x1) / 2, (y0 + y1) / 2
    d0, d1 = 0.18, 0.19
    depth = (d0 + d1) / 2
    width = (x1 - x0) / 64 - (d1 - d0)
    center_w = (
        -0.5 + depth - (target_u - 64) / 64
        if facing == "E"
        else 0.405625 - depth - (target_u - 64) / 64
    )
    x, y, _ = _world(facing, depth, center_w, 0)
    center_z = (224 + 32 * (x + y) - target_v) / K
    height = ((y1 - y0) - 32 * (width + d1 - d0)) / K
    latch_dims = (
        d0,
        d1,
        center_w - width / 2,
        center_w + width / 2,
        center_z - height / 2,
        center_z + height / 2,
    )
    _cabinet(mesh, facing, art, frame, interior, rear, metal, latch_dims)
    _finish(mesh, canvas, values, art, images)
    return (
        mesh,
        "Source-fitted wall-mounted fire-extinguisher cabinet with a supported recessed mirror, narrow perimeter rails, finite sill and measured raised latch.",
    )
