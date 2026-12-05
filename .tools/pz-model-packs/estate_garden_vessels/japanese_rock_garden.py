"""Finite, source-fitted rock and pebble assemblies for Estate 39 Ro-JRG."""

import math
from collections import defaultdict, deque

from PIL import Image, ImageDraw

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_garden02_{i}" for i in range(22))
ROUNDED_NAMES = {
    f"robin_garden02_{i}" for i in (2, 3, 6, 7, 9, 11, 13, 15, 16, 17, 18, 19, 20, 21)
}
CAMERA_K = 78.383666
PIXEL_HEIGHT = CAMERA_K
ALPHA_THRESHOLD = 96
MIN_COMPONENT_PIXELS = 12
RAY = (1 / math.sqrt(2 + (64 / CAMERA_K) ** 2),) * 2 + (
    64 / CAMERA_K / math.sqrt(2 + (64 / CAMERA_K) ** 2),
)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _scale(a, s):
    return tuple(x * s for x in a)


def _mask(image):
    alpha = image.getchannel("A")
    return [
        [alpha.getpixel((x, y)) >= ALPHA_THRESHOLD for x in range(image.width)]
        for y in range(image.height)
    ]


def _bridge_diagonals(mask, image):
    alpha = image.getchannel("A")
    h, w = len(mask), len(mask[0])
    while True:
        additions = set()
        for y in range(h - 1):
            for x in range(w - 1):
                nw, ne, sw, se = (
                    mask[y][x],
                    mask[y][x + 1],
                    mask[y + 1][x],
                    mask[y + 1][x + 1],
                )
                if nw and se and not ne and not sw:
                    options = ((x + 1, y), (x, y + 1))
                elif ne and sw and not nw and not se:
                    options = ((x, y), (x + 1, y + 1))
                else:
                    continue
                additions.add(
                    max(options, key=lambda p: (alpha.getpixel(p), -p[1], -p[0]))
                )
        if not additions:
            return mask
        for x, y in additions:
            mask[y][x] = True


def _components(mask):
    h, w = len(mask), len(mask[0])
    seen = [[False] * w for _ in range(h)]
    result = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            points = [(x, y)]
            seen[y][x] = True
            for px, py in points:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + dx, py + dy
                    if (
                        0 <= nx < w
                        and 0 <= ny < h
                        and mask[ny][nx]
                        and not seen[ny][nx]
                    ):
                        seen[ny][nx] = True
                        points.append((nx, ny))
            if len(points) >= MIN_COMPONENT_PIXELS:
                result.append(points)
    return sorted(
        result, key=lambda ps: (-len(ps), min(p[1] for p in ps), min(p[0] for p in ps))
    )


def _outward_normals(mesh, smooth_material):
    faces = []
    for points, material, uvs in mesh.faces:
        a, b, c = points[:3]
        n = _cross(_sub(b, a), _sub(c, a))
        length = math.sqrt(_dot(n, n))
        if length <= 1e-10:
            continue
        n = _scale(n, 1.0 / length)
        faces.append((points, material, uvs))
    mesh.faces = faces
    mesh.face_normals = {}
    mesh.smooth({smooth_material})
    for i, (points, material, _) in enumerate(mesh.faces):
        a, b, c = points[:3]
        normal = _cross(_sub(b, a), _sub(c, a))
        length = math.sqrt(_dot(normal, normal))
        flat = _scale(normal, 1 / length)
        current = mesh.face_normals.get(i)
        if current is None or any(_dot(flat, n) <= 1e-7 for n in current):
            mesh.face_normals[i] = [flat] * len(points)


