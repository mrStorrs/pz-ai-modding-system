"""Source-shaped metal laboratory sink for the Estate 39 movable sink sprite."""

import math
from PIL import Image
from model_geometry import Mesh


def _sampled_material(images, image, name, region, fallback, sample="mode"):
    key = "estate_lab_sink_" + name
    if key in images:
        return key
    crop = image.crop(region).convert("RGBA")
    pixels = [p[:3] for p in crop.getdata() if p[3] > 200]
    if pixels:
        counts = {}
        for color in pixels:
            counts[color] = counts.get(color, 0) + 1
        if sample == "median":
            pixels.sort(key=lambda c: sum(c) / 3)
            rgb = pixels[len(pixels) // 2]
        elif sample == "bright":
            rgb = max(counts, key=lambda c: (sum(c), counts[c]))
        elif sample == "dark":
            rgb = min(counts, key=lambda c: (sum(c), -counts[c]))
        else:
            rgb = max(counts, key=counts.get)
    else:
        rgb = fallback
    tex = Image.new("RGBA", (1, 1), tuple(rgb) + (255,))
    images[key] = tex
    return key


def _rounded_ring(cx, cy, rx, ry, cut, z):
    return [
        (cx - rx + cut, cy - ry, z),
        (cx + rx - cut, cy - ry, z),
        (cx + rx, cy - ry + cut, z),
        (cx + rx, cy + ry - cut, z),
        (cx + rx - cut, cy + ry, z),
        (cx - rx + cut, cy + ry, z),
        (cx - rx, cy + ry - cut, z),
        (cx - rx, cy - ry + cut, z),
    ]


def _closed_basin(mesh, cx, cy, metal, inner, rim):
    outer_bottom = _rounded_ring(cx, cy, 0.175, 0.139, 0.047, 0.84)
    outer_top = _rounded_ring(cx, cy, 0.226, 0.190, 0.062, 1.01)
    inner_top = _rounded_ring(cx, cy, 0.195, 0.157, 0.053, 1.01)
    inner_floor = _rounded_ring(cx, cy, 0.145, 0.105, 0.040, 0.935)
    mesh.face(list(reversed(outer_bottom)), metal)
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]], metal)
        mesh.face([outer_top[i], outer_top[j], inner_top[j], inner_top[i]], rim)
        mesh.face([inner_top[i], inner_top[j], inner_floor[j], inner_floor[i]], inner)
    mesh.face(inner_floor, inner)


