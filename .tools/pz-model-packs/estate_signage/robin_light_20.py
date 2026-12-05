"""Finite source-shaped Ro-Miku LKP wall display and produce shelf."""

from __future__ import annotations

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_light_20"
PREFIX = "estate_robin_lkp_shelves_"
VALUES = (590, 0, 95, 113, 3, 6, 128, 256)
SOURCE_HASH = "9cf4e77e435214dd615a1116e98b1021a48d48895a9dfcc5f5a284465e4fb257"
PROPERTIES = {
    "ContainerCapacity": "30",
    "ContainerPosition": "High",
    "CustomName": "Shelves",
    "Facing": "E",
    "GroupName": "Ro-Miku LKP",
    "IsHigh": "",
    "IsMoveAble": "",
    "LightRadius": "7",
    "MoveType": "WallObject",
    "PickUpWeight": "20",
    "attachedW": "",
    "container": "shelves",
    "lightB": "80",
    "lightG": "100",
    "lightR": "130",
}
WALL = -0.5
SCREEN_HEIGHT = 78.383666
SHELF_BOTTOM = 1.5182
SHELF_TOP = 1.56


def _canvas(values, crop):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return out


def _hash(values, crop):
    return hashlib.sha256(
        json.dumps(list(values[2:])).encode() + crop.convert("RGBa").tobytes()
    ).hexdigest()


def _sample(image, bounds, predicate, fallback):
    x0, y0, x1, y1 = bounds
    colors = [
        p[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if (p := image.getpixel((x, y)))[3] > 150 and predicate(p[:3])
    ]
    if not colors:
        return fallback
    colors.sort(key=lambda c: (sum(c), c))
    return colors[len(colors) // 2]


def _material(images, image, name, bounds, predicate, fallback, exposure=1.0):
    key = PREFIX + name
    if key not in images:
        rgb = tuple(
            min(255, round(channel * exposure))
            for channel in _sample(image, bounds, predicate, fallback)
        )
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _box(mesh, bounds, material):
    part = Mesh()
    part.box(*bounds, material)
    _closed_positive(part)
    mesh.add(part)


def _source_point(u, v, x):
    y = x - (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / SCREEN_HEIGHT
    return (x, y, z)


def _source_xy(u, v, z):
    d = (u - 64.0) / 64.0
    total = (v - 224.0 + SCREEN_HEIGHT * z) / 32.0
    return (total + d) / 2.0, (total - d) / 2.0


def _source_uv(u, v, size=(128, 256)):
    return u / (size[0] - 1), v / (size[1] - 1)


def _polygon_face(mesh, points, material, uv):
    normal_x = 0.0
    for i in range(1, len(points) - 1):
        a, b, c = points[0], points[i], points[i + 1]
        normal_x = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        if abs(normal_x) > 1e-10:
            break
    if normal_x < 0:
        points, uv = list(reversed(points)), list(reversed(uv))
    mesh.face(points, material, uv)


def _profiled_body(mesh, x, y, z0, profile, material, sides=10):
    part = Mesh()
    rings = []
    for height, radius in profile:
        rings.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    y + radius * math.sin(i * math.tau / sides),
                    z0 + height,
                )
                for i in range(sides)
            ]
        )
    part.face(rings[0][::-1], material)
    for low, high in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            part.face([low[i], low[j], high[j], high[i]], material)
    part.face(rings[-1], material)
    _closed_positive(part)
    mesh.add(part)


def _container(mesh, images, art, x, y, top_z, radius, body, lid, kind):
    base = SHELF_TOP
    height = top_z - base
    if kind == "bottle":
        profile = [
            (0, radius * 0.68),
            (height * 0.08, radius),
            (height * 0.56, radius),
            (height * 0.70, radius * 0.78),
            (height * 0.77, radius * 0.38),
            (height * 0.98, radius * 0.35),
            (height, radius * 0.42),
        ]
        _profiled_body(mesh, x, y, base, profile, body, 8)
        _profiled_body(
            mesh,
            x,
            y,
            top_z - 0.035,
            [(0, radius * 0.41), (0.035, radius * 0.41)],
            lid,
            8,
        )
        label = _material(
            images,
            art,
            body + "_label",
            (8, 82, 49, 111),
            lambda c: min(c) > 185 and max(c) - min(c) < 55,
            (192, 196, 178),
        )
        _box(
            mesh,
            (
                x + radius * 0.88,
                x + radius * 1.02,
                y - radius * 0.50,
                y + radius * 0.50,
                base + height * 0.22,
                base + height * 0.49,
            ),
            label,
        )
    else:
        body_profile = [
            (0, radius * 0.88),
            (0.025, radius),
            (height * 0.76, radius),
            (height - max(0.025, min(0.05, height * 0.18)), radius * 0.93),
        ]
        _profiled_body(mesh, x, y, base, body_profile, body, 10)
        lid_h = max(0.025, min(0.05, height * 0.18))
        _profiled_body(
            mesh,
            x,
            y,
            top_z - lid_h,
            [(0, radius * 1.04), (lid_h, radius * 0.98)],
            lid,
            10,
        )