def _component_record(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bbox = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    width, height_px = bbox[2] - bbox[0], bbox[3] - bbox[1]
    inferred = max(0.035, (height_px - width * 0.46) / PIXEL_HEIGHT)
    inferred = min(inferred, 1.15)
    return {
        "points": points,
        "bbox": bbox,
        "height": inferred,
    }


def _rear_finish(name, index, image, comp, images, veined):
    colors = sorted((image.getpixel(p)[:3] for p in comp["points"]), key=sum)
    highlight = colors[len(colors) * 93 // 100]
    colors = colors[len(colors) // 7 : len(colors) * 6 // 7]
    key = f"jrg_{name}_{index}_stone"
    texture = Image.new("RGBA", (32, 32) if veined else (16, 16))
    cells = ((4, 3), (15, 6), (25, 1), (9, 15), (22, 15), (2, 23), (15, 28), (27, 26))
    for y in range(texture.height):
        for x in range(texture.width):
            mottling = (
                0.55
                + 0.20 * math.sin(x * 0.26 + y * 0.49)
                + 0.14 * math.sin(x * 1.7 - y * 0.83)
            )
            sample = colors[int(mottling * len(colors))]
            if veined:
                distances = sorted(
                    math.hypot(min(abs(x - u), 32 - abs(x - u)), y - v)
                    for u, v in cells
                )
                line = distances[1] - distances[0]
                if line < 1.2:
                    blend = (1 - line / 1.2) * 0.68
                    sample = tuple(
                        round(a + (b - a) * blend) for a, b in zip(sample, highlight)
                    )
            texture.putpixel((x, y), (*sample, 255))
    images[key] = texture
    return key


def _paint_field(image, comp, key, images):
    left, top, right, bottom = comp["bbox"]
    padded = Image.new("RGBA", (right - left, bottom - top))
    grow = deque()
    for x, y in comp["points"]:
        point = (x - left, y - top)
        padded.putpixel(point, (*image.getpixel((x, y))[:3], 255))
        grow.append(point)
    while grow:
        x, y = grow.popleft()
        color = padded.getpixel((x, y))
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            a, b = x + dx, y + dy
            if (
                0 <= a < padded.width
                and 0 <= b < padded.height
                and not padded.getpixel((a, b))[3]
            ):
                padded.putpixel((a, b), color)
                grow.append((a, b))
    images[key] = padded


def _rounded_pebble(mesh, comp, image, values, front_key, images, name, index):
    left, top, right, bottom = comp["bbox"]
    width, height = right - left, bottom - top
    if min(width, height) < 2:
        return
    if name == "robin_garden02_4" and index >= 2:
        image = image.copy()
        pale = [image.getpixel(pt) for pt in comp["points"] if min(image.getpixel(pt)[:3]) > 145]
        if pale:
            replacement = sorted(pale,key=sum)[len(pale)//2]
            for pt in comp["points"]:
                if min(image.getpixel(pt)[:3]) < 120:
                    image.putpixel(pt,replacement)
    aspect = height / width
    pixels = comp["points"]
    # Keep the crown aligned with the upper source outline on tall stones.
    high_band = [x for x, y in pixels if y < top + height * 0.24]
    shift = ((sum(high_band) / len(high_band) - left) / width - 0.5) * 1.32
    peak = max(0.19, min(0.68, 0.61 - aspect * 0.31))
    boulder = name not in ROUNDED_NAMES and width >= 14
    count = 12 if boulder else 10
    rings = []
    shoulder = 0.61 if aspect > 1.25 else 0.86
    profile = ((0.0, 0.87), (0.22, 1.0), (0.72, shoulder), (1.0, peak))
    if name.endswith("_0") and boulder:
        profile = ((0.0, 0.79), (0.24, 0.99), (0.88, 0.93), (1.0, 0.73))
    if boulder and index == 0:
        if name.endswith("_1"):
            profile = ((0,0.83),(0.20,1.0),(0.57,0.82),(0.84,0.56),(1.0,0.29))
        elif name.endswith("_8"):
            profile = ((0,0.94),(0.18,1.0),(0.49,0.84),(0.79,0.50),(1.0,0.20))
        elif name.endswith("_5"):
            profile = ((0,0.81),(0.22,1.0),(0.66,0.89),(0.91,0.62),(1,0.35))
        elif name.endswith("_12"):
            profile = ((0,0.84),(0.24,1.0),(0.67,0.78),(0.91,0.56),(1,0.30))
        elif name.endswith("_10"):
            profile = ((0,0.86),(0.22,1.0),(0.58,0.74),(0.84,0.46),(1.0,0.19))
    for tier, (z, radius) in enumerate(
        profile
        if boulder
        else (
            (0.0, 0.72),
            (0.28, 1.0),
            (0.75, 0.63 if aspect > 1.25 else 0.81),
            (1.0, peak),
        )
    ):
        level = []
        for i in range(count):
            theta = i * math.tau / count + 0.13
            edge = radius * (1.0 + math.sin(i * 7.7 + index * 1.4) * 0.08)
            lift = (
                0
                if tier == 0
                else math.sin(i * 3.1 + index * 1.9) * min(z * 0.18, 0.105)
            )
            if boulder and index == 0 and name in {"robin_garden02_1","robin_garden02_8","robin_garden02_10"} and z == 1:
                lift = 0.017*math.cos(theta-0.55)
            level.append(
                (
                    edge * math.cos(theta) + z * shift,
                    edge * math.sin(theta) * 0.85 - z * shift,
                    z + lift,
                )
            )
        rings.append(level)

    def project(point):
        x, y, z = point
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_K * z

    flat = [p for ring in rings for p in ring]
    projected = [project(p) for p in flat]
    lo, hi = min(p[0] for p in projected), max(p[0] for p in projected)
    radius_scale = width / (hi - lo)
    dx = (
        (left + right) / 2 + values[4] - (64 + ((lo + hi) / 2 - 64) * radius_scale)
    ) / 128

    def fit_vertical(scale):
        return [
            224 + 32 * radius_scale * (x + y) - CAMERA_K * z * scale for x, y, z in flat
        ]

    low, high = min(0.023, comp["height"]), max(0.1, height / CAMERA_K * 1.6)
    for _ in range(20):
        mid = (low + high) / 2
        view = fit_vertical(mid)
        if max(view) - min(view) < height:
            low = mid
        else:
            high = mid
    zscale = high
    if name in ROUNDED_NAMES:
        zscale = min(high, max(0.025, width*0.64/CAMERA_K))
    dy = (bottom + values[5] - max(fit_vertical(zscale))) / 64
    rings = [
        [
            (x * radius_scale + dx + dy, y * radius_scale - dx + dy, z * zscale)
            for x, y, z in ring
        ]
        for ring in rings
    ]
    if boulder:
        # Nudge the physical crown and shoulders along the image horizontal.
        rows = defaultdict(list)
        for u, v in pixels:
            rows[v].append(u)
        row_bounds = {v: (min(xs), max(xs) + 1) for v, xs in rows.items()}
        fitted = []
        for ring in rings:
            level = []
            for x, y, z in ring:
                u, v = project((x, y, z))
                row = max(top, min(bottom - 1, int(v - values[5])))
                if row not in row_bounds:
                    row = min(row_bounds, key=lambda r: abs(row - r))
                lo, hi = row_bounds[row]
                u -= values[4]
                outside = min(max(u, lo), hi) - u
                du = outside * 0.68 / 128
                level.append((x + du, y - du, z))
            fitted.append(level)
        rings = fitted
    variant = int(name.rsplit("_", 1)[1])
    veined = boulder and (
        index == 0 and variant in {0, 1, 8, 10} or index == 1 and variant == 4
    )
    stone = _rear_finish(name, index, image, comp, images, veined)
    vertex_uv = {
        point: (i / count, level / (len(rings) - 1))
        for level, ring in enumerate(rings)
        for i, point in enumerate(ring)
    }

    front = f"{front_key}_{index}"
    _paint_field(image, comp, front, images)

    def visible_uv(point):
        u, v = project(point)
        return (
            min(1, max(0, (u - values[4] - left - 0.5) / (width - 1))),
            min(1, max(0, (v - values[5] - top - 0.5) / (height - 1))),
        )

    def facet(points, use_source=True):
        orientation = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
        if use_source and variant in (1,4,5,8,10,12,14) and boulder:
            cx = sum(p[0] for p in rings[0])/count
            cy = sum(p[1] for p in rings[0])/count
            # Project the source onto the nearest of four upright planes.
            axes = ((1,1),(-1,1),(-1,-1),(1,-1))
            direction = max(range(4),key=lambda k: orientation[0]*axes[k][0]+orientation[1]*axes[k][1])
            if orientation[2] > 1.3*math.hypot(*orientation[:2]):
                direction = 0
            mapped = []
            for x,y,z in points:
                dx,dy = x-cx,y-cy
                for turn in range(direction):
                    dx,dy = dy,-dx
                mapped.append(visible_uv((cx+dx,cy+dy,z)))
            if variant in (4,5,8,10,12,14):
                atlas_key = f"{front}_facet_{len(mesh.faces)}"
                field = images[front]
                texture = Image.new("RGBA",(24,24))
                cx = sum(v[0] for v in rings[0])/count
                cy = sum(v[1] for v in rings[0])/count
                for py in range(24):
                    for px in range(24):
                        b,c = px/23, py/23
                        if b+c>1:
                            b,c = b/(b+c),c/(b+c)
                        pos = tuple((1-b-c)*u+b*v+c*w for u,v,w in zip(*points))
                        dx,dy = pos[0]-cx,pos[1]-cy
                        weights = [max(0,dx*a+dy*d)**3 for a,d in axes]
                        weights[0] += 0.001*radius_scale**3
                        total = sum(weights)
                        colors = []
                        for k in range(4):
                            u,v = visible_uv((cx+dx,cy+dy,pos[2]))
                            colors.append(field.getpixel((round(u*(width-1)),round(v*(height-1)))))
                            dx,dy = dy,-dx
                        texture.putpixel((px,py),tuple(round(sum(w*color[ch] for w,color in zip(weights,colors))/total) for ch in range(3))+(255,))
                images[atlas_key] = texture
                mesh.face(points,atlas_key,[(0,0),(1,0),(0,1)])
            else:
                mesh.face(points,front,mapped)
        elif use_source and name == "robin_garden02_0" and boulder:
            cx = sum(p[0] for p in rings[0])/count
            cy = sum(p[1] for p in rings[0])/count
            mapped = []
            for x,y,z in points:
                depth = (x-cx+y-cy)/2
                side = (x-cx-y+cy)/2
                mapped.append(visible_uv((cx+abs(depth)+side,cy+abs(depth)-side,z)))
            mesh.face(points,front,mapped)
        elif use_source and _dot(orientation, RAY) > (
            0.24 * math.sqrt(_dot(orientation, orientation)) if boulder else 0
        ):
            mesh.face(points, front, [visible_uv(p) for p in points])
        else:
            if veined and all(p in vertex_uv for p in points):
                uv = [vertex_uv[p] for p in points]
                if max(u for u, _ in uv) - min(u for u, _ in uv) > 0.5:
                    uv = [(1 if u == 0 else u, v) for u, v in uv]
                mesh.face(points, stone, uv)
            elif boulder:
                axis = max(range(3), key=lambda i: abs(orientation[i]))
                u, v = (i for i in range(3) if i != axis)
                scale = max(width / 90.5, comp["height"], 0.02)
                reference = rings[0][0]
                uv = [
                    (
                        max(0, min(1, 0.5 + (p[u] - reference[u]) / (scale * 2))),
                        max(0, min(1, 0.5 + (p[v] - reference[v]) / (scale * 2))),
                    )
                    for p in points
                ]
                mesh.face(points, stone, uv)
            elif name in ROUNDED_NAMES and use_source:
                cx = sum(p[0] for p in rings[0])/count
                cy = sum(p[1] for p in rings[0])/count
                mapped = [visible_uv((2*cx-x,2*cy-y,z)) for x,y,z in points]
                mesh.face(points,front,mapped)
            else:
                mesh.face(points, stone)

    foot = tuple(sum(p[axis] for p in rings[0]) / count for axis in range(3))
    cover = tuple(sum(p[axis] for p in rings[-1]) / count for axis in range(3))
    rounded = name in ROUNDED_NAMES
    if rounded:
        facet(rings[0][::-1], False)
    for i in range(count):
        j = (i + 1) % count
        if not rounded:
            facet([rings[0][j], rings[0][i], foot], False)
        facet([rings[-1][i], rings[-1][j], cover])
        for lower, upper in zip(rings, rings[1:]):
            facet([lower[i], lower[j], upper[j]])
            facet([lower[i], upper[j], upper[i]])


# At these boundaries touching rocks share alpha pixels in the source tile.
BOULDER_MASKS = {
    0: (
        ((10, 0), (90, 0), (90, 37), (77, 40), (58, 50), (26, 50), (17, 39), (10, 36)),
    ),
    1: (
        ((15, 0), (87, 0), (83, 79), (67, 86), (66, 94), (43, 91), (34, 81), (18, 81)),
    ),
    4: (
        ((0, 97), (28, 97), (42, 102), (43, 125), (0, 129)),
        (
            (14, 74),
            (82, 74),
            (81, 109),
            (66, 108),
            (42, 117),
            (41, 103),
            (28, 97),
            (14, 99),
        ),
    ),
    5: (
        ((25, 0), (94, 0), (94, 38), (63, 40), (53, 34), (39, 34), (34, 32), (25, 34)),
    ),
    8: (
        (
            (26, 0),
            (92, 0),
            (95, 55),
            (77, 61),
            (79, 66),
            (58, 67),
            (48, 59),
            (27, 60),
            (19, 52),
            (26, 41),
        ),
    ),
    10: (
        (
            (11, 0),
            (78, 0),
            (78, 64),
            (64, 69),
            (61, 82),
            (44, 85),
            (39, 89),
            (22, 87),
            (12, 83),
            (11, 73),
        ),
    ),
    12: (
        (
            (20, 0),
            (72, 0),
            (69, 12),
            (63, 23),
            (54, 25),
            (46, 19),
            (35, 19),
            (27, 23),
            (22, 19),
        ),
    ),
    14: (((13, 0), (31, 0), (31, 16), (13, 14)),),
}

PEBBLE_CENTERS = {
    0: ((3, 40), (11, 41)),
    1: ((21, 82), (32, 87), (56, 95), (69, 87), (77, 93), (84, 84), (92, 88), (99, 85)),
    4: ((60, 115), (51, 120), (71, 108)),
    5: ((27, 47), (34, 42), (37, 36), (42, 48), (49, 39), (56, 40)),
    8: (
        (26, 36),
        (18, 45),
        (11, 49),
        (22, 51),
        (25, 63),
        (32, 67),
        (41, 69),
        (52, 66),
        (80, 62),
        (87, 57),
    ),
    10: (
        (18, 86),
        (36, 91),
        (45, 89),
        (57, 83),
        (53, 93),
        (66, 82),
        (71, 72),
        (64, 72),
    ),
    12: (
        (17, 28),
        (24, 22),
        (30, 29),
        (38, 31),
        (42, 24),
        (49, 30),
        (55, 26),
        (63, 17),
        (70, 18),
        (76, 21),
        (83, 23),
        (89, 29),
    ),
    14: ((5, 10), (11, 9)),
}


def _separate_stones(mask, image, variant):
    outlines = BOULDER_MASKS.get(variant)
    if not outlines:
        return _components(mask)
    stones = []
    for polygon in outlines:
        region = Image.new("1", image.size)
        ImageDraw.Draw(region).polygon(polygon, fill=1)
        pixels = [
            (x, y)
            for y, row in enumerate(mask)
            for x, value in enumerate(row)
            if value and region.getpixel((x, y))
        ]
        if pixels:
            stones.append(pixels)
            for x, y in pixels:
                mask[y][x] = False
    for component in _components(mask):
        centers = [
            p
            for p in PEBBLE_CENTERS[variant]
            if min(math.dist(p, pixel) for pixel in component) < 3.2
        ]
        if len(centers) < 2:
            stones.append(component)
            continue
        groups = defaultdict(list)
        for pixel in component:
            nearest = min(centers, key=lambda p: math.dist(p, pixel))
            groups[nearest].append(pixel)
        stones.extend(
            pixels for pixels in groups.values() if len(pixels) >= MIN_COMPONENT_PIXELS
        )
    return stones


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mask = _mask(image)
    _bridge_diagonals(mask, image)
    variant = int(name.rsplit("_", 1)[1])
    point_sets = _separate_stones(mask, image, variant)
    if not point_sets:
        raise ValueError(f"No physical stone or pebble components in {name}")
    # Overlapping silhouettes are separated using the centers and extents visible in the source crop.
    clusters = {
        9: {(1,3): ((28,13,15,10),(9,20,9,5),(21,24,6,4)),
            (60,20): ((65,24,5,5),(70,29,4,2)),
            (34,23): ((37,25,3,2),(42,27,3,2))},
        11: {(38,2): ((40,4,3,2),(49,6,7,4))},
        14: {(61,20): ((64,25,4,3),(69,22,4,3))},
        15: {(1,16): ((7,25,7,4),(17,19,7,4)),
             (31,38): ((35,41,5,4),(45,41,4,3),(47,46,4,3))},
        17: {(0,7): ((6,12,6,5),(11,16,2.5,2))},
        18: {(36,15): ((43,22,8,5),(56,20,7,5),(51,27,6,4)),
             (26,4): ((30,7,4,3),(37,10,7,4))},
        21: {(21,34): ((24,36,4,2.5),(30,37,4,3))},
    }.get(variant,{})
    if clusters:
        separate = []
        for points in point_sets:
            box = _component_record(points)["bbox"]
            seeds = clusters.get(box[:2])
            if not seeds:
                separate.append(points)
                continue
            groups = defaultdict(list)
            for x,y in points:
                seed = min(seeds,key=lambda s: ((x-s[0])/s[2])**2+((y-s[1])/s[3])**2)
                groups[seed].append((x,y))
            separate.extend(groups.values())
        point_sets = separate
    if variant == 6:
        stones = []
        for points in point_sets:
            groups = defaultdict(list)
            for x,y in points:
                if x >= 32:
                    group = "cream" if x <= 42 and y >= 29+(x-37)*0.22 else "large"
                elif x < 28 and y >= 7:
                    if y <= 12 and x >= 19:
                        group = "back"
                    elif y >= 19 and x >= 19:
                        group = "right"
                    elif y >= 21 and x < 19:
                        group = "left"
                    else:
                        group = "tan"
                else:
                    group = "single"
                groups[group].append((x,y))
            stones.extend(part for part in groups.values() if len(part)>=MIN_COMPONENT_PIXELS)
        point_sets = stones
    if variant == 10:
        separate = [point_sets[0]]
        for points in point_sets[1:]:
            left, top, right, bottom = _component_record(points)["bbox"]
            if bottom-top > 5*(right-left):
                point_sets[0].extend(points)
            else:
                separate.append(points)
        point_sets = separate
    components = [_component_record(points) for points in point_sets]
    front_key = f"jrg_{name}_source_front"
    mesh = Mesh()
    component_ranges = []
    for index, comp in enumerate(components):
        start = len(mesh.faces)
        _rounded_pebble(mesh, comp, image, values, front_key, images, name, index)
        component_ranges.append((start, len(mesh.faces)))
    _outward_normals(mesh, front_key)
    mesh.component_ranges = component_ranges
    # All shell pieces use outward geometric faces; color-mapped front normals remain geometric.
    kind = "pebble" if name in ROUNDED_NAMES else "stone"
    description = f"{len(components)} individually grounded {kind} volumes with fitted source-facing colors and rounded, mottled backs"
    return mesh, description
