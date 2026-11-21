"""Source-fitted Ro-MG AC-03 metal chest with real frame and latch geometry."""

import numpy as np
from PIL import Image

from model_geometry import Mesh


NAMES = {
    "robin_furniture04_16": ("E", 0, -0.1307, 0.0016),
    "robin_furniture04_17": ("S", 90, -0.0016, -0.1307),
    "robin_furniture04_18": ("W", 180, 0.1307, -0.0016),
    "robin_furniture04_19": ("N", 270, 0.0016, 0.1513),
}
CANONICAL_CENTER = (-0.1307, 0.0016)
BOX = (-0.4245, 0.1631, -0.4322, 0.4354, 0.0, 0.5141)
PROJECTION_K = 78.383666
CAMERA = (1.0, 1.0, 0.816)
PREFIX = "estate_ro_mg_ac03"


def restore_canvas(values, image):
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas size: {values[6:8]}")
    full = Image.new("RGBA", (128, 256))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def opaque_fill(image):
    pixels = np.asarray(image.convert("RGBA")).copy()
    known = pixels[:, :, 3] > 0
    height, width = known.shape
    owner = np.full((height, width), -1, dtype=np.int32)
    flat = owner.ravel()
    queue = []
    for index in np.flatnonzero(known):
        flat[index] = index
        queue.append(index)
    head = 0
    while head < len(queue):
        index = queue[head]
        head += 1
        y, x = divmod(index, width)
        source = flat[index]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width:
                neighbour = ny * width + nx
                if flat[neighbour] < 0:
                    flat[neighbour] = source
                    queue.append(neighbour)
    empty = ~known
    pixels[empty, :3] = pixels.reshape((-1, 4))[owner[empty], :3]
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - PROJECTION_K * z


def source_uv(point, values):
    u, v = project(point)
    x0, y0, width, height = (
        int(values[4]),
        int(values[5]),
        int(values[2]),
        int(values[3]),
    )
    return (
        min(1.0, max(0.0, (u - x0) / max(1, width - 1))),
        min(1.0, max(0.0, (v - y0) / max(1, height - 1))),
    )


def world_point(point, facing):
    x, y, z = point
    angle, tx, ty = facing[1:]
    radians = np.deg2rad(angle)
    dx, dy = x - CANONICAL_CENTER[0], y - CANONICAL_CENTER[1]
    return (
        tx + dx * np.cos(radians) - dy * np.sin(radians),
        ty + dx * np.sin(radians) + dy * np.cos(radians),
        z,
    )


def face_normal(points):
    a = np.asarray(points[1]) - np.asarray(points[0])
    b = np.asarray(points[2]) - np.asarray(points[0])
    n = np.cross(a, b)
    length = np.linalg.norm(n)
    if length < 1e-10:
        raise ValueError("degenerate chest face")
    return n / length


def source_camera_visible(normal):
    return float(np.dot(normal, CAMERA)) > 1e-7


def add_box(
    mesh, bounds, hidden_material, source_key, values, facing, source_surface=False
):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for local_points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        points = [world_point(point, facing) for point in local_points]
        if source_surface and source_camera_visible(face_normal(points)):
            material = source_key
            uv = [source_uv(point, values) for point in points]
        else:
            material = hidden_material
            uv = [(0.5, 0.5)] * len(points)
        mesh.face(points, material, uv)


def source_image(name, source_art, images):
    key = f"{PREFIX}_{name}_source"
    if key not in images:
        values, image = source_art[name]
        images[key] = opaque_fill(
            restore_canvas(values, image).crop(
                (
                    int(values[4]),
                    int(values[5]),
                    int(values[4]) + int(values[2]),
                    int(values[5]) + int(values[3]),
                )
            )
        )
    return key


