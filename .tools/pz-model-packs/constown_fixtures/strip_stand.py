"""Source-mapped low strip stand with five supported wooden top boards."""

import statistics

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_tiles_03_9"
PREFIX = "constown_strip_stand_"
CANVAS = (128, 256)
TEXTURE_SIZE = (130, 258)
FLOOR = 0.0
BODY_TOP = 0.419
BOARD_BOTTOM = 0.417
TOP_Z = 35 / 78.383666
HALF = 0.5
BOARD_GAP = 0.009
BOARD_COUNT = 5
EXPECTED_PROPS = {
    "BlocksPlacement": "",
    "CustomName": "Strip stand",
    "IsLow": "",
    "IsMoveAble": "",
    "IsTable": "",
    "PickUpLevel": "4",
    "PickUpTool": "Crowbar",
    "PickUpWeight": "150",
    "Surface": "16",
    "solidtrans": "",
}


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _world_uv(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _source_uv(point):
    u, v = _world_uv(point)
    return (u + 0.5) / 129, (v + 0.5) / 257


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    uv = list(uv) if uv is not None else None
    normal = _cross(points[0], points[1], points[2])
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv.reverse()
    mesh.face(points, material, uv)


def _solid(color):
    return Image.new("RGBA", (8, 8), tuple(color) + (255,))


def _padded_opaque_source(art, values, base, image_key, images):
    if image_key in images:
        return image_key
    full = Image.new("RGBA", CANVAS, tuple(base) + (255,))
    full.alpha_composite(art, (values[4], values[5]))
    padded = Image.new("RGBA", TEXTURE_SIZE, tuple(base) + (255,))
    padded.alpha_composite(full, (1, 1))
    images[image_key] = padded
    return image_key


def _med_color(samples, fallback):
    if not samples:
        return fallback
    return tuple(
        round(statistics.median(sample[channel] for sample in samples))
        for channel in range(3)
    )


def _palettes(art):
    top = []
    side = []
    wood_edge = []
    for y in range(art.height):
        for x in range(art.width):
            color = art.getpixel((x, y))
            if color[3] < 180:
                continue
            full_y = y + 157
            if full_y < 66:
                top.append(color[:3])
                if full_y > 58:
                    wood_edge.append(color[:3])
            elif full_y > 70:
                side.append(color[:3])
    wood = _med_color(top, (92, 65, 46))
    charcoal = _med_color(side, (55, 53, 50))
    edge = _med_color(wood_edge, tuple(round(c * 0.58) for c in wood))
    underside = tuple(round(c * 0.62) for c in charcoal)
    return wood, charcoal, edge, underside


def _box(mesh, bounds, face_materials):
    x0, x1, y0, y1, z0, z1 = bounds
    faces = (
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), "top"),
        (
            [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
            (0, 0, -1),
            "bottom",
        ),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0), "x_plus"),
        (
            [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            (-1, 0, 0),
            "x_minus",
        ),
        ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], (0, 1, 0), "y_plus"),
        (
            [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            (0, -1, 0),
            "y_minus",
        ),
    )
    for points, normal, face_key in faces:
        material, source_mapped = face_materials[face_key]
        uv = [_source_uv(point) for point in points] if source_mapped else None
        _face(mesh, points, material, normal, uv)


def _make_mesh(values, art, images):
    wood, charcoal, edge, underside = _palettes(art)
    wood_map = _padded_opaque_source(art, values, wood, PREFIX + "wood_map", images)
    side_map = _padded_opaque_source(art, values, charcoal, PREFIX + "side_map", images)
    names = {
        key: PREFIX + key
        for key in ("body_gap", "body_back", "board_edge", "board_back")
    }
    colors = {
        "body_gap": charcoal,
        "body_back": underside,
        "board_edge": edge,
        "board_back": tuple(round(c * 0.72) for c in wood),
    }
    for key, name in names.items():
        images.setdefault(name, _solid(colors[key]))

    face_materials = {
        "top": (names["body_gap"], False),
        "bottom": (names["body_back"], False),
        "x_plus": (side_map, True),
        "y_plus": (side_map, True),
        "x_minus": (names["body_back"], False),
        "y_minus": (names["body_back"], False),
    }
    mesh = Mesh()
    _box(mesh, (-HALF, HALF, -HALF, HALF, FLOOR, BODY_TOP), face_materials)

    plank_materials = {
        "top": (wood_map, True),
        "bottom": (names["board_back"], False),
        "x_plus": (names["board_edge"], False),
        "x_minus": (names["board_edge"], False),
        "y_plus": (names["board_edge"], False),
        "y_minus": (names["board_edge"], False),
    }
    width = (2 * HALF - BOARD_GAP * (BOARD_COUNT - 1)) / BOARD_COUNT
    for index in range(BOARD_COUNT):
        x0 = -HALF + index * (width + BOARD_GAP)
        x1 = x0 + width
        _box(mesh, (x0, x1, -HALF, HALF, BOARD_BOTTOM, TOP_Z), plank_materials)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props != EXPECTED_PROPS:
        raise ValueError("Strip stand source properties changed")
    art_source = source_art if source_art is not None else {name: (values, image)}
    if name not in art_source:
        raise ValueError("Exact strip stand source art is required")
    source_values, source = art_source[name]
    if (
        list(source_values) != list(values)
        or source.size != (128, 99)
        or values[4:6] != [0, 157]
        or values[6:] != [128, 256]
    ):
        raise ValueError("Strip stand source canvas packing changed")
    mesh = _make_mesh(values, source, images)
    if mesh.triangles() > 5000:
        raise ValueError("Strip stand triangle budget exceeded")
    return mesh, (
        "floor-supported low strip stand; closed charcoal square plinth with five "
        "separate source-mapped wooden top boards, no source-visible upright pole"
    )
