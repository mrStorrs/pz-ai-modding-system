"""Source-matched two-cell Stars office desk in S/E/W poses."""

from collections import deque
import hashlib
import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "stars_office_desk1_"
FACING_NAMES = {
    "S": ("shisan_rpd5_104", "shisan_rpd5_105"),
    "E": ("shisan_rpd5_106", "shisan_rpd5_107"),
    "W": ("shisan_rpd5_108", "shisan_rpd5_109"),
}
NAMES = {name for names in FACING_NAMES.values() for name in names}
SOURCE = {
    "shisan_rpd5_104": (
        (0, 243, 124, 147, 4, 103, 128, 256),
        "f7ced9778af9e18bad4c1072fb10cae6ed2c656bf996109d1c577ae0e7372273",
    ),
    "shisan_rpd5_105": (
        (387, 0, 122, 151, 6, 105, 128, 256),
        "0a3240ff8c6b636f4efb78b9fd96f97d97e2b5f2b83a7e086ee642f0752f33c6",
    ),
    "shisan_rpd5_106": (
        (126, 273, 121, 152, 0, 104, 128, 256),
        "bff73b2cc62f5e9f619725860709545fd0daa94dac4101a5dea585504302e848",
    ),
    "shisan_rpd5_107": (
        (130, 0, 127, 147, 1, 102, 128, 256),
        "386e2ec8547c851af2c5fd2c71021aefb72ab0693bd7888b0fdc8bbbf314c8ef",
    ),
    "shisan_rpd5_108": (
        (130, 149, 123, 122, 4, 134, 128, 256),
        "b5da232ea91bae1c2a0416f781daf75279da351332169c8ce9e8e5b365e5e34e",
    ),
    "shisan_rpd5_109": (
        (502, 188, 112, 127, 16, 129, 128, 256),
        "f3132df90575f8d53b89652abc4592bc3d1458d569bfe1bd72526fbba7d94ced",
    ),
}
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
CANVAS_X_OFFSET = 32


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = cross(a, b)
    length = math.sqrt(dot(n, n))
    if length < 1e-12:
        raise ValueError("degenerate source face")
    return tuple(v / length for v in n)


def rounded_rect(x0, x1, y0, y1, radius, steps=2):
    corners = (
        (x1 - radius, y0 + radius, -90),
        (x1 - radius, y1 - radius, 0),
        (x0 + radius, y1 - radius, 90),
        (x0 + radius, y0 + radius, 180),
    )
    return [
        (
            cx + radius * math.cos(math.radians(angle + j * 90 / steps)),
            cy + radius * math.sin(math.radians(angle + j * 90 / steps)),
        )
        for cx, cy, angle in corners
        for j in range(steps)
    ]


def prism(m, x0, x1, y0, y1, z0, z1, key="wood", bevel=0.0):
    if bevel <= 0:
        m.box(x0, x1, y0, y1, z0, z1, key)
        return
    outlines = [
        rounded_rect(x0 + bevel, x1 - bevel, y0 + bevel, y1 - bevel, bevel * 0.55),
        rounded_rect(x0, x1, y0, y1, bevel * 0.55),
        rounded_rect(x0, x1, y0, y1, bevel * 0.55),
        rounded_rect(x0 + bevel, x1 - bevel, y0 + bevel, y1 - bevel, bevel * 0.55),
    ]
    levels = (z0, z0 + bevel, z1 - bevel, z1)
    rings = [[(x, y, z) for x, y in outline] for z, outline in zip(levels, outlines)]
    m.face(list(reversed(rings[0])), key)
    m.face(rings[-1], key)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            m.face([lower[i], lower[j], upper[j], upper[i]], key)


def slanted_end_support(m):
    # The source has a broad cantilevered end panel whose foot angles inward.
    front = (
        (1.76, 0.08, 0),
        (1.76, 0.91, 0),
        (1.92, 0.965, 0.882),
        (1.92, 0.035, 0.882),
    )
    back = tuple((x - 0.075, y, z) for x, y, z in front)
    center = tuple(sum(p[i] for p in front + back) / 8 for i in range(3))

    def triangle(a, b, c):
        n = cross(
            tuple(b[i] - a[i] for i in range(3)), tuple(c[i] - a[i] for i in range(3))
        )
        mid = tuple((a[i] + b[i] + c[i]) / 3 for i in range(3))
        if dot(n, tuple(mid[i] - center[i] for i in range(3))) < 0:
            b, c = c, b
        m.face([a, b, c], "wood")

    quads = [front[::-1], back]
    quads.extend(
        [front[i], front[(i + 1) % 4], back[(i + 1) % 4], back[i]] for i in range(4)
    )
    for quad in quads:
        triangle(quad[0], quad[1], quad[2])
        triangle(quad[0], quad[2], quad[3])


