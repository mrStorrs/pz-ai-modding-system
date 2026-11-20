"""Finite, articulated wall-hung corpse geometry with source-mapped original finishes."""

from collections import Counter, defaultdict
import math

from PIL import Image, ImageChops, ImageDraw

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_28", "cathaya_furniture_03_29"}
PREFIX = "cathaya_corpse3_"
K = 78.383666
# Source-photo regions are deliberately independent finite shells. They meet at shoulders,
# wrists, hips, knees, ankles and the cut-off hanging cord, instead of forming one image slab.
PARTS = [
    (
        "cord",
        [
            (17, 0),
            (32, 0),
            (38, 18),
            (39, 36),
            (30, 42),
            (25, 47),
            (20, 42),
            (23, 31),
            (22, 16),
        ],
        0.035,
    ),
    (
        "head",
        [
            (18, 34),
            (28, 33),
            (38, 35),
            (50, 38),
            (53, 45),
            (53, 53),
            (48, 61),
            (38, 63),
            (28, 62),
            (18, 59),
            (8, 56),
            (6, 50),
            (8, 44),
        ],
        0.17,
    ),
    (
        "jacket",
        [
            (5, 54),
            (15, 54),
            (23, 57),
            (31, 57),
            (40, 56),
            (48, 60),
            (52, 66),
            (51, 76),
            (47, 83),
            (40, 88),
            (31, 90),
            (22, 88),
            (13, 86),
            (5, 83),
            (1, 77),
            (1, 67),
        ],
        0.16,
    ),
    (
        "left_sleeve",
        [
            (7, 61),
            (14, 60),
            (19, 67),
            (18, 78),
            (17, 89),
            (15, 99),
            (12, 105),
            (7, 105),
            (3, 101),
            (0, 94),
            (0, 82),
            (2, 71),
        ],
        0.09,
    ),
    (
        "left_hand",
        [(3, 94), (10, 94), (15, 99), (14, 106), (10, 109), (4, 106), (0, 102)],
        0.06,
    ),
    (
        "right_sleeve",
        [
            (38, 60),
            (46, 60),
            (51, 65),
            (53, 76),
            (53, 87),
            (52, 98),
            (48, 102),
            (43, 99),
            (41, 90),
            (39, 81),
            (37, 72),
        ],
        0.09,
    ),
    (
        "right_hand",
        [(43, 94), (50, 93), (53, 98), (53, 105), (48, 109), (43, 106), (40, 100)],
        0.06,
    ),
    (
        "pelvis",
        [
            (14, 80),
            (24, 78),
            (35, 79),
            (43, 84),
            (42, 94),
            (37, 100),
            (29, 102),
            (20, 99),
            (13, 92),
        ],
        0.13,
    ),
    (
        "left_trouser",
        [
            (13, 89),
            (25, 91),
            (29, 99),
            (28, 108),
            (24, 117),
            (20, 125),
            (13, 136),
            (10, 145),
            (4, 145),
            (2, 139),
            (2, 130),
            (4, 120),
            (6, 110),
            (8, 101),
            (10, 95),
        ],
        0.085,
    ),
    (
        "right_trouser",
        [
            (27, 90),
            (37, 91),
            (42, 97),
            (42, 107),
            (40, 118),
            (39, 129),
            (39, 138),
            (36, 146),
            (31, 149),
            (25, 146),
            (20, 139),
            (20, 130),
            (21, 121),
            (23, 112),
            (25, 103),
        ],
        0.095,
    ),
    (
        "left_boot",
        [
            (0, 132),
            (17, 132),
            (25, 140),
            (30, 153),
            (27, 162),
            (2, 162),
            (0, 158),
            (0, 150),
        ],
        0.10,
    ),
    (
        "right_boot",
        [
            (26, 138),
            (35, 136),
            (47, 139),
            (51, 146),
            (51, 154),
            (49, 158),
            (29, 155),
            (25, 148),
        ],
        0.105,
    ),
]


def _area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(p, a, b, c):
    x = _cross(a, b, p)
    y = _cross(b, c, p)
    z = _cross(c, a, p)
    return (x >= -1e-8 and y >= -1e-8 and z >= -1e-8) or (
        x <= 1e-8 and y <= 1e-8 and z <= 1e-8
    )


