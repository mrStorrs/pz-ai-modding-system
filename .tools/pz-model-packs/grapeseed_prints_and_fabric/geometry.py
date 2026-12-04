"""Grapeseed wall art, folded cloth, books, and floor textiles in source positions."""

import math

from PIL import Image

from community_waterbeach_paintings import convex_hull, simplify_closed
from havenfall_storage01_furniture.paint import paint_observed_faces
from nearest_pixels import nearest_pixels
from mesh_clip import partition
from model_geometry import Mesh
from . import dog_sign, royale_menu

OWNER = "42Grapeseed"
PREFIX = "grapeseed_printed_objects_"
WALL = "grapeseed_wall_art_01_"
CHEESE = "location_restaurant_cheese_01_"
GARDEN = "location_garden_goods_02_"
STREET = "misc_street_details_01_"
FRAMES = tuple(
    tuple(WALL + str(i) for i in group) for group in ((1, 0), (2, 3), (5, 4), (6, 7))
)
FLAGS = tuple(
    tuple(WALL + str(i) for i in group)
    for group in (
        (8,),
        (9,),
        (10, 11),
        (13, 12),
        (16, 17),
        (19, 18),
        (20, 21),
        (23, 22),
        (24, 25),
        (27, 26),
    )
)
PANELS = tuple(
    (name,)
    for name in (
        *(WALL + str(i) for i in (30, 31, 33, 34, 35, 36)),
        *(CHEESE + str(i) for i in range(24, 28)),
        *(GARDEN + str(i) for i in range(60, 64)),
        STREET + "14",
        STREET + "15",
    )
) + ((CHEESE + "34", CHEESE + "33", CHEESE + "32"),)
BOOKS = (WALL + "14", WALL + "15", WALL + "32")
RUGS = tuple(CHEESE + str(i) for i in range(16, 24))
GROUPS = {name: group for group in (*FRAMES, *FLAGS, *PANELS) for name in group}
NAMES = (*GROUPS, *BOOKS, *RUGS)
K = 78.383666
PALETTE = {
    "frame": (91, 62, 45),
    "painting": (108, 94, 77),
    "paper": (144, 135, 109),
    "cloth": (112, 104, 91),
    "page": (198, 188, 168),
    "cover": (74, 88, 98),
    "nameplate": (135, 129, 117),
    "rug": (141, 71, 64),
}


def wall_point(u, v, west, depth):
    d = (u - 64) / 64
    x, y = (depth, depth - d) if west else (depth + d, depth)
    return x, y, (224 + 32 * (x + y) - v) / K


def floor_point(u, v, z):
    a, b = (u - 64) / 64, (v - 224 + K * z) / 32
    return (a + b) / 2, (b - a) / 2, z


def outline(canvas, left):
    bounds = canvas.getbbox()
    a = canvas.getchannel("A")
    pixels = [
        (x - left + dx, y + dy)
        for y in range(bounds[1], bounds[3])
        for x in range(bounds[0], bounds[2])
        if a.getpixel((x, y)) >= 128
        for dx, dy in ((0, 0), (1, 0), (1, 1), (0, 1))
    ]
    return simplify_closed(convex_hull(pixels), 0.47)


def rim(m, a, b, role):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face([a[i], a[j], b[j]], PREFIX + role)
        m.face([a[i], b[j], b[i]], PREFIX + role)


def cap(m, row, role):
    center = tuple(sum(p[i] for p in row) / len(row) for i in range(3))
    for j, p in enumerate(row):
        m.face([center, p, row[(j + 1) % len(row)]], PREFIX + role)


def wall_art(canvas, left, west, kind):
    m = Mesh()
    loop = outline(canvas, left)
    if kind == "frame":
        left_u, right_u = min(u for u, v in loop), max(u for u, v in loop)
        slope = -0.5 if west else 0.5
        high = min(v - slope * u for u, v in loop)
        low = max(v - slope * u for u, v in loop)

        def rect(inset, depth):
            u0, u1 = left_u + inset, right_u - inset
            v0, v1 = high + inset, low - inset
            return [
                wall_point(u, v + slope * u, west, depth)
                for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
            ]

        a, b, c, d = (
            rect(i, z)
            for i, z in ((0, -0.50), (0, -0.458), (4.0, -0.458), (4.0, -0.475))
        )
        cap(m, a[::-1], "frame")
        rim(m, a, b, "frame")
        rim(m, b, c, "frame")
        rim(m, c, d, "frame")
        cap(m, d, "painting")
    elif kind == "flag":
        flag(m, canvas, left, west)
    else:
        a = [wall_point(u, v, west, -0.50) for u, v in loop]
        b = [wall_point(u, v, west, -0.487) for u, v in loop]
        cap(m, a[::-1], "paper")
        rim(m, a, b, "paper")
        cap(m, b, "paper")
    return m


