"""Source-fitted two-opening Stars office display cabinet."""

import math
import random
from collections import deque

from PIL import Image

from begonia_furniture import orient
from model_geometry import Mesh

NAMES = {"shisan_rpd5_90", "shisan_rpd5_91"}
PREFIX = "stars_lockers1_"


def _solid(images, name, color):
    key = PREFIX + name
    if key not in images:
        rng = random.Random(key)
        tex = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                delta = rng.randrange(-2, 3)
                tex.putpixel(
                    (x, y),
                    tuple(max(0, min(255, c + delta)) for c in color) + (255,),
                )
        images[key] = tex
    return key


def _source_canvas(source_art, name):
    values, source = source_art[name]
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.alpha_composite(source, (values[4], values[5]))
    return canvas


def _wood(color):
    r, g, b, alpha = color
    return alpha >= 245 and 18 <= r <= 165 and r > g * 1.12 and g >= b * 0.92


def _nearest_fill(tex, valid):
    width, height = tex.size
    px = tex.load()
    queue = deque()
    owner = [[None] * width for _ in range(height)]
    for y in range(height):
        for x in range(width):
            if valid[y][x]:
                owner[y][x] = (x, y)
                queue.append((x, y))
    if not queue:
        raise ValueError("Source surface has no valid wood pixels")
    while queue:
        x, y = queue.popleft()
        color = px[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < width and 0 <= ny < height and owner[ny][nx] is None:
                owner[ny][nx] = owner[y][x]
                px[nx, ny] = color
                queue.append((nx, ny))


def _sample_surface(
    images, key, source, width, height, map_point, allowed=None, wood_filter=_wood
):
    if key in images:
        return key
    pixels = source.load()
    tex = Image.new("RGBA", (width, height))
    target = tex.load()
    valid = [[False] * width for _ in range(height)]
    for py in range(height):
        for px in range(width):
            u, v = (px + 0.5) / width, (py + 0.5) / height
            if allowed is not None and not allowed(u, v):
                continue
            sx, sy = map_point(u, v)
            ix, iy = round(sx - 0.5), round(sy - 0.5)
            color = (
                pixels[ix, iy]
                if 0 <= ix < source.width and 0 <= iy < source.height
                else (0, 0, 0, 0)
            )
            if wood_filter(color):
                target[px, py] = color
                valid[py][px] = True
    _nearest_fill(tex, valid)
    images[key] = tex
    return key


def _projection_for(facing):
    if facing == "S":
        dx, dy = 0.0, -0.28125
    else:
        dx, dy = -0.28125, 0.0

    def project(x, y, z):
        if facing == "E":
            x, y = y, -x
        x, y, z = 0.898 * x, 0.898 * y, 0.853 * z
        x, y = x + dx, y + dy
        return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z

    return project


def _source_maps(images, source_art, facing):
    name = "shisan_rpd5_90" if facing == "S" else "shisan_rpd5_91"
    source = _source_canvas(source_art, name)
    project = _projection_for(facing)
    back = _sample_surface(
        images,
        PREFIX + facing + "_back_wood",
        source,
        128,
        192,
        lambda u, v: project(-0.43 + 0.86 * u, -0.225, 0.14 + 1.56 * (1 - v)),
        allowed=lambda u, v: (
            not (
                0.68 <= 0.14 + 1.56 * (1 - v) <= 1.10
                and -0.34 <= -0.43 + 0.86 * u <= 0.40
            )
            and not (
                1.10 < 0.14 + 1.56 * (1 - v) <= 1.69
                and -0.30 <= -0.43 + 0.86 * u <= 0.34
            )
        ),
    )
    door = _sample_surface(
        images,
        PREFIX + facing + "_door_wood",
        source,
        128,
        96,
        lambda u, v: project(-0.43 + 0.86 * u, 0.272, 0.14 + 0.52 * (1 - v)),
    )
    top = _sample_surface(
        images,
        PREFIX + facing + "_top_wood",
        source,
        128,
        64,
        lambda u, v: project(-0.50 + u, -0.30 + 0.60 * v, 1.78),
    )
    side = _sample_surface(
        images,
        PREFIX + facing + "_right_side",
        source,
        128,
        192,
        lambda u, v: project(0.50, -0.27 + 0.54 * u, 0.14 + 1.56 * (1 - v)),
    )
    left_side = _sample_surface(
        images,
        PREFIX + facing + "_left_side",
        source,
        128,
        192,
        lambda u, v: project(-0.50, -0.27 + 0.54 * u, 0.14 + 1.56 * (1 - v)),
    )
    return back, door, top, side, left_side


def _textured_box(mesh, x0, x1, y0, y1, z0, z1, material, overrides=None):
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    )
    for index, points in enumerate(faces):
        override = (overrides or {}).get(index)
        mesh.face(
            points,
            override[0] if override else material,
            override[1] if override else None,
        )