def _cylinder_z(mesh, x, y, z, radius, height, material, sides=10):
    bottom = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    top = [(px, py, z + height) for px, py, _ in bottom]
    mesh.face(list(reversed(bottom)), material)
    mesh.face(top, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("source floor plate has fewer than three boundary points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _source_floor_plate(
    mesh, images, image, values, name, facing, lower, steel, chrome, dark, lower_rgb
):
    ox, oy = values[4], values[5]
    source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (ox, oy))
    alpha = source.getchannel("A")
    boundary = set()
    for y in range(180, 256):
        for x in range(128):
            if alpha.getpixel((x, y)) < 128:
                continue
            if x == 0 or alpha.getpixel((x - 1, y)) < 128:
                boundary.add((x, y))
                boundary.add((x, y + 1))
            if x == 127 or alpha.getpixel((x + 1, y)) < 128:
                boundary.add((x + 1, y))
                boundary.add((x + 1, y + 1))
            if y == 180 or alpha.getpixel((x, y - 1)) < 128:
                boundary.add((x, y))
                boundary.add((x + 1, y))
            if y == 255 or alpha.getpixel((x, y + 1)) < 128:
                boundary.add((x, y + 1))
                boundary.add((x + 1, y + 1))
    hull = _convex_hull(boundary)
    texture = Image.new("RGBA", (128, 76), tuple(lower_rgb) + (255,))
    texture.alpha_composite(source.crop((0, 180, 128, 256)))
    centers = (
        ((58.5, 91.5), (18.5, 112.5))
        if facing == "E"
        else ((18.5, 91.5), (58.5, 112.5))
    )
    texture.putalpha(255)
    texture_key = "estate_lab_sink_" + name + "_floor_finish"
    images[texture_key] = texture

    turns = {"S": 0, "E": 270, "N": 180, "W": 90}
    angle = math.radians(turns.get(facing, 0))
    c, s = math.cos(angle), math.sin(angle)
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    top, bottom, uvs = [], [], []
    for px, py in hull:
        # The projected contour is the measured physical footprint of a floor
        # plate. Solve the actual source camera at its visible top surface.
        u, v, z = px, py, 0.018
        xf = (u - 64) / 128 + (v - 224 + 78.383666 * z) / 64
        yf = -(u - 64) / 128 + (v - 224 + 78.383666 * z) / 64
        xf -= tx
        yf -= ty
        x, y = c * xf + s * yf, -s * xf + c * yf
        top.append((x, y, z))
        bottom.append((x, y, 0.0))
        uvs.append((px / 128, (py - 180) / 76))
    for i in range(1, len(top) - 1):
        mesh.face(
            [top[0], top[i], top[i + 1]], texture_key, [uvs[0], uvs[i], uvs[i + 1]]
        )
        mesh.face([bottom[0], bottom[i + 1], bottom[i]], lower)
    for i in range(len(top)):
        j = (i + 1) % len(top)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], lower)

    for px, py in centers:
        u, v, z = px + ox, py + oy, 0.018
        xf = (u - 64) / 128 + (v - 224 + 78.383666 * z) / 64 - tx
        yf = -(u - 64) / 128 + (v - 224 + 78.383666 * z) / 64 - ty
        x, y = c * xf + s * yf, -s * xf + c * yf
        _cylinder_z(mesh, x, y, 0.018, 0.024, 0.006, chrome, 12)
        _cylinder_z(mesh, x, y, 0.024, 0.015, 0.002, steel, 12)
        _cylinder_z(mesh, x, y, 0.026, 0.004, 0.001, dark, 8)


def _upper_source_finish(images, image, values, name, steel_rgb):
    key = "estate_lab_sink_" + name + "_upper_source_finish"
    if key not in images:
        ox, oy = values[4], values[5]
        source = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        source.alpha_composite(image.convert("RGBA"), (ox, oy))
        tex = Image.new("RGBA", (128, 256), tuple(steel_rgb) + (255,))
        tex.alpha_composite(source.crop((0, 0, 128, 180)), (0, 0))
        tex.putalpha(255)
        images[key] = tex
    return key


def _apply_source_finish(mesh, first_face, material):
    camera = (0.519615, 0.69282, 0.5)
    for index in range(first_face, len(mesh.faces)):
        points, old_material, uv = mesh.faces[index]
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * camera[i] for i in range(3)) <= 1e-9:
            continue
        mapped = []
        for x, y, z in points:
            px = 64 + 64 * (x - y)
            py = 224 + 32 * (x + y) - 78.383666 * z
            mapped.append((max(0.0, min(1.0, px / 128)), max(0.0, min(1.0, py / 256))))
        mesh.faces[index] = (points, material, mapped)


