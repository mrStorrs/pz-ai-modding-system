"""Open-top, wood-planked HavenFall grocer counter."""

from PIL import Image, ImageEnhance

from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {f"HavenFall-Storage-01_{i}" for i in (8, 9, 10, 11)}
PREFIX = "havenfall_storage01_8_"
ANGLES = {"S": 0, "E": -90, "W": 180, "N": 90}
ANCHORS = {
    "HavenFall-Storage-01_8": (-0.0235, 0.0235),
    "HavenFall-Storage-01_9": (0.0078, -0.0078),
    "HavenFall-Storage-01_10": (0.1017, 0.1173),
    "HavenFall-Storage-01_11": (0.1094, 0.1250),
}
PACKING = {
    (109, 131, 8, 123, 128, 256),
    (109, 132, 12, 123, 128, 256),
    (110, 115, 9, 136, 128, 256),
    (109, 115, 9, 136, 128, 256),
}


def _materials(images, source_art):
    body_key = PREFIX + "body_grain"
    if body_key not in images:
        _, source = source_art["HavenFall-Storage-01_8"]
        board = source.crop((30, 62, 42, 112)).convert("RGBA")
        body = Image.new("RGBA", (48, 50))
        for index in range(4):
            body.paste(board, (index * 12, 0))
        groove_rgb = source.getpixel((75, 115))
        if groove_rgb[3] < 200:
            raise ValueError("Plank seam sample is not visibly opaque source paint")
        groove = groove_rgb[:3] + (255,)
        for x in (11, 23, 35, 47):
            for y in range(50):
                body.putpixel((x, y), groove)
        if body.getchannel("A").getextrema() != (255, 255):
            raise ValueError(
                "Body finish crop includes pixels outside the physical source surface"
            )
        images[body_key] = ImageEnhance.Brightness(body).enhance(1.2)
        rim_top = source.getpixel((35, 15))[:3]
        rim_side = source.getpixel((83, 51))
        if rim_side[3] < 250:
            raise ValueError("Rim fascia sample is outside visible source paint")
        rim_side = tuple(round(channel * 1.4) for channel in rim_side[:3])
        floor = source.getpixel((55, 50))[:3]
        images[PREFIX + "rim_top"] = ImageEnhance.Brightness(
            Image.new("RGBA", (8, 8), rim_top + (255,))
        ).enhance(1.05)
        images[PREFIX + "rim_side"] = Image.new("RGBA", (8, 8), rim_side + (255,))
        images[PREFIX + "cavity_floor"] = ImageEnhance.Brightness(
            Image.new("RGBA", (8, 8), floor + (255,))
        ).enhance(1.05)
        images[PREFIX + "inside_wood"] = ImageEnhance.Brightness(
            images[body_key]
        ).enhance(0.76)
    return {
        k: PREFIX + k
        for k in ("body_grain", "rim_top", "rim_side", "cavity_floor", "inside_wood")
    }


def _counter(mesh, materials):
    half, height = 0.41, 0.94
    body_h, floor_z = 0.84, 0.73
    wall_t, rim_w = 0.026, 0.075
    inner = half - wall_t

    def box(bounds, side_mats, cap_mat):
        x0, x1, y0, y1, z0, z1 = bounds
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        faces = (
            (a, d, c, b),
            (e, f, g, h),
            (a, b, f, e),
            (d, h, g, c),
            (a, e, h, d),
            (b, c, g, f),
        )
        for index, points in enumerate(faces):
            if index < 2:
                uv = ((0, 0), (1, 0), (1, 1), (0, 1))
                material = cap_mat
            else:
                horizontal = 0 if index in (2, 3) else 1
                low = min(p[horizontal] for p in points)
                span = max(p[horizontal] for p in points) - low
                uv = tuple(
                    ((p[horizontal] - low) / span, 1 - (p[2] - z0) / (z1 - z0))
                    for p in points
                )
                material = side_mats[index - 2]
            mesh.face(points, material, uv)

    wood, inside = materials["body_grain"], materials["inside_wood"]
    trim_top, trim_side = materials["rim_top"], materials["rim_side"]
    box((-inner, inner, -inner, inner, 0, 0.05), (inside,) * 4, inside)

    low, high = 0.001, body_h - 0.001
    wall_x0, wall_x1 = -half + 0.001, half - 0.001
    box(
        (wall_x0, wall_x1, -half, -half + wall_t, low, body_h),
        (wood, inside, inside, inside),
        inside,
    )
    box(
        (wall_x0, wall_x1, half - wall_t, half, low, body_h),
        (inside, wood, inside, inside),
        inside,
    )
    side_y0, side_y1 = -half + wall_t / 2, half - wall_t / 2
    box(
        (-half, -half + wall_t, side_y0, side_y1, low + 0.001, high - 0.001),
        (inside, inside, wood, inside),
        inside,
    )
    box(
        (half - wall_t, half, side_y0, side_y1, low + 0.001, high - 0.001),
        (inside, inside, inside, wood),
        inside,
    )

    floor_t = 0.018
    box(
        (
            -inner - 0.001,
            inner + 0.001,
            -inner - 0.001,
            inner + 0.001,
            floor_z,
            floor_z + floor_t,
        ),
        (materials["cavity_floor"],) * 4,
        materials["cavity_floor"],
    )

    lip_low, lip_high = body_h, height
    box(
        (-half, half, -half - 0.001, -half + rim_w, lip_low - 0.001, lip_high),
        (trim_side,) * 4,
        trim_top,
    )
    box(
        (-half, half, half - rim_w, half + 0.001, lip_low - 0.001, lip_high),
        (trim_side,) * 4,
        trim_top,
    )
    side_lip_y0, side_lip_y1 = -half + rim_w / 2, half - rim_w / 2
    box(
        (
            -half - 0.001,
            -half + rim_w,
            side_lip_y0,
            side_lip_y1,
            lip_low,
            lip_high - 0.001,
        ),
        (trim_side,) * 4,
        trim_top,
    )
    box(
        (
            half - rim_w,
            half + 0.001,
            side_lip_y0,
            side_lip_y1,
            lip_low,
            lip_high - 0.001,
        ),
        (trim_side,) * 4,
        trim_top,
    )


def _transform(mesh, angle, anchor):
    tx, ty = anchor
    for index, (points, material, uv) in enumerate(mesh.faces):
        out = []
        for x, y, z in points:
            if angle == 0:
                rx, ry = x, y
            elif angle == 90:
                rx, ry = -y, x
            elif angle == -90:
                rx, ry = y, -x
            else:
                rx, ry = -x, -y
            out.append((rx + tx, ry + ty, z))
        mesh.faces[index] = (out, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values[2:]) not in PACKING:
        raise ValueError("Unexpected counter source packing or canvas scale")
    if (
        props.get("GroupName") != "ESHF_green_01"
        or props.get("CustomName") != "Counter"
    ):
        raise ValueError("Unexpected counter metadata")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All exact counter facings are required for source materials")
    materials = _materials(images, source_art)
    mesh = Mesh()
    _counter(mesh, materials)
    _transform(mesh, ANGLES[props["Facing"]], ANCHORS[name])
    return (
        mesh,
        "Square four-plank-per-face grocer counter with raised lip and recessed empty interior",
    )
