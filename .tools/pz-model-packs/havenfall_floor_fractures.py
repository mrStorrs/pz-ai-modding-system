"""Build the source-shaped HavenFall animal-hole/crater tile."""

from collections import deque
from hashlib import sha256

from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_floor_fractures"
OWNER = "HavenFall"
AUDITED = {
    "HavenFall-Storage-02_100": (
        (213, 489, 95, 51, 19, 196, 128, 256),
        {
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "rabbit",
            "GroupName": "ESHF_hole",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "PickUpWeight": "20",
            "container": "crate",
        },
    ),
    "HavenFall-Storage-02_88": (
        (213, 542, 95, 51, 19, 196, 128, 256),
        {
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "sheep",
            "GroupName": "ESHF_hole",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "PickUpWeight": "20",
            "container": "crate",
        },
    ),
    "HavenFall-Storage-02_90": (
        (97, 665, 95, 51, 19, 196, 128, 256),
        {
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "monkey",
            "GroupName": "ESHF_hole",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "PickUpWeight": "20",
            "container": "crate",
        },
    ),
    "HavenFall-Storage-02_96": (
        (196, 612, 95, 51, 19, 196, 128, 256),
        {
            "ContainerCapacity": "100",
            "ContainerPosition": "Low",
            "CustomName": "blackcat",
            "GroupName": "ESHF_hole",
            "IsLow": "",
            "IsMoveAble": "",
            "IsStackable": "",
            "PickUpWeight": "20",
            "container": "crate",
        },
    ),
}
NAMES = tuple(AUDITED)
SOURCE_HASH = "9a69ca70286dedfc442d220cd2dc4c2ba7c3377405b457b5d4fc8e1c9b4a35a7"
SOURCE_KEY = PREFIX + "_fracture"
BASE_KEY = PREFIX + "_underside"
WALL_KEY = PREFIX + "_cutwall"
BASE_Z = 0.0
PIT_Z = 0.0015
RIM_Z = 0.005


def _solid(rgb):
    return Image.new("RGBA", (4, 4), tuple(rgb) + (255,))


def _source_texture(image):
    padded = Image.new("RGBA", (image.width + 2, image.height + 2))
    padded.paste(image, (1, 1))
    padded.paste(image.crop((0, 0, image.width, 1)).resize((image.width, 1)), (1, 0))
    padded.paste(
        image.crop((0, image.height - 1, image.width, image.height)).resize(
            (image.width, 1)
        ),
        (1, image.height + 1),
    )
    padded.paste(image.crop((0, 0, 1, image.height)).resize((1, image.height)), (0, 1))
    padded.paste(
        image.crop((image.width - 1, 0, image.width, image.height)).resize(
            (1, image.height)
        ),
        (image.width + 1, 1),
    )
    for xy, src in (
        ((0, 0), (0, 0)),
        ((image.width + 1, 0), (image.width - 1, 0)),
        ((0, image.height + 1), (0, image.height - 1)),
        ((image.width + 1, image.height + 1), (image.width - 1, image.height - 1)),
    ):
        padded.putpixel(xy, image.getpixel(src))
    return padded


def _largest_black_component(image):
    black = [
        [
            image.getpixel((x, y))[3] >= 200 and max(image.getpixel((x, y))[:3]) <= 8
            for x in range(image.width)
        ]
        for y in range(image.height)
    ]
    seen = set()
    largest = set()
    for y, row in enumerate(black):
        for x, present in enumerate(row):
            if not present or (x, y) in seen:
                continue
            component = set()
            queue = deque([(x, y)])
            seen.add((x, y))
            while queue:
                px, py = queue.popleft()
                component.add((px, py))
                for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    if (
                        0 <= nx < image.width
                        and 0 <= ny < image.height
                        and black[ny][nx]
                        and (nx, ny) not in seen
                    ):
                        seen.add((nx, ny))
                        queue.append((nx, ny))
            if len(component) > len(largest):
                largest = component
    return largest


