"""Conference Room Table4, rebuilt from its two source-facing table assemblies."""

import math

from PIL import Image, ImageFilter

from model_geometry import Mesh
from mesh_clip import partition


PREFIX = "conference_room_table4_"
NAMES = {f"shisan_rpd6_{i}" for i in (76, 77, 78, 79)}
K = 78.383666
TOP = 1.10
BOTTOM = 1.03


def project(point):
    x, y, z = point
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def _texture_materials(artwork, images):
    keys = [PREFIX + key for key in ("edge", "steel", "darksteel")]
    if all(key in images for key in keys):
        return
    samples = []
    metal = []
    for name, (values, image) in artwork.items():
        rgba = image.convert("RGBA")
        for r, g, b, a in rgba.getdata():
            if a < 160:
                continue
            if r > 1.25 * g and g > 1.15 * b and 35 < r < 180:
                samples.append((r, g, b))
            if 100 < r < 220 and abs(r - g) < 18 and abs(g - b) < 18:
                metal.append((r, g, b))
    wood = tuple(
        int(sorted(c[i] for c in samples)[len(samples) // 2]) for i in range(3)
    )
    steel = tuple(int(sorted(c[i] for c in metal)[len(metal) // 2]) for i in range(3))
    for key, color in (("edge", wood), ("steel", steel), ("darksteel", (36, 39, 39))):
        image = Image.new("RGBA", (8, 8), color + (255,))
        images[PREFIX + key] = image


def _source_top_texture(facing, artwork, images, bounds):
    x0, y0, x1, y1 = bounds
    left, top = math.floor(x0), math.floor(y0)
    right, bottom = math.ceil(x1), math.ceil(y1)
    key = PREFIX + "top_" + facing
    if key in images:
        return key, (left, top, right, bottom)
    texture = Image.new(
        "RGBA", (right - left + 1, bottom - top + 1), (104, 58, 42, 255)
    )
    canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    shift = 192
    names = (
        ("shisan_rpd6_76", "shisan_rpd6_77")
        if facing == "S"
        else ("shisan_rpd6_79", "shisan_rpd6_78")
    )
    for name in names:
        if name not in artwork:
            continue
        values, image = artwork[name]
        props_pos = {
            "shisan_rpd6_76": (0, 0),
            "shisan_rpd6_77": (1, 0),
            "shisan_rpd6_78": (0, 1),
            "shisan_rpd6_79": (0, 0),
        }[name]
        gx, gy = props_pos
        px = shift + (gx - gy) * 64 + values[4]
        py = shift + (gx + gy) * 32 + values[5]
        canvas.alpha_composite(image.convert("RGBA"), (px, py))
    crop = canvas.crop(
        (left + shift, top + shift, right + shift + 1, bottom + shift + 1)
    ).convert("RGBA")
    paper = Image.new("L", crop.size)
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = crop.getpixel((x, y))
            if a and min(r, g, b) > 150 and max(r, g, b) - min(r, g, b) < 100:
                paper.putpixel((x, y), 255)
    paper = paper.filter(ImageFilter.MaxFilter(9))
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = crop.getpixel((x, y))
            warm = r > g * 1.2 and g > b * 1.12 and r > 30
            saturated = max(r, g, b) - min(r, g, b) > 38 and max(r, g, b) > 70
            if not (warm or saturated or paper.getpixel((x, y))):
                crop.putpixel((x, y), (r, g, b, 0))
    texture.alpha_composite(crop)
    images[key] = texture
    return key, (left, top, right, bottom)


def _face_uv(points, bounds):
    x0, y0, x1, y1 = bounds
    return [
        ((project(p)[0] - x0) / max(1, x1 - x0), (project(p)[1] - y0) / max(1, y1 - y0))
        for p in points
    ]


def _poly_area(poly):
    return sum(
        poly[i - 1][0] * p[1] - p[0] * poly[i - 1][1] for i, p in enumerate(poly)
    )


def _clean_points(poly):
    out = []
    for point in poly:
        if not out or math.dist(point, out[-1]) > 1e-9:
            out.append(point)
    if len(out) > 1 and math.dist(out[0], out[-1]) <= 1e-9:
        out.pop()
    return out


def _extruded(poly, z0, z1, material, top_material=None, top_bounds=None):
    poly = _clean_points(poly)
    if _poly_area(poly) < 0:
        poly = list(reversed(poly))
    mesh = Mesh()
    bottom = [(x, y, z0) for x, y in poly]
    upper = [(x, y, z1) for x, y in poly]
    mesh.face(list(reversed(bottom)), material)
    mesh.face(
        upper,
        top_material or material,
        _face_uv(upper, top_bounds) if top_material else None,
    )
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        mesh.face([bottom[i], bottom[j], upper[j], upper[i]], material)
    return mesh


def _whole(facing, bounds, top_material, top_bounds):
    mesh = Mesh()
    x0, x1, y0, y1 = bounds
    bevel = 0.028
    corners = [
        (x0 + bevel, y0),
        (x1 - bevel, y0),
        (x1, y0 + bevel),
        (x1, y1 - bevel),
        (x1 - bevel, y1),
        (x0 + bevel, y1),
        (x0, y1 - bevel),
        (x0, y0 + bevel),
    ]
    mesh.add(_extruded(corners, BOTTOM, TOP, PREFIX + "edge", top_material, top_bounds))
    steel, dark = PREFIX + "steel", PREFIX + "darksteel"

    def place(x, y, z):
        return (x, y, z) if facing == "S" else (y, x, z)

    for u in (0.30, 1.70):
        legs = []
        for v in (-0.045, 0.745):
            foot = place(
                u + (-0.026 if u < 1 else 0.026),
                v + (-0.023 if v < 0.35 else 0.023),
                0.019,
            )
            root = place(u, v, BOTTOM + 0.009)
            mesh.segment(root, foot, 0.017, steel, 8)
            x, y, _ = foot
            mesh.box(x - 0.017, x + 0.017, y - 0.017, y + 0.017, 0, 0.025, steel)
            legs.append((root, foot))

        def at(rail, height):
            top, bottom = rail
            t = (height - bottom[2]) / (top[2] - bottom[2])
            return tuple(b + (a - b) * t for a, b in zip(top, bottom))

        mesh.segment(at(legs[0], 0.59), at(legs[1], 0.74), 0.013, dark, 6)
        mesh.segment(
            place(u, -0.046, BOTTOM - 0.017),
            place(u, 0.746, BOTTOM - 0.017),
            0.024,
            dark,
            6,
        )

    for v in (-0.045, 0.745):
        mesh.segment(
            place(0.26, v, BOTTOM - 0.016),
            place(1.74, v, BOTTOM - 0.016),
            0.024,
            dark,
            6,
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    artwork = source_art or {name: (values, image)}
    _texture_materials(artwork, images)
    facing = props.get("Facing", "S")
    if facing == "S":
        bounds = (0.21, 1.79, -0.08, 0.78)
        screen_corners = [
            project((x, y, TOP))
            for x in (bounds[0], bounds[1])
            for y in (bounds[2], bounds[3])
        ]
    elif facing == "E":
        bounds = (-0.08, 0.78, 0.21, 1.79)
        screen_corners = [
            project((x, y, TOP))
            for x in (bounds[0], bounds[1])
            for y in (bounds[2], bounds[3])
        ]
    else:
        raise ValueError("Unexpected conference-table facing " + facing)
    x0 = min(p[0] for p in screen_corners) - 2
    x1 = max(p[0] for p in screen_corners) + 2
    y0 = min(p[1] for p in screen_corners) - 2
    y1 = max(p[1] for p in screen_corners) + 2
    top_material, top_bounds = _source_top_texture(
        facing, artwork, images, (x0, y0, x1, y1)
    )
    mesh = _whole(facing, bounds, top_material, top_bounds)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    cells = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    mesh = partition(mesh.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "conference table with original source-projected paperwork and a braced steel four-leg frame",
    )