def _triangulate(poly):
    ids = list(range(len(poly)))
    if _area(poly) < 0:
        ids.reverse()
    out = []
    while len(ids) > 3:
        found = False
        for k, b in enumerate(ids):
            a, c = ids[k - 1], ids[(k + 1) % len(ids)]
            if _cross(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(
                _inside(poly[q], poly[a], poly[b], poly[c])
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            del ids[k]
            found = True
            break
        if not found:
            raise ValueError("Anatomical silhouette is not a simple polygon")
    out.append(tuple(ids))
    return out


def _distance(point, start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    den = dx * dx + dy * dy
    t = (
        0
        if den == 0
        else max(
            0, min(1, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / den)
        )
    )
    return math.hypot(point[0] - start[0] - t * dx, point[1] - start[1] - t * dy)


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    k = max(
        range(1, len(points) - 1),
        key=lambda i: _distance(points[i], points[0], points[-1]),
    )
    if _distance(points[k], points[0], points[-1]) <= tolerance:
        return [points[0], points[-1]]
    return _rdp(points[: k + 1], tolerance)[:-1] + _rdp(points[k:], tolerance)


def _simplify_closed(points, tolerance=0.48):
    i = max(
        range(len(points)),
        key=lambda j: (points[j][0] - points[0][0]) ** 2
        + (points[j][1] - points[0][1]) ** 2,
    )
    j = max(
        range(len(points)),
        key=lambda k: (points[k][0] - points[i][0]) ** 2
        + (points[k][1] - points[i][1]) ** 2,
    )
    first = points[i : j + 1] if i < j else points[i:] + points[: j + 1]
    second = points[j:] + points[: i + 1] if i < j else points[j : i + 1]
    out = _rdp(first, tolerance)[:-1] + _rdp(second, tolerance)[:-1]
    compact = []
    for p in out:
        if not compact or p != compact[-1]:
            compact.append(p)
    return compact


def _world(px, py, values, facing, wall_depth):
    # Wall-normal thickness keeps the hanging body plane parallel to its declared attachment.
    u = values[4] + px
    v = values[5] + py
    diff = (u - 64) / 64
    if facing == "E":
        x = -0.5 + wall_depth
        y = x - diff
    else:
        y = -0.5 + wall_depth
        x = y + diff
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(px, py, image):
    # Atlas.uv adds the half-texel offset; local UV therefore names the source pixel center.
    return (
        max(0, min(1, px / max(1, image.width - 1))),
        max(0, min(1, py / max(1, image.height - 1))),
    )


def _sample_color(image, mask):
    colors = []
    alpha = mask
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) > 20:
                colors.append(image.getpixel((x, y))[:3])
    if not colors:
        return (80, 80, 80)
    return tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))


def _part_mask(image, polygon, mirrored):
    if mirrored:
        polygon = [(image.width - x, y) for x, y in polygon]
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    return ImageChops.multiply(image.getchannel("A"), mask), polygon


