"""Finite source-shaped Ro-Miku LKM wall shelf and printed panel."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_robin_light_21_"
WALL_X = -0.5


def source_material(images, name, source, mask, fallback, size=8, gain=(1.0, 1.0, 1.0)):
    key = PREFIX + name
    if key in images:
        return key
    pixels = source[:, :, :3][mask]
    rgb = (
        np.median(pixels, axis=0).astype(float)
        if len(pixels)
        else np.array(fallback, dtype=float)
    )
    rgb = np.clip(np.rint(rgb * np.asarray(gain)), 0, 255).astype(np.uint8)
    out = np.empty((size, size, 4), dtype=np.uint8)
    out[:, :, :3] = rgb
    out[:, :, 3] = 255
    images[key] = Image.fromarray(out, "RGBA")
    return key


def restore_canvas(values, image):
    full = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def projected_point(u, v, x):
    y = x + 1.0 - u / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / 78.383666
    return (x, y, z)


def add_beam_yz(mesh, a, b, width, depth, material):
    direction = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in direction))
    direction = tuple(v / length for v in direction)
    across = (0.0, -direction[2], direction[1])
    center = tuple((a[i] + b[i]) * 0.5 for i in range(3))
    mesh_axes_box(
        mesh,
        center,
        (direction, across, (1.0, 0.0, 0.0)),
        (length * 0.5 + width * 0.2, width * 0.5, depth * 0.5),
        material,
    )


def mesh_axes_box(mesh, center, axes, half_sizes, material):
    u, v, n = axes

    def point(a, b, c):
        return tuple(
            center[k]
            + u[k] * a * half_sizes[0]
            + v[k] * b * half_sizes[1]
            + n[k] * c * half_sizes[2]
            for k in range(3)
        )

    a, b, c, d = (
        point(-1, -1, -1),
        point(1, -1, -1),
        point(1, 1, -1),
        point(-1, 1, -1),
    )
    e, f, g, h = (point(-1, -1, 1), point(1, -1, 1), point(1, 1, 1), point(-1, 1, 1))
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        mesh.face(face, material)


def add_printed_panel(mesh, outline, x_front, x_back, material, backing):
    front = [projected_point(u, v, x_front) for u, v in outline]
    back = [projected_point(u, v, x_back) for u, v in outline]
    tex_uv = [(u / 127.0, v / 255.0) for u, v in outline]
    mesh.face(front, material, tex_uv)
    mesh.face(list(reversed(back)), backing)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face((front[i], back[i], back[j], front[j]), backing)


def add_screen_box(
    mesh, center_u, center_v, x_front, width_px, height_px, depth, material
):
    center = projected_point(center_u, center_v, x_front)
    half_y = width_px / 128.0
    half_z = height_px / (2 * 78.383666)
    mesh.box(
        x_front - depth,
        x_front,
        center[1] - half_y,
        center[1] + half_y,
        center[2] - half_z,
        center[2] + half_z,
        material,
    )


def add_screen_prism(mesh, outline, x_front, depth, material):
    front = [projected_point(u, v, x_front) for u, v in outline]
    back = [projected_point(u, v, x_front - depth) for u, v in outline]
    mesh.face(front, material)
    mesh.face(list(reversed(back)), material)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face((front[i], back[i], back[j], front[j]), material)


def source_masks(full):
    pixels = np.asarray(full.convert("RGBA"))
    r, g, b, a = pixels.transpose(2, 0, 1)
    opaque = a > 0
    teal = opaque & (g > 85) & (b > 75) & (g > r * 1.45) & (b > r * 1.35)
    white = (
        opaque
        & (r > 135)
        & (g > 135)
        & (b > 130)
        & (np.maximum.reduce((r, g, b)) - np.minimum.reduce((r, g, b)) < 35)
    )
    tan = opaque & (r > 105) & (g > 65) & (r > g * 1.2) & (b < g * 1.2) & (r < 235)
    dark = opaque & (r < 70) & (g < 75) & (b < 75)
    return pixels, teal, white, tan, dark


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_light_21":
        return None
    full = restore_canvas(values, image)
    source, teal_mask, white_mask, tan_mask, dark_mask = source_masks(full)
    teal = source_material(
        images, "teal_frame_shelf", source, teal_mask, (49, 145, 141)
    )
    white = source_material(images, "painted_rail", source, white_mask, (194, 197, 194))
    tan = source_material(
        images, "hanging_tan", source, tan_mask, (177, 128, 78), gain=(1.36, 1.52, 1.78)
    )
    dark = source_material(images, "frame_dark", source, dark_mask, (31, 30, 29))
    metal = source_material(images, "dark_metal", source, dark_mask, (50, 48, 46))
    print_key = PREFIX + "original_print"
    if print_key not in images:
        print_pixels = np.asarray(full).copy()
        print_pixels[:, :, :3] = np.clip(
            np.rint(print_pixels[:, :, :3].astype(float) * 1.42), 0, 255
        ).astype(np.uint8)
        images[print_key] = Image.fromarray(print_pixels, "RGBA")

    mesh = Mesh()

    # The back plate is a closed wall-contacting board; its front receives the original printed panel.
    left_u, right_u = 8.0, 54.0
    top_left_v, bottom_left_v = 35.0, 95.0
    top_right_v, bottom_right_v = 11.5, 71.5
    x_back, x_front = WALL_X, -0.465
    panel_outline = (
        (left_u, top_left_v),
        (right_u, top_right_v),
        (right_u, bottom_right_v),
        (left_u, bottom_left_v),
    )
    add_printed_panel(mesh, panel_outline, x_front, x_back, print_key, dark)

    # Real teal rails match the narrow outer border visible around the source panel.
    outer = [
        projected_point(left_u, top_left_v, x_front + 0.004),
        projected_point(right_u, top_right_v, x_front + 0.004),
        projected_point(right_u, bottom_right_v, x_front + 0.004),
        projected_point(left_u, bottom_left_v, x_front + 0.004),
    ]
    for a, b in zip(outer, outer[1:] + outer[:1]):
        add_beam_yz(mesh, a, b, 0.020, 0.030, teal)

    # Horizontal shelf projects from the same west wall and meets the lower panel edge.
    shelf_z = 1.594
    shelf_x0, shelf_x1 = -0.5, -0.35
    shelf_y0, shelf_y1 = -0.50, 0.344
    mesh.box(shelf_x0, shelf_x1, shelf_y0, shelf_y1, shelf_z - 0.050, shelf_z, teal)

    # The pale lower rack is a shallow supported shelf, not a deep solid cabinet.
    rack_x_back, rack_x_front = -0.50, -0.24
    rack_y0, rack_y1 = -0.44, 0.42
    deck_z = 1.47
    mesh.box(rack_x_back, rack_x_front, rack_y0, rack_y1, deck_z - 0.018, deck_z, white)
    mesh.box(
        rack_x_front - 0.015,
        rack_x_front,
        rack_y0,
        rack_y1,
        deck_z - 0.015,
        deck_z + 0.018,
        white,
    )

    # One narrow outer bracket is visible at the right end of the source shelf.
    bracket_x = -0.24
    bracket_y = bracket_x + 1.0 - 60.0 / 64.0
    mesh.segment(
        (bracket_x, bracket_y, 1.22),
        (bracket_x, bracket_y, deck_z),
        0.010,
        white,
        sides=8,
    )

    # A low right-hand rim marks the shallow compartment without filling its opening.
    tray_x0, tray_x1 = -0.45, -0.24
    tray_y1 = 0.18
    tray_wall_bottom = deck_z - 0.001
    mesh.box(
        tray_x0,
        tray_x1 - 0.001,
        tray_y1 - 0.012,
        tray_y1,
        tray_wall_bottom,
        deck_z + 0.045,
        white,
    )

    # Colored tools have visible grips and their shanks stay inside the hanging rack.
    rail_z = 1.51
    mesh.box(
        -0.38, -0.34, rack_y0 + 0.025, rack_y1 - 0.018, rail_z, rail_z + 0.024, metal
    )
    for i, u in enumerate((25, 31, 37, 43, 49)):
        x = -0.35 - (i % 2) * 0.014
        _, y, z = projected_point(u, 89 + i * 0.7, x)
        bottom = (x, y, rail_z + 0.010)
        kink = (x + 0.016, y, max(z - 0.104, rail_z + 0.069))
        tip = (x + 0.012, y, max(z + 0.032, rail_z + 0.172))
        mesh.segment(bottom, kink, 0.009, tan, 7)
        mesh.segment(kink, tip, 0.017, teal, 8)
        mesh.ellipsoid(*tip, 0.017, 0.017, 0.014, teal, 6, 2)
    roll_x, roll_z = -0.215, 1.438
    y0, y1 = -0.105, 0.232
    mesh.segment(
        (roll_x, y0 - 0.023, roll_z), (roll_x, y1 + 0.024, roll_z), 0.022, metal, 10
    )
    mesh.segment((roll_x, y0, roll_z), (roll_x, y1, roll_z), 0.059, white, 16)
    for y in (y0 - 0.025, y1 + 0.024):
        mesh.segment(
            (rack_x_front - 0.02, y, deck_z), (roll_x, y, roll_z), 0.013, white, 8
        )
    mesh.box(
        roll_x + 0.046,
        roll_x + 0.061,
        y0 + 0.011,
        y1 - 0.010,
        roll_z - 0.063,
        roll_z - 0.007,
        white,
    )

    # The two tan hanging pieces taper below their attachment points.
    for u, v, w, h in ((35, 127.5, 10.0, 25), (50, 121.5, 15.0, 23)):
        x_front = -0.18
        outline = (
            (u - w * 0.40, v - h * 0.50),
            (u + w * 0.40, v - h * 0.50),
            (u + w * 0.50, v - h * 0.10),
            (u + w * 0.36, v + h * 0.38),
            (u + w * 0.12, v + h * 0.50),
            (u - w * 0.30, v + h * 0.39),
            (u - w * 0.50, v - h * 0.02),
        )
        add_screen_prism(mesh, outline, x_front, 0.030, tan)
        bag_top = projected_point(u, v - h * 0.48, x_front)
        mount = (shelf_x1, bag_top[1], shelf_z - 0.050)
        mesh.segment(mount, bag_top, 0.006, metal, sides=8)

    # A pale narrow hanging piece remains visible between the tan forms.
    pale_u, pale_v, pale_width, pale_height = 42, 124, 8.0, 21.0
    pale_outline = (
        (pale_u - 0.38 * pale_width, pale_v - 0.50 * pale_height),
        (pale_u + 0.38 * pale_width, pale_v - 0.50 * pale_height),
        (pale_u + 0.50 * pale_width, pale_v - 0.15 * pale_height),
        (pale_u + 0.38 * pale_width, pale_v + 0.30 * pale_height),
        (pale_u + 0.12 * pale_width, pale_v + 0.50 * pale_height),
        (pale_u - 0.24 * pale_width, pale_v + 0.42 * pale_height),
        (pale_u - 0.50 * pale_width, pale_v + 0.08 * pale_height),
        (pale_u - 0.46 * pale_width, pale_v - 0.32 * pale_height),
    )
    pale_front = -0.22
    add_screen_prism(mesh, pale_outline, pale_front, 0.024, white)
    pale_top = projected_point(pale_u, pale_v - pale_height * 0.48, pale_front)
    pale_mount = (shelf_x1, pale_top[1], shelf_z - 0.050)
    mesh.segment(pale_mount, pale_top, 0.006, metal, sides=8)

    # The pale hanging fitting has a narrow handle and three source-visible tines.
    fork_u = 26
    fork_handle = (
        (fork_u - 1.4, 113),
        (fork_u + 1.4, 113),
        (fork_u + 1.1, 128),
        (fork_u - 1.1, 128),
    )
    add_screen_prism(mesh, fork_handle, rack_x_front, 0.024, white)
    for du in (-1.6, 0.0, 1.6):
        end = projected_point(fork_u + du, 140, rack_x_front)
        start = projected_point(fork_u + du * 0.6, 128, rack_x_front)
        mesh.segment(start, end, 0.0065, white, sides=6)

    return (
        mesh,
        "Source-finished, wall-mounted Ro-Miku LKM panel and open shelf/rack with supported small stock and hanging pieces",
    )