def _separate_diagonal_touches(image, mask):
    removed = []
    while True:
        overlap = None
        for y in range(image.height - 1):
            for x in range(image.width - 1):
                a, b = mask[y][x], mask[y][x + 1]
                c, d = mask[y + 1][x], mask[y + 1][x + 1]
                if a and d and not b and not c:
                    candidates = ((x, y), (x + 1, y + 1))
                elif b and c and not a and not d:
                    candidates = ((x + 1, y), (x, y + 1))
                else:
                    continue
                pa, pb = (image.getpixel(p)[3] for p in candidates)
                overlap = candidates[0] if pa <= pb else candidates[1]
                break
            if overlap is not None:
                break
        if overlap is None:
            break
        mask[overlap[1]][overlap[0]] = False
        removed.append((overlap[0], overlap[1], image.getpixel(overlap)[3]))
    return removed


def _rectangles(mask):
    open_rects = {}
    result = []
    width = len(mask[0])
    for y, row in enumerate(mask + [[False] * width]):
        spans = []
        x = 0
        while x < width:
            if not row[x]:
                x += 1
                continue
            x0 = x
            while x < width and row[x]:
                x += 1
            spans.append((x0, x))
        current = set(spans)
        for span, y0 in list(open_rects.items()):
            if span not in current:
                result.append((span[0], y0, span[1], y))
                del open_rects[span]
        for span in current:
            open_rects.setdefault(span, y)
    return result


def _uv_edge(x, y, width, height):
    return ((x + 0.5) / (width + 1), (y + 0.5) / (height + 1))


def _point(x, y, z, offset_x, offset_y):
    sx = offset_x + x
    sy = offset_y + y
    dx, dy = sx - 64, sy - 224 + 0.23
    return (dx / 128 + dy / 64, dy / 64 - dx / 128, z)


def _triangulate_convex(points):
    # Preserve collinear edge splits so adjacent rectangles share whole edges.
    # Using only perimeter vertices saves four triangles per rectangular prism.
    remaining = list(range(len(points)))
    triangles = []

    def turn(a, b, c):
        x, y = points[a]
        bx, by = points[b]
        cx, cy = points[c]
        return (bx - x) * (cy - y) - (by - y) * (cx - x)

    while len(remaining) > 3:
        for i, b in enumerate(remaining):
            a, c = remaining[i - 1], remaining[(i + 1) % len(remaining)]
            if turn(a, b, c) <= 0:
                continue
            rest = remaining[:i] + remaining[i + 1 :]
            first, second = rest[:2]
            if not any(turn(first, second, c) for c in rest[2:]):
                continue
            triangles.append((a, b, c))
            remaining = rest
            break
        else:
            raise ValueError(f"Non-convex or degenerate fracture perimeter: {points}")
    triangles.append(tuple(remaining))
    return triangles


def _rect_boundary(rect, corners):
    x0, y0, x1, y1 = rect
    top = sorted((x, y0) for x, y in corners if y == y0 and x0 <= x <= x1)
    right = sorted(
        ((x1, y) for x, y in corners if x == x1 and y0 <= y <= y1), key=lambda p: p[1]
    )
    bottom = sorted(
        ((x, y1) for x, y in corners if y == y1 and x0 <= x <= x1), reverse=True
    )
    left = sorted(
        ((x0, y) for x, y in corners if x == x0 and y0 <= y <= y1),
        key=lambda p: p[1],
        reverse=True,
    )
    points = []
    for edge in (top, right, bottom, left):
        points.extend(edge[:-1])
    return points


def _edge_outside(rect, a, b):
    x0, y0, x1, y1 = rect
    if a[1] == b[1] == y0:
        return (-1 / 64, -1 / 64)
    if a[0] == b[0] == x1:
        return (1 / 128, -1 / 128)
    if a[1] == b[1] == y1:
        return (1 / 64, 1 / 64)
    if a[0] == b[0] == x0:
        return (-1 / 128, 1 / 128)
    raise ValueError("Unexpected rectangle boundary segment")


