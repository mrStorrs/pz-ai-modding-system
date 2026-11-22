"""Source-fitted Ro-Miku Pub-L pendant sign and wall-mounted arm."""

import math

from PIL import Image, ImageEnhance

from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_light_47"
PREFIX = "estate_robin_light_47_"
CANVAS = (128, 256)
WALL_X = -0.5
K = 78.383666
FACE_Y = 0.39


def restore(values, image):
    if values[6:8] != list(CANVAS):
        raise ValueError(f"Unexpected canvas: {values[6:8]}")
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def xyz(u, v, y=FACE_Y):
    x = y + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return x, y, z


def tex_crop(canvas, key, box, images, opaque_rgb=None):
    crop = canvas.crop(box).convert("RGBA")
    if opaque_rgb is not None:
        base = Image.new("RGBA", crop.size, (*opaque_rgb, 255))
        base.alpha_composite(crop)
        crop = base
    if key not in images:
        images[key] = crop
    return key


def source_wood(canvas, key, box, images):
    crop = canvas.crop(box).convert("RGBA")
    source = crop.load()
    candidates = []
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = source[x, y]
            if a >= 128 and r > g * 1.22 and g > b * 1.18:
                candidates.append((x, y))
    if not candidates:
        raise ValueError("No source wood pixels in the measured wood crop")
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = source[x, y]
            if a < 128 or not (r > g * 1.22 and g > b * 1.18):
                px, py = min(
                    candidates, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2
                )
                source[x, y] = source[px, py]
            else:
                source[x, y] = (r, g, b, 255)
    crop = ImageEnhance.Brightness(crop).enhance(1.25)
    if key not in images:
        images[key] = crop
    return key


def source_sign(canvas, key, box, images):
    if key not in images:
        crop = canvas.crop(box).convert("RGBA")
        base = Image.new("RGBA", crop.size, (34, 37, 36, 255))
        base.alpha_composite(crop)
        images[key] = ImageEnhance.Brightness(base).enhance(1.26)
    return key


def source_tint(canvas, key, box, images, color, brightness=1.0):
    if key not in images:
        crop = canvas.crop(box).convert("RGBA")
        base = Image.new("RGBA", crop.size, (*color, 255))
        base.alpha_composite(crop)
        images[key] = ImageEnhance.Brightness(base).enhance(brightness)
    return key


def prism(mesh, uv_poly, y_front, thickness, material, back_material, uv_box=None):
    """Close an XZ-plane polygon with its source-facing side pointing +Y."""
    x0 = min(u for u, _ in uv_poly) if uv_box is None else uv_box[0]
    v0 = min(v for _, v in uv_poly) if uv_box is None else uv_box[1]
    x1 = max(u for u, _ in uv_poly) if uv_box is None else uv_box[2]
    v1 = max(v for _, v in uv_poly) if uv_box is None else uv_box[3]
    uv = [
        ((u - x0) / max(1.0, x1 - x0), (v - v0) / max(1.0, v1 - v0)) for u, v in uv_poly
    ]
    front = [xyz(u, v, y_front) for u, v in uv_poly]
    back = [xyz(u, v, y_front - thickness) for u, v in uv_poly]
    mesh.face(front, material, uv)
    mesh.face(back[::-1], back_material, uv[::-1])
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], back[i], back[j], front[j]], back_material)


