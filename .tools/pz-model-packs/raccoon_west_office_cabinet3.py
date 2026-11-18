"""Source-matched closed metal cabinet for West District Office."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "west_office_cabinet3_"
NAME = "shisan_rpd6_99"


def source_canvas(source_art):
    values, art = source_art[NAME]
    _, _, _, _, ox, oy, ow, oh = values
    canvas = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def sampled(images, key, image, crop, fallback):
    if key not in images:
        patch = image.crop(crop).convert("RGBA")
        base = Image.new("RGBA", patch.size, fallback + (255,))
        base.alpha_composite(patch)
        images[key] = base.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def set_box_uv(mesh, start):
    for i in range(start, len(mesh.faces)):
        points, key, _ = mesh.faces[i]
        mesh.faces[i] = (points, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def projected_uv(point, x0, x1, z0, z1):
    x, y, z = point
    return ((x - x0) / (x1 - x0), (z1 - z) / (z1 - z0))


def box(mesh, bounds, material, projected=None):
    start = len(mesh.faces)
    mesh.box(*bounds, material)
    set_box_uv(mesh, start)
    if projected is not None:
        x0, x1, z0, z1 = projected
        for i in range(start, len(mesh.faces)):
            points, key, uv = mesh.faces[i]
            if (
                max(p[1] for p in points) - min(p[1] for p in points) < 1e-8
                and sum(p[1] for p in points) / len(points) > bounds[3] - 1e-6
            ):
                mesh.faces[i] = (
                    points,
                    key,
                    [projected_uv(p, x0, x1, z0, z1) for p in points],
                )


def projected_front(image, x0, x1, y, z0, z1):
    texture = Image.new("RGBA", (64, 128))
    pixels = texture.load()
    fallback = image.getpixel((31, 160))
    for j in range(texture.height):
        for i in range(texture.width):
            x = x0 + i / (texture.width - 1) * (x1 - x0)
            z = z1 - j / (texture.height - 1) * (z1 - z0)
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            sx, sy = math.floor(u), math.floor(v)
            p = (
                image.getpixel((sx, sy))
                if 0 <= sx < image.width and 0 <= sy < image.height
                else (0, 0, 0, 0)
            )
            if p[3] < 255:
                a = p[3] / 255
                p = tuple(round(p[k] * a + fallback[k] * (1 - a)) for k in range(3)) + (
                    255,
                )
            pixels[i, j] = tuple(min(255, round(c / 0.79)) for c in p[:3]) + (255,)
    return texture


def prism(mesh, ring, z0, z1, materials):
    mesh.face(
        [(x, y, z0) for x, y in reversed(ring)],
        materials["bottom"],
        [(0, 0)] * len(ring),
    )
    mesh.face([(x, y, z1) for x, y in ring], materials["top"], [(0, 0)] * len(ring))
    for i, (x, y) in enumerate(ring):
        x2, y2 = ring[(i + 1) % len(ring)]
        key = materials["side"](i)
        mesh.face(
            [(x, y, z0), (x2, y2, z0), (x2, y2, z1), (x, y, z1)],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def cabinet(images, source_art):
    art = source_canvas(source_art)
    materials = {
        "front": sampled(
            images,
            PREFIX + "source_blue_gray_front",
            art,
            (31, 140, 41, 214),
            (119, 133, 137),
        ),
        "side": sampled(
            images,
            PREFIX + "source_blue_gray_side",
            art,
            (54, 134, 63, 218),
            (91, 105, 110),
        ),
        "top": sampled(
            images, PREFIX + "source_pale_top", art, (34, 107, 57, 120), (146, 164, 169)
        ),
        "rust": sampled(
            images, PREFIX + "source_rust_edges", art, (20, 207, 29, 239), (94, 58, 39)
        ),
        "rust_corner": sampled(
            images, PREFIX + "source_rust_seam", art, (21, 132, 27, 203), (104, 63, 43)
        ),
        "bottom": sampled(
            images,
            PREFIX + "source_dark_kickplate",
            art,
            (24, 228, 45, 243),
            (64, 69, 66),
        ),
        "inside": sampled(
            images,
            PREFIX + "source_inside_shadow",
            art,
            (55, 190, 62, 218),
            (58, 66, 67),
        ),
    }
    x0, x1, y0, y1 = -0.203125, 0.21875, 0.140625, 0.46875
    ch = 0.020
    front_key = PREFIX + "source_projected_front_pixel_centers"
    if front_key not in images:
        images[front_key] = projected_front(
            art, x0 + 0.018, x1 - 0.018, y1 + 0.006, 0.075, 1.46
        )
    materials["projected_front"] = front_key
    mesh = Mesh()
    ring = [
        (x0 + ch, y0),
        (x1 - ch, y0),
        (x1, y0 + ch),
        (x1, y1 - ch),
        (x1 - ch, y1),
        (x0 + ch, y1),
        (x0, y1 - ch),
        (x0, y0 + ch),
    ]
    prism(
        mesh,
        ring,
        0.045,
        1.49,
        {
            "bottom": materials["bottom"],
            "top": materials["top"],
            "side": lambda i: (
                materials["front"]
                if i in (0, 4)
                else materials["side"] if i in (2, 6) else materials["front"]
            ),
        },
    )
    # A lightly proud front sheet and narrow folded perimeter lip define the closed door without inventing a handle.
    box(
        mesh,
        (x0 + 0.018, x1 - 0.018, y1 - 0.008, y1 + 0.006, 0.075, 1.46),
        materials["projected_front"],
        (x0 + 0.018, x1 - 0.018, 0.075, 1.46),
    )
    for x in (x0 + 0.015, x1 - 0.015):
        box(
            mesh,
            (x - 0.009, x + 0.009, y1 - 0.010, y1 + 0.012, 0.065, 1.48),
            materials["rust_corner"],
        )
    # Thin crown, lower kickplate and folded rear seam match the visible trim.
    box(
        mesh,
        (x0 - 0.008, x1 + 0.008, y0 - 0.008, y1 + 0.008, 1.46, 1.51),
        materials["top"],
    )
    box(
        mesh,
        (x0 - 0.005, x1 + 0.005, y0 - 0.006, y1 + 0.006, 0, 0.050),
        materials["rust"],
    )
    box(
        mesh,
        (x0 + 0.016, x1 - 0.016, y0 - 0.009, y1 + 0.005, 0.002, 0.055),
        materials["bottom"],
    )
    # Recover the observed top paint and corrosion on the actual crown surface.
    key = PREFIX + "source_projected_crown"
    if key not in images:
        cap = Image.new("RGBA", (33, 33))
        pixels = cap.load()
        fallback = art.getpixel((40, 115))
        for j in range(33):
            for i in range(33):
                x = x0 - 0.008 + (x1 - x0 + 0.016) * i / 32
                y = y1 + 0.008 - (y1 - y0 + 0.016) * j / 32
                u = 64 + 64 * (x - y)
                v = 224 + 32 * (x + y) - 78.383666 * 1.51
                color = (
                    art.getpixel((math.floor(u), math.floor(v)))
                    if 0 <= u < art.width and 0 <= v < art.height
                    else fallback
                )
                if color[3] < 128:
                    color = fallback
                pixels[i, j] = tuple(
                    min(255, round(c / (0.65 + 0.35 * 0.8660254))) for c in color[:3]
                ) + (255,)
        images[key] = cap
    for i, (points, material, uv) in enumerate(mesh.faces):
        if all(abs(p[2] - 1.51) < 1e-7 for p in points):
            mesh.faces[i] = (points, key, uv)
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material != materials["rust_corner"]:
            continue
        if (
            max(p[1] for p in points) - min(p[1] for p in points) > 1e-8
            or points[0][1] < y1
        ):
            continue
        lowx, highx = min(p[0] for p in points), max(p[0] for p in points)
        lowz, highz = min(p[2] for p in points), max(p[2] for p in points)
        key = PREFIX + f"source_corner_{i}"
        if key not in images:
            images[key] = projected_front(art, lowx, highx, points[0][1], lowz, highz)
        mesh.faces[i] = (
            points,
            key,
            [projected_uv(p, lowx, highx, lowz, highz) for p in points],
        )
    for i, (points, material, uv) in enumerate(mesh.faces):
        if material != materials["rust"]:
            continue
        a, b, c = points[:3]
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - a[j] for j in range(3)]
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = sum(q * q for q in n) ** 0.5
        n = tuple(q / length for q in n)
        if n[0] + n[1] + n[2] <= 0:
            continue
        coords = [
            (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)
            for x, y, z in points
        ]
        left = math.floor(min(p[0] for p in coords)) - 1
        top = math.floor(min(p[1] for p in coords)) - 1
        right = math.ceil(max(p[0] for p in coords)) + 1
        bottom = math.ceil(max(p[1] for p in coords)) + 1
        key = PREFIX + f"observed_base_{i}"
        if key not in images:
            patch = art.crop((left, top, right, bottom))
            fallback = art.getpixel((31, 160))
            light = 0.65 + 0.35 * max(0, n[0] * 0.3 + n[1] * 0.4 + n[2] * 0.8660254)
            data = []
            for color in patch.getdata():
                if color[3] < 128:
                    color = fallback
                gain = min(1 / light, 255 / max(*color[:3], 1))
                data.append(tuple(round(c * gain) for c in color[:3]) + (255,))
            patch.putdata(data)
            images[key] = patch
        mesh.faces[i] = (
            points,
            key,
            [
                (
                    (u - left - 0.5) / (right - left - 1),
                    (v - top - 0.5) / (bottom - top - 1),
                )
                for u, v in coords
            ],
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("West Office Cabinet3 requires its verified source sprite")
    if props.get("Facing") != "S" or props.get("SpriteGridPos", "0,0") != "0,0":
        raise ValueError("Unexpected West Office Cabinet3 facing/grid")
    whole = cabinet(images, source_art)
    return (
        partition(whole, {"SpriteGridPos": "0,0", "_GridCells": ((0, 0),)}),
        "closed, rust-edged single-bay metal cabinet with source-matched faces and base",
    )
