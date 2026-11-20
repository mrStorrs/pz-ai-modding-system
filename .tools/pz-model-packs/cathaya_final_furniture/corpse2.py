"""Anatomically separated impaled corpse volumes for Cathaya's corpse sprites."""

from collections import Counter, defaultdict

from PIL import Image, ImageChops, ImageDraw

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_26", "cathaya_furniture_03_27"}
PREFIX = "cathaya_corpse2_"
K = 78.383666
S_BASE = 0.0625
SIMPLIFY_TOLERANCE = 0.45

PARTS = [
    {
        "key": "stake",
        "polygon": [
            (10, 0),
            (31, 0),
            (36, 29),
            (34, 47),
            (34, 91),
            (36, 119),
            (40, 135),
            (17, 137),
            (20, 119),
            (22, 91),
            (20, 47),
            (18, 29),
        ],
        "front": 0.23125,
        "depth": 0.075,
        "profile": ((0.0, 1.0), (1.0, 1.0)),
        "supporting": True,
    },
    {
        "key": "coat_torso",
        "polygon": [
            (2, 31),
            (13, 31),
            (22, 34),
            (31, 30),
            (42, 30),
            (41, 32),
            (51, 37),
            (53, 49),
            (47, 56),
            (48, 69),
            (44, 79),
            (33, 85),
            (19, 83),
            (7, 78),
            (2, 67),
            (1, 52),
        ],
        "front": 0.20,
        "depth": 0.24,
    },
    {
        "key": "crossed_arm",
        "polygon": [
            (22, 49),
            (35, 48),
            (49, 50),
            (56, 50),
            (56, 62),
            (50, 68),
            (40, 70),
            (28, 66),
            (22, 60),
        ],
        "front": 0.24,
        "depth": 0.16,
    },
    {
        "key": "hanging_arm",
        "polygon": [
            (3, 52),
            (13, 53),
            (17, 60),
            (14, 72),
            (11, 84),
            (6, 84),
            (1, 77),
            (1, 64),
        ],
        "front": 0.22,
        "depth": 0.18,
    },
    {
        "key": "left_trouser_leg",
        "polygon": [
            (6, 77),
            (26, 79),
            (28, 91),
            (27, 104),
            (29, 116),
            (24, 125),
            (16, 127),
            (7, 122),
            (4, 113),
            (5, 98),
        ],
        "front": 0.17,
        "depth": 0.17,
    },
    {
        "key": "right_trouser_leg",
        "polygon": [
            (26, 78),
            (43, 80),
            (47, 92),
            (46, 103),
            (44, 116),
            (39, 126),
            (30, 124),
            (26, 114),
            (27, 101),
            (25, 90),
        ],
        "front": 0.17,
        "depth": 0.17,
    },
    {
        "key": "left_boot",
        "polygon": [
            (0, 110),
            (12, 113),
            (22, 119),
            (27, 126),
            (22, 135),
            (7, 135),
            (0, 128),
        ],
        "front": 0.20,
        "depth": 0.10625,
    },
    {
        "key": "right_boot",
        "polygon": [
            (29, 111),
            (40, 112),
            (50, 117),
            (54, 125),
            (47, 134),
            (32, 134),
            (29, 121),
        ],
        "front": 0.20,
        "depth": 0.10625,
    },
    {
        "key": "ground_blood",
        "polygon": [(0, 136), (56, 136), (56, 151), (0, 151)],
        "ground": True,
    },
]


def _cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _contours(image, ignore_holes=False):
    alpha = image.getchannel("A")
    edges = []
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) == 0:
                continue
            if y == 0 or alpha.getpixel((x, y - 1)) == 0:
                edges.append(((x, y), (x + 1, y)))
            if x == image.width - 1 or alpha.getpixel((x + 1, y)) == 0:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y == image.height - 1 or alpha.getpixel((x, y + 1)) == 0:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or alpha.getpixel((x - 1, y)) == 0:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for index, (start, _) in enumerate(edges):
        outgoing[start].append(index)
    unused = set(range(len(edges)))
    loops = []
    while unused:
        first = min(unused)
        start = edges[first][0]
        current = first
        polygon = []
        while current in unused:
            unused.remove(current)
            a, b = edges[current]
            polygon.append(a)
            if b == start:
                break
            candidates = [i for i in outgoing[b] if i in unused]
            if not candidates:
                raise ValueError("A part mask has an open boundary")
            direction = (b[0] - a[0], b[1] - a[1])
            turn_order = [
                (direction[1], -direction[0]),
                direction,
                (-direction[1], direction[0]),
                (-direction[0], -direction[1]),
            ]
            current = min(
                candidates,
                key=lambda i: turn_order.index(
                    (edges[i][1][0] - edges[i][0][0], edges[i][1][1] - edges[i][0][1])
                ),
            )
        area = (
            sum(
                polygon[i][0] * polygon[(i + 1) % len(polygon)][1]
                - polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
                for i in range(len(polygon))
            )
            / 2
        )
        loops.append((area, polygon))
    if any(area < 0 for area, _ in loops) and not ignore_holes:
        raise ValueError(
            "A source component contains a hole that needs explicit triangulation"
        )
    return [
        polygon
        for area, polygon in sorted(loops, key=lambda item: -abs(item[0]))
        if area > 0
    ]


