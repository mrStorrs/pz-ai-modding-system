"""Source-projected wood counter with the visible office contents modeled separately."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh

NAME = "shisan_rpd7_10"
PREFIX = "east_office_lockers2_"
VIEW = (0.6123724357, 0.6123724357, 0.5)


def source_canvas(source_art):
    values, art = source_art[NAME]
    _, _, _, _, ox, oy, w, h = values
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (ox, oy))
    return canvas


def sampled(images, key, source, rect):
    if key not in images:
        crop = source.crop(rect).convert("RGBA")
        if min(p[3] for p in crop.getdata()) < 240:
            raise ValueError("Non-surface pixels in counter finish: " + key)
        crop.putalpha(255)
        images[key] = crop.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def counter_finish(images, source):
    key = PREFIX + "countertop"
    if key in images:
        return key
    samples = []
    for y in range(148, 181):
        for x in range(20, 48):
            r, g, b, a = source.getpixel((x, y))
            if a >= 240 and y < 160 + 0.5 * x and r > g * 1.25 and g > b * 1.3:
                samples.append((r, g, b))
    if not samples:
        raise ValueError("No observed counter-top wood color")
    target = [sorted(p[c] for p in samples)[len(samples) // 2] for c in range(3)]
    patch = source.crop((20, 184, 35, 195))
    raw = list(patch.getdata())
    if min(p[3] for p in raw) < 240:
        raise ValueError("Hidden counter grain includes non-wood pixels")
    means = [sum(p[c] for p in raw) / len(raw) for c in range(3)]
    patch.putdata(
        [
            tuple(
                max(0, min(255, round(target[c] + 0.6 * (p[c] - means[c]))))
                for c in range(3)
            )
            + (255,)
            for p in raw
        ]
    )
    images[key] = patch.resize((64, 64), Image.Resampling.BICUBIC)
    return key


def source_uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - 78.383666 * z
    return (max(0, min(1, (u - 0.5) / 95)), max(0, min(1, (v - 130 - 0.5) / 125)))


def projected_field(images, source, material, polygon=None, exclude=()):
    keys = tuple(material + "_source_" + axis for axis in "xy")
    if keys[0] in images:
        return keys
    mask = Image.new("L", source.size, 0 if polygon else 255)
    draw = ImageDraw.Draw(mask)
    if polygon:
        draw.polygon(polygon, fill=255)
    for points in exclude:
        draw.polygon(points, fill=0)
    if exclude and polygon is None:
        mask = mask.filter(ImageFilter.MinFilter(5))
    texture = images[material]
    field = Image.new("RGBA", (96, 126))
    for y in range(126):
        for x in range(96):
            original = source.getpixel((x, y + 130))
            background = texture.getpixel(
                (x % texture.width, (y + 130) % texture.height)
            )
            a = original[3] / 255 if mask.getpixel((x, y + 130)) else 0
            if material == PREFIX + "wood_case" and not (
                original[0] > original[1] * 1.15 and original[1] > original[2] * 1.12
            ):
                a = 0
            field.putpixel(
                (x, y),
                tuple(
                    round(original[c] * a + background[c] * (1 - a)) for c in range(3)
                )
                + (255,),
            )
    for key, shade in zip(keys, (0.755, 0.79)):
        image = field.copy()
        image.putdata(
            [
                tuple(min(255, round(c / shade)) for c in p[:3]) + (255,)
                for p in field.getdata()
            ]
        )
        images[key] = image
    return keys


def face_normal(points):
    a, b, c = points[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    return tuple(q / length for q in n) if length else (0, 0, 0)


def box(mesh, bounds, side, artmat, topmat=None, threshold=0.04):
    start = len(mesh.faces)
    mesh.box(*bounds, side)
    for i in range(start, len(mesh.faces)):
        points, _, _ = mesh.faces[i]
        n = face_normal(points)
        if n[2] > 0.8:
            mesh.faces[i] = (points, topmat or side, [(0, 1), (1, 1), (1, 0), (0, 0)])
        elif artmat and sum(n[j] * VIEW[j] for j in range(3)) > threshold:
            material = artmat[max(range(2), key=lambda j: abs(n[j]))]
            mesh.faces[i] = (points, material, [source_uv(p) for p in points])
        else:
            mesh.faces[i] = (points, side, [(0, 1), (1, 1), (1, 0), (0, 0)])


def brick(mesh, front, normal, thickness, material):
    back = [tuple(p[j] - thickness * normal[j] for j in range(3)) for p in front]
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    mesh.face(front, material, uv)
    mesh.face(back[::-1], material, uv)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[i], back[i], back[j], front[j]], material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None or NAME not in source_art:
        raise ValueError("verified East Office Lockers2 source required")
    if (
        props.get("CustomName") != "Lockers2"
        or props.get("Material") != "Wood"
        or props.get("container") != "counter"
    ):
        raise ValueError("unexpected Lockers2 metadata")
    source = source_canvas(source_art)
    wood = sampled(images, PREFIX + "wood_case", source, (15, 195, 42, 211))
    topwood = counter_finish(images, source)
    sidewood = sampled(images, PREFIX + "wood_side", source, (73, 205, 83, 221))
    pages = sampled(images, PREFIX + "paper_edges", source, (14, 151, 22, 158))
    paper_top = sampled(images, PREFIX + "paper_cover", source, (14, 144, 21, 147))
    cream = sampled(images, PREFIX + "cardboard", source, (73, 167, 83, 178))
    cream_top = sampled(images, PREFIX + "cardboard_top", source, (67, 150, 76, 153))
    red = sampled(images, PREFIX + "red_folder", source, (23, 155, 28, 162))
    navy = sampled(images, PREFIX + "binder_spine", source, (46, 167, 48, 174))
    pale = sampled(images, PREFIX + "binder_cover", source, (41, 166, 42, 173))
    paper_polygon = [(3, 147), (14, 138), (29, 145), (30, 158), (19, 165), (3, 159)]
    cream_polygon = [(49, 156), (70, 143), (90, 154), (90, 179), (65, 192), (49, 183)]
    red_polygon = [(17, 150), (43, 150), (44, 174), (17, 172)]
    binders_polygon = [(38, 156), (52, 156), (52, 185), (38, 180)]
    wood_art = projected_field(
        images,
        source,
        wood,
        exclude=(paper_polygon, cream_polygon, red_polygon, binders_polygon),
    )
    paper_art = projected_field(images, source, pages, paper_polygon)
    parcel_art = projected_field(
        images, source, cream, cream_polygon, exclude=(binders_polygon,)
    )
    mesh = Mesh()
    # Closed counter carcass: plain front and end panels in the source, no unsupported drawer hardware.
    box(mesh, (-0.53, 0.455, 0.015, 0.469, 0.14, 0.76), wood, wood_art)
    # Overhanging wooden top covers the carcass and carries the observed clutter.
    box(mesh, (-0.51, 0.455, 0.015, 0.47, 0.74, 0.82), topwood, wood_art)
    # Four short square wood supports meet both the floor and the carcass bottom.
    for x in (-0.485, 0.415):
        for y in (0.055, 0.42):
            shift = 0.02 if y > 0.2 else 0
            box(
                mesh,
                (x + shift - 0.03, x + shift + 0.03, y - 0.03, y + 0.03, 0, 0.17),
                sidewood,
                wood_art,
            )
    # Left: a supported stack of paper-bound books/files with alternating cream and ochre page edges.
    bookx = (-0.552, -0.352)
    booky = (0.2266, 0.3666)
    z = 0.82
    for i, (cover, thickness, dx, dy, top) in enumerate(
        (
            (pages, 0.055, 0, 0, pages),
            (cream, 0.052, 0.012, -0.008, cream),
            (pages, 0.013, -0.006, 0.006, paper_top),
        )
    ):
        box(
            mesh,
            (
                bookx[0] + dx,
                bookx[1] + dx,
                booky[0] + dy,
                booky[1] + dy,
                z,
                z + thickness,
            ),
            cover,
            paper_art,
            top,
        )
        z += thickness
    # The observed red volume is a leaning book, not a flat folder.
    n = (0, 0.741636, 0.670802)
    z0 = 0.82 + 0.03 * n[2]
    uu = (18 - 64) / 64
    vv = (164 - 224 + 78.383666 * z0) / 32
    origin = ((uu + vv) / 2, (vv - uu) / 2, z0)
    width = (0.25, 0, 0)
    lean = (0, -0.109375, 0.1212)

    def point(a, b):
        return tuple(origin[j] + a * width[j] + b * lean[j] for j in range(3))

    front = [point(0, 0), point(0, 1), point(1, 1), point(1, 0)]
    brick(mesh, front, n, 0.03, pages)
    # The pale rear leaf completes the observed open file and supports its lean.
    upper0 = tuple(front[1][j] - 0.003 * n[j] for j in range(3))
    upper1 = tuple(front[2][j] - 0.003 * n[j] for j in range(3))
    lower0 = (origin[0], 0.27, 0.82)
    lower1 = (origin[0] + 0.25, 0.27, 0.82)
    direction = (0, upper0[1] - 0.27, upper0[2] - 0.82)
    rear_normal = (0, -direction[2], direction[1])
    ll = math.sqrt(sum(v * v for v in rear_normal))
    rear_normal = tuple(v / ll for v in rear_normal)
    brick(mesh, [lower0, lower1, upper1, upper0], rear_normal, 0.006, paper_top)
    cover = [
        point(0.025, 0.035),
        point(0.025, 0.965),
        point(0.90, 0.965),
        point(0.90, 0.035),
    ]
    cover = [tuple(p[j] + 0.0015 * n[j] for j in range(3)) for p in cover]
    brick(mesh, cover, n, 0.004, red)
    for xa, xb, top in [(0.095, 0.15, 1.04), (0.162, 0.222, 1.065)]:
        box(mesh, (xa, xb, 0.36, 0.46, 0.82, top), pale, None, pale)
        box(mesh, (xa + 0.009, xb - 0.009, 0.456, 0.464, 0.824, top), navy, None, navy)
    box(mesh, (0.23, 0.48, 0.10, 0.45, 0.82, 1.13), cream, parcel_art, cream_top)
    return (
        mesh,
        "Wood office counter on four finite feet with stacked papers, an open leaning red file, two real upright navy binders and an opaque cream parcel",
    )