def _bottle(mesh, x, y, z, materials, scale=1.0):
    glass, label, metal, cap = materials
    mesh.frustum(x, y, z, 0.073 * scale, 0.070 * scale, 0.055 * scale, label, 12)
    mesh.frustum(
        x, y, z + 0.05 * scale, 0.066 * scale, 0.061 * scale, 0.17 * scale, glass, 12
    )
    mesh.frustum(
        x, y, z + 0.21 * scale, 0.061 * scale, 0.043 * scale, 0.065 * scale, glass, 12
    )
    mesh.frustum(
        x, y, z + 0.27 * scale, 0.043 * scale, 0.024 * scale, 0.085 * scale, metal, 10
    )
    mesh.frustum(
        x, y, z + 0.34 * scale, 0.025 * scale, 0.027 * scale, 0.045 * scale, cap, 10
    )
    mesh.box(
        x - 0.049 * scale,
        x + 0.049 * scale,
        y - 0.073 * scale,
        y + 0.003 * scale,
        z + 0.09 * scale,
        z + 0.15 * scale,
        label,
    )


def _clock(mesh, x, y, z, dark, brass, face, ink):
    mesh.box(x - 0.115, x + 0.115, y - 0.085, y + 0.085, z, z + 0.25, dark)
    mesh.box(x - 0.098, x + 0.098, y + 0.085, y + 0.092, z + 0.018, z + 0.23, dark)
    mesh.ellipsoid(x, y + 0.10, z + 0.145, 0.062, 0.014, 0.062, brass, 12, 5)
    mesh.ellipsoid(x, y + 0.114, z + 0.145, 0.050, 0.009, 0.050, face, 12, 5)
    mesh.segment(
        (x, y + 0.119, z + 0.145), (x + 0.024, y + 0.119, z + 0.160), 0.003, ink, 6
    )
    mesh.segment(
        (x, y + 0.119, z + 0.145), (x - 0.010, y + 0.119, z + 0.116), 0.003, ink, 6
    )


def _book_stack(mesh, x, y, z, papers, colors):
    for i, (color, height) in enumerate(zip(colors, (0.045, 0.05, 0.04))):
        dx = (i % 2) * 0.012
        mesh.box(
            x - 0.16 + dx, x + 0.16 + dx, y - 0.095, y + 0.095, z, z + height, papers
        )
        mesh.box(
            x - 0.16 + dx,
            x + 0.16 + dx,
            y + 0.09,
            y + 0.10,
            z + 0.004,
            z + height - 0.004,
            color,
        )
        z += height - 0.004