def add_source_rod(mesh, a, b, radius, material, y=0.30, sides=8):
    mesh.segment(xyz(a[0], a[1], y), xyz(b[0], b[1], y), radius, material, sides)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("Facing") != "E"
        or "attachedW" not in props
        or props.get("MoveType") != "WallObject"
    ):
        raise ValueError("Unexpected Pub-L placement metadata")
    canvas = restore(values, image)
    wood = source_wood(canvas, PREFIX + "wood_source", (7, 50, 21, 80), images)
    beam_mat = source_wood(canvas, PREFIX + "beam_source", (11, 51, 61, 80), images)
    sign = source_sign(canvas, PREFIX + "sign_source", (19, 64, 49, 108), images)
    black = PREFIX + "charcoal"
    teal = PREFIX + "frame_teal"
    pale = PREFIX + "cord_pale"
    blue = PREFIX + "blue_globe"
    red = PREFIX + "red_pendant"
    red_print = source_tint(
        canvas,
        PREFIX + "red_pendant_source",
        (52, 112, 60, 126),
        images,
        (150, 55, 43),
        1.15,
    )
    darkwood = PREFIX + "wood_back"
    for key, rgb in (
        (black, (34, 37, 36)),
        (teal, (101, 164, 158)),
        (pale, (185, 232, 220)),
        (blue, (78, 160, 188)),
        (red, (175, 110, 85)),
        (darkwood, (64, 43, 29)),
    ):
        if key not in images:
            images[key] = Image.new("RGBA", (16, 16), (*rgb, 255))

    mesh = Mesh()

    # The west-wall plate and the arm are joined at the wall edge. The visible
    # source-facing plate/arm remain on their measured XZ plane.
    mesh.box(WALL_X, WALL_X + 0.035, 0.30, 0.39, 1.82, 2.17, wood)
    arm_poly = [(11, 53), (14, 51), (60, 74), (59, 78)]
    prism(mesh, arm_poly, 0.42, 0.07, beam_mat, darkwood, (11, 51, 60, 78))
    mesh.box(-0.49, -0.43, 0.34, 0.39, 2.10, 2.16, wood)

    # The hanging panel is a closed finite slab. Its face carries the exact
    # observed cyan frame and dark printed sign; rails below add real relief.
    panel = [(20, 66), (47, 79), (47, 105), (20, 92)]
    prism(mesh, panel, 0.395, 0.055, sign, black, (19, 64, 49, 108))

    # Two dark hanger straps join the arm underside to the board crown.
    add_source_rod(mesh, (27.5, 61), (27.5, 70), 0.009, black, 0.40)
    add_source_rod(mesh, (40.0, 67), (40.0, 76), 0.009, black, 0.40)

    # Raised narrow edging follows all four actual board edges, with corners
    # physically meeting the matching frame segments.
    for a, b in zip(panel, panel[1:] + panel[:1]):
        mesh.segment(xyz(a[0], a[1], 0.400), xyz(b[0], b[1], 0.400), 0.010, teal, 8)
    inner = [(21.8, 68), (45.2, 79.3), (45.2, 102.5), (21.8, 91.2)]
    for a, b in zip(inner, inner[1:] + inner[:1]):
        mesh.segment(xyz(a[0], a[1], 0.399), xyz(b[0], b[1], 0.399), 0.0045, pale, 6)

    # The fine right-hand strand is a cord with individually supported beads.
    cord_x = 55.4
    add_source_rod(mesh, (cord_x, 75.3), (cord_x, 108), 0.0042, teal, 0.395, 6)
    for index, v in enumerate((77, 81, 85, 89, 93, 97, 101)):
        x, y, z = xyz(cord_x, v, 0.395)
        link = Mesh()
        link.torus(0, 0, 0, 0.011, 0.0035, pale, 8, 4)
        for points, material, uv in link.faces:
            if index % 2:
                transformed = [(x + a, y - c, z + b) for a, b, c in points]
            else:
                transformed = [(x + c, y + a, z + b) for a, b, c in points]
            mesh.face(transformed, material, uv)

    globe = xyz(54.5, 109.5, 0.395)
    mesh.ellipsoid(*globe, 0.040, 0.030, 0.069, blue, 12, 5)
    lip = PREFIX + "glaze_reflection"
    images[lip] = Image.new("RGBA", (4, 4), (131, 204, 204, 255))
    for theta in (-0.65, 0.50, 2.39):
        profile = []
        for i in range(7):
            angle = -1.38 + 2.76 * i / 6
            profile.append(
                (
                    globe[0] + 0.040 * math.cos(angle) * math.cos(theta),
                    globe[1] + 0.031 * math.cos(angle) * math.sin(theta),
                    globe[2] + 0.069 * math.sin(angle),
                )
            )
        for a, b in zip(profile, profile[1:]):
            mesh.segment(a, b, 0.0034, lip, 5)
    drop_top = xyz(54.8, 113.2, 0.39)
    mesh.segment(drop_top, xyz(54.8, 115.0, 0.39), 0.009, red, 6)
    tassel = [(53.5, 114), (57.5, 114), (57.3, 123), (54.5, 124)]
    prism(mesh, tassel, 0.406, 0.036, red_print, red, (52, 112, 60, 126))
    for u in (54.5, 55.6, 56.8):
        add_source_rod(mesh, (u, 118.0), (u, 125.0), 0.0026, red, 0.398, 5)

    return (
        mesh,
        "Closed west-wall-supported timber cantilever with framed source-printed pub sign, twin hangers, beaded drop, blue globe and red pendant",
    )