def _rod(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def _orient(mesh, facing):
    turns = {"S": 0, "E": 270, "N": 180, "W": 90}
    angle = math.radians(turns.get(facing, 0))
    c, s = math.cos(angle), math.sin(angle)
    # Tile geometry shows separate native pivots for the two original facings.
    # These measured shifts put each source canvas back on its actual local anchor.
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = (
            [(c * x - s * y + tx, s * x + c * y + ty, z) for x, y, z in points],
            material,
            uv,
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in ("robin_cooking01_54", "robin_cooking01_55"):
        return None

    # These medians come from distinct opaque source regions: steel body, basin
    # shadow and chrome highlights. Variant-specific keys prevent cross-facing
    # reuse when the source crop has a different cast.
    steel = _sampled_material(
        images, image, name + "_steel", (16, 4, 62, 54), (107, 112, 115)
    )
    cavity = _sampled_material(
        images, image, name + "_cavity", (36, 26, 48, 37), (110, 117, 122)
    )
    chrome = _sampled_material(
        images, image, name + "_chrome", (23, 8, 57, 29), (203, 212, 217), "bright"
    )
    dark = _sampled_material(
        images, image, name + "_drain", (36, 26, 48, 37), (79, 87, 93), "dark"
    )
    lower = _sampled_material(
        images, image, name + "_lower_plate", (10, 75, 70, 115), (71, 80, 83), "median"
    )
    m = Mesh()

    # Build the detached lower artwork as a thin source-shaped floor plate
    # with two physical end recesses; its exact function remains uncertain.
    lower_rgb = images[lower].getpixel((0, 0))[:3]
    _source_floor_plate(
        m,
        images,
        image,
        values,
        name,
        props.get("Facing", "S"),
        lower,
        steel,
        chrome,
        dark,
        lower_rgb,
    )
    upper_start = len(m.faces)

    # Wall mounting rails sit behind the visible backsplash and reach the
    # native wall plane at local Y=-0.5 without changing the source-facing art.
    facing = props.get("Facing", "S")
    shift = -14.5 if facing == "E" else 12.5 if facing == "S" else 0.0
    tx, ty = shift / 128, -shift / 128
    wall_offset = tx if facing == "E" else ty
    wall_back = -0.5 - wall_offset
    m.box(-0.12, -0.07, wall_back, -0.238, 0.68, 0.90, steel)
    m.box(-0.12, -0.07, -0.252, -0.12, 0.80, 0.858, steel)

    # Wall-side backsplash and real basin cavity.
    m.box(-0.24, 0.24, -0.245, -0.215, 0.78, 1.16, steel)
    m.box(-0.245, 0.245, -0.254, -0.224, 0.76, 0.80, dark)

    # Closed shell with an open top and a real inset basin floor.
    _closed_basin(m, 0.0, 0.015, steel, cavity, chrome)
    # Drain is a recessed dark metal ring on the actual basin floor.
    _cylinder_z(m, 0.0, 0.010, 0.933, 0.026, 0.007, chrome, 12)
    _cylinder_z(m, 0.0, 0.010, 0.938, 0.014, 0.005, dark, 12)

    # Two valve stems and cross grips plus a forward-reaching curved spout.
    for x in (-0.115, 0.115):
        _cylinder_z(m, x, -0.115, 0.991, 0.022, 0.074, chrome, 10)
        _cylinder_z(m, x, -0.115, 1.061, 0.032, 0.022, steel, 10)
        _rod(
            m, (x - 0.036, -0.115, 1.075), (x + 0.036, -0.115, 1.075), 0.008, chrome, 6
        )
    _cylinder_z(m, 0.0, -0.145, 0.990, 0.018, 0.17, chrome, 10)
    _rod(m, (0.0, -0.145, 1.16), (0.0, -0.095, 1.20), 0.014, chrome, 10)
    _rod(m, (0.0, -0.095, 1.20), (0.0, -0.010, 1.20), 0.014, chrome, 10)
    _rod(m, (0.0, -0.010, 1.20), (0.0, 0.020, 1.165), 0.012, chrome, 10)
    for y, z in ((-0.145, 1.16), (-0.095, 1.20), (-0.010, 1.20)):
        m.ellipsoid(0, y, z, 0.014, 0.014, 0.014, chrome, sides=8, rings=4)

    m = _orient(m, props.get("Facing", "S"))
    source_finish = _upper_source_finish(
        images, image, values, name, images[steel].getpixel((0, 0))[:3]
    )
    _apply_source_finish(m, upper_start, source_finish)
    return (
        m,
        "Estate 39 steel sink with basin cavity, paired controls, wall-contacting backsplash, concealed wall rail and separate source-shaped floor plate",
    )
