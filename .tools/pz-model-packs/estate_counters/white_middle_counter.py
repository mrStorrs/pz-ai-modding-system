"""Source-fitted four-facing Ro-Miku middle counter."""

import hashlib

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
SPECS = {
    "robin_cooking01_41": {
        "facing": "N",
        "top": ((37, 136), (104, 169), (65, 194), (0, 155)),
        "door_edge": (0, 1),
        "door_normal": (0.0, -1.0, 0.0),
        "visible_doors": False,
    },
    "robin_cooking01_43": {
        "facing": "E",
        "top": ((64, 125), (105, 147), (42, 184), (2, 159)),
        "door_edge": (1, 2),
        "door_normal": (1.0, 0.0, 0.0),
        "visible_doors": True,
    },
    "robin_cooking01_45": {
        "facing": "S",
        "top": ((61, 125), (124, 159), (85, 183), (21, 143)),
        "door_edge": (3, 2),
        "door_normal": (0.0, 1.0, 0.0),
        "visible_doors": True,
    },
    "robin_cooking01_47": {
        "facing": "W",
        "top": ((88, 136), (127, 155), (60, 194), (23, 174)),
        "door_edge": (3, 0),
        "door_normal": (-1.0, 0.0, 0.0),
        "visible_doors": False,
    },
}
SOURCE_VALUES = {
    "robin_cooking01_41": (0, 119, 127, 119, 0, 136, 128, 256),
    "robin_cooking01_43": (749, 132, 105, 120, 1, 125, 128, 256),
    "robin_cooking01_45": (597, 367, 105, 120, 20, 125, 128, 256),
    "robin_cooking01_47": (232, 469, 104, 119, 23, 136, 128, 256),
}
SOURCE_HASHES = {
    "robin_cooking01_41": "fe9a0bbcf370afbee92e3fdff1c7aec09aa254f906482e6843064582f83aac1b",
    "robin_cooking01_43": "6b0c116ec8a2ccd03f39be0df0f02d5608100d348c07dfc891b7a41bc6a7bb39",
    "robin_cooking01_45": "0ce38cd0edc57f988fc025bf3f6f49b2dd8d854a8013f1baa30ded526aa6798a",
    "robin_cooking01_47": "39334345dc8597fccc733d1abdf0e63aa5d2594566fdcb6a055b3dcf270223c9",
}
TOP_Z = 35 * 2.4494896 / 96
SLAB = 0.075
BODY_TOP = TOP_Z - SLAB
TOE_TOP = 0.055
PAINT_DEPTH = 0.012
P = "estate39_middle_counter_"


def _canvas(values, image):
    result = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _median(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*pixels))


def _inside(point, polygon):
    x, y = point
    odd = False
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            odd = not odd
    return odd


def _materials(source, name, corners):
    pixels = list(source.getdata())
    top_pixels = [
        p[:3]
        for y in range(256)
        for x in range(128)
        for p in (pixels[y * 128 + x],)
        if p[3] >= 210
        and _inside((x + 0.5, y + 0.5), list(corners))
        and min(p[:3]) > 90
    ]
    side_dark = [p[:3] for p in pixels if p[3] >= 210 and max(p[:3]) < 95]
    teal = [
        p[:3]
        for p in pixels
        if p[3] >= 210 and p[1] > p[0] * 1.25 and p[1] > p[2] * 0.8 and p[1] > 70
    ]
    knobs = [
        p[:3]
        for p in pixels
        if p[3] >= 210 and p[1] > p[0] * 1.15 and p[1] > p[2] * 0.7 and p[1] > 45
    ]
    stone = _median(top_pixels, (173, 170, 161))
    wood = _median(side_dark, (31, 31, 30))
    trim = _median(teal, (35, 123, 121))
    knob = _median(knobs, (34, 98, 99))
    stone_key = P + "top_" + name
    side_key = P + "side_" + name
    teal_key = P + "teal_" + name
    knob_key = P + "knob_" + name
    wood_key = P + "wood_" + name
    top = Image.new("RGBA", source.size, stone + (255,))
    top.alpha_composite(source)
    side = Image.new("RGBA", source.size, wood + (255,))
    side.alpha_composite(source)
    images = {
        stone_key: top,
        side_key: side,
        teal_key: Image.new("RGBA", (8, 8), trim + (255,)),
        knob_key: Image.new("RGBA", (8, 8), knob + (255,)),
        wood_key: Image.new("RGBA", (8, 8), wood + (255,)),
    }
    return images, {
        "top": stone_key,
        "side": side_key,
        "teal": teal_key,
        "knob": knob_key,
        "wood": wood_key,
    }