def material_images(source_art, images):
    all_pixels = np.concatenate(
        [
            np.asarray(restore_canvas(values, image)).reshape((-1, 4))
            for values, image in source_art.values()
        ],
        axis=0,
    )
    all_pixels = all_pixels[all_pixels[:, 3] >= 200, :3].astype(np.int16)
    low, high = all_pixels.min(axis=1), all_pixels.max(axis=1)
    brightness = all_pixels.mean(axis=1)
    teal_mask = (all_pixels[:, 1] > all_pixels[:, 0] + 18) & (
        all_pixels[:, 2] > all_pixels[:, 0] + 15
    )
    metal_mask = ((high - low) <= 18) & (brightness > 90)
    mesh_mask = ((high - low) <= 14) & (brightness < 60)
    definitions = {
        "metal": np.median(all_pixels[metal_mask], axis=0),
        "teal": np.median(all_pixels[teal_mask], axis=0),
        "mesh": np.median(all_pixels[mesh_mask], axis=0),
        "rubber": np.percentile(all_pixels[mesh_mask], 20, axis=0),
    }
    for material, fallback in definitions.items():
        key = f"{PREFIX}_{material}"
        if key in images:
            continue
        rgb = np.clip(np.rint(fallback), 0, 255).astype(np.uint8)
        images[key] = Image.new("RGBA", (1, 1), tuple(int(c) for c in rgb) + (255,))


def add_rect_border(
    mesh,
    x0,
    x1,
    y0,
    y1,
    z0,
    z1,
    surface,
    material,
    source_key,
    values,
    facing,
    vertical_axis,
):
    rail = 0.014
    if vertical_axis == "x":
        outer, inner = surface
        specs = (
            (outer, inner, y0, y0 + rail, z0, z1),
            (outer, inner, y1 - rail, y1, z0, z1),
            (outer + 0.001, inner + 0.001, y0 + 0.002, y1 - 0.002, z0, z0 + rail),
            (outer + 0.001, inner + 0.001, y0 + 0.002, y1 - 0.002, z1 - rail, z1),
        )
    else:
        outer, inner = surface
        specs = (
            (x0, x0 + rail, outer, inner, z0, z1),
            (x1 - rail, x1, outer, inner, z0, z1),
            (x0, x1, outer, inner, z0, z0 + rail),
            (x0, x1, outer, inner, z1 - rail, z1),
        )
    for bounds in specs:
        add_box(mesh, bounds, material, source_key, values, facing)


