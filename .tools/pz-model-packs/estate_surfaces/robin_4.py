"""Build the four original sections of the Rella-Miku wall mural."""

import numpy as np
from PIL import Image

from model_geometry import Mesh


NAMES = {
    "robin_4": ("E", (0, 1)),
    "robin_5": ("E", (0, 0)),
    "robin_6": ("S", (0, 0)),
    "robin_7": ("S", (1, 0)),
}
PROJECTION_K = 78.383666
FRONT_PLANE = -0.488
WALL_PLANE = -0.500
PREFIX = "estate_ro_zhenyue"
PRINT_EXPOSURE = 1.25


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


def fit_alpha_parallelogram(values, image):
    alpha = np.asarray(image.convert("RGBA"))[:, :, 3]
    height, width = alpha.shape
    columns = []
    for x in range(width):
        ys = np.flatnonzero(alpha[:, x] >= 128)
        if len(ys) >= max(8, round(height * 0.25)):
            columns.append((x, int(ys[0]), int(ys[-1]) + 1))
    if len(columns) < 8:
        raise ValueError("Source art does not contain a stable planar silhouette")
    x0, x1 = columns[0][0], columns[-1][0] + 1
    sample_x = np.asarray([x + 0.5 for x, _, _ in columns])
    top = np.asarray([y for _, y, _ in columns], dtype=float)
    bottom = np.asarray([y for _, _, y in columns], dtype=float)
    top_fit, bottom_fit = np.polyfit(sample_x, top, 1), np.polyfit(sample_x, bottom, 1)

    def line_at(fit, x):
        return float(fit[0] * x + fit[1])

    local = (
        (x0, line_at(top_fit, x0)),
        (x1, line_at(top_fit, x1)),
        (x1, line_at(bottom_fit, x1)),
        (x0, line_at(bottom_fit, x0)),
    )
    ox, oy = int(values[4]), int(values[5])
    return [(ox + x, oy + y) for x, y in local]


def source_point(u, v, facing, plane):
    if facing == "E":
        x = plane
        y = 1.0 + x - u / 64.0
    else:
        y = plane
        x = u / 64.0 - 1.0 + y
    z = (224.0 + 32.0 * (x + y) - v) / PROJECTION_K
    return x, y, z


def uv_for_source(u, v):
    return u / 128.0, v / 256.0


def source_image(name, source_art, images):
    key = f"{PREFIX}_{name}_front"
    if key not in images:
        values, image = source_art[name]
        pixels = np.asarray(opaque_fill(restore_canvas(values, image))).copy()
        pixels[:, :, :3] = np.clip(
            np.rint(pixels[:, :, :3].astype(float) * PRINT_EXPOSURE), 0, 255
        ).astype(np.uint8)
        images[key] = Image.fromarray(pixels, "RGBA")
    return key


def backing_material(source_art, images):
    key = f"{PREFIX}_backing"
    if key not in images:
        samples = []
        for _, image in source_art.values():
            pixels = np.asarray(image.convert("RGBA"))
            rgb = pixels[:, :, :3].astype(np.int16)
            mask = (pixels[:, :, 3] >= 200) & (rgb.max(axis=2) < 48)
            samples.extend(rgb[mask].tolist())
        color = np.median(np.asarray(samples), axis=0).round().astype(np.uint8)
        images[key] = Image.new("RGBA", (1, 1), tuple(map(int, color)) + (255,))
    return key


def add_sheet(mesh, facing, source_key, backing_key, corners, seam_edge):
    front_points = [source_point(u, v, facing, FRONT_PLANE) for u, v in corners]
    back_points = [source_point(u, v, facing, WALL_PLANE) for u, v in corners]
    front_uv = [uv_for_source(u, v) for u, v in corners]
    mesh.face(front_points, source_key, front_uv)
    mesh.face(list(reversed(back_points)), backing_key, [(0.5, 0.5)] * 4)

    for edge in range(4):
        if seam_edge is not None and edge == seam_edge:
            continue
        next_edge = (edge + 1) % 4
        points = (
            front_points[edge],
            back_points[edge],
            back_points[next_edge],
            front_points[next_edge],
        )
        mesh.face(points, backing_key, [(0.5, 0.5)] * 4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("All four original facing sections are required")
    facing, grid = NAMES[name]
    attachment = "attachedW" if facing == "E" else "attachedN"
    other_attachment = "attachedN" if facing == "E" else "attachedW"
    if (
        props.get("Facing") != facing
        or props.get("GroupName") != "Ro-Zhenyue"
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
        or other_attachment in props
    ):
        raise ValueError(f"Unexpected source placement/properties for {name}: {props}")
    if tuple(map(int, props.get("SpriteGridPos", "0,0").split(","))) != grid:
        raise ValueError(f"Grid-position mismatch for {name}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(
            f"Unexpected source canvas dimensions for {name}: {values[6:8]}"
        )

    source_key = source_image(name, source_art, images)
    backing_key = backing_material(source_art, images)
    corners = fit_alpha_parallelogram(values, image)
    seam_edge = None
    mesh = Mesh()
    add_sheet(mesh, facing, source_key, backing_key, corners, seam_edge)
    wall = "west" if facing == "E" else "north"
    return (
        mesh,
        f"{wall}-wall Ro-Zhenyue printed painting section {grid}, finite dark-backed sheet with original white border",
    )