def flag(m, canvas, left, west):
    alpha = canvas.getchannel("A")
    x0, _, x1, _ = alpha.point(lambda value: 255 if value >= 128 else 0).getbbox()
    rows = []
    for j in range(6):
        x = x0 + (x1 - x0) * j / 5
        probe = min(x1 - 2, max(x0 + 1, round(x)))
        col = [y for y in range(canvas.height) if alpha.getpixel((probe, y)) >= 128]
        if not col:
            col = [
                y for y in range(canvas.height) if alpha.getpixel((probe - 1, y)) >= 128
            ]
        if not col:
            raise ValueError("Missing cloth source column")
        high, low = min(col), max(col) + 1
        rows.append((x - left, high, low))
    back, front = [], []
    for j, (u, a, b) in enumerate(rows):
        base, top = [], []
        for t in (0, 0.085, 1):
            v = a + (b - a) * t
            wave = 0 if t <= 0.085 else 0.043 * (0.57 + 0.43 * math.cos(j * 1.97)) * t
            base.append(wall_point(u, v, west, -0.50 + wave))
            top.append(wall_point(u, v, west, -0.492 + wave))
        back.append(base)
        front.append(top)
    for i in range(len(rows) - 1):
        for j in range(2):
            a = [back[i][j], back[i + 1][j], back[i + 1][j + 1], back[i][j + 1]]
            b = [front[i][j], front[i + 1][j], front[i + 1][j + 1], front[i][j + 1]]
            m.face(a[::-1][:3], PREFIX + "cloth_reverse")
            m.face([a[3], a[1], a[0]], PREFIX + "cloth_reverse")
            m.face(b[:3], PREFIX + "cloth")
            m.face([b[0], b[2], b[3]], PREFIX + "cloth")
    ix = (
        [(i, 0) for i in range(len(rows))]
        + [(len(rows) - 1, j) for j in (1, 2)]
        + [(i, 2) for i in reversed(range(len(rows) - 1))]
        + [(0, 1)]
    )
    rim(m, [back[i][j] for i, j in ix], [front[i][j] for i, j in ix], "cloth")


def layer(source_art, group, west, gx=0, gy=0, wide=False):
    offset = 64 * (len(group) - 1) if wide and west else 0
    image = Image.new(
        "RGBA",
        (
            128 + 64 * (len(group) - 1) if wide else 128,
            256 + 32 * (len(group) - 1) if wide else 256,
        ),
    )
    for i, name in enumerate(group):
        values, original = source_art[name]
        x, y = (0, i) if west else (i, 0)
        x -= gx
        y -= gy
        image.alpha_composite(
            original, (offset + values[4] + 64 * (x - y), values[5] + 32 * (x + y))
        )
    return image, offset


