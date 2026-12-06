"""Two-cell distressed white/red-print table with two transverse pedestal feet."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from mesh_clip import clean_polygon, clip_polygon

NAMES = {"shisan_bar_" + str(i) for i in range(100, 104)}
PREFIX = "bar_table2_"
GROUPS = {"S": (100, 101), "E": (102, 103)}
POSITIONS = {100: (0, 0), 101: (1, 0), 102: (0, 1), 103: (0, 0)}
BOUNDS = {
    "S": (-0.37811104875, 1.31720145125, -0.52654854875, 0.41876395125),
    "E": (-0.54998604875, 0.39532645125, -0.40936104875, 1.28595145125),
}
HEIGHT = 0.68
# The original sprite join follows a tile axis and bends at a vertical screen edge.
JOINS = {"S": (0.350, 0.1875), "E": (0.360, 0.21875)}


def outline(x0, x1, y0, y1, radius, steps=5):
    points = []
    for cx, cy, start in (
        (x1 - radius, y1 - radius, 0),
        (x0 + radius, y1 - radius, 90),
        (x0 + radius, y0 + radius, 180),
        (x1 - radius, y0 + radius, 270),
    ):
        for i in range(steps + 1):
            theta = math.radians(start + i * 90 / steps)
            points.append(
                (cx + radius * math.cos(theta), cy + radius * math.sin(theta))
            )
    return points


def top_texture(facing, name, values, image, images, source_art):
    names = ["shisan_bar_" + str(i) for i in GROUPS[facing]]
    complete = source_art is not None and all(n in source_art for n in names)
    entries = {n: source_art[n] for n in names} if complete else {name: (values, image)}
    key = PREFIX + ("top_" + facing if complete else name)
    if key in images:
        return key
    # Composite only source pixels; pale backing fills unseen antialias margins.
    width, height = 420, 400
    sxoff = 140
    source = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for n, (v, im) in entries.items():
        gx, gy = POSITIONS[int(n.rsplit("_", 1)[1])]
        source.alpha_composite(
            im, (sxoff + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
        )
    x0, x1, y0, y1 = BOUNDS[facing]
    texture = Image.new("RGBA", (128, 80), (221, 220, 209, 255))
    for v in range(texture.height):
        y = y0 + (y1 - y0) * v / (texture.height - 1)
        for u in range(texture.width):
            x = x0 + (x1 - x0) * u / (texture.width - 1)
            px, py = round(64 * (x - y) + 64 + sxoff), round(
                224 + 32 * (x + y) - 78.383666 * HEIGHT
            )
            color = source.getpixel((px, py))
            if color[3] > 0:
                a = color[3] / 255
                texture.putpixel(
                    (u, v),
                    tuple(
                        round(color[j] * a + (221, 220, 209)[j] * (1 - a))
                        for j in range(3)
                    )
                    + (255,),
                )
    images[key] = texture
    return key


def plate(m, cx, cy, key):
    ring = outline(cx - 0.056, cx + 0.056, cy - 0.195, cy + 0.195, 0.012, 2)
    m.face([(x, y, 0) for x, y in ring[::-1]], key)
    m.face([(x, y, 0.018) for x, y in ring], key)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face([(x, y, 0), (a, b, 0), (a, b, 0.018), (x, y, 0.018)], key)


def slab_section(mesh, facing, far):
    grid_limit, screen_limit = JOINS[facing]
    nx, ny = (1, 0) if facing == "S" else (0, 1)
    side = 1 if facing == "S" else -1
    result = Mesh()
    for points, key, uv in mesh.faces:
        polygon = list(zip(points, uv))
        # Apply both cuts to all regions so neighbouring polygons share their edges.
        for grid_side, screen_side in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            if (grid_side == screen_side == -1) != far:
                continue
            region = clip_polygon(
                polygon, grid_side * nx, grid_side * ny, grid_side * grid_limit
            )
            vertices = clean_polygon(clip_polygon(
                region, screen_side * side, -screen_side * side, screen_side * screen_limit
            ))
            if len(vertices) >= 3:
                result.face([p for p, _ in vertices], key, [t for _, t in vertices])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Printed table requires both complete source facings")
    facing = props["Facing"]
    top = top_texture(facing, name, values, image, images, source_art)
    edge = material(images, PREFIX + "dark_edge", (43, 37, 27))
    feet = material(images, PREFIX + "foot_plate", (105, 117, 135))
    post = material(images, PREFIX + "pedestal", (77, 77, 60))
    shine = material(images, PREFIX + "post_highlight", (131, 137, 120))
    m = Mesh()
    x0, x1, y0, y1 = BOUNDS[facing]
    rings = [
        outline(x0 + inset, x1 - inset, y0 + inset, y1 - inset, 0.040 - inset)
        for inset in (0.005, 0, 0, 0.003)
    ]
    levels = (0.625, 0.637, 0.675, HEIGHT)
    m.face([(x, y, levels[0]) for x, y in rings[0][::-1]], edge)
    for j in range(3):
        for i in range(len(rings[j])):
            k = (i + 1) % len(rings[j])
            a, b = rings[j][i], rings[j][k]
            c, d = rings[j + 1][k], rings[j + 1][i]
            m.face(
                [
                    (*a, levels[j]),
                    (*b, levels[j]),
                    (*c, levels[j + 1]),
                    (*d, levels[j + 1]),
                ],
                edge,
            )
    m.face(
        [(x, y, HEIGHT) for x, y in rings[-1]],
        top,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in rings[-1]],
    )
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    far = bool(gx or gy)
    slab = slab_section(m, facing, far)
    support = Mesh()
    cx = 0.915 if far else 0.101
    cy = -0.008
    plate(support, cx, cy, feet)
    support.box(cx - 0.023, cx + 0.023, cy - 0.023, cy + 0.023, 0.018, levels[0], post)
    for offset in (-1, -3):
        ps, _, uv = support.faces[offset]
        support.faces[offset] = (ps, shine, uv)
    if facing == "E":
        support = support.transformed(90, dx=-0.023)
    slab.add(support)
    for i, (ps, key, uv) in enumerate(slab.faces):
        if key != top:
            slab.faces[i] = (ps, key, [(0.5, 0.5)] * len(ps))
    return (
        slab.transformed(dx=-gx, dy=-gy),
        "Two-cell rounded distressed white/red handprint table with dark edge and two rectangular metal pedestals",
    )