def _cap_norm(points, desired):
    a, b, c = points[:3]
    n = (
        (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
        (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
        (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
    )
    return sum(n[i] * desired[i] for i in range(3))


def _contours(mask):
    a = mask.load()
    w, h = mask.size
    edges = []
    for y in range(h):
        for x in range(w):
            if a[x, y] < 16:
                continue
            if y == 0 or a[x, y - 1] < 16:
                edges.append(((x, y), (x + 1, y)))
            if x == w - 1 or a[x + 1, y] < 16:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or a[x, y + 1] < 16:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or a[x - 1, y] < 16:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for i, (p, _) in enumerate(edges):
        outgoing[p].append(i)
    unused = set(range(len(edges)))
    loops = []
    while unused:
        first = min(unused)
        start = edges[first][0]
        current = first
        poly = []
        while current in unused:
            unused.remove(current)
            a0, b0 = edges[current]
            poly.append(a0)
            if b0 == start:
                break
            candidates = [i for i in outgoing[b0] if i in unused]
            if not candidates:
                raise ValueError("Open source contour")
            d = (b0[0] - a0[0], b0[1] - a0[1])
            order = [(d[1], -d[0]), d, (-d[1], d[0]), (-d[0], -d[1])]
            current = min(
                candidates,
                key=lambda i: order.index(
                    (edges[i][1][0] - edges[i][0][0], edges[i][1][1] - edges[i][0][1])
                ),
            )
        if len(poly) >= 3:
            loops.append((_area(poly), poly))
    return [poly for area, poly in sorted(loops, key=lambda r: -abs(r[0])) if area > 0]


def _closed_part(mesh, name, sprite, source, values, mask, front_depth, facing, images):
    contours = _contours(mask)
    if not contours:
        return 0
    art_key = PREFIX + sprite + "_source"
    images.setdefault(art_key, source.convert("RGBA").copy())
    rgb = _sample_color(source, mask)
    images.setdefault(
        PREFIX + sprite + "_" + name + "_rear",
        Image.new("RGBA", (8, 8), tuple(round(c * 0.54) for c in rgb) + (255,)),
    )
    images.setdefault(
        PREFIX + sprite + "_" + name + "_edge",
        Image.new("RGBA", (8, 8), tuple(round(c * 0.78) for c in rgb) + (255,)),
    )
    rear = PREFIX + sprite + "_" + name + "_rear"
    edge = PREFIX + sprite + "_" + name + "_edge"
    count = 0
    for poly in contours:
        poly = _simplify_closed(poly)
        if len(poly) < 3:
            continue
        if _area(poly) < 0:
            poly = list(reversed(poly))
        tris = _triangulate(poly)
        cx = sum(x for x, y in poly) / len(poly)
        cy = sum(y for x, y in poly) / len(poly)
        front = [_world(x, y, values, facing, front_depth) for x, y in poly]
        mid = [
            _world(
                cx + (x - cx) * 0.965,
                cy + (y - cy) * 0.965,
                values,
                facing,
                front_depth * 0.55,
            )
            for x, y in poly
        ]
        back = [
            _world(cx + (x - cx) * 0.86, cy + (y - cy) * 0.86, values, facing, 0.0)
            for x, y in poly
        ]
        uvs = [_uv(x - 0.5, y - 0.5, source) for x, y in poly]
        for tri in tris:
            mesh.face([front[i] for i in tri], art_key, [uvs[i] for i in tri])
            mesh.face([back[i] for i in reversed(tri)], rear)
            count += 2
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            mesh.face([front[j], front[i], mid[i], mid[j]], edge)
            mesh.face([mid[j], mid[i], back[i], back[j]], edge)
            count += 4
    return count


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_28") else "S"
    attachment = "attachedE" if facing == "E" else "attachedS"
    if image.size != (values[2], values[3]) or tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Source dimensions changed for {name}: {image.size} {values}")
    if (
        props.get("GroupName") != "corpse"
        or props.get("CustomName") != "3"
        or props.get("Facing") != facing
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected source metadata for {name}: {props}")
    mirrored = facing == "S"
    mesh = Mesh()
    counts = Counter()
    all_mask = Image.new("L", image.size, 0)
    for key, poly, depth in PARTS:
        mask, p = _part_mask(image, poly, mirrored)
        if mask.getbbox() is None:
            continue
        all_mask = ImageChops.lighter(all_mask, mask)
        counts[key] = _closed_part(
            mesh, key, name, image, values, mask, depth, facing, images
        )
    missing = ImageChops.subtract(image.getchannel("A"), all_mask)
    if missing.getbbox():
        # Fail loudly: each source-visible pixel belongs to a modeled physical component.
        raise ValueError(
            f"Unmodeled source pixels remain for {name}: {missing.getbbox()}"
        )
    # The crop terminates the visible cord at its upper boundary. Its wall-plane endpoint is
    # the only support inference; the original art contains no readable screw/hook silhouette.
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return (
        mesh,
        f"Hanging corpse with separate source-shaped rope/noose, bowed head, jacket body and sleeves, hands, split trousers and boots; wall-facing {facing}; {mesh.triangles()} triangles; part triangles {dict(counts)}",
    )