def _closed_positive(mesh):
    edge_map = {}
    for index, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            key = tuple(sorted((a, b)))
            edge_map.setdefault(key, []).append((index, (a, b)))
    bad = [
        uses
        for uses in edge_map.values()
        if len(uses) != 2 or uses[0][1] != uses[1][1][::-1]
    ]
    if bad:
        raise ValueError(f"Open/nonmanifold or misdirected shelf geometry: {bad[:4]}")
    volume = 0.0
    for points, _, _ in mesh.faces:
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            volume += (
                sum(
                    (
                        a[0] * (b[1] * c[2] - b[2] * c[1]),
                        a[1] * (b[2] * c[0] - b[0] * c[2]),
                        a[2] * (b[0] * c[1] - b[1] * c[0]),
                    )
                )
                / 6
            )
    if volume <= 0:
        raise ValueError(f"Shelf geometry has nonpositive signed volume: {volume}")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES or _hash(values, image) != SOURCE_HASH:
        raise ValueError("Ro-Miku LKP source packing or pixels drifted")
    if props != PROPERTIES:
        raise ValueError(f"Ro-Miku LKP properties drifted: {props}")
    art = _canvas(values, image)
    board_key = PREFIX + "chalkboard_print"
    if board_key not in images:
        board = Image.new("RGBA", art.size, (20, 33, 34, 255))
        board.alpha_composite(art)
        board.putdata(
            [
                tuple(min(255, round(channel * 1.22)) for channel in pixel[:3]) + (255,)
                for pixel in board.getdata()
            ]
        )
        # The board polygon samples only its own printed area; transparent margins become opaque blackboard paint.
        images[board_key] = board
    frame = _material(
        images,
        art,
        "teal_frame",
        (10, 20, 24, 75),
        lambda c: c[1] > c[0] * 1.30 and c[2] > c[0] * 1.25,
        (19, 100, 96),
        1.12,
    )
    shelf = _material(
        images,
        art,
        "white_wire_shelf",
        (40, 86, 98, 119),
        lambda c: min(c) > 165 and max(c) - min(c) < 45,
        (185, 187, 177),
        1.18,
    )
    green_glass = _material(
        images,
        art,
        "green_glass",
        (5, 73, 42, 108),
        lambda c: c[1] > c[0] * 1.30 and c[1] > c[2] * 1.1,
        (66, 112, 63),
        1.2,
    )
    rose_glass = _material(
        images,
        art,
        "rose_glass",
        (9, 69, 49, 106),
        lambda c: c[0] > c[1] * 1.25 and c[2] > c[1] * 1.1,
        (135, 75, 95),
        1.18,
    )
    teal_glass = _material(
        images,
        art,
        "teal_glass",
        (11, 69, 55, 108),
        lambda c: c[2] > c[0] * 1.15 and c[1] > c[0] * 1.2,
        (80, 132, 132),
        1.18,
    )
    neutral_container = _material(
        images,
        art,
        "cream_container",
        (46, 68, 86, 111),
        lambda c: min(c) > 155 and max(c) - min(c) < 50,
        (210, 204, 177),
        1.15,
    )

    m = Mesh()
    # The chalkboard backing makes a real rear surface at the E/attachedW wall plane.
    panel_back = PREFIX + "board_back"
    images[panel_back] = Image.new("RGBA", (4, 4), (48, 59, 55, 255))
    _box(m, (WALL, WALL + 0.026, -0.445, 0.295, 1.81, 2.41), panel_back)
    # The inset print is a thin closed board insert, not a source-alpha cutout.
    inset = [(20, 32), (62, 10), (62, 53), (20, 75)]
    panel_x = WALL + 0.042
    points = [_source_point(u, v, panel_x) for u, v in inset]
    ys, zs = [p[1] for p in points], [p[2] for p in points]
    px0, px1 = panel_x - 0.019, panel_x + 0.003
    x0, x1, y0, y1, z0, z1 = px0, px1, min(ys), max(ys), min(zs), max(zs)
    box_points = {
        "a": (x0, y0, z0),
        "b": (x1, y0, z0),
        "c": (x1, y1, z0),
        "d": (x0, y1, z0),
        "e": (x0, y0, z1),
        "f": (x1, y0, z1),
        "g": (x1, y1, z1),
        "h": (x0, y1, z1),
    }
    part = Mesh()
    for face_points, material in (
        ((box_points[k] for k in "adcb"), frame),
        ((box_points[k] for k in "efgh"), frame),
        ((box_points[k] for k in "abfe"), frame),
        ((box_points[k] for k in "dhgc"), frame),
        ((box_points[k] for k in "aehd"), frame),
        ((box_points[k] for k in "bcgf"), board_key),
    ):
        face_points = list(face_points)
        uv = None
        if material == board_key:
            uv = [
                _source_uv(
                    64 + 64 * (p[0] - p[1]),
                    224 + 32 * (p[0] + p[1]) - SCREEN_HEIGHT * p[2],
                )
                for p in face_points
            ]
        part.face(face_points, material, uv)
    _closed_positive(part)
    m.add(part)

    # Raised teal edging follows the source-framed board perimeter and meets the lower shelf.
    _box(m, (WALL + 0.022, WALL + 0.052, -0.445, 0.295, 2.385, 2.41), frame)
    _box(m, (WALL + 0.022, WALL + 0.052, -0.445, 0.295, 1.81, 1.84), frame)
    _box(m, (WALL + 0.022, WALL + 0.052, -0.47, -0.445, 1.83, 2.395), frame)
    _box(m, (WALL + 0.022, WALL + 0.052, 0.295, 0.32, 1.83, 2.395), frame)

    # The jars span three floor wires and the bottles rest on the cross wires.
    x0,x1=-0.34,-0.010
    y0,y1=-0.342,0.53
    wire=0.014
    for i in range(6):
        x=x0+i*(x1-x0)/5
        _box(m,(x-wire/2,x+wire/2,y0,y1,SHELF_TOP-wire,SHELF_TOP),shelf)
    for i in range(12):
        y=y0+i*(y1-y0)/11
        _box(m,(x0,x1,y-wire/2,y+wire/2,SHELF_TOP-2*wire,SHELF_TOP-wire),shelf)
    for low,high in ((SHELF_TOP-0.024,SHELF_TOP-0.008),(SHELF_TOP+0.071,SHELF_TOP+0.087)):
        for x in (x0,x1):
            _box(m,(x-wire/2,x+wire/2,y0,y1,low,high),shelf)
        for y in (y0,y1):
            _box(m,(x0,x1,y-wire/2,y+wire/2,low,high),shelf)
    for i in range(8):
        y=y0+i*(y1-y0)/7
        for x in (x0,x1):
            _box(m,(x-wire/2,x+wire/2,y-wire/2,y+wire/2,SHELF_TOP-0.015,SHELF_TOP+0.076),shelf)
    _box(m,(WALL,WALL+0.037,y0,y1,SHELF_TOP-0.048,SHELF_TOP+0.105),frame)
    for y in (y0+0.045,y1-0.045):
        _box(m,(WALL,x1,y-0.012,y+0.012,SHELF_TOP-0.036,SHELF_TOP-0.021),shelf)
        m.segment((WALL+0.014,y,SHELF_TOP+0.093),(x0,y,SHELF_TOP-0.025),0.012,shelf,6)
    goods = [
        (20,67,-0.27,0.038,"green_glass","bottle"),
        (26,72,-0.197,0.034,"green_glass","bottle"),
        (30,73,-0.125,0.034,"rose_glass","bottle"),
        (35,75,-0.056,0.032,"teal_glass","bottle"),
        (41,80,-0.252,0.055,"cream_container","jar"),
        (50,75,-0.252,0.055,"cream_container","jar"),
        (60,77,-0.252,0.050,"cream_container","jar"),
        (51,90,-0.087,0.057,"cream_container","jar"),
        (59,85,-0.087,0.052,"cream_container","jar"),
        (67,82,-0.087,0.054,"cream_container","jar"),
    ]
    body_by_name = {
        "rose_glass": rose_glass,
        "green_glass": green_glass,
        "teal_glass": teal_glass,
        "cream_container": neutral_container,
    }
    for u, v, x, radius, material_name, kind in goods:
        _, y, top_z = _source_point(u,v,x)
        body = body_by_name[material_name]
        lid_rgb=art.getpixel((u,v))[:3]
        lid=PREFIX+f"lid_{u}_{v}"
        images[lid]=Image.new("RGBA",(3,3),(*lid_rgb,255))
        if kind=="jar":
            sample=art.crop((u-2,v+5,u+2,v+9))
            colors=[p for p in sample.getdata() if p[3]>220]
            if colors:
                body=PREFIX+f"ceramic_{u}_{v}"
                swatch=Image.new("RGBA",sample.size)
                swatch.putdata([(*tuple(max(0,min(255,int(c*1.1))) for c in colors[i%len(colors)][:3]),255)
                                for i in range(sample.width*sample.height)])
                images[body]=swatch
        _container(m, images, art, x, y, top_z, radius, body, lid, kind)

    for material in (green_glass, rose_glass, teal_glass):
        rgb = images[material].getpixel((0, 0))[:3]
        images[material] = Image.new("RGBA", (4, 4), (*rgb, 255))
    m.smooth({green_glass, rose_glass, teal_glass, neutral_container})
    if m.triangles() > 5000:
        raise ValueError(
            f"Ro-Miku LKP exceeds the per-sprite triangle budget: {m.triangles()}"
        )
    if any(
        abs(p[0] - WALL) > 1e-8 for face, _, _ in m.faces for p in face if p[0] <= WALL
    ):
        raise ValueError("Wall attachment has drifted from x=-0.5")
    return (
        m,
        "Wall-supported chalkboard display with framed source print, open white shelf frame, four glass bottles and six lidded jars",
    )
