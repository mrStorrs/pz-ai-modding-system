"""Source-shaped wall glass panels and floor-standing display panel."""

from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PANELS = {f"robin_furniture02_{i}" for i in (56, 57, 58)}
BOARD = "robin_furniture02_63"
NAMES = PANELS | {BOARD}
WALL_FRONT_X = -0.43


def source_texture(images, art, name, exposure=1.0, role="surface"):
    key = f"estate_bed_m3n2_{name}_{role}_source"
    if key not in images:
        texture = art[name][1].convert("RGBA").copy()
        if exposure != 1.0:
            table = [min(255, round(v * exposure)) for v in range(256)]
            rgb = texture.convert("RGB").point(table * 3)
            rgb.putalpha(texture.getchannel("A"))
            texture = rgb
        images[key] = texture
    return key


def solid(images, art, key, name, region, predicate):
    if key in images:
        return key
    pixels = [
        p[:3]
        for p in art[name][1].convert("RGBA").crop(region).getdata()
        if p[3] >= 240 and predicate(p[:3])
    ]
    if not pixels:
        raise ValueError(f"No opaque source pixels for {key}")
    pixels.sort()
    rgb = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
    images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def glass_back(images, art, name):
    key = f"estate_bed_m3n2_{name}_glass_back"
    if key not in images:
        src = art[name][1].convert("RGBA")
        candidates = [
            p
            for p in src.getdata()
            if 70 <= p[3] <= 180 and p[1] > p[0] * 1.25 and p[2] > 120
        ]
        if not candidates:
            raise ValueError(f"Missing translucent pane samples for {name}")
        candidates.sort(key=lambda p: (p[0], p[1], p[2]))
        p = candidates[len(candidates) // 2]
        images[key] = Image.new("RGBA", (8, 8), p)
    return key


def projected_uv(point, values):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - 78.383666 * z
    _, _, w, h, ox, oy, _, _ = values
    u = (sx - ox - 0.5) / max(1, w - 1)
    v = (sy - oy - 0.5) / max(1, h - 1)
    if u < -0.02 or u > 1.02 or v < -0.02 or v > 1.02:
        raise ValueError(f"Projected source UV outside crop: {point} -> {(u, v)}")
    return max(0, min(1, u)), max(0, min(1, v))


def box(mesh, bounds, material, front=None, values=None, front_axis="x"):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    if front is not None:
        index = start + (5 if front_axis == "x" else 3)
        points, _, _ = mesh.faces[index]
        mesh.faces[index] = (points, front, [projected_uv(p, values) for p in points])


def wall_panel(name, values, art, images):
    mesh = Mesh()
    frame = solid(
        images,
        art,
        f"estate_bed_m3n2_{name}_frame",
        name,
        (1, 75, 6, 185),
        lambda c: 74 <= max(c) <= 142 and max(c) - min(c) < 28,
    )
    fastener = solid(
        images,
        art,
        f"estate_bed_m3n2_{name}_fastener",
        name,
        (1, 80, 7, 190),
        lambda c: max(c) < 88,
    )
    source = source_texture(images, art, name, exposure=1.30, role="glass")
    frame_source = source_texture(images, art, name, role="frame")
    backglass = glass_back(images, art, name)

    y0, y1 = (-0.46, 0.56) if name.endswith(("56", "57")) else (-0.42, 0.56)
    z0, z1 = 0.0, 2.09 if name.endswith(("56", "57")) else 2.065
    # The rear frame plane rests against the source wall plane at x=-0.5.
    side = 0.085
    rail = 0.065
    joint = 0.003
    center_y = 0.008
    center_w = 0.028
    glass_y0 = -0.375 if name.endswith(("56", "57")) else -0.313
    glass_y1 = 0.453
    glass_z0 = 0.067
    glass_z1 = 2.025 if name.endswith("58") else 2.031
    joint = 0.003

    # The five structural rails form a real frame, not a textured plate.
    frame_boxes = [
        (y0, y0 + side, z0, z1),
        (y1 - side, y1, z0, z1),
        (y0 + side - joint, y1 - side + joint, z0, z0 + rail),
        (y0 + side - joint, y1 - side + joint, z1 - rail, z1),
        (center_y - center_w / 2, center_y + center_w / 2, z0 + rail, z1 - rail),
    ]
    for a, b, low, high in frame_boxes:
        box(
            mesh,
            (WALL_FRONT_X - 0.07, WALL_FRONT_X, a, b, low, high),
            frame,
            frame_source,
            values,
            "x",
        )

    # Each frosted pane is a closed translucent volume joined into the frame.
    panes = (
        (glass_y0, center_y - center_w / 2 + joint),
        (center_y + center_w / 2 - joint, glass_y1),
    )
    for a, b in panes:
        box(
            mesh,
            (
                WALL_FRONT_X - 0.06,
                WALL_FRONT_X - 0.002,
                a - joint,
                b + joint,
                glass_z0 - joint,
                glass_z1 + joint,
            ),
            backglass,
            source,
            values,
            "x",
        )

    # Small dark fasteners sit on the side rails where the source marks repeat.
    for y in (y0 + side * 0.52, y1 - side * 0.52):
        for i in range(7):
            z = 0.17 + i * 0.285
            mesh.segment(
                (WALL_FRONT_X - 0.004, y, z),
                (WALL_FRONT_X + 0.004, y, z),
                0.008,
                fastener,
                sides=8,
            )
    return (
        mesh,
        "Wall-supported frosted double-pane panel with finite metal frame, center mullion, and fasteners",
    )


def display_board(name, values, art, images):
    mesh = Mesh()
    metal = solid(
        images,
        art,
        "estate_bed_m3n2_display_metal",
        name,
        (57, 45, 64, 150),
        lambda c: 60 <= max(c) <= 155 and max(c) - min(c) < 28,
    )
    edge = solid(
        images,
        art,
        "estate_bed_m3n2_display_edge",
        name,
        (56, 38, 62, 55),
        lambda c: max(c) < 135,
    )
    source = source_texture(images, art, name)

    x0, x1 = -0.428, 0.457
    y0, y1 = -0.417, -0.327
    z0, z1 = 0.0, 2.0576
    panel_front = y1 + 0.006
    # The solid body and perimeter frame carry the visible load to the floor.
    box(mesh, (x0, x1, y0, y1, z0, z1), metal)
    # Rectify the lower metal plate for the exposed back, keeping its rivet spacing.
    backing = f"{metal}_back"
    plate = art[name][1].transform(
        (48, 66), Image.Transform.QUAD, (7, 101, 7, 154, 52, 177, 52, 124),
        Image.Resampling.NEAREST,
    ).convert("RGB").convert("RGBA")
    images[backing] = Image.new("RGBA", (48, 132))
    images[backing].paste(plate, (0, 0))
    images[backing].paste(plate.transpose(Image.Transpose.ROTATE_180), (0, 66))
    points, _, _ = mesh.faces[-4]
    mesh.faces[-4] = points, backing, [(0, 1), (1, 1), (1, 0), (0, 0)]
    rail_x = 0.045
    rail_z = 0.055
    joint = 0.003
    for a, b in ((x0, x0 + rail_x), (x1 - rail_x, x1)):
        box(mesh, (a, b, y1 - 0.012, panel_front, z0, z1), edge, source, values, "y")
    for low, high in ((z0, z0 + rail_z), (1.02, 1.075), (z1 - rail_z, z1)):
        box(
            mesh,
            (
                x0 + rail_x - joint,
                x1 - rail_x + joint,
                y1 - 0.012,
                panel_front,
                low,
                high,
            ),
            edge,
            source,
            values,
            "y",
        )

    # Source pixels are limited to the real upper paper and lower steel surfaces.
    def world_rect(px0, px1, top_left, bottom_left):
        x0 = (px0 - 64) / 64 + y1
        x1 = (px1 - 64) / 64 + y1
        z1 = (224 + 32 * (x0 + y1) - top_left) / 78.383666
        z0 = (224 + 32 * (x0 + y1) - bottom_left) / 78.383666
        return x0, x1, z0, z1

    px0, px1, pz0, pz1 = world_rect(66, 105, 61, 124)
    lx0, lx1, lz0, lz1 = world_rect(60, 116, 128, 195)
    box(mesh, (px0, px1, y1 - joint, y1 + 0.007, pz0, pz1), edge)
    box(
        mesh,
        (px0 + 0.008, px1 - 0.008, y1 + 0.004, y1 + 0.011, pz0 + 0.008, pz1 - 0.008),
        source,
        source,
        values,
        "y",
    )
    box(mesh, (lx0, lx1, y1 - joint, y1 + 0.007, lz0, lz1), metal, source, values, "y")
    return (
        mesh,
        "Floor-standing steel display panel with framed portrait print, riveted lower plate, and finite backing",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four Estate furniture02 source sprites are required")
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("Unexpected source canvas scale")
    if name in PANELS:
        if "wall" not in props or "WallWTrans" not in props:
            raise ValueError(f"Expected wall panel properties for {name}")
        return wall_panel(name, values, source_art, images)
    if "BlocksPlacement" not in props or "wall" in props:
        raise ValueError("Unexpected display-panel placement properties")
    return display_board(name, values, source_art, images)