def bound_book(name, values, image, images):
    thick = name == WALL + "15"
    height_px = 7 if thick else 2
    left = (0, 9)
    far = (18, 0)
    near = (26, 22)
    right = (44, 13)
    z = 0.87 + height_px / K
    top = [
        floor_point(u + values[4], v + values[5], z)
        for u, v in (left, near, right, far)
    ]
    bottom = [(x, y, 0.87) for x, y, _ in top]
    key = PREFIX + name
    # Keep the cover lettering on its native pixel grid, including the 2 px paperback edge.
    pixels = image.load()
    w, h = image.size
    seeds = [(x, y) for y in range(h) for x in range(w) if pixels[x, y][3] >= 128]
    field = Image.new("RGBA", (w, h))
    field.putdata([pixels[x, y][:3] + (255,) for x, y in nearest_pixels(seeds, w, h)])
    images[key] = field

    def uv(points):
        return [
            (max(0, min(1, (u - 0.5) / (w - 1))), max(0, min(1, (v - 0.5) / (h - 1))))
            for u, v in points
        ]

    mesh = Mesh()
    loop = [left, near, right, far]
    mesh.face(top[::-1], key, uv(loop[::-1]))
    mesh.face(bottom, key, uv([(1, 10), (3, 11), (3, 12), (1, 11)]))
    mesh.face(
        [top[0], top[1], bottom[1], bottom[0]],
        key,
        uv(
            [left, near, (near[0], near[1] + height_px), (left[0], left[1] + height_px)]
        ),
    )
    # The sloping source edge alternates paper and binding within one pixel.
    # Sample vertically inside it to keep the cover lips parallel to the pages.
    page_rows = (
        [pixels[1, 10]] + [pixels[27, y] for y in range(22, 28)] + [pixels[1, 16]]
        if thick
        else [pixels[26, 21], pixels[27, 22], pixels[27, 22], pixels[26, 23]]
    )
    pages = Image.new("RGBA", (1, len(page_rows)))
    pages.putdata([color[:3] + (255,) for color in page_rows])
    images[key + "_pages"] = pages
    for i in range(1, 4):
        j = (i + 1) % 4
        mesh.face(
            [top[i], top[j], bottom[j], bottom[i]],
            key + "_pages",
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return mesh, "Hardback with source cover, printed spine, and exposed paper edges"


def flat_object(name, values, image, role):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    loop = outline(canvas, 0)
    low, high = (0, 0.007) if role == "rug" else (0.87, 0.920)
    m = Mesh()
    if name == WALL + "32":
        u0, u1 = min(u for u, v in loop), max(u for u, v in loop)
        v0 = min(v - 0.5 * (u - 64) for u, v in loop)
        v1 = max(v - 0.5 * (u - 64) for u, v in loop)
        y = (K * 0.87 - 224 + v1) / 64
        plane = [
            wall_point(u, v + 0.5 * (u - 64), False, y)
            for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
        ]
        back = [(x, yp - 0.043, z) for x, yp, z in plane]
        cap(m, back[::-1], "nameplate")
        rim(m, back, plane, "frame")
        cap(m, plane, "nameplate")
        return m
    a = [floor_point(u, v, high) for u, v in loop]
    b = [(x, y, low) for x, y, z in a]
    cap(m, b[::-1], role)
    rim(m, b, a, role)
    cap(m, a, role)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    for role, rgb in PALETTE.items():
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if name in (GARDEN + "62", GARDEN + "63"):
        return dog_sign.make(name, values, image, images, wall_point)
    if name in (GARDEN + "60", GARDEN + "61"):
        west = "attachedW" in props
        slope = -0.5 if west else 0.5
        left, top = (1, 14.75) if west else (0, 0.75)
        width, height = 28, 14
        paint = Image.new("RGBA", (width, height))
        for x in range(width):
            for y in range(height):
                paint.putpixel(
                    (x, y),
                    image.getpixel((left + x, round(top + slope * (left + x) + y)))[:3]
                    + (255,),
                )
        images[name] = paint
        uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        front = []
        for u, v in uv:
            x = left + u * width
            y = top + slope * x + v * height
            front.append(wall_point(x + values[4], y + values[5], west, -0.488))
        back = [(x - 0.012, y, z) if west else (x, y - 0.012, z) for x, y, z in front]
        mesh = Mesh()
        mesh.face(front, name, uv)
        mesh.face(back[::-1], name + "_return", uv[::-1])
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([front[j], front[i], back[i], back[j]], name + "_return")
        neutral = sorted(
            (r, g, b)
            for r, g, b, a in image.getdata()
            if a >= 200 and max(r, g, b) - min(r, g, b) < 8
        )
        case = Image.new("RGBA", (4, 4))
        case.putdata(
            [
                neutral[int((0.05 + 0.25 * i / 15) * (len(neutral) - 1))] + (255,)
                for i in range(16)
            ]
        )
        images[name + "_return"] = case
        return (
            mesh,
            "Security Alert plaque with source-printed red stripe and matching grey metal edges",
        )
    if name in (WALL + "14", WALL + "15"):
        return bound_book(name, values, image, images)
    if name in BOOKS or name in RUGS:
        role = "rug" if name in RUGS else "cover"
        m = flat_object(name, values, image, role)
        label = (
            "Fitted shallow floor textile with exact original artwork"
            if role == "rug"
            else "Finite tabletop book or desk plaque with original printed details"
        )
    else:
        group = GROUPS[name]
        west = "attachedW" in props
        cells = tuple((0, i) if west else (i, 0) for i in range(len(group)))
        gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
        view, left = layer(source_art, group, west, wide=True)
        if group == (CHEESE+"34", CHEESE+"33", CHEESE+"32"):
            return royale_menu.make(name, group, props, view, left, images, wall_point)
        kind = "frame" if group in FRAMES else ("flag" if group in FLAGS else "panel")
        m = wall_art(view, left, west, kind)
        if len(group) > 1:
            m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
        image, _ = layer(source_art, group, west, gx, gy)
        values = (0, 0, 128, 256, 0, 0, 128, 256)
        label = {
            "frame": "Vertically recessed frame with joined timber rim and exact source painting",
            "flag": "Thin supported cloth flag with folded depth and original printed panels",
            "panel": "Thin supported plaque with original lettering and physical backing",
        }[kind]
    # Both sides of dyed cloth share the print. Bake them from its printed side,
    # then restore each rear triangle's outward winding and matching UV order.
    cloth_reverse = [
        i for i, (_, role, _) in enumerate(m.faces) if role == PREFIX + "cloth_reverse"
    ]
    for i in cloth_reverse:
        points, _, uv = m.faces[i]
        m.faces[i] = points[::-1], PREFIX + "cloth", uv[::-1]
    paint_observed_faces(m, name, values, image, images)
    for i in cloth_reverse:
        points, material, uv = m.faces[i]
        m.faces[i] = points[::-1], material, uv[::-1]
    return m, label