def whole_geometry(facing):
    m = Mesh()

    # The slab and its rolled edge form a closed, beveled tabletop.
    prism(m, 0.0, 2.0, 0.0, 1.0, 0.87, 0.94, bevel=0.025)

    # Drawer pedestal, four seated drawer fronts and the opposite full-height end.
    prism(m, 0.08, 0.67, 0.04, 0.96, 0, 0.884)
    for i, (z0, z1) in enumerate(
        ((0.075, 0.255), (0.267, 0.447), (0.459, 0.639), (0.651, 0.831))
    ):
        prism(m, 0.105, 0.645, 0.958, 0.991, z0, z1, bevel=0.008)
        prism(
            m, 0.365, 0.435, 0.988, 1.006, (z0 + z1) / 2 - 0.006, (z0 + z1) / 2 + 0.006
        )
    slanted_end_support(m)

    # A rear modesty panel leaves a clear, open knee space at the working front.
    prism(m, 0.664, 1.91, 0.018, 0.065, 0.48, 0.883)
    prism(m, 0.66, 1.91, 0.07, 0.91, 0.801, 0.884)

    # The raised three-sided desk ledge is joined to the top slab and its ends.
    prism(m, 0.015, 1.985, 0.0, 0.055, 0.933, 1.52, bevel=0.012)
    prism(m, 0.0, 0.055, 0.04, 0.985, 0.931, 1.28, bevel=0.012)
    prism(m, 1.945, 2.0, 0.04, 0.985, 0.931, 1.28, bevel=0.012)
    prism(m, 0.05, 1.95, 0.048, 0.08, 1.48, 1.52)

    # Short front returns close the ledge beside the pedestal without blocking the knee opening.
    prism(m, 0.0, 0.06, 0.93, 1.0, 0.935, 1.12, bevel=0.01)
    prism(m, 1.94, 2.0, 0.93, 1.0, 0.935, 1.12, bevel=0.01)

    if facing == "E":
        return m.transformed(270, dy=2.0)
    if facing == "W":
        return m.transformed(90, dx=1.0)
    return m


def project(point, facing):
    x, y, z = point
    base = (64 if facing == "S" else 192) + CANVAS_X_OFFSET
    return base + 64 * (x - y), 224 + 32 * (x + y) - K * z


def source_canvas(source_art, facing):
    canvas = Image.new("RGBA", (384, 352))
    xbase = (0 if facing == "S" else 128) + CANVAS_X_OFFSET
    for name in FACING_NAMES[facing]:
        values, image = source_art[name]
        gx, gy = map(int, _props(name)["SpriteGridPos"].split(","))
        canvas.alpha_composite(
            image, (xbase + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return canvas


def _props(name):
    p = {
        "shisan_rpd5_104": {"SpriteGridPos": "0,0"},
        "shisan_rpd5_105": {"SpriteGridPos": "1,0"},
        "shisan_rpd5_106": {"SpriteGridPos": "0,1"},
        "shisan_rpd5_107": {"SpriteGridPos": "0,0"},
        "shisan_rpd5_108": {"SpriteGridPos": "0,1"},
        "shisan_rpd5_109": {"SpriteGridPos": "0,0"},
    }
    return p[name]


def raster(mesh, facing):
    width, height = 384, 352
    depth = [-1e9] * (width * height)
    labels = [""] * (width * height)
    shades = [1.0] * (width * height)
    for points, material, _ in mesh.faces:
        n = normal(points)
        if dot(n, CAMERA) <= 1e-9:
            continue
        shade = 0.65 + 0.35 * max(0.0, dot(n, LIGHT))
        tri_points = [points[0], points[1], points[2]]
        for fan in range(1, len(points) - 1):
            tri_points = [points[0], points[fan], points[fan + 1]]
            a, b, c = [project(p, facing) + (dot(p, CAMERA),) for p in tri_points]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, math.floor(min(ay, by, cy))),
                min(height, math.ceil(max(ay, by, cy)) + 1),
            ):
                for x in range(
                    max(0, math.floor(min(ax, bx, cx))),
                    min(width, math.ceil(max(ax, bx, cx)) + 1),
                ):
                    px, py = x + 0.5, y + 0.5
                    wa = ((by - cy) * (px - cx) + (cx - bx) * (py - cy)) / den
                    wb = ((cy - ay) * (px - cx) + (ax - cx) * (py - cy)) / den
                    wc = 1 - wa - wb
                    if min(wa, wb, wc) < -1e-9:
                        continue
                    zbuf = wa * az + wb * bz + wc * cz
                    index = y * width + x
                    if zbuf > depth[index]:
                        depth[index] = zbuf
                        labels[index] = material
                        shades[index] = shade
    return labels, shades