def _hidden_panel(source_art, images):
    key = P + "hidden_door_panel"
    if key in images:
        return key
    if source_art is None or "robin_cooking01_43" not in source_art:
        raise ValueError(
            "Hidden door finishes require the source-observed E-facing panels"
        )
    values, image = source_art["robin_cooking01_43"]
    if (
        tuple(values) != SOURCE_VALUES["robin_cooking01_43"]
        or hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()
        != SOURCE_HASHES["robin_cooking01_43"]
    ):
        raise ValueError("E-facing panel source changed")
    source = _canvas(values, image)
    reference = SPECS["robin_cooking01_43"]
    a, b = reference["door_edge"]
    top_a = _source_world(reference["top"][a], BODY_TOP)
    top_b = _source_world(reference["top"][b], BODY_TOP)
    panel = Image.new("RGBA", (32, 40))
    for y in range(panel.height):
        t = 0.142 + (y + 0.5) / panel.height * (0.858 - 0.142)
        for x in range(panel.width):
            s = 0.092 + (x + 0.5) / panel.width * (0.483 - 0.092)
            point = _door_point(top_a, top_b, s, t, reference["door_normal"], 0.005)
            u, v = _project(point)
            ix = max(0, min(127, round(u - 0.5)))
            iy = max(0, min(255, round(v - 0.5)))
            panel.putpixel((x, y), source.getpixel((ix, iy)))
    images[key] = panel
    return key


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _uv(pixel):
    x, y = pixel
    x = max(0.5, min(127.5, x))
    y = max(0.5, min(255.5, y))
    return ((x - 0.5) / 127, (y - 0.5) / 255)


def _source_world(pixel, z):
    u, v = pixel
    difference = (u - 64) / 64
    total = (v - 224 + 78.383666 * z) / 32
    return ((difference + total) / 2, (total - difference) / 2, z)


def _vertical(point, z):
    return (point[0], point[1], z)


def _face(mesh, points, material, uv=None):
    mesh.face(points, material, uv)


def _body(mesh, spec, materials):
    source_top = list(spec["top"])
    outer = 0.4999
    inner = 0.12
    x0,x1,y0,y1 = {
        "S": (-outer,outer,-outer,inner),
        "E": (-outer,inner,-outer,outer),
        "N": (-outer,outer,-inner,outer),
        "W": (-inner,outer,-outer,outer),
    }[spec["facing"]]
    top = [(x0,y0,TOP_Z),(x1,y0,TOP_Z),(x1,y1,TOP_Z),(x0,y1,TOP_Z)]
    slab = [_vertical(point, BODY_TOP) for point in top]
    toe = [_vertical(point, TOE_TOP) for point in top]
    floor = [_vertical(point, 0.0) for point in top]
    _face(mesh, top, materials["top"], [_uv(pixel) for pixel in source_top])
    _face(mesh, list(reversed(floor)), materials["wood"])
    for i in range(4):
        j = (i + 1) % 4
        upper_pixel = source_top[i]
        next_pixel = source_top[j]
        slab_pixels = [
            (upper_pixel[0], upper_pixel[1] + SLAB * 78.383666),
            (next_pixel[0], next_pixel[1] + SLAB * 78.383666),
        ]
        toe_pixels = [
            (upper_pixel[0], upper_pixel[1] + TOP_Z * 78.383666 - TOE_TOP * 78.383666),
            (next_pixel[0], next_pixel[1] + TOP_Z * 78.383666 - TOE_TOP * 78.383666),
        ]
        floor_pixels = [
            (upper_pixel[0], upper_pixel[1] + TOP_Z * 78.383666),
            (next_pixel[0], next_pixel[1] + TOP_Z * 78.383666),
        ]
        side_material = materials["side"] if i in (1, 2) else materials["wood"]
        side_uv = [
            _uv(upper_pixel),
            _uv(slab_pixels[0]),
            _uv(slab_pixels[1]),
            _uv(next_pixel),
        ]
        band_uv = [
            _uv(slab_pixels[0]),
            _uv(toe_pixels[0]),
            _uv(toe_pixels[1]),
            _uv(slab_pixels[1]),
        ]
        _face(
            mesh,
            [top[i], slab[i], slab[j], top[j]],
            side_material,
            side_uv if i in (1, 2) else None,
        )
        _face(
            mesh,
            [slab[i], toe[i], toe[j], slab[j]],
            side_material,
            band_uv if i in (1, 2) else None,
        )
        _face(
            mesh,
            [toe[i], floor[i], floor[j], toe[j]],
            materials["wood"],
            [
                _uv(toe_pixels[0]),
                _uv(floor_pixels[0]),
                _uv(floor_pixels[1]),
                _uv(toe_pixels[1]),
            ],
        )
    return top


