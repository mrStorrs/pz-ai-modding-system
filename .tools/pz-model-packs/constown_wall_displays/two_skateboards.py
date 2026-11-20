"""Build source-fitted finite decks for the two skateboards wall display."""

import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_tiles_02_1", "pineville_tiles_02_13")
PREFIX = "constown_two_skateboards_"
WALL_X = -0.5
# The source depicts a wall-hung pair; a thin real shell preserves its outline
# in the authored camera while still leaving a closed rear face on the wall.
FRONT_X = -0.498
PROJECTION_Z = 78.383666


def convex_hull(points):
    points = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def component_sets(image, threshold=16):
    alpha = image.getchannel("A")
    remaining = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= threshold
    }
    groups = []
    while remaining:
        todo = [remaining.pop()]
        group = set(todo)
        while todo:
            x, y = todo.pop()
            for yy in range(max(0, y - 1), min(image.height, y + 2)):
                for xx in range(max(0, x - 1), min(image.width, x + 2)):
                    if (xx, yy) in remaining:
                        remaining.remove((xx, yy))
                        group.add((xx, yy))
                        todo.append((xx, yy))
        groups.append(group)
    return sorted(
        groups, key=lambda group: (min(x for x, _ in group), min(y for _, y in group))
    )


def face_outward(mesh, points, material, desired, uv=None):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * desired[i] for i in range(3)) < 0:
        points = tuple(reversed(points))
        if uv is not None:
            uv = tuple(reversed(uv))
    mesh.face(points, material, uv)


def source_pixel_to_world(point, x):
    u, v = point
    y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / PROJECTION_Z
    return x, y, z


def board_texture(full, component, name, index, images):
    art_key = PREFIX + name + f"_deck{index}_art"
    edge_key = PREFIX + name + f"_deck{index}_edge"
    xs, ys = [x for x, _ in component], [y for _, y in component]
    x0, y0 = max(0, min(xs) - 2), max(0, min(ys) - 2)
    x1, y1 = min(full.width, max(xs) + 3), min(full.height, max(ys) + 3)
    crop = full.crop((x0, y0, x1, y1)).convert("RGBA")
    valid = [(x - x0, y - y0) for x, y in component]
    src_rgb = crop.convert("RGB")
    filled = Image.new("RGBA", crop.size)
    out = filled.load()
    for y in range(crop.height):
        for x in range(crop.width):
            px = crop.getpixel((x, y))
            if px[3] >= 16:
                color = px[:3]
            else:
                sx, sy = min(valid, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                color = src_rgb.getpixel((sx, sy))
            out[x, y] = color + (255,)
    if art_key not in images:
        images[art_key] = filled

    full.getchannel("A")
    edge_colors = []
    for x, y in component:
        if any(
            (nx, ny) not in component
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        ):
            edge_colors.append(full.getpixel((x, y))[:3])
    if edge_colors:
        base = tuple(round(statistics.median(channel)) for channel in zip(*edge_colors))
    else:
        base = (95, 95, 95)
    # Use the sampled deck edge as an opaque, finite sidewall finish.
    if edge_key not in images:
        images[edge_key] = Image.new("RGBA", (8, 8), base + (255,))
    bounds = (x0, y0, x1, y1)
    hull = convex_hull([(x + 0.5, y + 0.5) for x, y in component])
    return art_key, edge_key, bounds, hull


def add_deck(mesh, front, back, hull, uv, art_key, edge_key):
    face_outward(mesh, tuple(front), art_key, (1, 0, 0), tuple(uv))
    face_outward(mesh, tuple(reversed(back)), edge_key, (-1, 0, 0))
    center = tuple(
        sum(p[i] for p in front + back) / (len(front) + len(back)) for i in range(3)
    )
    for i in range(len(hull)):
        j = (i + 1) % len(hull)
        points = (front[i], front[j], back[j], back[i])
        midpoint = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outward = (
            midpoint[0] - center[0],
            midpoint[1] - center[1],
            midpoint[2] - center[2],
        )
        face_outward(mesh, points, edge_key, outward)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") not in ("E", "S") or "attachedW" not in props:
        raise ValueError("Unexpected skateboard placement properties for " + name)
    full = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    components = component_sets(full)
    if len(components) != 2:
        raise ValueError(
            f"Expected two connected skateboard decks in {name}; found {len(components)}"
        )
    mesh = Mesh()
    for index, component in enumerate(components):
        art_key, edge_key, bounds, hull = board_texture(
            full, component, name, index, images
        )
        x0, y0, x1, y1 = bounds
        front, back, uv = [], [], []
        for point in hull:
            front_point = source_pixel_to_world(point, FRONT_X)
            front.append(front_point)
            back.append((WALL_X, front_point[1], front_point[2]))
            uv.append(
                (
                    (point[0] - x0 - 0.5) / max(1, x1 - x0 - 1),
                    (point[1] - y0 - 0.5) / max(1, y1 - y0 - 1),
                )
            )
        add_deck(mesh, front, back, hull, uv, art_key, edge_key)
    description = "Two separate source-contoured skateboard deck shells with individual sampled graphics and finite sidewalls; both backs contact the attached west wall"
    return mesh, description