def _geometry(images, source_art, facing):
    back, door, top, side, left_side = _source_maps(images, source_art, facing)
    walnut = _solid(images, "walnut", (77, 39, 25))
    dark = _solid(images, "cavity_dark", (31, 17, 12))
    edge = _solid(images, "wood_edges", (111, 59, 35))
    trim = _solid(images, "trim", (85, 43, 27))
    brass = _solid(images, "brass", (142, 105, 55))
    bottle_glass = _solid(images, "pale_bottle", (171, 153, 117))
    label = _solid(images, "bottle_label", (185, 169, 127))
    silver = _solid(images, "bottle_metal", (168, 155, 126))
    book_green = _solid(images, "book_green", (80, 81, 51))
    book_red = _solid(images, "book_red", (130, 54, 32))
    book_gold = _solid(images, "book_gold", (160, 111, 47))
    papers = _solid(images, "paper", (180, 163, 122))
    clock_face = _solid(images, "clock_face", (187, 181, 156))
    clock_ink = _solid(images, "clock_ink", (50, 41, 28))

    mesh = Mesh()
    y0, y1 = -0.27, 0.27
    # Sides and rear stand directly on the floor-supporting plinth and cap.
    _textured_box(
        mesh,
        -0.50,
        -0.42,
        y0,
        y1,
        0.134,
        1.705,
        walnut,
        {4: (left_side, [(0, 1), (0, 0), (1, 0), (1, 1)])},
    )
    _textured_box(
        mesh,
        0.42,
        0.50,
        y0,
        y1,
        0.134,
        1.705,
        walnut,
        {5: (side, [(0, 1), (1, 1), (1, 0), (0, 0)])},
    )
    _textured_box(
        mesh,
        -0.428,
        0.428,
        -0.266,
        -0.222,
        0.14,
        1.70,
        walnut,
        {3: (back, [(0, 1), (0, 0), (1, 0), (1, 1)])},
    )

    # Plinth and top slab carry the case down to the floor and cap it with a sampled top.
    mesh.box(-0.50, 0.50, -0.30, 0.30, 0.0, 0.14, edge)
    _textured_box(
        mesh,
        -0.50,
        0.50,
        -0.30,
        0.30,
        1.697,
        1.78,
        edge,
        {
            1: (top, [(0, 1), (1, 1), (1, 0), (0, 0)]),
            3: (trim, [(0, 1), (0, 0), (1, 0), (1, 1)]),
        },
    )

    # Each board spans the full interior depth; the two bays remain open at the front.
    top_uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    _textured_box(
        mesh, -0.429, 0.429, -0.229, 0.248, 0.68, 0.7505, walnut, {1: (top, top_uv)}
    )
    _textured_box(
        mesh, -0.429, 0.429, -0.229, 0.248, 1.08, 1.1505, walnut, {1: (top, top_uv)}
    )

    # Lower double doors are closed panels with a genuine center seam and mounted knobs.
    _textured_box(
        mesh,
        -0.405,
        -0.012,
        0.242,
        0.272,
        0.135,
        0.66,
        walnut,
        {3: (door, [(0.03, 1), (0.03, 0), (0.485, 0), (0.485, 1)])},
    )
    _textured_box(
        mesh,
        0.012,
        0.405,
        0.242,
        0.272,
        0.135,
        0.66,
        walnut,
        {3: (door, [(0.515, 1), (0.515, 0), (0.97, 0), (0.97, 1)])},
    )
    for x in (-0.032, 0.032):
        mesh.ellipsoid(x, 0.276, 0.414, 0.014, 0.008, 0.014, silver, 10, 4)

    # Front shelf rails are real wood thickness, not decals across the openings.
    mesh.box(-0.427, 0.427, 0.243, 0.273, 0.68, 0.7505, edge)
    mesh.box(-0.427, 0.427, 0.243, 0.273, 1.08, 1.1505, edge)

    # Source-visible upper-shelf vessels read as small glass/brass decanters.
    _bottle(mesh, -0.22, 0.07, 1.1505, (bottle_glass, book_red, silver, brass), 1.05)
    _bottle(mesh, 0.18, 0.07, 1.1505, (bottle_glass, label, silver, silver), 0.96)
    mesh.frustum(0.01, 0.07, 1.1505, 0.055, 0.04, 0.045, brass, 10)
    mesh.segment((0.01, 0.07, 1.1955), (0.01, 0.07, 1.4055), 0.018, brass, 8)
    mesh.ellipsoid(0.01, 0.07, 1.4155, 0.03, 0.03, 0.03, brass, 8, 4)

    # Lower bay contents: horizontal books, one thin upright volume and a faced clock.
    _book_stack(mesh, -0.23, 0.12, 0.7455, papers, (book_green, book_red, book_gold))
    mesh.box(-0.022, 0.044, 0.055, 0.17, 0.7475, 0.9705, book_gold)
    mesh.box(-0.015, 0.037, 0.168, 0.177, 0.7705, 0.9505, papers)
    _clock(mesh, 0.24, 0.12, 0.7505, dark, brass, clock_face, clock_ink)
    return mesh


def _fit_projection(mesh, facing):
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        if normals is not None:
            scaled = []
            for nx, ny, nz in normals:
                v = (nx / 0.898, ny / 0.898, nz / 0.853)
                length = math.sqrt(sum(c * c for c in v))
                scaled.append(tuple(c / length for c in v))
            normals = scaled
        out.face(
            [(0.898 * x, 0.898 * y, 0.853 * z) for x, y, z in points],
            material,
            uv,
            normals,
        )
    if facing == "S":
        return out.transformed(dx=0.0, dy=-0.28125)
    return out.transformed(dx=-0.28125, dy=0.0)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= set(source_art):
        raise ValueError("Lockers1 requires both original source facings")
    if props.get("Facing") not in ("S", "E"):
        raise ValueError(f"Unsupported locker cabinet facing: {props.get('Facing')}")
    facing = props["Facing"]
    mesh = orient(_geometry(images, source_art, facing), props)
    mesh = _fit_projection(mesh, facing)
    return (
        mesh,
        "Tall two-opening walnut shelf cabinet with source-visible vessels, books, clock, and closed lower doors",
    )