def texture_field(facing, whole, source_art, images):
    key = PREFIX + facing + "_wood"
    if key in images:
        return
    src = source_canvas(source_art, facing)
    labels, shades = raster(whole, facing)
    seeds = {}
    for index, label in enumerate(labels):
        if label != "wood":
            continue
        x, y = index % src.width, index // src.width
        rgba = src.getpixel((x, y))
        if rgba[3] < 128 or rgba[0] < 47:
            continue
        if rgba[0] <= rgba[1] * 1.08 or rgba[1] <= rgba[2] * 1.08:
            continue
        shade = shades[index]
        seeds[x, y] = tuple(min(255, round(c / shade)) for c in rgba[:3]) + (255,)
    if not seeds:
        raise ValueError(f"No source-matched wood samples for facing {facing}")
    points = [project(p, facing) for face, _, _ in whole.faces for p in face]
    rect = (
        max(0, math.floor(min(p[0] for p in points)) - 2),
        max(0, math.floor(min(p[1] for p in points)) - 2),
        min(src.width, math.ceil(max(p[0] for p in points)) + 3),
        min(src.height, math.ceil(max(p[1] for p in points)) + 3),
    )
    queue = deque(seeds)
    while queue:
        x, y = queue.popleft()
        color = seeds[x, y]
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                rect[0] <= q[0] < rect[2]
                and rect[1] <= q[1] < rect[3]
                and q not in seeds
            ):
                seeds[q] = color
                queue.append(q)
    field = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
    field.putdata(
        [seeds[x, y] for y in range(rect[1], rect[3]) for x in range(rect[0], rect[2])]
    )
    field.info.update(
        rect=rect,
        facing=facing,
        source_seed_count=len(seeds),
        kind="wood",
        source_visible=True,
    )
    images[key] = field
    size = (48, 32)
    base = tuple(
        sorted(p[channel] for p in seeds.values())[len(seeds) // 2]
        for channel in range(3)
    )
    grain = Image.new("RGBA", size)
    grain.putdata(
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
                                + 0.045 * math.sin(1.9 * y + 0.10 * x)
                                + 0.025 * math.sin(4.5 * y - 0.076 * x)
                            )
                        ),
                    ),
                )
                for c in base
            )
            + (255,)
            for y in range(size[1])
            for x in range(size[0])
        ]
    )
    images[key + "_reverse"] = grain


def paint(mesh, facing, images):
    out = Mesh()
    rect = images[PREFIX + facing + "_wood"].info["rect"]
    x0, y0, x1, y1 = rect
    for points, _, original_uv in mesh.faces:
        n = normal(points)
        if dot(n, CAMERA) <= 0.04:
            out.face(
                points,
                PREFIX + facing + "_wood_reverse",
                original_uv,
                [n] * len(points),
            )
            continue
        uv = [
            (
                (project(p, facing)[0] - x0 - 0.5) / max(1, x1 - x0 - 1),
                (project(p, facing)[1] - y0 - 0.5) / max(1, y1 - y0 - 1),
            )
            for p in points
        ]
        out.face(points, PREFIX + facing + "_wood", uv, [n] * len(points))
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected, digest = SOURCE[name]
    assert tuple(values) == expected
    assert hashlib.sha256(image.tobytes()).hexdigest() == digest
    assert props["CustomName"] == "Desk1" and props["GroupName"] == "Stars office"
    facing = props["Facing"]
    assert name in FACING_NAMES[facing]
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All original S/E/W desk source sprites are required")
    for source_name in NAMES:
        source_values, source_image = source_art[source_name]
        assert tuple(source_values) == SOURCE[source_name][0]
        assert (
            hashlib.sha256(source_image.tobytes()).hexdigest() == SOURCE[source_name][1]
        )
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = whole_geometry(facing)
    texture_field(facing, whole, source_art, images)
    painted = paint(whole, facing, images)
    cells = [(0, 0), (1, 0)] if facing == "S" else [(0, 0), (0, 1)]
    local = painted.transformed(dx=-gx, dy=-gy)
    section = partition(local, dict(props, _GridCells=cells))
    if section.triangles() > 5000:
        raise ValueError(f"Triangle limit exceeded: {name}: {section.triangles()}")
    return (
        section,
        "Two-cell Stars office desk with beveled wood top, raised three-sided privacy ledge, four-drawer pedestal, rear modesty panel and opposite floor support; empty desktop",
    )
