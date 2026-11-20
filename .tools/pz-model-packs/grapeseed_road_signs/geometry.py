"""Grapeseed wayfinding signs with separate printed plates and support posts."""

from collections import defaultdict
from statistics import median

from PIL import Image

from community_waterbeach_paintings import convex_hull, simplify_closed
from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "42Grapeseed"
PREFIX = "grapeseed_road_sign_"
DECO = "grapeseed_deco_01_"
PAPER = "location_gas_paperco_01_"
STREET = "misc_street_details_01_"
K = 78.383666
MULTI = (
    ((DECO + "17", DECO + "16"), True, "steel"),
    ((DECO + "19", DECO + "18"), True, "steel"),
    ((DECO + "25", DECO + "24"), True, "steel"),
    ((PAPER + "44", PAPER + "45"), False, "steel"),
    ((PAPER + "62", PAPER + "61"), True, "wood"),
)
STREET_CONFIG = {
    0: False,
    1: True,
    8: False,
    9: True,
    10: True,
    11: False,
    12: True,
    13: False,
    32: False,
    34: False,
    35: True,
    36: False,
    37: True,
    38: True,
    39: True,
}
PAIRS = {name: (group, west, key) for group, west, key in MULTI for name in group}
NAMES = (*PAIRS, *(STREET + str(i) for i in STREET_CONFIG))


def position(u, v, z=0):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def wall_point(u, v, west, depth):
    d = (u - 64) / 64
    x, y = (depth, depth - d) if west else (depth + d, depth)
    return x, y, (224 + 32 * (x + y) - v) / K


def source_pixels(values, image, du=0, dv=0):
    return {
        (x + values[4] + du, y + values[5] + dv)
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
    }


def sign_fields(media, west, diamond, advert):
    points = set()
    posts = []
    for i, (values, image) in enumerate(media):
        dx, dy = (-64 * i, 32 * i) if west else (64 * i, 32 * i)
        pixels = source_pixels(values, image, dx, dy)
        lowest = max(v for u, v in pixels)
        foot = [(u, v) for u, v in pixels if v >= lowest - 3]
        median_u = median(u for u, v in foot) + 0.5
        radius = max(
            0.016,
            min(
                0.071,
                (max(u for u, v in foot) - min(u for u, v in foot) + 1) / (128 * 1.25),
            ),
        )
        posts.append((median_u, lowest + 1, radius))
        if advert:
            bounds = sorted({u for u, v in pixels})
            posts = []
            for nearest in (bounds[0], bounds[-1]):
                cluster = [(u, v) for u, v in pixels if abs(u - nearest) < 9]
                lower = max(v for u, v in cluster)
                near = [u for u, v in cluster if v >= lower - 4]
                posts.append((median(near) + 0.5, lower + 1, 0.032))
        if diamond:
            foot_columns = {u for u, v in foot}
            wide = [v for u, v in pixels if min(abs(u - p) for p in foot_columns) > 2]
            bottom = max(wide) + 1
            pixels = {(u, v) for u, v in pixels if v <= bottom}
        points.update(pixels)
    return points, posts


def plate_outline(points):
    corners = [
        (u + du, v + dv)
        for u, v in points
        for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1))
    ]
    return simplify_closed(convex_hull(corners), 0.48)


def sign_plate(m, loop, west, plane, key):
    front = [wall_point(u, v, west, plane + 0.019) for u, v in loop]
    back = [wall_point(u, v, west, plane - 0.007) for u, v in loop]
    for cap, role in ((back[::-1], key), (front, "face")):
        center = tuple(sum(p[j] for p in cap) / len(cap) for j in range(3))
        for i, a in enumerate(cap):
            m.face([center, a, cap[(i + 1) % len(cap)]], PREFIX + role)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face([back[i], back[j], front[j]], PREFIX + key)
        m.face([back[i], front[j], front[i]], PREFIX + key)
    return loop


def rectangular_plates(points, west, separate):
    rows = defaultdict(set)
    slope = -0.5 if west else 0.5
    for u, v in points:
        rows[round(v - slope * u)].add(u)
    width = max(len(us) for us in rows.values())
    active = [
        h
        for h, us in sorted(rows.items())
        if len(us) >= max(6, width * (0.21 if separate else 0.42))
    ]
    spans = [[active[0]]]
    for value in active[1:]:
        if value > spans[-1][-1] + 2:
            spans.append([])
        spans[-1].append(value)
    spans = [span for span in spans if len(span) >= 5]
    if not separate:
        spans = [max(spans, key=len)]
    result = []
    for span in spans:
        lo, hi = span[0] - 0.38, span[-1] + 0.75
        left = min(u for row in span for u in rows[row])
        right = max(u for row in span for u in rows[row]) + 1
        result.append(
            [
                (u, h + slope * u)
                for u, h in ((left, lo), (right, lo), (right, hi), (left, hi))
            ]
        )
    return result