def _cell_neighbor(a, b, rect):
    x0, y0, x1, y1 = rect
    mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
    if my == y0:
        return int(mx), y0 - 1
    if mx == x1:
        return x1, int(my)
    if my == y1:
        return int(mx), y1
    if mx == x0:
        return x0 - 1, int(my)
    raise ValueError("Unexpected rectangle boundary midpoint")


def _face_quad_oriented(mesh, points, material, outside):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if normal[0] * outside[0] + normal[1] * outside[1] < 0:
        points = list(reversed(points))
    mesh.face(points, material, [(0.5, 0.5)] * len(points))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in AUDITED:
        return None
    packed, expected = AUDITED[name]
    props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if props != expected:
        raise ValueError(f"Audited HavenFall fracture props changed: {name}")
    if not source_art or name not in source_art:
        raise ValueError(f"Exact fracture artwork is required: {name}")
    for rect, crop in ((values, image), source_art[name]):
        if (
            tuple(rect) != packed
            or crop.mode != "RGBA"
            or crop.size != packed[2:4]
            or sha256(crop.tobytes()).hexdigest() != SOURCE_HASH
        ):
            raise ValueError(f"Audited HavenFall fracture artwork changed: {name}")
    width, height = image.size
    images[SOURCE_KEY] = _source_texture(image)
    images[BASE_KEY] = _solid((34, 33, 32))
    images[WALL_KEY] = _solid((27, 26, 25))
    mesh = Mesh()
    core = _largest_black_component(image)
    mask = [
        [image.getpixel((x, y))[3] > 0 for x in range(width)] for y in range(height)
    ]
    removed_diagonal_pixels = _separate_diagonal_touches(image, mask)
    core = {(x, y) for x, y in core if mask[y][x]}
    elevated = [
        [mask[y][x] and (x, y) not in core for x in range(width)] for y in range(height)
    ]
    core_mask = [
        [mask[y][x] and (x, y) in core for x in range(width)] for y in range(height)
    ]
    rects = _rectangles(elevated) + _rectangles(core_mask)
    corners = {(x, y) for x0, y0, x1, y1 in rects for x in (x0, x1) for y in (y0, y1)}
    zmap = [[None for _ in range(width)] for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if elevated[y][x]:
                zmap[y][x] = RIM_Z
            elif core_mask[y][x]:
                zmap[y][x] = PIT_Z

    offset_x, offset_y = values[4], values[5]
    for rect in rects:
        x0, y0, x1, y1 = rect
        is_core = core_mask[y0][x0]
        z = PIT_Z if is_core else RIM_Z
        boundary = _rect_boundary(rect, corners)
        top = [_point(*p, z, offset_x, offset_y) for p in boundary]
        underside = [_point(*p, BASE_Z, offset_x, offset_y) for p in boundary]
        uv = [_uv_edge(*p, width, height) for p in boundary]
        for face in _triangulate_convex(boundary):
            mesh.face([top[i] for i in face], SOURCE_KEY, [uv[i] for i in face])
            mesh.face(
                [underside[i] for i in reversed(face)], BASE_KEY, [(0.5, 0.5)] * 3
            )

        for i, a in enumerate(boundary):
            b = boundary[(i + 1) % len(boundary)]
            nx, ny = _cell_neighbor(a, b, rect)
            neighbor_z = zmap[ny][nx] if 0 <= nx < width and 0 <= ny < height else None
            if neighbor_z is not None and neighbor_z >= z:
                continue
            low_z = BASE_Z if neighbor_z is None else neighbor_z
            outside2 = _edge_outside(rect, a, b)
            points = [
                _point(*a, low_z, offset_x, offset_y),
                _point(*b, low_z, offset_x, offset_y),
                _point(*b, z, offset_x, offset_y),
                _point(*a, z, offset_x, offset_y),
            ]
            _face_quad_oriented(mesh, points, WALL_KEY, outside2)

    return mesh, (
        "Closed finite source-mask shell: visible fracture pixels are "
        "represented by source-textured surface geometry, with a lower opaque black "
        "core floor, shallow inward step, exterior cut walls, and a grounded underside."
        f" Removed faint lower-alpha diagonal-touch pixels: {removed_diagonal_pixels}."
    )