def build_chest(mesh, source_key, values, facing):
    x0, x1, y0, y1, _, top = BOX
    panel_bottom, panel_top = 0.058, 0.427
    inset = 0.040
    post = 0.034
    add_box(
        mesh, (x0, x1, y0, y1, 0, 0.045), f"{PREFIX}_metal",
        source_key, values, facing, source_surface=True,
    )

    # The dark inner case closes the chest; all exterior rails and face panels are separate solids.
    add_box(
        mesh,
        (
            x0 + post - 0.004,
            x1 - post + 0.004,
            y0 + post - 0.004,
            y1 - post + 0.004,
            0.045,
            0.457,
        ),
        f"{PREFIX}_rubber",
        source_key,
        values,
        facing,
    )

    for x in (x0, x1 - post):
        for y in (y0, y1 - post):
            add_box(
                mesh,
                (x, x + post, y, y + post, 0.035, top - 0.045),
                f"{PREFIX}_metal",
                source_key,
                values,
                facing,
            )

    # Lower and upper perimeter rails tie the four corner posts into a rigid frame.
    for z0, z1 in ((0.035, 0.070), (0.430, 0.465)):
        add_box(
            mesh,
            (
                x0 + post - 0.003,
                x1 - post + 0.003,
                y0 + 0.003,
                y0 + post + 0.003,
                z0,
                z1,
            ),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )
        add_box(
            mesh,
            (
                x0 + post - 0.003,
                x1 - post + 0.003,
                y1 - post - 0.003,
                y1 - 0.003,
                z0,
                z1,
            ),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )
        add_box(
            mesh,
            (
                x0 + 0.003,
                x0 + post + 0.003,
                y0 + post - 0.003,
                y1 - post + 0.003,
                z0,
                z1,
            ),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )
        add_box(
            mesh,
            (
                x1 - post - 0.003,
                x1 - 0.003,
                y0 + post - 0.003,
                y1 - post + 0.003,
                z0,
                z1,
            ),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )

    front_panel = (
        x1 - inset,
        x1 - inset + 0.012,
        y0 + post + 0.018,
        y1 - post - 0.018,
        panel_bottom,
        panel_top,
    )
    rear_panel = (
        x0 + inset - 0.012,
        x0 + inset,
        y0 + post + 0.018,
        y1 - post - 0.018,
        panel_bottom,
        panel_top,
    )
    add_box(
        mesh,
        front_panel,
        f"{PREFIX}_mesh",
        source_key,
        values,
        facing,
        source_surface=True,
    )
    add_box(
        mesh,
        rear_panel,
        f"{PREFIX}_mesh",
        source_key,
        values,
        facing,
        source_surface=True,
    )

    side_a = (
        x0 + post + 0.018,
        x1 - post - 0.018,
        y1 - inset,
        y1 - inset + 0.012,
        panel_bottom,
        panel_top,
    )
    side_b = (
        x0 + post + 0.018,
        x1 - post - 0.018,
        y0 + inset - 0.012,
        y0 + inset,
        panel_bottom,
        panel_top,
    )
    add_box(
        mesh, side_a, f"{PREFIX}_mesh", source_key, values, facing, source_surface=True
    )
    add_box(
        mesh, side_b, f"{PREFIX}_mesh", source_key, values, facing, source_surface=True
    )

    # Teal outline rails are raised metal trim around the two broad faces.
    for surface_x in (x1 - inset + 0.010, x0 + inset - 0.014):
        add_rect_border(
            mesh,
            x0 + post + 0.018,
            x1 - post - 0.018,
            y0 + post + 0.018,
            y1 - post - 0.018,
            panel_bottom,
            panel_top,
            (surface_x, surface_x + 0.009),
            f"{PREFIX}_teal",
            source_key,
            values,
            facing,
            "x",
        )

    # The lid is a closed raised assembly with a dark inset panel, teal edging and transverse ribs.
    add_box(
        mesh,
        (x0, x1, y0, y1, 0.455, 0.493),
        f"{PREFIX}_metal",
        source_key,
        values,
        facing,
        source_surface=True,
    )
    lid_x0, lid_x1 = x0 + 0.090, x1 - 0.090
    lid_y0, lid_y1 = y0 + 0.115, y1 - 0.115
    add_box(
        mesh,
        (lid_x0, lid_x1, lid_y0, lid_y1, 0.490, 0.499),
        f"{PREFIX}_mesh",
        source_key,
        values,
        facing,
        source_surface=True,
    )
    for x in (lid_x0, lid_x1 - 0.012):
        add_box(
            mesh,
            (x, x + 0.012, lid_y0, lid_y1, 0.498, 0.507),
            f"{PREFIX}_teal",
            source_key,
            values,
            facing,
        )
    for y in (lid_y0, lid_y1 - 0.012):
        add_box(
            mesh,
            (lid_x0 + 0.003, lid_x1 - 0.003, y, y + 0.012, 0.497, 0.506),
            f"{PREFIX}_teal",
            source_key,
            values,
            facing,
        )
    for y in (-0.270, -0.090, 0.090, 0.270):
        add_box(
            mesh,
            (x0 + 0.035, x1 - 0.035, y - 0.009, y + 0.009, 0.490, 0.5141),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )

    # Center pull and the two side lifting loops are actual mounted metal geometry.
    for y in (-0.075, 0.075):
        add_box(
            mesh,
            (x1 - inset + 0.008, x1 + 0.012, y - 0.010, y + 0.010, 0.270, 0.299),
            f"{PREFIX}_metal",
            source_key,
            values,
            facing,
        )
    add_box(
        mesh,
        (x1 + 0.009, x1 + 0.020, -0.091, 0.091, 0.288, 0.302),
        f"{PREFIX}_metal",
        source_key,
        values,
        facing,
    )
    for y in (y0, y1 - 0.010):
        face_y = y0 + inset - 0.020 if y == y0 else y1 - inset + 0.010
        for x in (-0.054, 0.042):
            add_box(
                mesh,
                (x, x + 0.012, face_y, face_y + 0.010, 0.305, 0.360),
                f"{PREFIX}_teal",
                source_key,
                values,
                facing,
            )
        add_box(
            mesh,
            (-0.057, 0.057, face_y - 0.002, face_y + 0.012, 0.350, 0.363),
            f"{PREFIX}_teal",
            source_key,
            values,
            facing,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = NAMES[name]
    if props.get("Facing") != facing[0]:
        raise ValueError(f"Facing mismatch for {name}: {props.get('Facing')}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(
            f"Unexpected source canvas dimensions for {name}: {values[6:8]}"
        )
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("All four original facing images are required")
    source_key = source_image(name, source_art, images)
    material_images(source_art, images)
    mesh = Mesh()
    build_chest(mesh, source_key, values, facing)
    return (
        mesh,
        f"{facing[0]}-facing low metal chest with closed inset panels, raised lid ribs and mounted front/side handles",
    )