def _distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if not length2:
        return ((point[0] - start[0]) ** 2 + (point[1] - start[1]) ** 2) ** 0.5
    t = max(
        0.0,
        min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2),
    )
    return (
        (point[0] - start[0] - t * dx) ** 2 + (point[1] - start[1] - t * dy) ** 2
    ) ** 0.5


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    distances = [
        _distance(points[i], points[0], points[-1]) for i in range(1, len(points) - 1)
    ]
    if not distances or max(distances) <= tolerance:
        return [points[0], points[-1]]
    index = distances.index(max(distances)) + 1
    return _rdp(points[: index + 1], tolerance)[:-1] + _rdp(points[index:], tolerance)


def _simplify_closed(points):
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
    result = (
        _rdp(first, SIMPLIFY_TOLERANCE)[:-1] + _rdp(second, SIMPLIFY_TOLERANCE)[:-1]
    )
    compact = []
    for p in result:
        if not compact or p != compact[-1]:
            compact.append(p)
    return compact


def _triangulate(polygon):
    ids = list(range(len(polygon)))
    area = sum(
        polygon[i][0] * polygon[(i + 1) % len(polygon)][1]
        - polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
        for i in range(len(polygon))
    )
    if area < 0:
        ids.reverse()
    triangles = []
    while len(ids) > 3:
        for k, b in enumerate(ids):
            a, c = ids[k - 1], ids[(k + 1) % len(ids)]
            if _cross2(polygon[a], polygon[b], polygon[c]) <= 1e-9:
                continue
            if any(
                _cross2(polygon[a], polygon[b], polygon[q]) >= -1e-9
                and _cross2(polygon[b], polygon[c], polygon[q]) >= -1e-9
                and _cross2(polygon[c], polygon[a], polygon[q]) >= -1e-9
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            triangles.append((a, b, c))
            del ids[k]
            break
        else:
            raise ValueError("Could not triangulate a part contour")
    triangles.append(tuple(ids))
    return triangles


def _region_image(image, polygon):
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    alpha = Image.new("L", image.size, 0)
    alpha.paste(image.getchannel("A"))
    alpha = ImageChops.multiply(alpha, mask)
    out = image.copy()
    out.putalpha(alpha)
    return out


def _source_world(pixel, values, depth_sum):
    u = values[4] + pixel[0]
    v = values[5] + pixel[1]
    difference = (u - 64) / 64
    x, y = (depth_sum + difference) / 2, (depth_sum - difference) / 2
    z = (224 + 32 * depth_sum - v) / K
    return x, y, z


def _floor_world(pixel, values, z):
    u = values[4] + pixel[0]
    v = values[5] + pixel[1]
    depth_sum = (v - 224 + K * z) / 32
    difference = (u - 64) / 64
    return (depth_sum + difference) / 2, (depth_sum - difference) / 2, z


def _uv(pixel, image):
    return pixel[0] / image.width, pixel[1] / image.height


def _cross3(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _solid_part(mesh, name, part, image, region, values, images):
    art_key = PREFIX + name + "_source"
    images.setdefault(art_key, image.copy())
    if part.get("ground"):
        bounds = region.getchannel("A").getbbox()
        if not bounds:
            return 0, 0
        decal_key = PREFIX + name + "_ground_blood"
        decal = image.crop(bounds)
        decal.putalpha(region.getchannel("A").crop(bounds))
        images.setdefault(decal_key, decal)
        x0, y0, x1, y1 = bounds
        pixels = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        points = [_floor_world(p, values, 0.002) for p in pixels]
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if _cross3(*points[:3])[2] < 0:
            pixels.reverse()
            points.reverse()
            uv.reverse()
        mesh.face(points, decal_key, uv)
        bottom = [(x, y, 0) for x, y, z in points]
        mesh.face(bottom[::-1], decal_key, uv[::-1])
        for i in range(4):
            j = (i + 1) % 4
            mesh.face(
                [bottom[i], bottom[j], points[j], points[i]],
                decal_key,
                [uv[i], uv[j], uv[j], uv[i]],
            )
        return 12, 1
    contours = _contours(region)
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(image.height)
        for x in range(image.width)
        if region.getpixel((x, y))[3]
    ]
    if not pixels:
        return 0, 0
    rear_color = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
    rear_key = PREFIX + name + "_" + part["key"] + "_rear"
    images.setdefault(
        rear_key,
        Image.new("RGBA", (8, 8), tuple(round(c * 0.70) for c in rear_color) + (255,)),
    )
    side_key = PREFIX + name + "_" + part["key"] + "_edge"
    border = [
        image.getpixel((x, y))[:3]
        for contour in contours
        for x, y in contour
        if x < image.width and y < image.height
    ]
    edge_color = tuple(sorted(p[i] for p in border)[len(border) // 2] for i in range(3))
    images.setdefault(side_key, Image.new("RGBA", (8, 8), tuple(edge_color) + (255,)))
    tri_count = 0
    for contour in contours:
        polygon = _simplify_closed(contour)
        if len(polygon) < 3:
            continue
        triangles = _triangulate(polygon)
        if part.get("ground"):
            front = [_floor_world(p, values, 0.002) for p in polygon]
            back = [_floor_world(p, values, 0.0) for p in polygon]
            side_steps = 1
        else:
            front_sum = part["front"]
            back_sum = front_sum - part["depth"]
            center = tuple(sum(p[i] for p in polygon) / len(polygon) for i in range(2))
            profile = part.get(
                "profile", ((0.0, 1.0), (0.18, 0.96), (0.55, 0.80), (1.0, 0.66))
            )
            rings = []
            for depth_fraction, radius_scale in profile:
                points = [
                    (
                        center[0] + (p[0] - center[0]) * radius_scale,
                        center[1] + (p[1] - center[1]) * radius_scale,
                    )
                    for p in polygon
                ]
                depth_sum = front_sum * (1 - depth_fraction) + back_sum * depth_fraction
                rings.append([_source_world(p, values, depth_sum) for p in points])
            front, back = rings[0], rings[-1]
            if min(point[2] for point in back) < -1e-5:
                raise ValueError(f"Part {part['key']} extends below the floor")
            side_steps = len(rings) - 1
        for a, b, c in triangles:
            if part.get("ground"):
                if _cross3(front[a], front[b], front[c])[2] < 0:
                    b, c = c, b
            mesh.face(
                [front[a], front[b], front[c]],
                art_key,
                [_uv(polygon[i], image) for i in (a, b, c)],
            )
            if not part.get("ground"):
                mesh.face([back[a], back[c], back[b]], rear_key)
            tri_count += 1 if part.get("ground") else 2
        for a, b in zip(range(len(polygon)), range(1, len(polygon) + 1)):
            if part.get("ground"):
                break
            j = b % len(polygon)
            for step in range(side_steps):
                qa, qb = rings[step][a], rings[step][j]
                ra, rb = rings[step + 1][a], rings[step + 1][j]
                mesh.face([qb, qa, ra, rb], side_key)
                tri_count += 2
        tri_count += max(0, len(contour) - len(polygon))
    return tri_count, len(contours)


def _build(name, values, image, images):
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(
            f"Unexpected source packing for {name}: {image.size}, {values}"
        )
    mirrored = name.endswith("_27")
    regions = [
        _region_image(
            image,
            [(image.width - x, y) for x, y in part["polygon"]]
            if mirrored
            else part["polygon"],
        )
        for part in PARTS
    ]
    alpha = image.getchannel("A")
    covered = Image.new("1", image.size, 0)
    for region in regions:
        for y in range(image.height):
            for x in range(image.width):
                if region.getpixel((x, y))[3]:
                    covered.putpixel((x, y), 1)
    missing = [
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) and not covered.getpixel((x, y))
    ]
    if missing:
        raise ValueError(
            f"Anatomical regions leave {len(missing)} visible source pixels uncovered; revise PARTS"
        )
    mesh = Mesh()
    evidence = Counter()
    for part, region in zip(PARTS, regions):
        if mirrored and part["key"] == "stake":
            part = {**part, "depth": 0.10625}
        triangles, components = _solid_part(
            mesh, name, part, image, region, values, images
        )
        evidence[part["key"]] = triangles
        if components == 0:
            raise ValueError(f"Empty physical part {part['key']}")
    color = PREFIX + name + "_stake_rear"
    lowest = min(
        (
            q
            for ps, key, _ in mesh.faces
            if not key.endswith("_ground_blood")
            for q in ps
        ),
        key=lambda q: q[2],
    )
    x, y, z = lowest
    mesh.frustum(x, y, 0, 0.035, 0.030, max(0.025, z + 0.016), color, 7)
    a, b = (0.021, 0.193, 1.605), (-0.041, 0.236, 1.611)
    if mirrored:
        a, b = (a[1], a[0], a[2]), (b[1], b[0], b[2])
    mesh.segment(a, b, 0.014, color, 6)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return mesh, evidence


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("GroupName") != "corpse"
        or props.get("CustomName") != "2"
        or props.get("Facing") not in {"S", "E"}
        or props.get("IsLow") != ""
    ):
        raise ValueError(f"Unexpected corpse metadata for {name}")
    mesh, evidence = _build(name, values, image, images)
    description = (
        "Impaled upright corpse with a continuous planted stake, distinct jacket torso, "
        "crossed and lowered arms, separated trouser legs, boots, and a grounded blood scar; "
        f"part triangles {dict(evidence)}"
    )
    return mesh, description
