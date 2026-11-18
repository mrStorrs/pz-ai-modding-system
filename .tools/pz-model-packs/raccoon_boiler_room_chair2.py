"""Whole-built low industrial three-seat bench with its observed metal frame."""

import math

from model_geometry import Mesh
from mesh_clip import partition

PREFIX = "boiler_room_chair2_"
NAMES = {"shisan_rpd5_12", "shisan_rpd5_13"}
CELLS = ((0, 0), (0, 1))
SECTION_GRIDS = {"shisan_rpd5_12": (0, 1), "shisan_rpd5_13": (0, 0)}


def finish_tiles(source_art):
    groups = {"upholstery": [], "steel": [], "wood": []}
    for name in sorted(NAMES):
        values, art = source_art[name]
        for r, g, b, a in art.convert("RGBA").getdata():
            if a < 70:
                continue
            if b > r + 4 and b > g * 0.94 and r < 115:
                groups["upholstery"].append((r, g, b))
            if abs(r - g) < 18 and abs(g - b) < 24 and r > 75:
                groups["steel"].append((r, g, b))
            if r > g * 1.18 and g > b * 1.13 and r > 50:
                groups["wood"].append((r, g, b))
    defaults = {
        "upholstery": (39, 49, 63),
        "steel": (154, 155, 147),
        "wood": (123, 50, 23),
    }
    from PIL import Image, ImageFilter

    textures = {}
    for key, pixels in groups.items():
        if not pixels:
            textures[key] = Image.new("RGBA", (32, 32), defaults[key] + (255,))
            continue
        stride = max(1, len(pixels) // 1024)
        samples = pixels[::stride][:1024]
        base = tuple(round(sum(p[i] for p in samples) / len(samples)) for i in range(3))
        light = [round((p[0] * 0.299 + p[1] * 0.587 + p[2] * 0.114)) for p in samples]
        mean_light = sum(light) / len(light)
        tile = Image.new("RGBA", (32, 32))
        for i in range(1024):
            j = (i * 29 + (i // 32) * 7) % len(samples)
            delta = max(-7, min(7, round(light[j] - mean_light)))
            rgb = tuple(max(0, min(255, c + delta)) for c in base)
            tile.putpixel((i % 32, i // 32), rgb + (255,))
        textures[key] = tile.filter(ImageFilter.GaussianBlur(1.25))
    return textures


def source_face_tiles(source_art):
    from PIL import Image

    reference = Image.new("RGBA", (512, 384), (0, 0, 0, 0))
    for name in sorted(NAMES):
        values, art = source_art[name]
        gx, gy = SECTION_GRIDS[name]
        reference.alpha_composite(
            art, (128 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
        )
    tiles = {}
    pads = [(-0.241, 0.241), (0.259, 0.741), (0.759, 1.241)]
    y0, y1 = 0.033, 0.547
    for index, (x0, x1) in enumerate(pads):
        tile = Image.new("RGBA", (48, 32), (42, 53, 62, 255))
        pixels = []
        valid = []
        for j in range(tile.height):
            v = (j + 0.5) / tile.height
            for i in range(tile.width):
                u = (i + 0.5) / tile.width
                x = x0 + (x1 - x0) * u
                y = y0 + (y1 - y0) * v
                bulge = 0.018 * max(0.0, 1 - max(abs(2 * u - 1), abs(2 * v - 1)))
                z = 0.422 + bulge
                px = 128 + 64 * (x + y)
                py = 256 + 32 * (y - x) - 78.383666 * z
                sx, sy = px - 0.5, py - 0.5
                ax, ay = math.floor(sx), math.floor(sy)
                fx, fy = sx - ax, sy - ay
                samples = [
                    reference.getpixel((ax, ay)),
                    reference.getpixel((ax + 1, ay)),
                    reference.getpixel((ax, ay + 1)),
                    reference.getpixel((ax + 1, ay + 1)),
                ]
                rgb = tuple(
                    round(
                        (samples[0][c] * (1 - fx) + samples[1][c] * fx) * (1 - fy)
                        + (samples[2][c] * (1 - fx) + samples[3][c] * fx) * fy
                    )
                    for c in range(3)
                )
                alpha = min(p[3] for p in samples)
                is_surface = alpha > 70 and rgb[2] > rgb[0] + 4 and rgb[0] < 115
                pixels.append((rgb[0], rgb[1], rgb[2], 255))
                if is_surface:
                    valid.append(len(pixels) - 1)
        valid_pixels = [pixels[k] for k in valid] or pixels
        fallback = tuple(
            round(sum(p[c] for p in valid_pixels) / len(valid_pixels)) for c in range(3)
        )
        for k, p in enumerate(pixels):
            tile.putpixel(
                (k % tile.width, k // tile.width),
                p if k in valid else fallback + (255,),
            )
        tiles[PREFIX + f"upholstery_top_{index}"] = tile
    wood = Image.new("RGBA", (40, 16))
    samples = {}
    for j in range(16):
        z = 0.35 - (0.35 - 0.14) * j / 15
        for i in range(40):
            x = -0.22 + 0.65 * i / 39
            px = 128 + 64 * (x + 0.557)
            py = 256 + 32 * (0.557 - x) - 78.383666 * z
            c = reference.getpixel((math.floor(px), math.floor(py)))
            if c[3] > 120 and c[0] > c[1] * 1.18 and c[1] > c[2] * 1.13 and c[0] > 50:
                samples[i, j] = (*c[:3], 255)
    if not samples:
        raise ValueError("Missing original bench apron finish")
    from collections import deque

    queue = deque(samples)
    while queue:
        i, j = queue.popleft()
        for q in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
            if 0 <= q[0] < 40 and 0 <= q[1] < 16 and q not in samples:
                samples[q] = samples[i, j]
                queue.append(q)
    for q, c in samples.items():
        wood.putpixel(q, c)
    tiles[PREFIX + "wood"] = wood
    return tiles


def segment(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def cushion(mesh, x0, x1, y0, y1, z0, ztop, material, top_material):
    radius = 0.03
    outline = []
    for cx, cy, start in [
        (x1 - radius, y1 - radius, 0),
        (x0 + radius, y1 - radius, math.pi / 2),
        (x0 + radius, y0 + radius, math.pi),
        (x1 - radius, y0 + radius, math.pi * 1.5),
    ]:
        for j in range(4):
            angle = start + j * math.pi / 6
            outline.append(
                (cx + radius * math.cos(angle), cy + radius * math.sin(angle))
            )
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rows = [
        [(cx + (x - cx) * scale, cy + (y - cy) * scale, z) for x, y in outline]
        for z, scale in [
            (z0, 0.96),
            (z0 + 0.015, 1),
            (ztop - 0.018, 1),
            (ztop - 0.008, 0.97),
        ]
    ]
    uv = lambda p: ((p[0] - x0) / (x1 - x0), (p[1] - y0) / (y1 - y0))
    mesh.face(rows[0][::-1], material, [uv(p) for p in rows[0][::-1]])
    for lower, upper in zip(rows, rows[1:]):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            points = [lower[i], lower[j], upper[j], upper[i]]
            mesh.face(points, material, [uv(p) for p in points])
    center = (cx, cy, ztop)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        points = [rows[-1][i], rows[-1][j], center]
        mesh.face(points, top_material, [uv(p) for p in points])


def wood_panel(mesh, x0, x1, y0, y1, z0, z1, material):
    # Lengthwise UVs keep the sampled wood grain in the board's long direction.
    x0, x1 = min(x0, x1), max(x0, x1)
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    faces = [
        ([a, d, c, b], [(0, 0), (0, 1), (1, 1), (1, 0)]),
        ([e, f, g, h], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([a, b, f, e], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([d, h, g, c], [(0, 1), (0, 0), (1, 0), (1, 1)]),
        ([a, e, h, d], [(0, 0), (1, 0), (1, 1), (0, 1)]),
        ([b, c, g, f], [(0, 0), (0, 1), (1, 1), (1, 0)]),
    ]
    for points, uv in faces:
        mesh.face(points, material, uv)


def build_canonical(images, source_art):
    if not all(PREFIX + k in images for k in ("upholstery", "steel", "wood")):
        for key, tile in finish_tiles(source_art).items():
            images[PREFIX + key] = tile
    top_keys = [PREFIX + f"upholstery_top_{i}" for i in range(3)]
    if not all(key in images for key in top_keys):
        for key, tile in source_face_tiles(source_art).items():
            images[key] = tile
    upholstery, steel, wood = (PREFIX + k for k in ("upholstery", "steel", "wood"))
    mesh = Mesh()
    x0, x1 = -0.25, 1.25
    y0, y1 = 0.015, 0.565
    railz = 0.36
    leg_x = (-0.22, 0.50, 1.22)
    leg_y = (0.035, 0.545)
    for x in leg_x:
        for y in leg_y:
            segment(mesh, (x, y, 0), (x, y, railz), 0.014, steel, 8)
    for y in leg_y:
        segment(mesh, (x0, y, railz), (x1, y, railz), 0.014, steel, 8)
        segment(mesh, (x0, y, 0.085), (x1, y, 0.085), 0.011, steel, 8)
    for x in leg_x:
        segment(mesh, (x, y0, railz), (x, y1, railz), 0.014, steel, 8)
        segment(mesh, (x, y0, 0.085), (x, y1, 0.085), 0.011, steel, 8)

    pad_edges = [x0, x0 + 0.5, x0 + 1.0, x1]
    for i in range(3):
        a = pad_edges[i] + 0.009
        b = pad_edges[i + 1] - 0.009
        cushion(
            mesh,
            a,
            b,
            y0 + 0.018,
            y1 - 0.018,
            0.37,
            0.44,
            upholstery,
            PREFIX + f"upholstery_top_{i}",
        )
    # One short, source-visible wood apron below the near side of the frame.
    wood_panel(mesh, -0.22, 0.43, 0.540, 0.557, 0.14, 0.35, wood)
    return mesh


def flat_triangles(mesh):
    result = Mesh()
    for points, material, uv in mesh.faces:
        for i in range(1, len(points) - 1):
            tri = [points[0], points[i], points[i + 1]]
            a = [tri[1][j] - tri[0][j] for j in range(3)]
            b = [tri[2][j] - tri[0][j] for j in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            length = math.sqrt(sum(v * v for v in n))
            if length < 1e-10:
                continue
            normal = tuple(v / length for v in n)
            result.face(tri, material, [uv[0], uv[i], uv[i + 1]], [normal] * 3)
    totals = {}
    for i, (points, material, uv) in enumerate(result.faces):
        if material != PREFIX + "upholstery" and not material.startswith(
            PREFIX + "upholstery_top_"
        ):
            continue
        normal = result.face_normals[i][0]
        for point in points:
            total = totals.setdefault(point, [0.0, 0.0, 0.0])
            for j in range(3):
                total[j] += normal[j]
    for i, (points, material, uv) in enumerate(result.faces):
        if material != PREFIX + "upholstery" and not material.startswith(
            PREFIX + "upholstery_top_"
        ):
            continue
        flat = result.face_normals[i][0]
        normals = []
        for point in points:
            total = totals[point]
            length = math.sqrt(sum(v * v for v in total))
            candidate = tuple(v / length for v in total)
            normals.append(
                candidate
                if sum(candidate[j] * flat[j] for j in range(3)) > 0.28
                else flat
            )
        result.face_normals[i] = normals
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Chair2 requires both original grid sections")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = build_canonical(images, source_art).transformed(270, dy=1)
    local = whole.transformed(dx=-gx, dy=-gy)
    section = flat_triangles(partition(local, dict(props, _GridCells=CELLS)))
    return (
        section,
        "Two-cell low upholstered bench with three separate dark cushions, supported silver tube frame and one short original wood side apron",
    )