def post(m, x, y, tx, ty, height, r, role):
    key = PREFIX + role
    a = [(x + dx * r, y + dy * r, 0) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    b = [
        (tx + dx * r, ty + dy * r, height)
        for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    m.face(a[::-1], key)
    m.face(b, key)
    for i in range(4):
        j = (i + 1) % 4
        m.face([a[i], a[j], b[j], b[i]], key)


def solid_sign(media, west, post_material, split=False, diamond=False, advert=False):
    m = Mesh()
    points, feet = sign_fields(media, west, diamond, advert)
    foot_points = [position(u, v) for u, v, r in feet]
    depth_axis = 0 if west else 1
    plane = sum(p[depth_axis] for p in foot_points) / len(foot_points)
    if post_material == "wood":
        plates = [
            [
                (u, v - 0.5 * u)
                for u, v in ((left, top), (right, top), (right, bottom), (left, bottom))
            ]
            for left, right, top, bottom in (
                (-13, 116, 94.6, 183.6),
                (64.8, 115.3, 191.0, 224.6),
            )
        ]
    else:
        plates = (
            [plate_outline(points)]
            if diamond
            else rectangular_plates(points, west, split)
        )
    for loop in plates:
        sign_plate(m, loop, west, plane, post_material)
    for (u, v, r), (x, y, z) in zip(feet, foot_points):
        panel = min(
            plates, key=lambda loop: abs(u - sum(p[0] for p in loop) / len(loop))
        )
        divide = sum(point[1] for point in panel) / len(panel)
        if not diamond:
            slope = -0.5 if west else 0.5
            high = min(v - slope * u for u, v in panel)
            low = max(v - slope * u for u, v in panel)
            divide = high + (low - high) * 0.43 + slope * u
        if post_material == "wood":
            divide = min(v for a0, v in points if abs(a0 - u) < 4) + 0.5
        tx, ty, up = wall_point(u, divide, west, plane - 0.009)
        if post_material == "wood":
            radius = 0.099
            m.frustum(x, y, 0, radius, radius, 0.075, PREFIX + "wood", 12)
            m.segment((x, y, 0.052), (tx, ty, up), radius, PREFIX + "wood", 12)
        else:
            post(m, x, y, tx, ty, max(0.11, up), r * 0.82, post_material)
    if advert:
        a, b = foot_points
        m.segment((a[0], a[1], 0.193), (b[0], b[1], 0.193), 0.021, PREFIX + "steel", 5)
    return m


def artwork(media, west, gx, gy):
    view = Image.new("RGBA", (128, 256))
    for i, (values, image) in enumerate(media):
        x, y = (0, i) if west else (i, 0)
        x -= gx
        y -= gy
        view.alpha_composite(
            image, (values[4] + 64 * (x - y), values[5] + 32 * (x + y))
        )
    return view


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    if name in PAIRS:
        group, west, post = PAIRS[name]
    else:
        group, west, post = (name,), STREET_CONFIG[n], "steel"
    media = [source_art[sprite] for sprite in group]
    m = solid_sign(
        media,
        west,
        post,
        split=group[0] in (DECO + "17", PAPER + "62"),
        diamond=name.startswith(STREET) and n in (32, 34, 35, 39),
        advert=name == STREET + "38",
    )
    if len(group) > 1:
        cells = tuple((0, i) if west else (i, 0) for i in range(len(group)))
        gx, gy = cells[group.index(name)]
        m = partition(
            m.transformed(dx=-gx, dy=-gy),
            {**props, "SpriteGridPos": f"{gx},{gy}", "_GridCells": cells},
        )
        image = artwork(media, west, gx, gy)
        values = (0, 0, 128, 256, 0, 0, 128, 256)
    for role, rgb in (
        ("steel", (115, 116, 110)),
        ("wood", (123, 96, 71)),
        ("face", (139, 140, 132)),
    ):
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    paint_observed_faces(m, name, values, image, images)
    return (
        m,
        "Source-printed road sign plates with thickness, grounded rails, and physical support",
    )