def _door_point(top_a, top_b, s, t, normal, offset=0.0):
    z = BODY_TOP * (1 - t)
    x = top_a[0] * (1 - s) + top_b[0] * s
    y = top_a[1] * (1 - s) + top_b[1] * s
    return (x + normal[0] * offset, y + normal[1] * offset, z)


def _quad_normal(points):
    a, b, c = points[:3]
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = sum(q * q for q in n) ** 0.5
    return tuple(q / length for q in n)


def _prism_quad(mesh, points, normal, depth, front_material, side_material, uv=None):
    points = list(points)
    if sum(a * b for a, b in zip(_quad_normal(points), normal)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    front = [tuple(p[i] + normal[i] * depth for i in range(3)) for p in points]
    _face(mesh, front, front_material, uv)
    _face(mesh, list(reversed(points)), side_material)
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [front[j], front[i], points[i], points[j]], side_material)


def _doors(mesh, top, spec, materials):
    ai, bi = spec["door_edge"]
    top_a, top_b = _vertical(top[ai], BODY_TOP), _vertical(top[bi], BODY_TOP)
    normal = spec["door_normal"]
    teal, side, knob = (
        materials["teal"],
        materials["side"],
        materials["knob"],
    )

    columns = (0.045, 0.09, 0.485, 0.515, 0.91, 0.955)
    rows = (0.08, 0.14, 0.86, 0.92)
    holes = {(1, 1), (3, 1)}
    frame_regions = [
        (columns[c], rows[r], columns[c + 1], rows[r + 1])
        for r in range(len(rows) - 1)
        for c in range(len(columns) - 1)
        if (c, r) not in holes
    ]

    def frame_surface(bounds, offset, expected):
        s0, t0, s1, t1 = bounds
        q = [
            _door_point(top_a, top_b, s0, t0, normal, offset),
            _door_point(top_a, top_b, s1, t0, normal, offset),
            _door_point(top_a, top_b, s1, t1, normal, offset),
            _door_point(top_a, top_b, s0, t1, normal, offset),
        ]
        if sum(a * b for a, b in zip(_quad_normal(q), expected)) < 0:
            q.reverse()
        _face(mesh, q, teal)

    for bounds in frame_regions:
        frame_surface(bounds, PAINT_DEPTH, normal)
        frame_surface(bounds, -0.002, tuple(-x for x in normal))

    tangent = tuple(top_b[i] - top_a[i] for i in range(3))
    side_edges = []
    for r in range(len(rows) - 1):
        side_edges.extend(
            (
                (
                    (columns[0], rows[r]),
                    (columns[0], rows[r + 1]),
                    tuple(-x for x in tangent),
                ),
                ((columns[-1], rows[r]), (columns[-1], rows[r + 1]), tangent),
            )
        )
    for c in range(len(columns) - 1):
        side_edges.extend(
            (
                ((columns[c], rows[0]), (columns[c + 1], rows[0]), (0.0, 0.0, 1.0)),
                ((columns[c], rows[-1]), (columns[c + 1], rows[-1]), (0.0, 0.0, -1.0)),
            )
        )
    for c in (1, 3):
        s0, s1 = columns[c], columns[c + 1]
        t0, t1 = rows[1], rows[2]
        side_edges.extend(
            (
                ((s0, t0), (s0, t1), tangent),
                ((s1, t0), (s1, t1), tuple(-x for x in tangent)),
                ((s0, t0), (s1, t0), (0.0, 0.0, -1.0)),
                ((s0, t1), (s1, t1), (0.0, 0.0, 1.0)),
            )
        )
    for (s0, t0), (s1, t1), expected in side_edges:
        q = [
            _door_point(top_a, top_b, s0, t0, normal, PAINT_DEPTH),
            _door_point(top_a, top_b, s1, t1, normal, PAINT_DEPTH),
            _door_point(top_a, top_b, s1, t1, normal, -0.002),
            _door_point(top_a, top_b, s0, t0, normal, -0.002),
        ]
        if sum(a * b for a, b in zip(_quad_normal(q), expected)) < 0:
            q.reverse()
        _face(mesh, q, teal)

    panel_material = side
    panel_uvs = None
    if not spec["visible_doors"]:
        panel_material = materials["hidden_panel"]
        panel_uvs = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    for s0, s1 in ((0.09, 0.485), (0.515, 0.91)):
        s0 += 0.002
        s1 -= 0.002
        q = [
            _door_point(top_a, top_b, s0, 0.142, normal, -0.002),
            _door_point(top_a, top_b, s1, 0.142, normal, -0.002),
            _door_point(top_a, top_b, s1, 0.858, normal, -0.002),
            _door_point(top_a, top_b, s0, 0.858, normal, -0.002),
        ]
        image_uv = panel_uvs or [_uv(_project(point)) for point in q]
        _prism_quad(mesh, q, normal, 0.007, panel_material, teal, image_uv)

    knob_s = (0.445, 0.555)
    for s in knob_s:
        center = _door_point(top_a, top_b, s, 0.22, normal, 0.005)
        x, y, z = center
        r = 0.018
        if normal[0]:
            mesh.box(
                min(x, x + normal[0] * 0.018),
                max(x, x + normal[0] * 0.018),
                y - r,
                y + r,
                z - r,
                z + r,
                knob,
            )
        else:
            mesh.box(
                x - r,
                x + r,
                min(y, y + normal[1] * 0.018),
                max(y, y + normal[1] * 0.018),
                z - r,
                z + r,
                knob,
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    if props.get("Facing") != spec["facing"] or props.get("Surface") != "35":
        raise ValueError(f"Unexpected counter facing or surface metadata: {name}")
    if tuple(values) != SOURCE_VALUES[name]:
        raise ValueError(f"Source packing changed for {name}")
    if (
        hashlib.sha256(_canvas(values, image).tobytes()).hexdigest()
        != SOURCE_HASHES[name]
    ):
        raise ValueError(f"Source artwork changed for {name}")
    material_keys = {
        "top": P + "top_" + name,
        "side": P + "side_" + name,
        "teal": P + "teal_" + name,
        "knob": P + "knob_" + name,
        "wood": P + "wood_" + name,
    }
    if material_keys["top"] not in images:
        source = _canvas(values, image)
        created, _ = _materials(source, name, spec["top"])
        images.update(created)
    if not spec["visible_doors"]:
        material_keys["hidden_panel"] = _hidden_panel(source_art, images)
    mesh = Mesh()
    top = _body(mesh, spec, material_keys)
    _doors(mesh, top, spec, material_keys)
    return (
        mesh,
        f"{spec['facing']}-facing black wood middle counter with sampled stone slab, source-textured sides and supported teal twin doors",
    )
